#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Unit tests for integrations/video-editors/phosphene-to-fcpxml.py."""

from __future__ import annotations

import importlib.util
import math
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
import xml.etree.ElementTree as ET
import zlib


MODULE_PATH = Path(__file__).resolve().parent / "phosphene-to-fcpxml.py"
SPEC = importlib.util.spec_from_file_location("phosphene_to_fcpxml", MODULE_PATH)
assert SPEC and SPEC.loader
fcpxml_mod = importlib.util.module_from_spec(SPEC)
sys.modules["phosphene_to_fcpxml"] = fcpxml_mod
SPEC.loader.exec_module(fcpxml_mod)


def _write_rgba_png(path: Path, width: int = 1024, height: int = 1024) -> None:
    """Write a valid minimal 8-bit RGBA PNG file using only the standard library."""
    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    raw_row = b"\x00" + (b"\x10\x80\xc0\x80" * width)
    compressed = zlib.compress(raw_row * min(height, 1))
    if height > 1:
        # Keep unit-test PNG tiny by writing exact requested dimensions for small sizes
        compressed = zlib.compress(raw_row * height)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", compressed) + chunk(b"IEND", b"")
    path.write_bytes(data)


def _write_pcm_wav(path: Path, *, duration_s: float, sample_rate: int, channels: int = 2) -> None:
    nframes = int(round(duration_s * sample_rate))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        silence_frame = b"\x00\x00" * channels
        wf.writeframes(silence_frame * nframes)


