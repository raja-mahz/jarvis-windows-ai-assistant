# JARVIS — Windows AI Voice Assistant

<p align="center">
  <strong>Your Personal AI Assistant for Windows</strong>
</p>

<p align="center">
  Built with Python, PySide6, Ollama and local AI.
</p>

---

## Overview

JARVIS is a Windows desktop AI voice assistant designed to bring conversational AI and useful computer controls together in one modern interface.

Powered by Ollama and Qwen 2.5 (3B), it supports local AI conversations, voice interaction, system monitoring and desktop utilities.

## Features

- **Local AI:** Conversational AI powered by Ollama.
- **Voice Recognition:** Speech input using Faster Whisper.
- **Voice Responses:** Offline text-to-speech.
- **Modern Interface:** PySide6 desktop interface with an animated reactor.
- **System Monitoring:** CPU, RAM and battery information.
- **Voice Settings:** Customize voice, speed and volume.
- **Quick Actions:** Open applications and websites.
- **Media Controls:** Manage playback and volume.
- **YouTube Integration:** Search and play YouTube content.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| PySide6 | Desktop interface |
| Ollama | Local AI runtime |
| Qwen 2.5 (3B) | Language model |
| Faster Whisper | Speech recognition |
| pyttsx3 | Text-to-speech |
| psutil | System monitoring |
| SoundDevice | Audio input |

## Requirements

- Windows 10 or Windows 11
- Python 3.10 or newer
- Ollama installed
- Microphone for voice input
- Internet connection for initial downloads

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/raja-mahz/jarvis-windows-ai-assistant.git
cd jarvis-windows-ai-assistant
```

### 2. Create a virtual environment

```powershell
python -m venv venv
```

### 3. Activate the environment

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Configure Ollama

Install Ollama and download the required model:

```powershell
ollama pull qwen2.5:3b
```

Make sure Ollama is running.

### 6. Launch JARVIS

```powershell
python main.py
```

## Project Structure

```text
jarvis-windows-ai-assistant/
│
├── assets/
│   └── jarvis.ico
│
├── core/
│   ├── commands.py
│   ├── listener.py
│   ├── ollama_client.py
│   ├── settings.py
│   └── voice.py
│
├── ui/
│   ├── main_window.py
│   ├── voice_panel.py
│   └── widgets.py
│
├── tests/
├── main.py
├── make_icon.py
├── Jarvis.spec
├── build.ps1
├── requirements.txt
└── README.md
```

## AI Model

JARVIS uses Qwen 2.5 (3B) through Ollama for local AI conversations.

Faster Whisper handles speech recognition, with its speech model downloaded separately when required.

## Building for Windows

A PyInstaller build script is included.

To build:

```powershell
.\build.ps1
```

The generated application is placed in the `dist` directory.

## Roadmap

- [ ] Improve conversational memory
- [ ] Expand system integrations
- [ ] Add more voice customization
- [ ] Improve desktop automation
- [ ] Further interface enhancements

## Author

**Raja Mahz**

GitHub: https://github.com/raja-mahz

## License

License information will be added after selecting an appropriate open-source license.

---

<p align="center">
  Made with Python and curiosity.
</p>
