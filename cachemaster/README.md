# 🧹 CacheMaster Pro

**منظف ملفات الكاش لنظام Windows — واجهة عصرية ثنائية اللغة (عربي / English)**
**Windows cache cleaner — modern bilingual UI (Arabic / English)**

![Preview](preview.png)

## التشغيل / How to run

### طريقة 1 — ملف تنفيذي EXE (الأفضل) / Build a standalone EXE (recommended)

1. شغّل `build_exe.bat` مرة واحدة — سينشئ `dist\CacheMaster Pro.exe` وينشئ أيقونة على سطح المكتب تلقائيًا
   Run `build_exe.bat` once — it creates `dist\CacheMaster Pro.exe` and a desktop shortcut automatically
2. انقل الـ EXE لأي مكان — يعمل بدون Python على أي جهاز ويندوز
   Move the EXE anywhere — runs without Python on any Windows PC

> 💡 لإعادة إنشاء أيقونة سطح المكتب في أي وقت: شغّل `create_desktop_shortcut.bat`
> To (re)create the desktop shortcut anytime: run `create_desktop_shortcut.bat`

### طريقة 2 — تشغيل مباشر / Run directly

1. ثبّت [Python 3](https://www.python.org/downloads/) (فعّل *Add to PATH*) — Install Python 3 with *Add to PATH*.
2. شغّل `تشغيل البرنامج.bat` بالنقر المزدوج — يقوم بتثبيت المكتبة المطلوبة تلقائيًا.
   Run `تشغيل البرنامج.bat` — it installs the required library automatically.

```bat
python -m pip install customtkinter
python cache_cleaner.py
```

> 💡 للتنظيف الكامل (Prefetch، Windows Update، السلة) انقر «ترقية الصلاحيات» داخل البرنامج.
> For a full clean (Prefetch, Windows Update, Recycle Bin), press "Elevate to Admin" inside the app.

## المزايا / Features

- 🌐 **زر تبديل اللغة فوري** — العربية (RTL) / English (LTR) بضغطة واحدة، الواجهة كلها تنقلب وتُترجم
  **Instant language switch** — Arabic (RTL) / English (LTR) with one click; the whole layout flips
- 🔍 **فحص قبل الحذف** — يحسب حجم كل فئة قبل أي حذف
  **Scan before delete** — measures each category size before removing anything
- 🎛️ **تحكم كامل** — مفاتيح تشغيل/إيقاف لكل فئة
  **Full control** — a switch per category
- ⚡ **سريع وسلس** — الفحص والتنظيف في الخلفية، الواجهة لا تتجمد أبدًا
  **Fast & smooth** — scan and clean run in background threads; the UI never freezes
- 🛡️ **آمن** — يتخطى الملفات المقفولة ولا يمس كلمات المرور أو الإعدادات
  **Safe** — skips locked files; never touches passwords or settings
- 📦 **بدون مكتبات خارجية تقريبًا** — CustomTkinter فقط
  **Minimal dependencies** — CustomTkinter only

## فئات التنظيف / Cleaning categories

| | العربية | English |
|---|---|---|
| 🗂️ | ملفات النظام المؤقتة | System Temp Files |
| ⚡ | Prefetch (تسريع الإقلاع) | Prefetch (Boot Speed-up) |
| 🛠️ | كاش Windows Update | Windows Update Cache |
| 🧾 | تقارير أخطاء Windows | Windows Error Reports |
| 🖼️ | كاش الصور المصغرة | Thumbnail Cache |
| 🎮 | كاش DirectX / Shader | DirectX / Shader Cache |
| 🌐 | كاش متصفح Edge | Edge Browser Cache |
| 🌍 | كاش متصفح Chrome | Chrome Browser Cache |
| 🦊 | كاش متصفح Firefox | Firefox Browser Cache |
| 🗑️ | سلة المحذوفات | Recycle Bin |
| 📡 | كاش DNS | DNS Cache |
