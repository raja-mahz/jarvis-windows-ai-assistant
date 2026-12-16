import ctypes
import os
import re
import subprocess
import urllib.parse
import webbrowser
from datetime import datetime

import psutil

APPS = {
    "notepad": "notepad", "calculator": "calc", "chrome": "chrome",
    "google chrome": "chrome", "edge": "msedge", "file explorer": "explorer",
    "explorer": "explorer", "paint": "mspaint", "task manager": "taskmgr",
    "settings": "ms-settings:", "vs code": "code", "visual studio code": "code",
    "word": "winword", "excel": "excel", "powerpoint": "powerpnt",
}

SITES = {
    "youtube": "https://www.youtube.com", "google": "https://www.google.com",
    "gmail": "https://mail.google.com", "github": "https://github.com",
    "whatsapp": "https://web.whatsapp.com",
}

# common mishearings -> the name used in APPS / SITES
FIXES = {
    "note pad": "notepad", "crome": "chrome", "you tube": "youtube",
    "calculator app": "calculator", "file manager": "file explorer",
    "google crome": "google chrome", "vscode": "vs code",
}

VK_MUTE, VK_VOL_DOWN, VK_VOL_UP = 0xAD, 0xAE, 0xAF
VK_NEXT, VK_PREV, VK_PLAY = 0xB0, 0xB1, 0xB3


def press(vk, times=1):
    for _ in range(times):
        ctypes.windll.user32.keybd_event(vk, 0, 0, 0)
        ctypes.windll.user32.keybd_event(vk, 0, 2, 0)


