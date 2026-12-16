import re

from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QTextCursor, QTextCharFormat, QColor
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                               QTextEdit, QLineEdit, QPushButton, QLabel)
from core.ollama_client import OllamaClient
from core.voice import VoiceWorker
from core.listener import Listener
from core.commands import Commands
from core import settings as store
from ui.widgets import ReactorWidget, StatsPanel
from ui.voice_panel import VoicePanel

STYLE = """
QMainWindow, QWidget { background-color: #0a0f1a; color: #cfefff; font-family: Segoe UI; font-size: 14px; }
QTextEdit { background-color: #0d1524; border: 1px solid #12627a; border-radius: 8px; padding: 8px; }
QLineEdit { background-color: #0d1524; border: 1px solid #12627a; border-radius: 8px; padding: 8px; }
QLineEdit:focus { border: 1px solid #00e5ff; }
QPushButton { background-color: #0b3b4d; border: 1px solid #00e5ff; border-radius: 8px; padding: 8px 18px; color: #00e5ff; }
QPushButton:hover { background-color: #0f5670; }
QPushButton:disabled { color: #3a6b78; border-color: #12627a; }
QProgressBar { background-color: #0d1524; border: 1px solid #12627a; border-radius: 5px; }
QProgressBar::chunk { background-color: #00e5ff; border-radius: 4px; }
QComboBox { background-color: #0d1524; border: 1px solid #12627a; border-radius: 6px; padding: 5px 8px; }
QComboBox QAbstractItemView { background-color: #0d1524; selection-background-color: #0b3b4d; color: #cfefff; }
QSlider::groove:horizontal { height: 6px; background: #12304a; border-radius: 3px; }
QSlider::sub-page:horizontal { background: #00e5ff; border-radius: 3px; }
QSlider::handle:horizontal { background: #cfefff; width: 14px; margin: -5px 0; border-radius: 7px; }
QCheckBox { spacing: 8px; }
#title { font-size: 22px; letter-spacing: 6px; color: #00e5ff; }
#status { color: #6fa8b8; font-size: 12px; }
#clock { font-size: 30px; color: #00e5ff; letter-spacing: 2px; }
#side { background-color: #0c1422; border: 1px solid #12627a; border-radius: 10px; }
"""


