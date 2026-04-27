"""
Atlas AI Assistant - AI Brain
Handles natural language understanding and command routing using OpenAI API.
Falls back to keyword-based command parsing when no API key is configured.
"""
import json
import os
import re
from atlas.config import load_config
from atlas.commands import file_manager, app_launcher, web_search, system_control

# All available functions the AI can call
AVAILABLE_FUNCTIONS = {
    # File operations
    "open_file": file_manager.open_file,
    "open_folder": file_manager.open_folder,
    "create_file": file_manager.create_file,
    "create_folder": file_manager.create_folder,
    "delete_path": file_manager.delete_path,
    "move_path": file_manager.move_path,
    "copy_path": file_manager.copy_path,
    "list_directory": file_manager.list_directory,
    "read_file": file_manager.read_file,
    "get_file_info": file_manager.get_file_info,
    # App operations
    "open_application": app_launcher.open_application,
    "close_application": app_launcher.close_application,
    "list_running_apps": app_launcher.list_running_apps,
    # Web operations
    "search_web": web_search.search_web,
    "search_youtube": web_search.search_youtube,
    "search_wikipedia": web_search.search_wikipedia,
    "open_url": web_search.open_url,
    "search_maps": web_search.search_maps,
    "search_amazon": web_search.search_amazon,
    # System operations
    "get_system_info": system_control.get_system_info,
    "take_screenshot": system_control.take_screenshot,
    "set_volume": system_control.set_volume,
    "mute_volume": system_control.mute_volume,
    "unmute_volume": system_control.unmute_volume,
    "shutdown_computer": system_control.shutdown_computer,
    "restart_computer": system_control.restart_computer,
    "sleep_computer": system_control.sleep_computer,
    "get_battery_status": system_control.get_battery_status,
    "get_current_datetime": system_control.get_current_datetime,
    "empty_recycle_bin": system_control.empty_recycle_bin,
}

