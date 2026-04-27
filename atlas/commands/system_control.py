"""
Atlas AI Assistant - System Control Commands
Handles: volume, brightness, screenshots, system info, shutdown/restart/sleep.
"""
import os
import subprocess
import platform
import datetime


def get_system_info():
    """Get system information."""
    import socket
    system = platform.system()
    info = []
    info.append(f"OS: {platform.system()} {platform.release()}")
    info.append(f"Machine: {platform.machine()}")
    info.append(f"Processor: {platform.processor() or 'N/A'}")
    info.append(f"Hostname: {socket.gethostname()}")
    info.append(f"Python: {platform.python_version()}")

    try:
        if system == "Windows":
            result = subprocess.run(
                ["wmic", "OS", "get", "FreePhysicalMemory", "/value"],
                capture_output=True, text=True
            )
            info.append(f"Memory info: {result.stdout.strip()}")
        elif system == "Linux":
            with open("/proc/meminfo", "r") as f:
                for line in f:
                    if line.startswith(("MemTotal", "MemAvailable")):
                        info.append(line.strip())
        elif system == "Darwin":
            result = subprocess.run(["sysctl", "-n", "hw.memsize"],
                                    capture_output=True, text=True)
            mem_bytes = int(result.stdout.strip())
            info.append(f"Total Memory: {mem_bytes / (1024**3):.1f} GB")
    except Exception:
        pass

    return "System Information:\n" + "\n".join(f"  {line}" for line in info)


def take_screenshot(save_path=None):
    """Take a screenshot and save it."""
    if save_path is None:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        save_dir = os.path.join(os.path.expanduser("~"), "Pictures", "Screenshots")
        os.makedirs(save_dir, exist_ok=True)
        save_path = os.path.join(save_dir, f"screenshot_{timestamp}.png")

    system = platform.system()
    try:
        if system == "Windows":
            try:
                import mss
                with mss.mss() as sct:
                    sct.shot(output=save_path)
            except ImportError:
                subprocess.run(
                    ["powershell", "-command",
                     f"Add-Type -AssemblyName System.Windows.Forms; "
                     f"[System.Windows.Forms.Screen]::PrimaryScreen | "
                     f"ForEach-Object {{ $bitmap = New-Object System.Drawing.Bitmap($_.Bounds.Width, $_.Bounds.Height); "
                     f"$graphics = [System.Drawing.Graphics]::FromImage($bitmap); "
                     f"$graphics.CopyFromScreen($_.Bounds.Location, [System.Drawing.Point]::Empty, $_.Bounds.Size); "
                     f"$bitmap.Save('{save_path}') }}"],
                    capture_output=True
                )
        elif system == "Darwin":
            subprocess.run(["screencapture", save_path], capture_output=True)
        else:
            try:
                subprocess.run(["gnome-screenshot", "-f", save_path], capture_output=True)
            except FileNotFoundError:
                subprocess.run(["scrot", save_path], capture_output=True)
        return f"Screenshot saved to: {save_path}"
    except Exception as e:
        return f"Error taking screenshot: {e}"


def set_volume(level):
    """Set system volume (0-100)."""
    level = max(0, min(100, int(level)))
    system = platform.system()
    try:
        if system == "Windows":
            # Use nircmd or PowerShell
            ps_cmd = (
                f"$obj = New-Object -ComObject WScript.Shell; "
                f"1..50 | ForEach-Object {{ $obj.SendKeys([char]174) }}; "
                f"1..{level // 2} | ForEach-Object {{ $obj.SendKeys([char]175) }}"
            )
            subprocess.run(["powershell", "-command", ps_cmd], capture_output=True)
        elif system == "Darwin":
            subprocess.run(["osascript", "-e", f"set volume output volume {level}"],
                           capture_output=True)
        else:
            subprocess.run(["amixer", "set", "Master", f"{level}%"],
                           capture_output=True)
        return f"Volume set to {level}%"
    except Exception as e:
        return f"Error setting volume: {e}"


