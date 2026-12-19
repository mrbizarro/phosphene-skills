#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Salomon Ptasevich (Mr Bizarro) / Phosphene contributors
"""Generate Final Cut Pro & DaVinci Resolve FCPXML 1.11 timelines from local Phosphene renders.

Zero external dependencies (Python 3.9+ standard library only). Inspects local
video clips, transparent RGBA PNG overlays, 48 kHz music tracks, 24 kHz spoken
dialogue WAVs, and SRT/WebVTT captions, then emits a standards-compliant
FCPXML 1.11 document ready for Final Cut Pro (10.6+ / 11) and DaVinci Resolve
(18 / 19 / 20) via File -> Import -> XML / Timeline.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import platform
import re
import shutil
import struct
import subprocess
import sys
import urllib.parse
import wave
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from typing import Iterable, List, Optional, Sequence, Tuple

# Canonical Apple FCPXML rational frame durations: (frame_num, frame_den, format_suffix, drop_frame)
FPS_RATIONALS: dict[str, Tuple[int, int, str, bool]] = {
    "23.976": (1001, 24000, "2398", False),
    "23.98": (1001, 24000, "2398", False),
    "24": (100, 2400, "24", False),
    "25": (100, 2500, "25", False),
    "29.97": (1001, 30000, "2997", False),
    "29.97df": (1001, 30000, "2997", True),
    "30": (100, 3000, "30", False),
    "48": (100, 4800, "48", False),
    "50": (100, 5000, "50", False),
    "59.94": (1001, 60000, "5994", False),
    "60": (100, 6000, "60", False),
}

BASIC_TITLE_UID = (
    ".../Titles.localized/Bumper:Opener.localized/"
    "Basic Title.localized/Basic Title.moti"
)

IMAGE_EXTS = {".png", ".webp", ".jpg", ".jpeg", ".tif", ".tiff", ".heic", ".bmp"}
AUDIO_EXTS = {".wav", ".aif", ".aiff", ".m4a", ".mp3", ".aac", ".flac", ".caf", ".ogg"}


@dataclass(frozen=True)
class MediaInfo:
    path: Path
    kind: str  # "video", "image", "audio"
    duration_s: float
    width: int = 0
    height: int = 0
    has_video: bool = False
    has_audio: bool = False
    sample_rate: int = 48000
    channels: int = 2


@dataclass(frozen=True)
class CaptionCue:
    index: int
    start_s: float
    end_s: float
    text: str


def resolve_fps(fps_value: str) -> Tuple[int, int, str, bool]:
    """Return (frame_num, frame_den, format_fps_tag, is_drop_frame) for an FPS string."""
    key = str(fps_value).strip().lower()
    if key in FPS_RATIONALS:
        return FPS_RATIONALS[key]
    try:
        val = float(key)
    except ValueError as exc:
        raise ValueError(f"Unsupported --fps value: {fps_value!r}") from exc
    if val <= 0:
        raise ValueError(f"--fps must be positive, got {fps_value!r}")
    for preset_key, spec in FPS_RATIONALS.items():
        if preset_key.endswith("df"):
            continue
        if abs(val - float(preset_key)) < 0.015:
            return spec
    if abs(val - round(val)) < 1e-6:
         whole = int(round(val))
         return (100, whole * 100, str(whole), False)
    den = 100000
    num = max(1, int(round(den / val)))
    return (num, den, f"{val:.2f}".replace(".", ""), False)


def seconds_to_frames(seconds: float, frame_num: int, frame_den: int, minimum: int = 0) -> int:
    """Quantize a floating-point duration or offset in seconds to exact timeline frames."""
    if seconds <= 0:
        return minimum
    raw_frames = (seconds * frame_den) / frame_num
    return max(minimum, int(round(raw_frames)))


def frames_to_fcpxml_time(frames: int, frame_num: int, frame_den: int) -> str:
    """Format an integer frame count as an FCPXML rational time string."""
    if frames <= 0:
        return "0s"
    return f"{frames * frame_num}/{frame_den}s"


def path_to_file_uri(path: Path) -> str:
    """Encode a local filesystem path as an RFC-8089 file:// URI."""
    resolved = path.expanduser().resolve()
    quoted = urllib.parse.quote(resolved.as_posix(), safe="/:")
    return f"file://{quoted}"


def format_name_for(width: int, height: int, fps_tag: str) -> str:
    """Build a descriptive FCPXML video format name."""
    if (width, height) == (1920, 1080):
        return f"FFVideoFormat1080p{fps_tag}"
    if (width, height) == (1280, 720):
        return f"FFVideoFormat720p{fps_tag}"
    if (width, height) == (3840, 2160):
        return f"FFVideoFormat3840x2160p{fps_tag}"
    if (width, height) == (1080, 1920):
        return f"FFVideoFormat1080x1920p{fps_tag}"
    return f"FFVideoFormat{width}x{height}p{fps_tag}"


