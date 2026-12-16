import time

import numpy as np
import sounddevice as sd
from PySide6.QtCore import QThread, Signal

MODEL_SIZE = "base.en"   # change to "small.en" for better accuracy (one-time ~460 MB download)
RATE = 16000
MAX_SECONDS = 10
_model = None


class Listener(QThread):
    """Records one sentence (stops when you go quiet), then transcribes it."""

    state = Signal(str)
    partial = Signal(str)
    heard = Signal(str)
    error = Signal(str)

    def __init__(self):
        super().__init__()
        self._stop = False

    def stop(self):
        self._stop = True

    def run(self):
        global _model
        try:
            if _model is None:
                self.state.emit("Loading speech model (first time downloads)...")
                from faster_whisper import WhisperModel
                _model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")

            self.state.emit("Calibrating... stay quiet for a moment")
            chunks, noise, started = [], [], False
            last_voice = None
            t0 = time.time()
            with sd.InputStream(samplerate=RATE, channels=1, dtype="float32",
                                blocksize=1600) as stream:
                while not self._stop:
                    data, _ = stream.read(1600)
                    block = data[:, 0].copy()
                    rms = float(np.sqrt(np.mean(block ** 2)))
                    now = time.time()

                    if now - t0 < 0.7:
                        noise.append(rms)
                        continue
                    if now - t0 < 0.8:
                        self.state.emit("Listening... speak now")
                    threshold = max(0.02, float(np.mean(noise)) * 4)

                    if rms > threshold:
                        started = True
                        last_voice = now
                    if started:
                        chunks.append(block)
                        if now - last_voice > 0.9:
                            break
                    if now - t0 > MAX_SECONDS:
                        break

            if self._stop:
                return
            if not started or not chunks:
                self.error.emit("I didn't hear anything. Check your microphone level.")
                return

            self.state.emit("Understanding...")
            audio = np.concatenate(chunks)
            segments, _ = _model.transcribe(
                audio, language="en", beam_size=5, vad_filter=True)
            text = " ".join(s.text for s in segments).strip()
            if text:
                self.heard.emit(text)
            else:
                self.error.emit("I didn't catch that. Try again.")
        except Exception as e:
            self.error.emit(f"Microphone error: {e}")