def mute_volume():
    """Mute system volume."""
    system = platform.system()
    try:
        if system == "Windows":
            subprocess.run(
                ["powershell", "-command",
                 "$obj = New-Object -ComObject WScript.Shell; $obj.SendKeys([char]173)"],
                capture_output=True
            )
        elif system == "Darwin":
            subprocess.run(["osascript", "-e", "set volume with output muted"],
                           capture_output=True)
        else:
            subprocess.run(["amixer", "set", "Master", "mute"], capture_output=True)
        return "Volume muted"
    except Exception as e:
        return f"Error muting: {e}"


def unmute_volume():
    """Unmute system volume."""
    system = platform.system()
    try:
        if system == "Windows":
            subprocess.run(
                ["powershell", "-command",
                 "$obj = New-Object -ComObject WScript.Shell; $obj.SendKeys([char]173)"],
                capture_output=True
            )
        elif system == "Darwin":
            subprocess.run(["osascript", "-e", "set volume without output muted"],
                           capture_output=True)
        else:
            subprocess.run(["amixer", "set", "Master", "unmute"], capture_output=True)
        return "Volume unmuted"
    except Exception as e:
        return f"Error unmuting: {e}"


def shutdown_computer(delay=0):
    """Shutdown the computer."""
    system = platform.system()
    try:
        if system == "Windows":
            subprocess.run(["shutdown", "/s", "/t", str(delay)])
        elif system == "Darwin":
            subprocess.run(["sudo", "shutdown", "-h", f"+{delay // 60 or 0}"])
        else:
            subprocess.run(["shutdown", "-h", f"+{delay // 60 or 0}"])
        return f"Computer will shut down in {delay} seconds"
    except Exception as e:
        return f"Error: {e}"


def restart_computer(delay=0):
    """Restart the computer."""
    system = platform.system()
    try:
        if system == "Windows":
            subprocess.run(["shutdown", "/r", "/t", str(delay)])
        elif system == "Darwin":
            subprocess.run(["sudo", "shutdown", "-r", f"+{delay // 60 or 0}"])
        else:
            subprocess.run(["shutdown", "-r", f"+{delay // 60 or 0}"])
        return f"Computer will restart in {delay} seconds"
    except Exception as e:
        return f"Error: {e}"


def sleep_computer():
    """Put the computer to sleep."""
    system = platform.system()
    try:
        if system == "Windows":
            subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"])
        elif system == "Darwin":
            subprocess.run(["pmset", "sleepnow"])
        else:
            subprocess.run(["systemctl", "suspend"])
        return "Computer going to sleep"
    except Exception as e:
        return f"Error: {e}"


def get_battery_status():
    """Get battery status if available."""
    system = platform.system()
    try:
        if system == "Windows":
            result = subprocess.run(
                ["wmic", "path", "Win32_Battery", "get",
                 "EstimatedChargeRemaining,BatteryStatus", "/value"],
                capture_output=True, text=True
            )
            return f"Battery: {result.stdout.strip()}"
        elif system == "Darwin":
            result = subprocess.run(["pmset", "-g", "batt"],
                                    capture_output=True, text=True)
            return f"Battery: {result.stdout.strip()}"
        else:
            bat_path = "/sys/class/power_supply/BAT0/capacity"
            if os.path.exists(bat_path):
                with open(bat_path) as f:
                    return f"Battery: {f.read().strip()}%"
            return "No battery detected (desktop system)"
    except Exception as e:
        return f"Error getting battery: {e}"


def get_current_datetime():
    """Get current date and time."""
    now = datetime.datetime.now()
    return now.strftime("Current date and time: %A, %B %d, %Y at %I:%M %p")


def empty_recycle_bin():
    """Empty the recycle bin / trash."""
    system = platform.system()
    try:
        if system == "Windows":
            subprocess.run(
                ["powershell", "-command",
                 "Clear-RecycleBin -Force -ErrorAction SilentlyContinue"],
                capture_output=True
            )
        elif system == "Darwin":
            subprocess.run(["osascript", "-e",
                            'tell application "Finder" to empty trash'],
                           capture_output=True)
        else:
            trash_path = os.path.expanduser("~/.local/share/Trash/files")
            if os.path.exists(trash_path):
                import shutil
                shutil.rmtree(trash_path)
                os.makedirs(trash_path)
        return "Recycle bin emptied"
    except Exception as e:
        return f"Error emptying recycle bin: {e}"
