"""
Atlas AI Assistant - File Manager Commands
Handles: open files, create files/folders, delete, move, copy, list directory contents.
"""
import os
import sys
import shutil
import subprocess
import platform


def open_file(filepath):
    """Open a file with the default system application."""
    filepath = os.path.expanduser(filepath)
    if not os.path.exists(filepath):
        return f"File not found: {filepath}"
    try:
        if platform.system() == "Windows":
            os.startfile(filepath)
        elif platform.system() == "Darwin":
            subprocess.Popen(["open", filepath])
        else:
            subprocess.Popen(["xdg-open", filepath])
        return f"Opened: {filepath}"
    except Exception as e:
        return f"Error opening file: {e}"


def open_folder(folderpath):
    """Open a folder in the system file explorer."""
    folderpath = os.path.expanduser(folderpath)
    if not os.path.isdir(folderpath):
        return f"Folder not found: {folderpath}"
    try:
        if platform.system() == "Windows":
            os.startfile(folderpath)
        elif platform.system() == "Darwin":
            subprocess.Popen(["open", folderpath])
        else:
            subprocess.Popen(["xdg-open", folderpath])
        return f"Opened folder: {folderpath}"
    except Exception as e:
        return f"Error opening folder: {e}"


def create_file(filepath, content=""):
    """Create a new file with optional content."""
    filepath = os.path.expanduser(filepath)
    try:
        directory = os.path.dirname(filepath)
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(filepath, "w") as f:
            f.write(content)
        return f"Created file: {filepath}"
    except Exception as e:
        return f"Error creating file: {e}"


def create_folder(folderpath):
    """Create a new folder."""
    folderpath = os.path.expanduser(folderpath)
    try:
        os.makedirs(folderpath, exist_ok=True)
        return f"Created folder: {folderpath}"
    except Exception as e:
        return f"Error creating folder: {e}"


def delete_path(filepath):
    """Delete a file or folder."""
    filepath = os.path.expanduser(filepath)
    if not os.path.exists(filepath):
        return f"Path not found: {filepath}"
    try:
        if os.path.isfile(filepath):
            os.remove(filepath)
            return f"Deleted file: {filepath}"
        else:
            shutil.rmtree(filepath)
            return f"Deleted folder: {filepath}"
    except Exception as e:
        return f"Error deleting: {e}"


def move_path(source, destination):
    """Move a file or folder to a new location."""
    source = os.path.expanduser(source)
    destination = os.path.expanduser(destination)
    if not os.path.exists(source):
        return f"Source not found: {source}"
    try:
        shutil.move(source, destination)
        return f"Moved: {source} -> {destination}"
    except Exception as e:
        return f"Error moving: {e}"


def copy_path(source, destination):
    """Copy a file or folder."""
    source = os.path.expanduser(source)
    destination = os.path.expanduser(destination)
    if not os.path.exists(source):
        return f"Source not found: {source}"
    try:
        if os.path.isfile(source):
            shutil.copy2(source, destination)
        else:
            shutil.copytree(source, destination)
        return f"Copied: {source} -> {destination}"
    except Exception as e:
        return f"Error copying: {e}"


def list_directory(dirpath="."):
    """List contents of a directory."""
    dirpath = os.path.expanduser(dirpath)
    if not os.path.isdir(dirpath):
        return f"Directory not found: {dirpath}"
    try:
        items = os.listdir(dirpath)
        if not items:
            return f"Directory is empty: {dirpath}"
        result = f"Contents of {dirpath}:\n"
        for item in sorted(items):
            full = os.path.join(dirpath, item)
            icon = "[DIR]" if os.path.isdir(full) else "[FILE]"
            result += f"  {icon} {item}\n"
        return result.strip()
    except Exception as e:
        return f"Error listing directory: {e}"


def read_file(filepath):
    """Read and return the contents of a text file."""
    filepath = os.path.expanduser(filepath)
    if not os.path.exists(filepath):
        return f"File not found: {filepath}"
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            content = f.read(10000)  # Limit to 10k chars
        if len(content) == 10000:
            content += "\n... (truncated)"
        return f"Contents of {filepath}:\n{content}"
    except Exception as e:
        return f"Error reading file: {e}"


def get_file_info(filepath):
    """Get info about a file (size, modified date, etc.)."""
    filepath = os.path.expanduser(filepath)
    if not os.path.exists(filepath):
        return f"Path not found: {filepath}"
    try:
        stat = os.stat(filepath)
        import datetime
        modified = datetime.datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
        size = stat.st_size
        if size < 1024:
            size_str = f"{size} bytes"
        elif size < 1024 * 1024:
            size_str = f"{size / 1024:.1f} KB"
        else:
            size_str = f"{size / (1024 * 1024):.1f} MB"
        kind = "Directory" if os.path.isdir(filepath) else "File"
        return f"{kind}: {filepath}\nSize: {size_str}\nModified: {modified}"
    except Exception as e:
        return f"Error getting file info: {e}"
