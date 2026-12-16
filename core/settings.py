import json
import os
import sys


def _path():
    if getattr(sys, "frozen", False):
        folder = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "Jarvis")
        os.makedirs(folder, exist_ok=True)
        return os.path.join(folder, "settings.json")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(root, "settings.json")


PATH = _path()
DEFAULTS = {"voice": "male", "rate": 175, "volume": 0.9, "speak": True}


def load():
    try:
        with open(PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    return {**DEFAULTS, **data}


def save(settings):
    try:
        with open(PATH, "w", encoding="utf-8") as f:
            json.dump(settings, f, indent=2)
    except OSError:
        pass