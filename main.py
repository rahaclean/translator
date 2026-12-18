import sys, time, threading, urllib.parse, urllib.request, json
from PySide6.QtCore import Qt, QTimer, QPoint, Signal, QObject
from PySide6.QtGui import QIcon, QAction, QGuiApplication, QCursor
from PySide6.QtWidgets import (QApplication, QWidget, QPushButton, QLabel, QVBoxLayout,
    QHBoxLayout, QTextEdit, QSystemTrayIcon, QMenu, QDialog, QComboBox, QMessageBox)
import pyperclip
from pynput import mouse, keyboard
import argostranslate.translate

APP_NAME = "Select & Translate"

def online_translate(text, source, target):
    params = urllib.parse.urlencode({"client":"gtx","sl":source,"tl":target,"dt":"t","q":text})
    url = "https://translate.googleapis.com/translate_a/single?" + params
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=12) as r:
        data = json.loads(r.read().decode("utf-8"))
    return "".join(part[0] for part in data[0] if part and part[0])

def offline_translate(text, source, target):
    langs = argostranslate.translate.get_installed_languages()
    src = next((x for x in langs if x.code == source), None)
    dst = next((x for x in langs if x.code == target), None)
    if not src or not dst:
        raise RuntimeError("حزمة الترجمة أوفلاين غير مثبتة. راجع ملف README.")
    translation = src.get_translation(dst)
    if not translation:
        raise RuntimeError("لا توجد حزمة ترجمة مباشرة بين اللغتين.")
    return translation.translate(text)

class Bridge(QObject):
    selected = Signal(str, int, int)
    translated = Signal(str, str)
    failed = Signal(str)

class ResultWindow(QWidget):
    def __init__(self):
        super().__init__(None, Qt.Tool | Qt.WindowStaysOnTopHint)
        self.setWindowTitle(APP_NAME)
        self.setMinimumWidth(360)
        self.setMaximumWidth(480)
        self.setStyleSheet("""
            QWidget { background:#171923; color:#f4f5f7; font-family:Segoe UI; }
            QTextEdit { background:#222635; border:1px solid #3b4256; border-radius:9px; padding:9px; }
            QPushButton { background:#3978e8; border:0; border-radius:8px; padding:8px 12px; color:white; }
            QLabel { color:#b8c0d4; }
        """)
        layout = QVBoxLayout(self)
        self.status = QLabel("الترجمة")
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setMinimumHeight(110)
        self.copy_btn = QPushButton("نسخ الترجمة")
        self.copy_btn.clicked.connect(lambda: pyperclip.copy(self.output.toPlainText()))
        layout.addWidget(self.status)
        layout.addWidget(self.output)
        layout.addWidget(self.copy_btn)

    def show_result(self, text):
        self.status.setText("الترجمة")
        self.output.setPlainText(text)
        self.adjustSize()
        self.show()
        self.raise_()

class Settings(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("الإعدادات")
        self.setStyleSheet("QDialog { background:#171923; color:white; } QLabel { color:white; }")
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("محرك الترجمة"))
        self.engine = QComboBox()
        self.engine.addItems(["أونلاين أولاً مع أوفلاين كبديل", "أوفلاين فقط", "أونلاين فقط"])
        layout.addWidget(self.engine)
        layout.addWidget(QLabel("اتجاه الترجمة"))
        self.direction = QComboBox()
        self.direction.addItems(["تلقائي: إنجليزي ↔ عربي", "إنجليزي → عربي", "عربي → إنجليزي"])
        layout.addWidget(self.direction)
        ok = QPushButton("حفظ")
        ok.clicked.connect(self.accept)
        layout.addWidget(ok)