# OpenAI function definitions for tool calling
TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "open_file",
            "description": "Open a file with the default system application",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "Path to the file to open"}
                },
                "required": ["filepath"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "open_folder",
            "description": "Open a folder in the system file explorer",
            "parameters": {
                "type": "object",
                "properties": {
                    "folderpath": {"type": "string", "description": "Path to the folder to open"}
                },
                "required": ["folderpath"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_file",
            "description": "Create a new file, optionally with content",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "Path for the new file"},
                    "content": {"type": "string", "description": "Content to write to the file", "default": ""}
                },
                "required": ["filepath"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_folder",
            "description": "Create a new folder/directory",
            "parameters": {
                "type": "object",
                "properties": {
                    "folderpath": {"type": "string", "description": "Path for the new folder"}
                },
                "required": ["folderpath"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_path",
            "description": "Delete a file or folder",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "Path to delete"}
                },
                "required": ["filepath"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "move_path",
            "description": "Move a file or folder to a new location",
            "parameters": {
                "type": "object",
                "properties": {
                    "source": {"type": "string", "description": "Source path"},
                    "destination": {"type": "string", "description": "Destination path"}
                },
                "required": ["source", "destination"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "copy_path",
            "description": "Copy a file or folder",
            "parameters": {
                "type": "object",
                "properties": {
                    "source": {"type": "string", "description": "Source path"},
                    "destination": {"type": "string", "description": "Destination path"}
                },
                "required": ["source", "destination"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_directory",
            "description": "List contents of a directory",
            "parameters": {
                "type": "object",
                "properties": {
                    "dirpath": {"type": "string", "description": "Path to directory (defaults to current)", "default": "."}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read and return the contents of a text file",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "Path to the file to read"}
                },
                "required": ["filepath"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_file_info",
            "description": "Get information about a file or folder (size, modified date)",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "Path to get info about"}
                },
                "required": ["filepath"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "open_application",
            "description": "Open/launch an application by name",
            "parameters": {
                "type": "object",
                "properties": {
                    "app_name": {"type": "string", "description": "Name of the application to open (e.g., 'chrome', 'notepad', 'spotify')"}
                },
                "required": ["app_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "close_application",
            "description": "Close/quit a running application by name",
            "parameters": {
                "type": "object",
                "properties": {
                    "app_name": {"type": "string", "description": "Name of the application to close"}
                },
                "required": ["app_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_running_apps",
            "description": "List currently running applications and processes",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Search Google for a query",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_youtube",
            "description": "Search YouTube for a video",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "YouTube search query"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_wikipedia",
            "description": "Search Wikipedia for information",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Wikipedia search query"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "open_url",
            "description": "Open a specific URL in the browser",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "URL to open"}
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_maps",
            "description": "Search Google Maps for a location",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Location or place to search"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_amazon",
            "description": "Search Amazon for products",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Product search query"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_system_info",
            "description": "Get system information (OS, memory, processor, etc.)",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "take_screenshot",
            "description": "Take a screenshot of the screen",
            "parameters": {
                "type": "object",
                "properties": {
                    "save_path": {"type": "string", "description": "Optional path to save the screenshot"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "set_volume",
            "description": "Set the system volume (0-100)",
            "parameters": {
                "type": "object",
                "properties": {
                    "level": {"type": "integer", "description": "Volume level from 0 to 100"}
                },
                "required": ["level"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "mute_volume",
            "description": "Mute the system volume",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "unmute_volume",
            "description": "Unmute the system volume",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "shutdown_computer",
            "description": "Shut down the computer",
            "parameters": {
                "type": "object",
                "properties": {
                    "delay": {"type": "integer", "description": "Delay in seconds before shutdown", "default": 0}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "restart_computer",
            "description": "Restart the computer",
            "parameters": {
                "type": "object",
                "properties": {
                    "delay": {"type": "integer", "description": "Delay in seconds before restart", "default": 0}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "sleep_computer",
            "description": "Put the computer to sleep",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_battery_status",
            "description": "Get battery level and charging status",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_datetime",
            "description": "Get the current date and time",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "empty_recycle_bin",
            "description": "Empty the recycle bin / trash",
            "parameters": {"type": "object", "properties": {}}
        }
    },
]

SYSTEM_PROMPT = """You are Atlas, a helpful AI desktop assistant. You can control the user's computer by calling functions.

You have access to these capabilities:
- File operations: open, create, delete, move, copy, read files and folders
- App control: open and close applications by name
- Web: search Google, YouTube, Wikipedia, Maps, Amazon; open any URL
- System: volume control, screenshots, system info, battery, date/time, shutdown/restart/sleep

When the user asks you to do something, use the appropriate function call(s).
When the user asks a general question (not a computer command), respond conversationally.
Be concise and helpful. If a command could be destructive (delete, shutdown), confirm with the user first.
Always respond in a friendly, assistant-like manner."""


class AIBrain:
    def __init__(self):
        self.config = load_config()
        self.conversation_history = []
        self.client = None
        self._init_client()

    def _init_client(self):
        """Initialize OpenAI client if API key is available."""
        api_key = self.config.get("openai_api_key", "")
        if api_key:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=api_key)
            except ImportError:
                self.client = None
            except Exception:
                self.client = None

    def update_api_key(self, api_key):
        """Update the OpenAI API key."""
        self.config["openai_api_key"] = api_key
        from atlas.config import save_config
        save_config(self.config)
        self._init_client()

    def process_message(self, user_message):
        """Process a user message and return a response."""
        if self.client:
            return self._process_with_ai(user_message)
        else:
            return self._process_with_keywords(user_message)

    def _process_with_ai(self, user_message):
        """Process using OpenAI API with function calling."""
        self.conversation_history.append({"role": "user", "content": user_message})

        # Trim history
        max_hist = self.config.get("max_history", 50)
        if len(self.conversation_history) > max_hist:
            self.conversation_history = self.conversation_history[-max_hist:]

        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + self.conversation_history

        try:
            response = self.client.chat.completions.create(
                model=self.config.get("model", "gpt-4o-mini"),
                messages=messages,
                tools=TOOL_DEFINITIONS,
                tool_choice="auto",
            )

            msg = response.choices[0].message

            if msg.tool_calls:
                results = []
                tool_messages = []
                for tool_call in msg.tool_calls:
                    func_name = tool_call.function.name
                    try:
                        args = json.loads(tool_call.function.arguments)
                    except json.JSONDecodeError:
                        args = {}

                    if func_name in AVAILABLE_FUNCTIONS:
                        result = AVAILABLE_FUNCTIONS[func_name](**args)
                    else:
                        result = f"Unknown function: {func_name}"

                    results.append(result)
                    tool_messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": str(result)
                    })

                # Get final response after tool execution
                self.conversation_history.append({
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in msg.tool_calls
                    ]
                })
                self.conversation_history.extend(tool_messages)

                follow_up = self.client.chat.completions.create(
                    model=self.config.get("model", "gpt-4o-mini"),
                    messages=[{"role": "system", "content": SYSTEM_PROMPT}] + self.conversation_history,
                )
                final_response = follow_up.choices[0].message.content or "\n".join(results)
                self.conversation_history.append({"role": "assistant", "content": final_response})
                return final_response
            else:
                text_response = msg.content or "I'm not sure how to help with that."
                self.conversation_history.append({"role": "assistant", "content": text_response})
                return text_response

        except Exception as e:
            error_msg = f"AI Error: {e}"
            # Fallback to keyword parsing
            fallback = self._process_with_keywords(user_message)
            if fallback != f"I'm not sure what you mean. Try commands like 'open chrome', 'search for cats', 'what time is it', etc.\n\nTip: Add an OpenAI API key in Settings for smarter responses!":
                return fallback
            return error_msg

    def _process_with_keywords(self, user_message):
        """Fallback keyword-based command parsing (no AI needed)."""
        msg = user_message.lower().strip()

        # Time/date
        if any(w in msg for w in ["time", "date", "day", "what day"]):
            return system_control.get_current_datetime()

        # System info
        if any(w in msg for w in ["system info", "computer info", "specs", "system specs"]):
            return system_control.get_system_info()

        # Battery
        if "battery" in msg:
            return system_control.get_battery_status()

        # Screenshot
        if "screenshot" in msg:
            return system_control.take_screenshot()

        # Volume controls
        if "mute" in msg and "unmute" not in msg:
            return system_control.mute_volume()
        if "unmute" in msg:
            return system_control.unmute_volume()
        vol_match = re.search(r'volume\s*(?:to\s*)?(\d+)', msg)
        if vol_match:
            return system_control.set_volume(int(vol_match.group(1)))

        # Shutdown/restart/sleep
        if any(w in msg for w in ["shut down", "shutdown", "power off"]):
            return "Are you sure you want to shut down? Type 'confirm shutdown' to proceed."
        if msg == "confirm shutdown":
            return system_control.shutdown_computer()
        if "restart" in msg or "reboot" in msg:
            return "Are you sure you want to restart? Type 'confirm restart' to proceed."
        if msg == "confirm restart":
            return system_control.restart_computer()
        if "sleep" in msg and "computer" in msg:
            return system_control.sleep_computer()

        # Empty trash
        if any(w in msg for w in ["empty trash", "empty recycle", "clear trash", "clear recycle"]):
            return system_control.empty_recycle_bin()

        # Open application
        open_match = re.match(r'open\s+(?:the\s+)?(?:app\s+)?(.+)', msg)
        if open_match:
            target = open_match.group(1).strip()
            # Check if it's a URL
            if "." in target and " " not in target and "/" in target or target.startswith("http"):
                return web_search.open_url(target)
            # Check if it's a file path
            expanded = os.path.expanduser(target)
            if os.path.exists(expanded):
                if os.path.isdir(expanded):
                    return file_manager.open_folder(expanded)
                return file_manager.open_file(expanded)
            return app_launcher.open_application(target)

        # Close application
        close_match = re.match(r'(?:close|quit|exit|kill)\s+(?:the\s+)?(.+)', msg)
        if close_match:
            return app_launcher.close_application(close_match.group(1).strip())

        # List running apps
        if any(w in msg for w in ["running apps", "running programs", "running processes", "what's running", "what is running", "list apps", "list processes"]):
            return app_launcher.list_running_apps()

        # Web searches
        if msg.startswith("search ") or msg.startswith("google ") or msg.startswith("look up "):
            query = re.sub(r'^(search|google|look up)\s+(for\s+)?', '', msg)
            return web_search.search_web(query)

        if msg.startswith("youtube ") or "on youtube" in msg:
            query = msg.replace("youtube ", "").replace("on youtube", "").replace("search", "").strip()
            return web_search.search_youtube(query)

        if msg.startswith("wikipedia ") or "on wikipedia" in msg:
            query = msg.replace("wikipedia ", "").replace("on wikipedia", "").replace("search", "").strip()
            return web_search.search_wikipedia(query)

        if "maps" in msg or "directions to" in msg or "where is" in msg:
            query = re.sub(r'(maps|directions to|where is|find on maps|show me)\s*', '', msg).strip()
            if query:
                return web_search.search_maps(query)

        if "amazon" in msg:
            query = re.sub(r'(amazon|search amazon|find on amazon|buy)\s*', '', msg).strip()
            if query:
                return web_search.search_amazon(query)

        # File operations
        if msg.startswith("create file ") or msg.startswith("make file ") or msg.startswith("new file "):
            filepath = re.sub(r'^(create|make|new)\s+file\s+', '', msg).strip()
            return file_manager.create_file(filepath)

        if msg.startswith("create folder ") or msg.startswith("make folder ") or msg.startswith("new folder ") or msg.startswith("mkdir "):
            folderpath = re.sub(r'^(create|make|new)\s+folder\s+|^mkdir\s+', '', msg).strip()
            return file_manager.create_folder(folderpath)

        if msg.startswith("delete ") or msg.startswith("remove "):
            filepath = re.sub(r'^(delete|remove)\s+', '', msg).strip()
            return file_manager.delete_path(filepath)

        if "move " in msg and " to " in msg:
            match = re.match(r'move\s+(.+?)\s+to\s+(.+)', msg)
            if match:
                return file_manager.move_path(match.group(1).strip(), match.group(2).strip())

        if "copy " in msg and " to " in msg:
            match = re.match(r'copy\s+(.+?)\s+to\s+(.+)', msg)
            if match:
                return file_manager.copy_path(match.group(1).strip(), match.group(2).strip())

        if msg.startswith("list ") or msg.startswith("ls ") or msg.startswith("dir "):
            dirpath = re.sub(r'^(list|ls|dir)\s+', '', msg).strip() or "."
            return file_manager.list_directory(dirpath)

        if msg.startswith("read ") or msg.startswith("show ") or msg.startswith("cat "):
            filepath = re.sub(r'^(read|show|cat)\s+', '', msg).strip()
            return file_manager.read_file(filepath)

        # Go to URL
        url_match = re.match(r'(?:go to|goto|visit|navigate to|browse)\s+(.+)', msg)
        if url_match:
            return web_search.open_url(url_match.group(1).strip())

        # Help
        if msg in ["help", "commands", "what can you do", "what can you do?"]:
            return self._get_help_text()

        return (
            "I'm not sure what you mean. Try commands like "
            "'open chrome', 'search for cats', 'what time is it', etc.\n\n"
            "Tip: Add an OpenAI API key in Settings for smarter responses!"
        )

    def _get_help_text(self):
        return """Here's what I can do:

FILE OPERATIONS:
  open <file/folder>     - Open a file or folder
  create file <path>     - Create a new file
  create folder <path>   - Create a new folder
  delete <path>          - Delete a file or folder
  move <src> to <dst>    - Move a file or folder
  copy <src> to <dst>    - Copy a file or folder
  list <directory>       - List directory contents
  read <file>            - Read a text file

APP CONTROL:
  open <app name>        - Launch an application
  close <app name>       - Close an application
  running apps           - List running applications

WEB:
  search <query>         - Google search
  youtube <query>        - YouTube search
  wikipedia <query>      - Wikipedia search
  go to <url>            - Open a URL
  maps <location>        - Search Google Maps
  amazon <product>       - Search Amazon

SYSTEM:
  time / date            - Current date and time
  system info            - System information
  battery                - Battery status
  screenshot             - Take a screenshot
  volume <0-100>         - Set volume
  mute / unmute          - Mute/unmute volume
  shutdown / restart     - Power options
  empty trash            - Empty recycle bin

Add an OpenAI API key in Settings for natural language understanding!"""

    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