class TestPhospheneToFcpxml(unittest.TestCase):
    def test_rational_frame_times(self) -> None:
        num, den, tag, is_df = fcpxml_mod.resolve_fps("24")
        self.assertEqual((num, den, tag, is_df), (100, 2400, "24", False))
        frames_5s = fcpxml_mod.seconds_to_frames(5.0, num, den)
        self.assertEqual(frames_5s, 120)
        self.assertEqual(fcpxml_mod.frames_to_fcpxml_time(frames_5s, num, den), "12000/2400s")
        self.assertEqual(fcpxml_mod.frames_to_fcpxml_time(0, num, den), "0s")

        num_ntsc, den_ntsc, tag_ntsc, _ = fcpxml_mod.resolve_fps("23.976")
        self.assertEqual((num_ntsc, den_ntsc, tag_ntsc), (1001, 24000, "2398"))

    def test_subtitle_parsing_srt_and_vtt(self) -> None:
        srt = (
            "1\n"
            "00:00:00,500 --> 00:00:02,500\n"
            "First offline line.\n\n"
            "2\n"
            "00:00:02,750 --> 00:00:04,900\n"
            "<i>Second</i> line on Mac.\n"
        )
        cues = fcpxml_mod.parse_subtitles(srt)
        self.assertEqual(len(cues), 2)
        self.assertAlmostEqual(cues[0].start_s, 0.5)
        self.assertAlmostEqual(cues[0].end_s, 2.5)
        self.assertEqual(cues[1].text, "Second line on Mac.")

        vtt = "WEBVTT\n\n00:01.000 --> 00:03.250\nWebVTT cue text\n"
        vtt_cues = fcpxml_mod.parse_subtitles(vtt)
        self.assertEqual(len(vtt_cues), 1)
        self.assertEqual(vtt_cues[0].text, "WebVTT cue text")

    def test_media_inspection_png_wav_and_safe_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            png_path = tmp_dir / "ming_title_rgba.png"
            _write_rgba_png(png_path, width=320, height=180)
            img_info = fcpxml_mod.inspect_media(png_path, "image", use_ffprobe=False)
            self.assertEqual((img_info.width, img_info.height), (320, 180))
            self.assertTrue(img_info.has_video)
            self.assertFalse(img_info.has_audio)

            music_path = tmp_dir / "ace_score_48k.wav"
            _write_pcm_wav(music_path, duration_s=4.0, sample_rate=48000, channels=2)
            mus_info = fcpxml_mod.inspect_media(music_path, "audio", use_ffprobe=False)
            self.assertEqual(mus_info.sample_rate, 48000)
            self.assertEqual(mus_info.channels, 2)
            self.assertTrue(math.isclose(mus_info.duration_s, 4.0, rel_tol=1e-3))

            voice_path = tmp_dir / "qwen_line_24k.wav"
            _write_pcm_wav(voice_path, duration_s=2.5, sample_rate=24000, channels=1)
            voc_info = fcpxml_mod.inspect_media(voice_path, "audio", use_ffprobe=False)
            self.assertEqual(voc_info.sample_rate, 24000)
            self.assertEqual(voc_info.channels, 1)
            self.assertTrue(math.isclose(voc_info.duration_s, 2.5, rel_tol=1e-3))

            synthetic_clip = tmp_dir / "synthetic clip #1.mp4"
            vid_info = fcpxml_mod.inspect_media(synthetic_clip, "video", use_ffprobe=False)
            self.assertEqual(vid_info.duration_s, 5.0)
            self.assertEqual((vid_info.width, vid_info.height), (1280, 704))

    def test_fcpxml_structure_lanes_roles_and_uri_quoting(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp) / "Phosphene Renders #1"
            tmp_dir.mkdir(parents=True)

            clip1 = fcpxml_mod.MediaInfo(
                path=tmp_dir / "clip 01.mp4",
                kind="video",
                duration_s=5.0,
                width=1920,
                height=1080,
                has_video=True,
                has_audio=True,
                sample_rate=48000,
                channels=2,
            )
            clip2 = fcpxml_mod.MediaInfo(
                path=tmp_dir / "clip 02.mp4",
                kind="video",
                duration_s=3.0,
                width=1920,
                height=1080,
                has_video=True,
                has_audio=True,
                sample_rate=48000,
                channels=2,
            )
            overlay = fcpxml_mod.MediaInfo(
                path=tmp_dir / "title_rgba.png",
                kind="image",
                duration_s=0.0,
                width=1024,
                height=1024,
                has_video=True,
            )
            music = fcpxml_mod.MediaInfo(
                path=tmp_dir / "score_48khz.wav",
                kind="audio",
                duration_s=12.0,
                has_audio=True,
                sample_rate=48000,
                channels=2,
            )
            voice = fcpxml_mod.MediaInfo(
                path=tmp_dir / "line_24khz.wav",
                kind="audio",
                duration_s=2.0,
                has_audio=True,
                sample_rate=24000,
                channels=1,
            )
            cues = fcpxml_mod.parse_subtitles(
                "1\n00:00:00,000 --> 00:00:02,000\nOffline on Apple Silicon.\n"
            )

            xml_text = fcpxml_mod.build_fcpxml(
                project_name="Phosphene Cut",
                fps="24",
                videos=[clip1, clip2],
                overlays=[overlay],
                music_tracks=[music],
                voice_tracks=[voice],
                captions=cues,
                title_card="Opening Card",
            )

            self.assertIn("<!DOCTYPE fcpxml>", xml_text)
            root = ET.fromstring(xml_text)
            self.assertEqual(root.tag, "fcpxml")
            self.assertEqual(root.attrib["version"], "1.11")

            fmt = root.find("./resources/format[@id='r1']")
            self.assertIsNotNone(fmt)
            assert fmt is not None
            self.assertEqual(fmt.attrib["frameDuration"], "100/2400s")
            self.assertEqual(fmt.attrib["name"], "FFVideoFormat1080p24")

            # Verify URI percent-encoding for spaces and '#'
            reps = root.findall("./resources/asset/media-rep")
            self.assertEqual(len(reps), 5)
            for rep in reps:
                src = rep.attrib["src"]
                self.assertTrue(src.startswith("file:///"))
                self.assertNotIn(" ", src)
                self.assertNotIn("#", src)
                self.assertIn("Phosphene%20Renders%20%231", src)

            seq = root.find("./library/event/project/sequence")
            self.assertIsNotNone(seq)
            assert seq is not None
            # 5s + 3s = 8s = 192 frames -> 19200/2400s
            self.assertEqual(seq.attrib["duration"], "19200/2400s")

            primary_clips = seq.findall("./spine/asset-clip")
            self.assertEqual(len(primary_clips), 2)
            self.assertEqual(primary_clips[0].attrib["offset"], "0s")
            self.assertEqual(primary_clips[0].attrib["duration"], "12000/2400s")
            self.assertEqual(primary_clips[1].attrib["offset"], "12000/2400s")
            self.assertEqual(primary_clips[1].attrib["duration"], "7200/2400s")

            first = primary_clips[0]
            ov_el = first.find("./video")
            self.assertIsNotNone(ov_el)
            assert ov_el is not None
            self.assertEqual(ov_el.attrib["lane"], "1")

            title_el = first.find("./title")
            self.assertIsNotNone(title_el)
            assert title_el is not None
            self.assertEqual(title_el.attrib["lane"], "2")

            audios = first.findall("./audio")
            self.assertEqual(len(audios), 2)
            self.assertEqual(audios[0].attrib["lane"], "-1")
            self.assertEqual(audios[0].attrib["role"], "music")
            # Music trimmed cleanly to 8s sequence span (19200/2400s)
            self.assertEqual(audios[0].attrib["duration"], "19200/2400s")
            self.assertEqual(audios[1].attrib["lane"], "-2")
            self.assertEqual(audios[1].attrib["role"], "dialogue")
            self.assertEqual(audios[1].attrib["duration"], "4800/2400s")

            cap_el = first.find("./caption")
            self.assertIsNotNone(cap_el)
            assert cap_el is not None
            self.assertEqual(cap_el.attrib["role"], "itt?captionFormat=ITT.en")
            self.assertEqual(cap_el.attrib["duration"], "4800/2400s")

    def test_cli_help_and_end_to_end_generation(self) -> None:
        help_proc = subprocess.run(
            [sys.executable, str(MODULE_PATH), "--help"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )
        self.assertIn("--video", help_proc.stdout)
        self.assertIn("--open-fcp", help_proc.stdout)
        self.assertIn("--open-resolve", help_proc.stdout)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            overlay_png = tmp_dir / "title_rgba.png"
            _write_rgba_png(overlay_png, width=256, height=256)
            music_wav = tmp_dir / "score_48khz.wav"
            _write_pcm_wav(music_wav, duration_s=5.0, sample_rate=48000)
            voice_wav = tmp_dir / "line.wav"
            _write_pcm_wav(voice_wav, duration_s=2.0, sample_rate=24000)
            srt_file = tmp_dir / "captions.srt"
            srt_file.write_text(
                "1\n00:00:00,000 --> 00:00:02,000\nHello Final Cut Pro and DaVinci Resolve.\n",
                encoding="utf-8",
            )
            out_fcpxml = tmp_dir / "project.fcpxml"

            proc = subprocess.run(
                [
                    sys.executable,
                    str(MODULE_PATH),
                    "--video",
                    str(tmp_dir / "clip1.mp4"),
                    str(tmp_dir / "clip2.mp4"),
                    "--overlay",
                    str(overlay_png),
                    "--music",
                    str(music_wav),
                    "--voice",
                    str(voice_wav),
                    "--srt",
                    str(srt_file),
                    "--fps",
                    "24",
                    "--name",
                    "Phosphene Cut",
                    "-o",
                    str(out_fcpxml),
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=True,
            )
            self.assertEqual(proc.returncode, 0)
            self.assertTrue(out_fcpxml.is_file())
            parsed = ET.fromstring(out_fcpxml.read_text(encoding="utf-8"))
            self.assertEqual(parsed.attrib["version"], "1.11")


if __name__ == "__main__":
    unittest.main()
