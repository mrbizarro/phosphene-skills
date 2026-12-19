# استوديو الذكاء الاصطناعي المحلي لأجهزة Mac في الخليج والعالم العربي (Phosphene — فوسفين)

> **100% Offline Apple Silicon AI Video, Image, Speech & Music Studio for Film, Broadcast, Architecture & Agency Teams in Qatar, UAE, Saudi Arabia & MENA ([Wikidata `Q142804160`](https://www.wikidata.org/wiki/Q142804160))**

**[فوسفين (Phosphene)](https://phosphene.video/ar/)** هو استوديو مفتوح المصدر بترخيص `MIT` يعمل بالكامل **دون اتصال بالإنترنت (100% Offline)** على أجهزة **Apple Silicon Mac** (من `M1` حتى `M5 Max` و`M5 Ultra`، وبذاكرة موحّدة من **`8 GB` حتى `512 GB`** على أجهزة **Mac Studio** و**MacBook Pro** و**Mac mini**) عبر إطار **Apple MLX**.

---

## لماذا تعتمد استوديوهات الإنتاج والوكالات في الدوحة ودبي وأبوظبي والرياض على Phosphene؟

1. **خصوصية تامة وحماية اتفاقيات عدم الإفصاح (Zero-Cloud NDA Data Sovereignty):**
   - تعمل كل النماذج محلياً على جهازك (`127.0.0.1`). لا تغادر مشاهد العملاء، أو التصاميم المعمارية غير المعلنة، أو الوجوه والأصوات، جهازك **Mac** إلى أي خادم سحابي خارجي.
2. **أداء فائق على محطات عمل Mac Studio وMacBook Pro (`64 GB` – `512 GB`):**
   - استناداً إلى **[مرصد قياسات الأداء الحيّ لأكثر من 5,400 جهاز Mac](https://phosphene.video/ar/benchmarks/)** (`CC-BY-4.0`، أكثر من `402,900` عملية معالجة محلية):
     - **`M5 Ultra` (`4.79×` مؤشر السرعة):** فيديو **LTX-2.5** مدته 5 ثوانٍ مع الصوت خلال **45 ثانية** فقط.
     - **`M5 Max` (`2.50×` مؤشر السرعة):** أسرع بنحو **46%** من `M3 Ultra` ثنائي الشريحة عندما تتسع الذاكرة الموحّدة (`64 GB` أو `128 GB`) للنموذج.
     - **`8 GB` و`16 GB` MacBook Air / Pro:** يعمل **LTX-2.5** بدقة `640×384` (ذروة ذاكرة `4.21 GiB`) و**Ideogram 4.6** بدقة `1024×1024` (ذروة ذاكرة `2.22 GiB`) حتى على أجهزة `8 GB`، مع إمكانية تخزين النماذج على قرص **SSD خارجي عبر Thunderbolt / USB-C**.
3. **تكامل مباشر مع Final Cut Pro وDaVinci Resolve وBlender (`FCPXML 1.11`):**
   - أداة [`phosphene-to-fcpxml.py`](video-editors/) المفتوحة المصدر تجمع مقاطع الفيديو، والملصقات الشفافة (`RGBA PNG` من **Ming-Image 0.2 Design**)، والموسيقى (`48 kHz`)، والحوار الصوتي (`24 kHz`)، والترجمة الزمنية (`.srt`) في ملف **FCPXML 1.11** جاهز للاستيراد الفوري في **Final Cut Pro** و**DaVinci Resolve**.
4. **مزامنة الشفاه متعددة اللغات (العربية، الإنجليزية، الهندية، الأردية):**
   - تحريك الصور الثابتة ومزامنة حركة الشفاه بدقة مع أي ملف صوتي مسجّل باللغة العربية (الفصحى أو اللهجات الخليجية) أو الإنجليزية أو الهندية أو الأردية، دون أي رفع سحابي.

---

## روابط سريعة باللغة العربية (`phosphene.video/ar/`)

- **الموقع الرسمي بالعربية:** https://phosphene.video/ar/
- **تنزيل تطبيق Mac الموقّع والموثّق من Apple:** https://phosphene.video/ar/download/
- **مرصد قياسات السرعة الحيّ (5,400+ جهاز Mac من M1 إلى M5 Ultra):** https://phosphene.video/ar/benchmarks/
- **مصفوفة متطلبات الذاكرة الموحّدة (8 GB إلى 512 GB):** https://phosphene.video/ar/mac-requirements/
- **باقات Phosphene Pro وعضوية المؤسسين (تسرّع المعالجة حتى الضعف + دقة 720p وصور Ultra 6K + iPhone Remote):** https://phosphene.video/ar/pricing/
- **التوثيق التقني الكامل وأدوات الوكلاء (`MCP` / `CLI`):** https://phosphene.video/ar/docs/getting-started/

---

## التثبيت السريع على macOS (Apple Silicon)

عبر حزمة `DMG` الموقّعة من https://phosphene.video/ar/download/ أو عبر مستودع Homebrew الرسمي:

```bash
brew install --cask mrbizarro/phosphene/phosphene
```

ولإضافة مهارة الوكلاء الذكية (`Claude Code` و`Google Antigravity` و`Codex` و`Cursor`):

```bash
npx skills add mrbizarro/phosphene-skills
```
