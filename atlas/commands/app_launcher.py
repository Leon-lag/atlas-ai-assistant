"""
Atlas AI Assistant - App Launcher Commands
Handles: opening applications, closing applications, listing running processes.
"""
import os
import subprocess
import platform

# Common application mappings per OS
WINDOWS_APPS = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "paint": "mspaint.exe",
    "word": "winword.exe",
    "excel": "excel.exe",
    "powerpoint": "powerpnt.exe",
    "file explorer": "explorer.exe",
    "explorer": "explorer.exe",
    "command prompt": "cmd.exe",
    "cmd": "cmd.exe",
    "terminal": "wt.exe",
    "powershell": "powershell.exe",
    "task manager": "taskmgr.exe",
    "settings": "ms-settings:",
    "control panel": "control.exe",
    "snipping tool": "SnippingTool.exe",
    "chrome": "chrome.exe",
    "google chrome": "chrome.exe",
    "firefox": "firefox.exe",
    "edge": "msedge.exe",
    "microsoft edge": "msedge.exe",
    "spotify": "spotify.exe",
    "discord": "discord.exe",
    "slack": "slack.exe",
    "steam": "steam.exe",
    "vscode": "code",
    "visual studio code": "code",
    "obs": "obs64.exe",
    "vlc": "vlc.exe",
    "teams": "ms-teams.exe",
    "outlook": "outlook.exe",
    "onenote": "onenote.exe",
}

MAC_APPS = {
    "safari": "Safari",
    "chrome": "Google Chrome",
    "google chrome": "Google Chrome",
    "firefox": "Firefox",
    "finder": "Finder",
    "terminal": "Terminal",
    "calculator": "Calculator",
    "notes": "Notes",
    "music": "Music",
    "spotify": "Spotify",
    "discord": "Discord",
    "slack": "Slack",
    "vscode": "Visual Studio Code",
    "visual studio code": "Visual Studio Code",
    "xcode": "Xcode",
    "settings": "System Preferences",
    "system preferences": "System Preferences",
    "messages": "Messages",
    "facetime": "FaceTime",
    "photos": "Photos",
    "preview": "Preview",
    "activity monitor": "Activity Monitor",
    "app store": "App Store",
}

LINUX_APPS = {
    "terminal": "x-terminal-emulator",
    "file manager": "nautilus",
    "files": "nautilus",
    "calculator": "gnome-calculator",
    "text editor": "gedit",
    "chrome": "google-chrome",
    "google chrome": "google-chrome",
    "firefox": "firefox",
    "settings": "gnome-control-center",
    "vscode": "code",
    "visual studio code": "code",
    "spotify": "spotify",
    "discord": "discord",
    "slack": "slack",
    "vlc": "vlc",
    "steam": "steam",
}


def _get_app_map():
    system = platform.system()
    if system == "Windows":
        return WINDOWS_APPS
    elif system == "Darwin":
        return MAC_APPS
    else:
        return LINUX_APPS


def open_application(app_name):
    """Open an application by name."""
    app_name_lower = app_name.lower().strip()
    app_map = _get_app_map()
    system = platform.system()

    resolved = app_map.get(app_name_lower, app_name)

    try:
        if system == "Windows":
            if resolved.startswith("ms-"):
                subprocess.Popen(["start", resolved], shell=True)
            else:
                subprocess.Popen(["start", "", resolved], shell=True)
        elif system == "Darwin":
            subprocess.Popen(["open", "-a", resolved])
        else:
            subprocess.Popen([resolved], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return f"Opened: {app_name}"
    except FileNotFoundError:
        return f"Application not found: {app_name}. Try the exact executable name."
    except Exception as e:
        return f"Error opening {app_name}: {e}"


def close_application(app_name):
    """Close an application by name."""
    app_name_lower = app_name.lower().strip()
    app_map = _get_app_map()
    system = platform.system()

    resolved = app_map.get(app_name_lower, app_name)

    try:
        if system == "Windows":
            exe_name = resolved if resolved.endswith(".exe") else resolved + ".exe"
            subprocess.run(["taskkill", "/IM", exe_name, "/F"],
                           capture_output=True, text=True)
            return f"Closed: {app_name}"
        elif system == "Darwin":
            subprocess.run(["osascript", "-e", f'quit app "{resolved}"'],
                           capture_output=True, text=True)
            return f"Closed: {app_name}"
        else:
            subprocess.run(["pkill", "-f", resolved],
                           capture_output=True, text=True)
            return f"Closed: {app_name}"
    except Exception as e:
        return f"Error closing {app_name}: {e}"


def list_running_apps():
    """List currently running applications/processes."""
    system = platform.system()
    try:
        if system == "Windows":
            result = subprocess.run(
                ["tasklist", "/FO", "CSV", "/NH"],
                capture_output=True, text=True
            )
            lines = result.stdout.strip().split("\n")
            apps = set()
            for line in lines[:50]:
                parts = line.split(",")
                if parts:
                    name = parts[0].strip('"')
                    if name and not name.startswith("svchost"):
                        apps.add(name)
            return "Running applications:\n" + "\n".join(f"  - {a}" for a in sorted(apps))
        elif system == "Darwin":
            result = subprocess.run(
                ["osascript", "-e",
                 'tell application "System Events" to get name of every process whose background only is false'],
                capture_output=True, text=True
            )
            apps = result.stdout.strip().split(", ")
            return "Running applications:\n" + "\n".join(f"  - {a}" for a in sorted(apps))
        else:
            result = subprocess.run(
                ["ps", "-eo", "comm", "--no-headers"],
                capture_output=True, text=True
            )
            apps = set(line.strip().split("/")[-1] for line in result.stdout.strip().split("\n") if line.strip())
            top_apps = sorted(apps)[:50]
            return "Running processes:\n" + "\n".join(f"  - {a}" for a in top_apps)
    except Exception as e:
        return f"Error listing apps: {e}"
