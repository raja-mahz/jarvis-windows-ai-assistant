# JARVIS – Windows AI Voice Assistant

A desktop AI assistant for Windows, powered by Ollama and Qwen 2.5. JARVIS combines conversational AI, voice recognition, text-to-speech, and system controls in a modern PySide6 interface.

## Features

- **AI Conversations:** Chat locally using Ollama and Qwen 2.5 (3B).
- **Voice Input:** Speak naturally using Faster Whisper.
- **Voice Output:** Hear responses using offline text-to-speech.
- **Desktop Interface:** Modern PySide6 interface with an animated reactor.
- **System Monitoring:** View CPU, RAM, and battery information.
- **Voice Customization:** Adjust voice, speed, and volume.
- **Quick Actions:** Open applications and websites.
- **Media Controls:** Control media playback and volume.
- **YouTube Integration:** Search and play YouTube content.

## Technology Stack

- Python
- PySide6
- Ollama
- Qwen 2.5 (3B)
- Faster Whisper
- pyttsx3
- SoundDevice
- Requests
- Pillow

## Requirements

- Windows 10 or Windows 11
- Python 3.10 or newer
- Ollama installed
- Microphone for voice input
- Internet connection for initial package and speech-model downloads

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/raja-mahz/jarvis-windows-ai-assistant.git
cd jarvis-windows-ai-assistant
```

### 2. Create a virtual environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and configure Ollama

Install Ollama, then download the model:

```bash
ollama pull qwen2.5:3b
```

Make sure Ollama is running.

### 5. Run JARVIS

```bash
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
├── main.py
├── make_icon.py
├── Jarvis.spec
├── requirements.txt
├── .gitignore
└── README.md
```

## AI Model

JARVIS uses Qwen 2.5 (3B) through Ollama for local AI conversations.

The Faster Whisper speech-recognition model is downloaded separately when required.

## Future Improvements

- More system integrations
- Improved conversational memory
- Additional voice options
- Enhanced desktop automation
- More customization features

## Author

**Raja Mahz**

GitHub: https://github.com/raja-mahz

## License

License information will be added after selecting an appropriate open-source license.