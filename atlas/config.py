"""
Atlas AI Assistant - Configuration
"""
import os
import json
import platform

APP_NAME = "Atlas AI Assistant"
VERSION = "1.0.0"

# Detect OS
CURRENT_OS = platform.system()  # "Windows", "Linux", "Darwin"

# Config file path
CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".atlas-ai")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")

DEFAULT_CONFIG = {
    "openai_api_key": "",
    "model": "gpt-4o-mini",
    "voice_enabled": True,
    "voice_rate": 175,
    "theme": "dark",
    "max_history": 50,
}


def load_config():
    os.makedirs(CONFIG_DIR, exist_ok=True)
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            saved = json.load(f)
            config = {**DEFAULT_CONFIG, **saved}
            return config
    return dict(DEFAULT_CONFIG)


def save_config(config):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)