class Main:
    def __init__(self, app):
        self.app = app
        self.bridge = Bridge()
        self.bridge.selected.connect(self.show_floating)
        self.bridge.translated.connect(self.show_translation)
        self.bridge.failed.connect(self.show_error)
        self.result = ResultWindow()
        self.floating = QPushButton("🌐", None, Qt.Tool | Qt.WindowStaysOnTopHint)
        self.floating.setFixedSize(42, 42)
        self.floating.setToolTip("ترجمة النص المحدد")
        self.floating.setStyleSheet("QPushButton{background:#3978e8;color:white;border:2px solid white;border-radius:21px;font-size:19px;} QPushButton:hover{background:#245fc5;}")
        self.floating.clicked.connect(self.translate_current)
        self.current_text = ""
        self.engine_mode = "both"
        self.direction = "auto"
        self.tray = QSystemTrayIcon(QIcon())
        menu = QMenu()
        settings = QAction("الإعدادات")
        settings.triggered.connect(self.open_settings)
        quit_action = QAction("خروج")
        quit_action.triggered.connect(self.quit)
        menu.addAction(settings)
        menu.addAction(quit_action)
        self.tray.setContextMenu(menu)
        self.tray.setToolTip(APP_NAME)
        self.tray.show()
        self.mouse_listener = mouse.Listener(on_click=self.on_click)
        self.mouse_listener.start()
        self.hotkey = keyboard.GlobalHotKeys({'<ctrl>+<shift>+t': self.hotkey_translate})
        self.hotkey.start()

    def on_click(self, x, y, button, pressed):
        if not pressed and button == mouse.Button.left:
            # Give the application time to finish selecting text.
            threading.Thread(target=self.capture_selection, args=(x,y), daemon=True).start()

    def capture_selection(self, x, y):
        time.sleep(0.22)
        old = ""
        try: old = pyperclip.paste()
        except: pass
        try:
            controller = keyboard.Controller()
            controller.press(keyboard.Key.ctrl)
            controller.press('c')
            controller.release('c')
            controller.release(keyboard.Key.ctrl)
            time.sleep(0.18)
            text = pyperclip.paste()
            if text and text.strip() and text != old:
                self.bridge.selected.emit(text.strip(), int(x), int(y))
        except Exception:
            pass

    def show_floating(self, text, x, y):
        self.current_text = text[:8000]
        screen = QApplication.primaryScreen().availableGeometry()
        px, py = min(x+12, screen.right()-55), min(y+12, screen.bottom()-55)
        self.floating.move(px, py)
        self.floating.show()
        QTimer.singleShot(5000, self.floating.hide)

    def hotkey_translate(self):
        try:
            text = pyperclip.paste().strip()
            if text: self.bridge.selected.emit(text, QCursor.pos().x(), QCursor.pos().y())
        except: pass

    def translate_current(self):
        text = self.current_text
        if not text: return
        self.floating.hide()
        self.result.status.setText("جارٍ الترجمة…")
        self.result.output.setPlainText("")
        self.result.adjustSize()
        self.result.move(QCursor.pos() + QPoint(12,12))
        self.result.show()
        threading.Thread(target=self.do_translate, args=(text,), daemon=True).start()

    def do_translate(self, text):
        if any('\u0600' <= c <= '\u06ff' for c in text):
            source, target = "ar", "en"
        else:
            source, target = "en", "ar"
        try:
            if self.engine_mode == "offline":
                result = offline_translate(text, source, target)
            elif self.engine_mode == "online":
                result = online_translate(text, source, target)
            else:
                try: result = online_translate(text, source, target)
                except Exception: result = offline_translate(text, source, target)
            self.bridge.translated.emit(result, "تمت الترجمة")
        except Exception as e:
            self.bridge.failed.emit(str(e))

    def show_translation(self, text, status):
        self.result.show_result(text)

    def show_error(self, message):
        self.result.status.setText("تعذرت الترجمة")
        self.result.output.setPlainText(message + "\n\nتأكد من اتصال الإنترنت أو تثبيت حزم الترجمة أوفلاين.")

    def open_settings(self):
        dlg = Settings()
        dlg.engine.setCurrentIndex({"both":0,"offline":1,"online":2}[self.engine_mode])
        dlg.direction.setCurrentIndex({"auto":0,"en-ar":1,"ar-en":2}[self.direction])
        if dlg.exec():
            self.engine_mode = ["both","offline","online"][dlg.engine.currentIndex()]
            self.direction = ["auto","en-ar","ar-en"][dlg.direction.currentIndex()]

    def quit(self):
        self.mouse_listener.stop()
        self.hotkey.stop()
        self.tray.hide()
        self.app.quit()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    main = Main(app)
    sys.exit(app.exec())
