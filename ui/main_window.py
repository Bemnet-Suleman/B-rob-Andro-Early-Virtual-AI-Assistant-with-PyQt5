# File: ui/main_window.py

import sys
import logging
import threading
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QWidget,
    QTextEdit, QPushButton, QLineEdit, QFileDialog, QAction
)
from PyQt5.QtCore import Qt

from settings import AppSettings
from audio.manager import AudioManager
from commands.processor import CommandProcessor

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

WAKE_WORDS = {"computer", "hey computer", "ok computer", "bot", "andr"}
EXIT_PHRASES = {
    "that's all", "no more", "no thanks", "nah",
    "nothing else", "i'm done", "sounds good",
    "over and out", "bye now", "that is all", "bye"
}

from PyQt5.QtCore import QObject, pyqtSignal

class SignalBridge(QObject):
    clear_text_signal = pyqtSignal()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("B-rob AI Assistant")
        self.settings = AppSettings()

        # Audio and command layers
        self.audio = AudioManager(self.settings)
        self.commands = CommandProcessor(self, self.audio)

        # Voice-control state: idle → listening → confirming → idle
        self.vc_state = "idle"
        # self.tablet=threading.Thread(target=self.accept_tablet(),daemon=True)
        # Load your music folder
        self.audio.add_music_folder(
            r"C:\Users\Bemnet\Documents\Documents\Pydroid3\B-rob\audio\musics"
        )

        # Build UI
        container = QWidget()
        layout = QVBoxLayout(container)

        self.text_area = QTextEdit(readOnly=True)
        self.input_line = QLineEdit(placeholderText="Type or call the assistant…")
        self.input_line.returnPressed.connect(self.on_enter)
        self.signal_bridge = SignalBridge()
        self.signal_bridge.clear_text_signal.connect(self.text_area.clear)

        self.send_btn = QPushButton("Send")
        self.send_btn.clicked.connect(self.on_enter)

        for w in (self.text_area, self.input_line, self.send_btn):
            layout.addWidget(w)

        self.setCentralWidget(container)
        self.init_menu()
        self.apply_theme(self.settings.get_theme())

        # Start background listening
        self.audio.start_listening(self.on_speech_recognized)
        self.start_tablet_listener()
    def start_tablet_listener(self):
        import threading
        threading.Thread(target=self.accept_tablet, daemon=True).start()

    def init_menu(self):
        menubar = self.menuBar()
        file_menu = menubar.addMenu("&File")

        open_act = QAction("Open Note...", self)
        open_act.triggered.connect(self.open_note)
        file_menu.addAction(open_act)

        save_act = QAction("Save Note...", self)
        save_act.triggered.connect(self.save_note)
        file_menu.addAction(save_act)

        exit_act = QAction("Exit", self)
        exit_act.triggered.connect(QApplication.instance().quit)
        file_menu.addAction(exit_act)
        # self.tablet.start()
    def apply_theme(self, theme: str):
        styles = {
            "dark":  "background-color: #2E3440; color: #D8DEE9;",
            "light": "background-color: #ECEFF4; color: #2E3440;",
            "default": ""
        }
        self.setStyleSheet(styles.get(theme, ""))
        self.settings.set_theme(theme)


    def display_text(self, msg: str):
        """Append a line of text to the main text area."""
        self.text_area.append(msg)
    def accept_tablet(self):
        import paho.mqtt.subscribe as subscribe
        import paho.mqtt.publish as publish

        def on_message(client, userdata, msg):
            message = msg.payload.decode()
            print(f"Received on {msg.topic}: {message}")
            handled = self.commands.handle(message)
            if not handled:
                publish.single("assistant/tablet/notify", payload="I didn't catch that. Could you try rephrasing?", hostname="192.168.139.128")
            else:
                response = self.text_area.toPlainText() if callable(self.text_area.toPlainText) else str(self.text_area.toPlainText)
                publish.single("assistant/tablet/notify", payload=response, hostname="192.168.139.128")

        subscribe.callback(callback=on_message, topics="assistant/tablet/command", hostname="192.168.139.128")

    def on_enter(self):
        """Handle manual text input / Send button."""
        text = self.input_line.text().strip()
        if not text:
            return

        self.display_text(f"> {text}")
        handled = self.commands.handle(text)
        if not handled:
            self.display_text("Type 'help' for a list of commands.")
        self.input_line.clear()


    def open_note(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open Note", "", "Text Files (*.txt)"
        )
        if path:
            with open(path, 'r', encoding='utf-8') as f:
                self.display_text(f.read())


    def save_note(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Note", "", "Text Files (*.txt)"
        )
        if path:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(self.text_area.toPlainText())


    def on_speech_recognized(self, phrase: str):
        """
        Called by AudioManager when speech is recognized.
        Implements the wake-word / command / exit state machine.
        """
        phrase = phrase.lower().strip()
        self.display_text(f"[voice] {phrase}")

        # 1) Immediate exit if user says an exit phrase (in any state)
        if self.vc_state != "idle" and any(ep in phrase for ep in EXIT_PHRASES):
            self.audio.speak("Okay, I'll wait until you call me.")
            self.vc_state = "idle"
            return

        # 2) Wake‐word detection when idle
        if self.vc_state == "idle":
            for w in WAKE_WORDS:
                if phrase.startswith(w):
                    handled=self.commands.handle(phrase.replace(w,""))
                    if handled:
                        self.audio.speak("Done!")
                        self.vc_state="idle"
                        return
                    else:
                        pass
            if any(w in phrase for w in WAKE_WORDS):
                self.vc_state = "listening"
                self.audio.speak("Yes?")
            return

        # 3) Command dispatch when listening
        if self.vc_state == "listening":
            handled = self.commands.handle(phrase)
            if handled:
                self.audio.speak("Done!")
                self.audio.speak("Anything else?")
            else:
                self.audio.speak("I didn't catch that. Could you try rephrasing?")
            self.vc_state = "confirming"
            return

        # 4) After confirming: either loop back to listening or reset
        if self.vc_state == "confirming":
            # (Having already handled global exit above)
            self.vc_state = "listening"
            self.audio.speak("What would you like next?")
            return


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.resize(600, 800)
    window.show()
    sys.exit(app.exec_())
