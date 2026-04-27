# Atlas AI Assistant

A powerful desktop AI assistant that can control almost everything on your computer through natural language. Just tell it what to do!

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## What Can Atlas Do?

- **Open & close applications** - "Open Chrome", "Close Spotify"
- **File management** - "Create a folder called Projects", "Open my Documents", "Delete old_file.txt"
- **Web searches** - "Search for Python tutorials", "YouTube funny cats", "Wikipedia Albert Einstein"
- **System control** - "Set volume to 50", "Take a screenshot", "What time is it?"
- **Navigate the web** - "Go to github.com", "Search Amazon for headphones"
- **System info** - "Battery status", "System info"
- **Voice commands** - Click the mic button and speak!
- **Smart AI mode** - With an OpenAI API key, Atlas understands complex natural language

## Quick Start

### 1. Download / Clone

```bash
git clone https://github.com/Leon-lag/atlas-ai-assistant.git
cd atlas-ai-assistant
```

### 2. Install Python

Make sure you have **Python 3.8 or newer**. Download from [python.org](https://www.python.org/downloads/).

### 3. Install Dependencies

```bash
# Basic install (text commands + AI)
pip install -r requirements.txt

# For voice commands (optional)
pip install pyttsx3 SpeechRecognition pyaudio
```

> **Note for Windows users:** If `pyaudio` fails to install, try:
> ```bash
> pip install pipwin
> pipwin install pyaudio
> ```

### 4. Run Atlas

```bash
# GUI mode (default)
python main.py

# CLI mode (terminal only, no window)
python main.py --cli
```

## Setting Up the AI (Optional but Recommended)

Atlas works out of the box with keyword-based commands. For **much smarter** natural language understanding, add an OpenAI API key:

### Option 1: Through the GUI
1. Open Atlas
2. Click **Settings**
3. Paste your OpenAI API key
4. Click **Save**

### Option 2: Environment Variable
```bash
# Windows (PowerShell)
$env:OPENAI_API_KEY = "your-key-here"

# macOS / Linux
export OPENAI_API_KEY="your-key-here"
```

### Option 3: Config File
Edit `~/.atlas-ai/config.json`:
```json
{
  "openai_api_key": "your-key-here",
  "model": "gpt-4o-mini"
}
```

> Get an API key at [platform.openai.com/api-keys](https://platform.openai.com/api-keys)

## Example Commands

### Without API Key (Keyword Mode)
These exact patterns work without an API key:

| Command | What it does |
|---------|-------------|
| `open chrome` | Opens Google Chrome |
| `close spotify` | Closes Spotify |
| `search for cats` | Google search for "cats" |
| `youtube piano music` | Search YouTube |
| `what time is it` | Shows current date/time |
| `take a screenshot` | Captures your screen |
| `volume 50` | Sets volume to 50% |
| `open ~/Documents` | Opens Documents folder |
| `create file notes.txt` | Creates a new file |
| `list ~/Desktop` | Lists Desktop contents |
| `system info` | Shows system specs |
| `help` | Shows all commands |

### With API Key (Smart Mode)
With an API key, you can say things naturally:

- *"Hey, can you open up my browser and search for the best restaurants nearby?"*
- *"I need to make a new folder on my desktop called Work Stuff"*
- *"What apps do I have running right now? Close anything that looks like a game."*
- *"Turn down the volume a bit, maybe to like 30 percent"*
- *"Find me some good headphones on Amazon"*

## Features

### GUI Mode
- Modern dark-themed chat interface
- Text input with Enter to send
- Voice input via microphone button
- Settings panel for API key, model, theme
- Chat history with clear option
- Light and dark themes

### CLI Mode
- Lightweight terminal interface
- Same command capabilities
- Great for servers or minimal setups

### Cross-Platform
- **Windows**: Full support including app shortcuts
- **macOS**: Native app launching and system control
- **Linux**: X11/Wayland compatible

### Voice
- **Speech-to-text**: Click Mic and speak your command
- **Text-to-speech**: Atlas reads short responses aloud
- Works with Google Speech Recognition (requires internet)

## Project Structure

```
atlas-ai-assistant/
├── main.py                 # Entry point (GUI + CLI)
├── requirements.txt        # Python dependencies
├── setup.py               # Package setup
├── README.md              # This file
└── atlas/                 # Main package
    ├── __init__.py
    ├── config.py          # Configuration management
    ├── ai_brain.py        # AI engine (OpenAI + keyword fallback)
    ├── voice.py           # Speech recognition & text-to-speech
    ├── gui.py             # Tkinter GUI
    ├── commands/          # Command modules
    │   ├── __init__.py
    │   ├── file_manager.py    # File/folder operations
    │   ├── app_launcher.py    # Application control
    │   ├── web_search.py      # Web search & browsing
    │   └── system_control.py  # System settings & info
    └── utils/
        └── __init__.py
```

## Configuration

Settings are stored in `~/.atlas-ai/config.json`:

```json
{
  "openai_api_key": "",
  "model": "gpt-4o-mini",
  "voice_enabled": true,
  "voice_rate": 175,
  "theme": "dark",
  "max_history": 50
}
```

## Supported AI Models

| Model | Speed | Intelligence | Cost |
|-------|-------|-------------|------|
| `gpt-4o-mini` | Fast | Good | Cheap |
| `gpt-4o` | Medium | Excellent | Medium |
| `gpt-4-turbo` | Medium | Excellent | Medium |
| `gpt-3.5-turbo` | Very Fast | Decent | Very Cheap |

## Troubleshooting

### "No module named 'tkinter'"
```bash
# Ubuntu/Debian
sudo apt-get install python3-tk

# Fedora
sudo dnf install python3-tkinter

# macOS (comes with Python from python.org)
```

### PyAudio install fails
```bash
# Ubuntu/Debian
sudo apt-get install portaudio19-dev python3-pyaudio

# macOS
brew install portaudio
pip install pyaudio

# Windows
pip install pipwin
pipwin install pyaudio
```

### Voice not working
- Make sure your microphone is connected and allowed
- Check that PyAudio and SpeechRecognition are installed
- Voice recognition requires an internet connection

## License

MIT License - feel free to modify and share!

## Credits

Built by Legacy Studios
