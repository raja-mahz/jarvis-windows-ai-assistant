param([switch]$Release)

$mode = "--console"
if ($Release) { $mode = "--windowed" }

$pyArgs = @(
    "--noconfirm", "--clean", "--onedir",
    "--name", "Jarvis",
    $mode,
    "--icon", "assets\jarvis.ico",
    "--add-data", "assets;assets",
    "--collect-all", "faster_whisper",
    "--collect-all", "ctranslate2",
    "--collect-all", "onnxruntime",
    "--collect-all", "sounddevice",
    "--collect-all", "av",
    "--hidden-import", "pyttsx3.drivers",
    "--hidden-import", "pyttsx3.drivers.sapi5",
    "--hidden-import", "comtypes",
    "--hidden-import", "comtypes.client",
    "--hidden-import", "win32com",
    "--hidden-import", "win32com.client",
    "--hidden-import", "pythoncom",
    "--hidden-import", "pywintypes",
    "--hidden-import", "yt_dlp",
    "--exclude-module", "vosk",
    "--exclude-module", "tkinter",
    "main.py"
)

python -m PyInstaller @pyArgs
Write-Host ""
Write-Host "Done. Run: dist\Jarvis\Jarvis.exe"