class ChatWorker(QThread):
    piece = Signal(str)
    failed = Signal(str)

    def __init__(self, client, text):
        super().__init__()
        self.client = client
        self.text = text

    def run(self):
        try:
            for p in self.client.stream_chat(self.text):
                self.piece.emit(p)
        except Exception as e:
            self.failed.emit(str(e))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S")
        self.resize(1100, 780)
        self.setStyleSheet(STYLE)
        self.client = OllamaClient()
        self.settings = store.load()
        self.worker = None
        self.listener = None
        self.commands = Commands()
        self.first_piece = True
        self.reply = ""
        self.buf = ""
        self.had_error = False

        self.voice = VoiceWorker()
        self.voice.started_speaking.connect(lambda: self.reactor.set_state("speaking"))
        self.voice.finished_speaking.connect(lambda: self.reactor.set_state("idle"))
        self.voice.error.connect(self.on_voice_error)
        self.voice.start()

        root = QWidget()
        self.setCentralWidget(root)
        main = QHBoxLayout(root)

        # ---- left: chat ----
        left = QVBoxLayout()
        title = QLabel("J.A.R.V.I.S")
        title.setObjectName("title")
        left.addWidget(title)

        self.chat = QTextEdit()
        self.chat.setReadOnly(True)
        left.addWidget(self.chat, 1)

        row = QHBoxLayout()
        self.input = QLineEdit()
        self.input.setPlaceholderText("Type a message, or click Mic and speak...")
        self.input.returnPressed.connect(self.send)
        self.mic_btn = QPushButton("Mic")
        self.mic_btn.clicked.connect(self.toggle_mic)
        self.send_btn = QPushButton("Send")
        self.send_btn.clicked.connect(self.send)
        row.addWidget(self.input, 1)
        row.addWidget(self.mic_btn)
        row.addWidget(self.send_btn)
        left.addLayout(row)

        self.status = QLabel("")
        self.status.setObjectName("status")
        left.addWidget(self.status)
        main.addLayout(left, 3)

        # ---- right: reactor + stats + voice ----
        side = QWidget()
        side.setObjectName("side")
        side.setFixedWidth(300)
        side_layout = QVBoxLayout(side)
        self.reactor = ReactorWidget()
        self.reactor.setMinimumSize(160, 160)
        side_layout.addWidget(self.reactor, 1)
        side_layout.addWidget(StatsPanel())
        vp = VoicePanel(self.settings)
        vp.preview_requested.connect(self.preview)
        side_layout.addWidget(vp)
        main.addWidget(side)

        self.check_ollama()

    def check_ollama(self):
        if self.client.is_running():
            self.status.setText(f"Online  |  model: {self.client.model}")
        else:
            self.status.setText("Ollama is NOT running. Start it and restart JARVIS.")

    # ---------- voice output ----------
    def speak(self, text):
        self.voice.say(text, self.settings["voice"],
                       self.settings["rate"], self.settings["volume"])

    def preview(self):
        self.speak("Good day, Raja. All systems are online and ready.")

    def on_voice_error(self, msg):
        self.status.setText(msg)
        self.reactor.set_state("idle")

    # ---------- voice input ----------
    def toggle_mic(self):
        if self.listener and self.listener.isRunning():
            self.listener.stop()
            return
        if self.worker and self.worker.isRunning():
            return
        self.listener = Listener()
        self.listener.partial.connect(self.input.setText)
        self.listener.state.connect(self.status.setText)
        self.listener.heard.connect(self.on_heard)
        self.listener.error.connect(self.on_listen_error)
        self.listener.finished.connect(self.on_listen_done)
        self.mic_btn.setText("Stop")
        self.status.setText("Starting microphone...")
        self.reactor.set_state("thinking")
        self.listener.start()

    def on_heard(self, text):
        self.input.setText(text)
        self.send()

    def on_listen_error(self, msg):
        self.status.setText(msg)

    def on_listen_done(self):
        self.mic_btn.setText("Mic")
        if not (self.worker and self.worker.isRunning()):
            self.reactor.set_state("idle")

    # ---------- chat ----------
    def _write(self, text, color="#cfefff", bold=False):
        cursor = self.chat.textCursor()
        cursor.movePosition(QTextCursor.End)
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(color))
        fmt.setFontWeight(75 if bold else 50)
        cursor.insertText(text, fmt)
        self.chat.setTextCursor(cursor)
        self.chat.ensureCursorVisible()

    def send(self):
        text = self.input.text().strip()
        if not text or (self.worker and self.worker.isRunning()):
            return
        self.input.clear()
        self._write("You: ", "#7fdbff", True)
        self._write(text + "\n")
        self._write("JARVIS: ", "#00e5ff", True)

        # fixed safe commands are checked before the AI
        result = self.commands.handle(text)
        if result is not None:
            self._write(result + "\n\n")
            if self.settings["speak"]:
                self.speak(result)
            return

        self.send_btn.setEnabled(False)
        self.status.setText("Thinking...")
        self.reactor.set_state("thinking")
        self.first_piece = True
        self.reply = ""
        self.buf = ""
        self.had_error = False

        self.worker = ChatWorker(self.client, text)
        self.worker.piece.connect(self.on_piece)
        self.worker.failed.connect(self.on_failed)
        self.worker.finished.connect(self.done)
        self.worker.start()

    def on_piece(self, piece):
        if self.first_piece:
            self.first_piece = False
            self.buf = ""
            self.reactor.set_state("speaking")
        self.reply += piece
        self._write(piece)
        if self.settings["speak"]:
            self.buf += piece
            while True:
                m = re.search(r"[.!?]\s|\n", self.buf)
                if not m:
                    break
                sentence = self.buf[:m.end()]
                self.buf = self.buf[m.end():]
                self.speak(sentence)

    def on_failed(self, err):
        self.had_error = True
        self._write("\n[" + err + "]", "#ff6b6b")

    def done(self):
        self._write("\n\n")
        self.send_btn.setEnabled(True)
        self.input.setFocus()
        self.check_ollama()
        leftover = self.buf
        self.buf = ""
        if self.settings["speak"] and not self.had_error and self.reply:
            if leftover.strip():
                self.speak(leftover)
        else:
            self.reactor.set_state("idle")

    def closeEvent(self, event):
        if self.listener and self.listener.isRunning():
            self.listener.stop()
            self.listener.wait(3000)
        if self.worker and self.worker.isRunning():
            self.worker.wait(3000)
        self.voice.shutdown()
        if not self.voice.wait(3000):
            self.voice.terminate()
        event.accept()