def _probe_png_dimensions(path: Path) -> Optional[Tuple[int, int]]:
    try:
        with path.open("rb") as fh:
            header = fh.read(24)
        if len(header) >= 24 and header[:8] == b"\x89PNG\r\n\x1a\n" and header[12:16] == b"IHDR":
            width, height = struct.unpack(">II", header[16:24])
            if width > 0 and height > 0:
                return int(width), int(height)
    except OSError:
        return None
    return None


def _probe_wav_stdlib(path: Path) -> Optional[Tuple[float, int, int]]:
    try:
        with wave.open(str(path), "rb") as wf:
            rate = wf.getframerate()
            channels = wf.getnchannels()
            nframes = wf.getnframes()
            if rate > 0:
                return (nframes / float(rate), int(rate), max(1, int(channels)))
    except (OSError, wave.Error, EOFError):
        return None
    return None


def _run_probe_cmd(cmd: Sequence[str], timeout: float = 10.0) -> Optional[str]:
    try:
        proc = subprocess.run(
            list(cmd),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout:
            return proc.stdout
    except (OSError, subprocess.SubprocessError):
        return None
    return None


def _probe_ffprobe(path: Path) -> Optional[dict]:
    ffprobe_bin = shutil.which("ffprobe")
    if not ffprobe_bin or not path.is_file():
        return None
    out = _run_probe_cmd(
        [
            ffprobe_bin,
            "-v",
            "error",
            "-show_format",
            "-show_streams",
            "-of",
            "json",
            str(path),
        ]
    )
    if not out:
        return None
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        return None


def _probe_afinfo(path: Path) -> Optional[Tuple[float, int, int]]:
    afinfo_bin = shutil.which("afinfo")
    if not afinfo_bin or not path.is_file():
        return None
    out = _run_probe_cmd([afinfo_bin, str(path)])
    if not out:
        return None
    dur_match = re.search(r"estimated duration:\s*([0-9]+(?:\.[0-9]+)?)\s*sec", out, re.I)
    fmt_match = re.search(r"Data format:\s*(\d+)\s*ch,\s*(\d+)\s*Hz", out, re.I)
    if not dur_match and not fmt_match:
        return None
    duration = float(dur_match.group(1)) if dur_match else 0.0
    channels = int(fmt_match.group(1)) if fmt_match else 2
    sample_rate = int(fmt_match.group(2)) if fmt_match else 48000
    return (duration, sample_rate, max(1, channels))


def _probe_sips(path: Path) -> Optional[Tuple[int, int]]:
    sips_bin = shutil.which("sips")
    if not sips_bin or not path.is_file():
        return None
    out = _run_probe_cmd([sips_bin, "-g", "pixelWidth", "-g", "pixelHeight", str(path)])
    if not out:
        return None
    w_match = re.search(r"pixelWidth:\s*(\d+)", out)
    h_match = re.search(r"pixelHeight:\s*(\d+)", out)
    if w_match and h_match:
        w, h = int(w_match.group(1)), int(h_match.group(1))
        if w > 0 and h > 0:
            return (w, h)
    return None


def _probe_mdls(path: Path) -> Tuple[Optional[float], Optional[int], Optional[int]]:
    mdls_bin = shutil.which("mdls")
    if not mdls_bin or not path.is_file():
        return (None, None, None)
    out = _run_probe_cmd(
        [
            mdls_bin,
            "-name",
            "kMDItemDurationSeconds",
            "-name",
            "kMDItemPixelWidth",
            "-name",
            "kMDItemPixelHeight",
            str(path),
        ]
    )
    if not out:
        return (None, None, None)
    dur_m = re.search(r"kMDItemDurationSeconds\s*=\s*([0-9]+(?:\.[0-9]+)?)", out)
    w_m = re.search(r"kMDItemPixelWidth\s*=\s*(\d+)", out)
    h_m = re.search(r"kMDItemPixelHeight\s*=\s*(\d+)", out)
    return (
        float(dur_m.group(1)) if dur_m else None,
        int(w_m.group(1)) if w_m else None,
        int(h_m.group(1)) if h_m else None,
    )


def inspect_media(
    raw_path: Path | str,
    expected_kind: str,
    *,
    default_duration_s: float = 5.0,
    default_width: int = 1280,
    default_height: int = 704,
    default_sample_rate: int = 48000,
    use_ffprobe: bool = True,
) -> MediaInfo:
    """Inspect a local media file with ffprobe, stdlib/macOS fallbacks, and safe defaults."""
    path = Path(raw_path)
    ext = path.suffix.lower()

    if expected_kind == "image" or (expected_kind == "auto" and ext in IMAGE_EXTS):
        dims = _probe_png_dimensions(path) if path.is_file() else None
        if dims is None and use_ffprobe:
            ff = _probe_ffprobe(path)
            if ff:
                for stream in ff.get("streams", []):
                    w = int(stream.get("width") or 0)
                    h = int(stream.get("height") or 0)
                    if w > 0 and h > 0:
                        dims = (w, h)
                        break
        if dims is None:
            dims = _probe_sips(path)
        if dims is None:
            _, mw, mh = _probe_mdls(path)
            if mw and mh:
                dims = (mw, mh)
        width, height = dims if dims else (1024, 1024)
        return MediaInfo(
            path=path,
            kind="image",
            duration_s=0.0,
            width=width,
            height=height,
            has_video=True,
            has_audio=False,
            sample_rate=0,
            channels=0,
        )

    if expected_kind == "audio" or (expected_kind == "auto" and ext in AUDIO_EXTS):
        wav_info = _probe_wav_stdlib(path) if (ext == ".wav" and path.is_file()) else None
        if wav_info and wav_info[0] > 0:
            dur, rate, ch = wav_info
            return MediaInfo(
                path=path,
                kind="audio",
                duration_s=dur,
                has_video=False,
                has_audio=True,
                sample_rate=rate,
                channels=ch,
            )
        if use_ffprobe:
            ff = _probe_ffprobe(path)
            if ff:
                fmt_dur = float(ff.get("format", {}).get("duration") or 0.0)
                rate = default_sample_rate
                channels = 2
                stream_dur = 0.0
                for stream in ff.get("streams", []):
                    if stream.get("codec_type") == "audio":
                        rate = int(stream.get("sample_rate") or default_sample_rate)
                        channels = max(1, int(stream.get("channels") or 2))
                        stream_dur = float(stream.get("duration") or 0.0)
                        break
                dur = fmt_dur if fmt_dur > 0 else (stream_dur if stream_dur > 0 else default_duration_s)
                return MediaInfo(
                    path=path,
                    kind="audio",
                    duration_s=dur,
                    has_video=False,
                    has_audio=True,
                    sample_rate=rate,
                    channels=channels,
                )
        af = _probe_afinfo(path)
        if af and af[0] > 0:
            return MediaInfo(
                path=path,
                kind="audio",
                duration_s=af[0],
                has_video=False,
                has_audio=True,
                sample_rate=af[1],
                channels=af[2],
            )
        md_dur, _, _ = _probe_mdls(path)
        return MediaInfo(
            path=path,
            kind="audio",
            duration_s=md_dur if (md_dur and md_dur > 0) else default_duration_s,
            has_video=False,
            has_audio=True,
            sample_rate=default_sample_rate,
            channels=2,
        )

    # Video path inspection
    if use_ffprobe:
        ff = _probe_ffprobe(path)
        if ff:
            fmt_dur = float(ff.get("format", {}).get("duration") or 0.0)
            width, height = default_width, default_height
            has_video = False
            has_audio = False
            rate = 48000
            channels = 2
            v_dur = 0.0
            for stream in ff.get("streams", []):
                ctype = stream.get("codec_type")
                if ctype == "video" and not has_video:
                    has_video = True
                    w = int(stream.get("width") or 0)
                    h = int(stream.get("height") or 0)
                    if w > 0 and h > 0:
                        width, height = w, h
                    v_dur = float(stream.get("duration") or 0.0)
                elif ctype == "audio" and not has_audio:
                    has_audio = True
                    rate = int(stream.get("sample_rate") or 48000)
                    channels = max(1, int(stream.get("channels") or 2))
            dur = fmt_dur if fmt_dur > 0 else (v_dur if v_dur > 0 else default_duration_s)
            return MediaInfo(
                path=path,
                kind="video",
                duration_s=dur,
                width=width,
                height=height,
                has_video=True,
                has_audio=has_audio,
                sample_rate=rate,
                channels=channels,
            )

    md_dur, mw, mh = _probe_mdls(path)
    return MediaInfo(
        path=path,
        kind="video",
        duration_s=md_dur if (md_dur and md_dur > 0) else default_duration_s,
        width=mw if (mw and mw > 0) else default_width,
        height=mh if (mh and mh > 0) else default_height,
        has_video=True,
        has_audio=True,
        sample_rate=48000,
        channels=2,
    )


def _parse_timestamp_seconds(ts: str) -> float:
    ts = ts.strip().replace(",", ".")
    parts = ts.split(":")
    if len(parts) == 3:
        hours, minutes, seconds = int(parts[0]), int(parts[1]), float(parts[2])
        return hours * 3600.0 + minutes * 60.0 + seconds
    if len(parts) == 2:
        minutes, seconds = int(parts[0]), float(parts[1])
        return minutes * 60.0 + seconds
    return float(parts[0])


def parse_subtitles(content: str) -> List[CaptionCue]:
    """Parse SRT or WebVTT subtitle text into ordered CaptionCue items."""
    normalized = content.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    blocks = re.split(r"\n\s*\n", normalized.strip())
    cues: List[CaptionCue] = []
    arrow_re = re.compile(
        r"((?:\d{1,2}:)?\d{2}:\d{2}[,.]\d{1,3})\s*-->\s*((?:\d{1,2}:)?\d{2}:\d{2}[,.]\d{1,3})"
    )
    for block in blocks:
        lines = [ln.strip() for ln in block.split("\n") if ln.strip()]
        if not lines:
            continue
        if lines[0].upper().startswith("WEBVTT") or lines[0].startswith("NOTE"):
            continue
        time_line_idx = -1
        match = None
        for idx, line in enumerate(lines[:3]):
            m = arrow_re.search(line)
            if m:
                time_line_idx = idx
                match = m
                break
        if match is None:
            continue
        start_s = _parse_timestamp_seconds(match.group(1))
        end_s = _parse_timestamp_seconds(match.group(2))
        if end_s <= start_s:
            end_s = start_s + 1.0
        raw_text = "\n".join(lines[time_line_idx + 1 :]).strip()
        clean_text = re.sub(r"<[^>]+>", "", raw_text).strip()
        if not clean_text:
            continue
        cues.append(
            CaptionCue(
                index=len(cues) + 1,
                start_s=start_s,
                end_s=end_s,
                text=clean_text,
            )
        )
    return cues


def build_fcpxml(
    *,
    project_name: str = "Phosphene Cut",
    fps: str = "24",
    videos: Sequence[MediaInfo] = (),
    overlays: Sequence[MediaInfo] = (),
    music_tracks: Sequence[MediaInfo] = (),
    voice_tracks: Sequence[MediaInfo] = (),
    captions: Sequence[CaptionCue] = (),
    title_card: Optional[str] = None,
    overlay_duration_s: Optional[float] = None,
    caption_lang: str = "en",
    srt_mode: str = "captions",
    width_override: Optional[int] = None,
    height_override: Optional[int] = None,
) -> str:
    """Assemble a standards-compliant FCPXML 1.11 timeline document string."""
    if not any([videos, overlays, music_tracks, voice_tracks, captions, title_card]):
        raise ValueError("At least one media input (--video, --overlay, --music, --voice, --srt, or --title) is required.")

    frame_num, frame_den, fps_tag, is_df = resolve_fps(fps)
    tc_format = "DF" if is_df else "NDF"

    seq_w = width_override or (videos[0].width if videos else (overlays[0].width if overlays else 1920))
    seq_h = height_override or (videos[0].height if videos else (overlays[0].height if overlays else 1080))

    fcpxml = ET.Element("fcpxml", {"version": "1.11"})
    resources = ET.SubElement(fcpxml, "resources")

    next_res_num = 1

    def alloc_id() -> str:
        nonlocal next_res_num
        rid = f"r{next_res_num}"
        next_res_num += 1
        return rid

    seq_format_id = alloc_id()
    ET.SubElement(
        resources,
        "format",
        {
            "id": seq_format_id,
            "name": format_name_for(seq_w, seq_h, fps_tag),
            "frameDuration": f"{frame_num}/{frame_den}s",
            "width": str(seq_w),
            "height": str(seq_h),
            "colorSpace": "1-1-1 (Rec. 709)",
        },
    )

    video_format_cache: dict[Tuple[int, int], str] = {(seq_w, seq_h): seq_format_id}
    still_format_cache: dict[Tuple[int, int], str] = {}

    def get_video_format_id(w: int, h: int) -> str:
        key = (w, h)
        if key not in video_format_cache:
            fid = alloc_id()
            ET.SubElement(
                resources,
                "format",
                {
                    "id": fid,
                    "name": format_name_for(w, h, fps_tag),
                    "frameDuration": f"{frame_num}/{frame_den}s",
                    "width": str(w),
                    "height": str(h),
                    "colorSpace": "1-1-1 (Rec. 709)",
                },
            )
            video_format_cache[key] = fid
        return video_format_cache[key]

    def get_still_format_id(w: int, h: int) -> str:
        key = (w, h)
        if key not in still_format_cache:
            fid = alloc_id()
            ET.SubElement(
                resources,
                "format",
                {
                    "id": fid,
                    "name": "FFVideoFormatRateUndefined",
                    "width": str(w),
                    "height": str(h),
                    "colorSpace": "1-13-1",
                },
            )
            still_format_cache[key] = fid
        return still_format_cache[key]

    video_assets: List[Tuple[str, MediaInfo, int, str]] = []
    for vid in videos:
        vid_frames = seconds_to_frames(vid.duration_s, frame_num, frame_den, minimum=1)
        fmt_id = get_video_format_id(vid.width, vid.height)
        aid = alloc_id()
        attrs = {
            "id": aid,
            "name": vid.path.stem,
            "start": "0s",
            "duration": frames_to_fcpxml_time(vid_frames, frame_num, frame_den),
            "hasVideo": "1",
            "format": fmt_id,
        }
        if vid.has_audio:
            attrs.update(
                {
                    "hasAudio": "1",
                    "audioSources": "1",
                    "audioChannels": str(max(1, vid.channels)),
                    "audioRate": str(vid.sample_rate or 48000),
                }
            )
        asset_el = ET.SubElement(resources, "asset", attrs)
        ET.SubElement(
            asset_el,
            "media-rep",
            {"kind": "original-media", "src": path_to_file_uri(vid.path)},
        )
        video_assets.append((aid, vid, vid_frames, fmt_id))

    overlay_assets: List[Tuple[str, MediaInfo]] = []
    for ov in overlays:
        sfmt_id = get_still_format_id(ov.width, ov.height)
        aid = alloc_id()
        asset_el = ET.SubElement(
            resources,
            "asset",
            {
                "id": aid,
                "name": ov.path.stem,
                "start": "0s",
                "duration": "0s",
                "hasVideo": "1",
                "format": sfmt_id,
            },
        )
        ET.SubElement(
            asset_el,
            "media-rep",
            {"kind": "original-media", "src": path_to_file_uri(ov.path)},
        )
        overlay_assets.append((aid, ov))

    music_assets: List[Tuple[str, MediaInfo, int]] = []
    for mus in music_tracks:
        m_frames = seconds_to_frames(mus.duration_s, frame_num, frame_den, minimum=1)
        aid = alloc_id()
        asset_el = ET.SubElement(
            resources,
            "asset",
            {
                "id": aid,
                "name": mus.path.stem,
                "start": "0s",
                "duration": frames_to_fcpxml_time(m_frames, frame_num, frame_den),
                "hasAudio": "1",
                "audioSources": "1",
                "audioChannels": str(max(1, mus.channels)),
                "audioRate": str(mus.sample_rate or 48000),
            },
        )
        ET.SubElement(
            asset_el,
            "media-rep",
            {"kind": "original-media", "src": path_to_file_uri(mus.path)},
        )
        music_assets.append((aid, mus, m_frames))

    voice_assets: List[Tuple[str, MediaInfo, int]] = []
    for voc in voice_tracks:
        v_frames = seconds_to_frames(voc.duration_s, frame_num, frame_den, minimum=1)
        aid = alloc_id()
        asset_el = ET.SubElement(
            resources,
            "asset",
            {
                "id": aid,
                "name": voc.path.stem,
                "start": "0s",
                "duration": frames_to_fcpxml_time(v_frames, frame_num, frame_den),
                "hasAudio": "1",
                "audioSources": "1",
                "audioChannels": str(max(1, voc.channels)),
                "audioRate": str(voc.sample_rate or 24000),
            },
        )
        ET.SubElement(
            asset_el,
            "media-rep",
            {"kind": "original-media", "src": path_to_file_uri(voc.path)},
        )
        voice_assets.append((aid, voc, v_frames))

    need_title_effect = bool(title_card) or (bool(captions) and srt_mode == "titles")
    title_effect_id: Optional[str] = None
    if need_title_effect:
        title_effect_id = alloc_id()
        ET.SubElement(
            resources,
            "effect",
            {
                "id": title_effect_id,
                "name": "Basic Title",
                "uid": BASIC_TITLE_UID,
            },
        )

    # Compute primary storyline frame span
    primary_video_frames = sum(item[2] for item in video_assets)
    music_total_frames = sum(item[2] for item in music_assets)
    voice_total_frames = sum(item[2] for item in voice_assets)
    caption_end_frames = (
        max(seconds_to_frames(c.end_s, frame_num, frame_den, minimum=1) for c in captions)
        if captions
        else 0
    )
    default_ov_frames = seconds_to_frames(
        overlay_duration_s if overlay_duration_s is not None else 5.0,
        frame_num,
        frame_den,
        minimum=1,
    )

    if primary_video_frames > 0:
        sequence_frames = primary_video_frames
    else:
        sequence_frames = max(
            music_total_frames,
            voice_total_frames,
            caption_end_frames,
            default_ov_frames,
            seconds_to_frames(5.0, frame_num, frame_den, minimum=1),
        )

    library = ET.SubElement(fcpxml, "library")
    event = ET.SubElement(library, "event", {"name": project_name})
    project = ET.SubElement(event, "project", {"name": project_name})
    sequence = ET.SubElement(
        project,
        "sequence",
        {
            "format": seq_format_id,
            "duration": frames_to_fcpxml_time(sequence_frames, frame_num, frame_den),
            "tcStart": "0s",
            "tcFormat": tc_format,
            "audioLayout": "stereo",
            "audioRate": "48k",
        },
    )
    spine = ET.SubElement(sequence, "spine")

    anchor_parent: ET.Element
    if video_assets:
        running_frames = 0
        first_clip_el: Optional[ET.Element] = None
        for aid, vid, vid_frames, fmt_id in video_assets:
            clip_attrs = {
                "ref": aid,
                "offset": frames_to_fcpxml_time(running_frames, frame_num, frame_den),
                "name": vid.path.stem,
                "start": "0s",
                "duration": frames_to_fcpxml_time(vid_frames, frame_num, frame_den),
                "format": fmt_id,
                "tcFormat": tc_format,
            }
            if vid.has_audio:
                clip_attrs["audioRole"] = "dialogue"
            clip_el = ET.SubElement(spine, "asset-clip", clip_attrs)
            if first_clip_el is None:
                first_clip_el = clip_el
            running_frames += vid_frames
        assert first_clip_el is not None
        anchor_parent = first_clip_el
    else:
        anchor_parent = ET.SubElement(
            spine,
            "gap",
            {
                "name": "Gap",
                "offset": "0s",
                "start": "0s",
                "duration": frames_to_fcpxml_time(sequence_frames, frame_num, frame_den),
            },
        )

    # Connected upper-lane transparent RGBA graphics (lane="1", "2", ...)
    upper_lane = 1
    for aid, ov in overlay_assets:
        ov_frames = (
            seconds_to_frames(overlay_duration_s, frame_num, frame_den, minimum=1)
            if overlay_duration_s is not None
            else sequence_frames
        )
        ET.SubElement(
            anchor_parent,
            "video",
            {
                "ref": aid,
                "lane": str(upper_lane),
                "offset": "0s",
                "name": ov.path.stem,
                "start": "0s",
                "duration": frames_to_fcpxml_time(ov_frames, frame_num, frame_den),
            },
        )
        upper_lane += 1

    ts_counter = 1

    def alloc_ts_id() -> str:
        nonlocal ts_counter
        tid = f"ts{ts_counter}"
        ts_counter += 1
        return tid

    # Optional top title card
    if title_card and title_effect_id:
        title_frames = min(
            sequence_frames,
            seconds_to_frames(overlay_duration_s or 5.0, frame_num, frame_den, minimum=1),
        )
        ts_id = alloc_ts_id()
        title_el = ET.SubElement(
            anchor_parent,
            "title",
            {
                "ref": title_effect_id,
                "lane": str(upper_lane),
                "offset": "0s",
                "name": title_card[:48],
                "start": "0s",
                "duration": frames_to_fcpxml_time(title_frames, frame_num, frame_den),
                "role": "titles",
            },
        )
        text_el = ET.SubElement(title_el, "text")
        ts_ref = ET.SubElement(text_el, "text-style", {"ref": ts_id})
        ts_ref.text = title_card
        ts_def = ET.SubElement(title_el, "text-style-def", {"id": ts_id})
        ET.SubElement(
            ts_def,
            "text-style",
            {
                "font": "Helvetica Neue",
                "fontSize": "64",
                "fontFace": "Bold",
                "fontColor": "1 1 1 1",
                "alignment": "center",
            },
        )
        upper_lane += 1

    # Connected lower-lane music stems (lane="-1", role="music")
    lower_lane = -1
    if music_assets:
        mus_offset = 0
        for aid, mus, m_frames in music_assets:
            usable_frames = min(m_frames, max(1, sequence_frames - mus_offset)) if primary_video_frames > 0 else m_frames
            ET.SubElement(
                anchor_parent,
                "audio",
                {
                    "ref": aid,
                    "lane": str(lower_lane),
                    "offset": frames_to_fcpxml_time(mus_offset, frame_num, frame_den),
                    "name": mus.path.stem,
                    "start": "0s",
                    "duration": frames_to_fcpxml_time(usable_frames, frame_num, frame_den),
                    "role": "music",
                },
            )
            mus_offset += usable_frames
            if primary_video_frames > 0 and mus_offset >= sequence_frames:
                break
        lower_lane -= 1

    # Connected lower-lane voice / dialogue stems (lane="-1" or "-2", role="dialogue")
    if voice_assets:
        voc_offset = 0
        for aid, voc, v_frames in voice_assets:
            ET.SubElement(
                anchor_parent,
                "audio",
                {
                    "ref": aid,
                    "lane": str(lower_lane),
                    "offset": frames_to_fcpxml_time(voc_offset, frame_num, frame_den),
                    "name": voc.path.stem,
                    "start": "0s",
                    "duration": frames_to_fcpxml_time(v_frames, frame_num, frame_den),
                    "role": "dialogue",
                },
            )
            voc_offset += v_frames
        lower_lane -= 1

    # Captions / SRT titles / SRT markers
    if captions:
        if srt_mode == "captions":
            itt_role = f"itt?captionFormat=ITT.{caption_lang}"
            for cue in captions:
                start_f = seconds_to_frames(cue.start_s, frame_num, frame_den, minimum=0)
                end_f = seconds_to_frames(cue.end_s, frame_num, frame_den, minimum=start_f + 1)
                dur_f = max(1, end_f - start_f)
                ts_id = alloc_ts_id()
                cap_el = ET.SubElement(
                    anchor_parent,
                    "caption",
                    {
                        "lane": "1",
                        "offset": frames_to_fcpxml_time(start_f, frame_num, frame_den),
                        "name": f"Caption {cue.index}",
                        "start": "0s",
                        "duration": frames_to_fcpxml_time(dur_f, frame_num, frame_den),
                        "role": itt_role,
                    },
                )
                text_el = ET.SubElement(cap_el, "text", {"placement": "bottom"})
                ts_ref = ET.SubElement(text_el, "text-style", {"ref": ts_id})
                ts_ref.text = cue.text
                ts_def = ET.SubElement(cap_el, "text-style-def", {"id": ts_id})
                ET.SubElement(
                    ts_def,
                    "text-style",
                    {
                        "font": "Helvetica Neue",
                        "fontSize": "13",
                        "fontColor": "1 1 1 1",
                        "backgroundColor": "0 0 0 0.75",
                        "alignment": "center",
                    },
                )
        elif srt_mode == "titles" and title_effect_id:
            title_lane = upper_lane
            for cue in captions:
                start_f = seconds_to_frames(cue.start_s, frame_num, frame_den, minimum=0)
                end_f = seconds_to_frames(cue.end_s, frame_num, frame_den, minimum=start_f + 1)
                dur_f = max(1, end_f - start_f)
                ts_id = alloc_ts_id()
                t_el = ET.SubElement(
                    anchor_parent,
                    "title",
                    {
                        "ref": title_effect_id,
                        "lane": str(title_lane),
                        "offset": frames_to_fcpxml_time(start_f, frame_num, frame_den),
                        "name": f"Subtitle {cue.index}",
                        "start": "0s",
                        "duration": frames_to_fcpxml_time(dur_f, frame_num, frame_den),
                        "role": "titles",
                    },
                )
                text_el = ET.SubElement(t_el, "text")
                ts_ref = ET.SubElement(text_el, "text-style", {"ref": ts_id})
                ts_ref.text = cue.text
                ts_def = ET.SubElement(t_el, "text-style-def", {"id": ts_id})
                ET.SubElement(
                    ts_def,
                    "text-style",
                    {
                        "font": "Helvetica Neue",
                        "fontSize": "42",
                        "fontColor": "1 1 1 1",
                        "alignment": "center",
                    },
                )
        elif srt_mode == "markers":
            for cue in captions:
                start_f = seconds_to_frames(cue.start_s, frame_num, frame_den, minimum=0)
                end_f = seconds_to_frames(cue.end_s, frame_num, frame_den, minimum=start_f + 1)
                dur_f = max(1, end_f - start_f)
                ET.SubElement(
                    anchor_parent,
                    "marker",
                    {
                        "start": frames_to_fcpxml_time(start_f, frame_num, frame_den),
                        "duration": frames_to_fcpxml_time(dur_f, frame_num, frame_den),
                        "value": cue.text.replace("\n", " "),
                    },
                )

    ET.indent(fcpxml, space="  ")
    xml_body = ET.tostring(fcpxml, encoding="unicode")
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n{xml_body}\n'


def _flatten(groups: Optional[Iterable[Iterable[str]]]) -> List[str]:
    if not groups:
        return []
    return [item for group in groups for item in group]


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="phosphene-to-fcpxml.py",
        description=(
            "Pack local Phosphene video clips, transparent RGBA PNG overlays, "
            "48 kHz music, 24 kHz spoken dialogue, and SRT/WebVTT captions into a "
            "Final Cut Pro & DaVinci Resolve FCPXML 1.11 timeline."
        ),
    )
    parser.add_argument(
        "--video",
        nargs="+",
        action="append",
        metavar="CLIP.mp4",
        help="One or more primary storyline video clips (LTX-2.5 or Hailuo H3 MP4/MOV).",
    )
    parser.add_argument(
        "--overlay",
        nargs="+",
        action="append",
        metavar="GRAPHIC.png",
        help="Connected upper-lane transparent RGBA PNG overlays (Ming-Image 0.2 Design or Ideogram 4.6).",
    )
    parser.add_argument(
        "--overlay-duration",
        type=float,
        default=None,
        metavar="SECONDS",
        help="Duration in seconds for still overlays (defaults to full timeline duration).",
    )
    parser.add_argument(
        "--music",
        nargs="+",
        action="append",
        metavar="SCORE.wav",
        help="Connected lower-lane music stems (e.g. 48 kHz ACE Music or YuE2 WAV, role='music').",
    )
    parser.add_argument(
        "--voice",
        nargs="+",
        action="append",
        metavar="LINE.wav",
        help="Connected lower-lane voiceover/dialogue WAVs (e.g. 24 kHz Qwen3-TTS WAV, role='dialogue').",
    )
    parser.add_argument(
        "--srt",
        metavar="CAPTIONS.srt",
        help="SRT or WebVTT subtitle file from Phosphene local Whisper captions.",
    )
    parser.add_argument(
        "--srt-mode",
        choices=("captions", "titles", "markers"),
        default="captions",
        help="How to emit --srt cues: iTT closed captions (default), editable Basic Titles, or timeline markers.",
    )
    parser.add_argument(
        "--caption-lang",
        default="en",
        metavar="LANG",
        help="BCP-47 language code for iTT captions (default: en -> itt?captionFormat=ITT.en).",
    )
    parser.add_argument(
        "--title",
        default=None,
        metavar="TEXT",
        help="Optional editable Basic Title card placed above the opening shot.",
    )
    parser.add_argument(
        "--fps",
        default="24",
        help="Sequence frame rate: 23.976, 24 (default), 25, 29.97, 30, 50, 59.94, or 60.",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=None,
        help="Override sequence width in pixels (defaults to first video clip width).",
    )
    parser.add_argument(
        "--height",
        type=int,
        default=None,
        help="Override sequence height in pixels (defaults to first video clip height).",
    )
    parser.add_argument(
        "--name",
        default="Phosphene Cut",
        help="Event and project timeline name in Final Cut Pro / DaVinci Resolve.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="project.fcpxml",
        help="Output .fcpxml file path (or '-' for stdout; default: project.fcpxml).",
    )
    parser.add_argument(
        "--open-fcp",
        action="store_true",
        help="Open the generated .fcpxml directly in Final Cut Pro on macOS.",
    )
    parser.add_argument(
        "--open-resolve",
        action="store_true",
        help="Open the generated .fcpxml directly in DaVinci Resolve on macOS.",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    video_paths = _flatten(args.video)
    overlay_paths = _flatten(args.overlay)
    music_paths = _flatten(args.music)
    voice_paths = _flatten(args.voice)

    captions: List[CaptionCue] = []
    if args.srt:
        srt_path = Path(args.srt)
        if not srt_path.is_file():
            parser.error(f"Subtitle file not found: {srt_path}")
        captions = parse_subtitles(srt_path.read_text(encoding="utf-8"))

    if not any([video_paths, overlay_paths, music_paths, voice_paths, captions, args.title]):
        parser.error("Provide at least one input (--video, --overlay, --music, --voice, --srt, or --title).")

    videos = [inspect_media(p, "video") for p in video_paths]
    overlays = [inspect_media(p, "image") for p in overlay_paths]
    music_tracks = [inspect_media(p, "audio", default_sample_rate=48000) for p in music_paths]
    voice_tracks = [inspect_media(p, "audio", default_sample_rate=24000) for p in voice_paths]

    try:
        xml_doc = build_fcpxml(
            project_name=args.name,
            fps=str(args.fps),
            videos=videos,
            overlays=overlays,
            music_tracks=music_tracks,
            voice_tracks=voice_tracks,
            captions=captions,
            title_card=args.title,
            overlay_duration_s=args.overlay_duration,
            caption_lang=args.caption_lang,
            srt_mode=args.srt_mode,
            width_override=args.width,
            height_override=args.height,
        )
    except ValueError as exc:
        parser.error(str(exc))

    if args.output == "-":
        sys.stdout.write(xml_doc)
        return 0

    out_path = Path(args.output).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(xml_doc, encoding="utf-8")
    print(f"Wrote FCPXML 1.11 timeline: {out_path}", file=sys.stderr)

    if (args.open_fcp or args.open_resolve) and platform.system() == "Darwin":
        if args.open_fcp:
            subprocess.run(["open", "-a", "Final Cut Pro", str(out_path)], check=False)
        if args.open_resolve:
            subprocess.run(["open", "-a", "DaVinci Resolve", str(out_path)], check=False)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