def play_on_youtube(query):
    try:
        from yt_dlp import YoutubeDL
        with YoutubeDL({"quiet": True, "extract_flat": True, "skip_download": True}) as ydl:
            info = ydl.extract_info(f"ytsearch1:{query}", download=False)
        entries = info.get("entries") or []
        if entries:
            webbrowser.open("https://www.youtube.com/watch?v=" + entries[0]["id"])
            return True
    except Exception:
        pass
    webbrowser.open("https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(query))
    return False


class Commands:
    def __init__(self):
        self.pending = None  # "shutdown" or "restart" waiting for a yes

    def handle(self, text):
        """Returns a reply string if a command matched, otherwise None."""
        t = re.sub(r"[^\w\s']", "", text.lower()).strip()
        t = re.sub(r"^(hey |hi |ok |okay )?jarvis,? ?", "", t).strip()
        t = re.sub(r"\s+", " ", t)
        if not t:
            return None

        # ----- confirmation for dangerous actions -----
        if self.pending:
            action, self.pending = self.pending, None
            if t in ("yes", "yes please", "confirm", "do it", "go ahead"):
                if action == "shutdown":
                    subprocess.run(["shutdown", "/s", "/t", "10"])
                    return "Shutting down in 10 seconds. Say cancel shutdown to stop it."
                subprocess.run(["shutdown", "/r", "/t", "10"])
                return "Restarting in 10 seconds. Say cancel shutdown to stop it."
            if t in ("no", "cancel", "stop", "no thanks"):
                return "Cancelled."

        if re.search(r"\bcancel (the )?(shutdown|restart)\b", t):
            subprocess.run(["shutdown", "/a"])
            return "Shutdown cancelled."

        # ----- information -----
        if re.search(r"\btime is it\b|\bwhat('s| is) the time\b|\bcurrent time\b|^time$", t):
            return "It is " + datetime.now().strftime("%I:%M %p").lstrip("0") + "."
        if re.search(r"\bwhat('s| is) (the )?(date|day)\b|\btoday's date\b|\bwhat day is it\b", t):
            return "Today is " + datetime.now().strftime("%A, %d %B %Y") + "."
        if re.search(r"\bbattery\b", t):
            b = psutil.sensors_battery()
            if b is None:
                return "I can't detect a battery on this device."
            state = "and charging" if b.power_plugged else "and not charging"
            return f"Battery is at {b.percent:.0f} percent, {state}."
        if re.search(r"\b(cpu|ram|memory usage|system status)\b", t):
            cpu = psutil.cpu_percent(interval=0.3)
            ram = psutil.virtual_memory().percent
            return f"CPU is at {cpu:.0f} percent and memory is at {ram:.0f} percent."

        # ----- volume and media -----
        if re.search(r"\b(volume up|increase (the )?volume|louder)\b", t):
            press(VK_VOL_UP, 5)
            return "Volume increased."
        if re.search(r"\b(volume down|decrease (the )?volume|lower (the )?volume|quieter)\b", t):
            press(VK_VOL_DOWN, 5)
            return "Volume decreased."
        if re.search(r"\b(mute|unmute)\b", t):
            press(VK_MUTE)
            return "Done."
        if re.search(r"\b(pause|resume) (the )?(music|video|song|media)\b|^pause$|^resume$", t):
            press(VK_PLAY)
            return "Done."
        if re.search(r"\bnext (song|track)\b", t):
            press(VK_NEXT)
            return "Next track."
        if re.search(r"\b(previous|last) (song|track)\b", t):
            press(VK_PREV)
            return "Previous track."

        # ----- system -----
        if re.search(r"\bscreenshot\b|\bscreen shot\b", t):
            return self.screenshot()
        if re.search(r"\block (the |my )?(computer|laptop|pc|screen)\b|^lock$", t):
            ctypes.windll.user32.LockWorkStation()
            return "Locking the computer."
        if re.search(r"\b(shut ?down|turn off) (the |my )?(computer|laptop|pc)\b", t):
            self.pending = "shutdown"
            return "Do you really want to shut down? Say yes to confirm."
        if re.search(r"\brestart (the |my )?(computer|laptop|pc)\b", t):
            self.pending = "restart"
            return "Do you really want to restart? Say yes to confirm."

        # ----- web searches -----
        m = re.match(r"^play (.+?)(?: on youtube)?$", t)
        if m:
            song = m.group(1)
            if play_on_youtube(song):
                return f"Playing {song} on YouTube."
            return f"I couldn't find a direct video, so I opened the search results for {song}."

        m = re.match(r"^(?:search )?youtube for (.+)$", t) or re.match(r"^search (.+) on youtube$", t)
        if m:
            q = urllib.parse.quote_plus(m.group(1))
            webbrowser.open("https://www.youtube.com/results?search_query=" + q)
            return f"Searching YouTube for {m.group(1)}."
        m = re.match(r"^(?:search|google)(?: for)? (.+)$", t)
        if m:
            q = urllib.parse.quote_plus(m.group(1))
            webbrowser.open("https://www.google.com/search?q=" + q)
            return f"Searching Google for {m.group(1)}."

        # ----- open apps and websites -----
        m = re.match(r"^(?:open|opened|opens|launch|start)(?: up)? (?:the )?(.+)$", t)
        if m:
            name = re.sub(r"\b(please|now|app|application|browser|for me)\b", "", m.group(1))
            name = re.sub(r"\s+", " ", name).strip()
            name = FIXES.get(name, name)
            if name in SITES:
                webbrowser.open(SITES[name])
                return f"Opening {name}."
            if name in APPS:
                try:
                    os.startfile(APPS[name])
                    return f"Opening {name}."
                except OSError:
                    return f"I couldn't open {name}. It may not be installed."
            return f"I don't know how to open {name} yet."

        return None

    def screenshot(self):
        try:
            from PIL import ImageGrab
            folder = os.path.join(os.path.expanduser("~"), "Pictures", "JARVIS")
            os.makedirs(folder, exist_ok=True)
            path = os.path.join(folder, datetime.now().strftime("shot_%Y%m%d_%H%M%S.png"))
            ImageGrab.grab().save(path)
            return "Screenshot saved in your Pictures folder, in a folder called JARVIS."
        except Exception as e:
            return f"Screenshot failed: {e}"