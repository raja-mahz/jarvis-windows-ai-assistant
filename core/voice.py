import queue
import re

import pythoncom
import pyttsx3
from PySide6.QtCore import QThread, Signal

HINTS = {
    "male": ["david", "mark", "george", "james"],
    "female": ["zira", "hazel", "susan", "eva"],
}


def clean(text):
    text = re.sub(r"[*#_`>~]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def pick_voice(engine, gender):
    voices = engine.getProperty("voices")
    for hint in HINTS.get(gender, []):
        for v in voices:
            if hint in v.name.lower():
                return v.id
    return voices[0].id if voices else None


class VoiceWorker(QThread):
    """Owns all speech on its own thread so the window never freezes.
    A fresh engine is made for every sentence, which lets you change
    voice, speed and volume instantly without restarting JARVIS."""

    started_speaking = Signal()
    finished_speaking = Signal()
    error = Signal(str)

    def __init__(self):
        super().__init__()
        self.q = queue.Queue()

    def say(self, text, gender, rate, volume):
        text = clean(text)
        if text:
            self.q.put((text, gender, rate, volume))

    def run(self):
        pythoncom.CoInitialize()
        try:
            while True:
                item = self.q.get()
                if item is None:
                    break
                self.started_speaking.emit()
                try:
                    self._speak(*item)
                except Exception as e:
                    self.error.emit(f"Voice error: {e}")
                if self.q.empty():
                    self.finished_speaking.emit()
        finally:
            pythoncom.CoUninitialize()

    def _speak(self, text, gender, rate, volume):
        engine = pyttsx3.init()
        try:
            vid = pick_voice(engine, gender)
            if vid:
                engine.setProperty("voice", vid)
            engine.setProperty("rate", int(rate))
            engine.setProperty("volume", float(volume))
            engine.say(text)
            engine.runAndWait()
        finally:
            try:
                engine.stop()
            except Exception:
                pass

    def shutdown(self):
        self.q.put(None)