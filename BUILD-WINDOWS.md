# بناء نسخة Windows EXE ومثبت Setup

هذا المشروع يحتوي على إعداد بناء آلي باستخدام GitHub Actions لأن بناء ملف Windows EXE موثوق يحتاج بيئة Windows.

## أسرع طريقة
1. أنشئ مستودعًا جديدًا على GitHub.
2. ارفع **محتويات هذا المجلد** إلى المستودع (وليس المجلد المضغوط نفسه).
3. افتح تبويب **Actions**.
4. اختر **Build Windows EXE and Installer** ثم **Run workflow**.
5. بعد اكتمال البناء افتح نتيجة التشغيل (workflow run) ثم قسم **Artifacts**.
6. نزّل `SelectTranslate-Windows-Installer`. بداخله ملف `SelectTranslate-Setup-1.1.0.exe`.

## البناء يدويًا على Windows
- ثبّت Python 3.11 و Inno Setup.
- افتح CMD داخل مجلد المشروع:
  `pip install -r requirements.txt`
  `pip install pyinstaller`
  `pyinstaller --noconfirm --clean --windowed --name SelectTranslate --collect-all PySide6 --collect-all pynput main.py`
- بعد ذلك شغّل Inno Setup Compiler وافتح `installer.iss` ثم Compile.

## تنبيه
لا أستطيع إصدار ملف EXE لويندوز من بيئة التشغيل الحالية غير Windows. ملفات البناء هنا تجهز عملية إنتاج EXE ومثبت Windows على جهاز Windows أو GitHub Actions.