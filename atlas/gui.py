"""
Atlas AI Assistant - GUI
Modern chat-style interface built with tkinter.
"""
import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
from atlas.config import APP_NAME, VERSION, load_config, save_config
from atlas.ai_brain import AIBrain
from atlas.voice import VoiceEngine


# Color schemes
THEMES = {
    "dark": {
        "bg": "#1a1a2e",
        "bg_secondary": "#16213e",
        "bg_input": "#0f3460",
        "fg": "#e0e0e0",
        "fg_secondary": "#a0a0a0",
        "accent": "#533483",
        "accent_hover": "#6c44a0",
        "user_bubble": "#0f3460",
        "bot_bubble": "#533483",
        "border": "#2a2a4a",
        "button_fg": "#ffffff",
        "entry_fg": "#ffffff",
        "scrollbar": "#2a2a4a",
    },
    "light": {
        "bg": "#f5f5f5",
        "bg_secondary": "#ffffff",
        "bg_input": "#ffffff",
        "fg": "#1a1a1a",
        "fg_secondary": "#666666",
        "accent": "#6200ea",
        "accent_hover": "#7c4dff",
        "user_bubble": "#e3f2fd",
        "bot_bubble": "#f3e5f5",
        "border": "#e0e0e0",
        "button_fg": "#ffffff",
        "entry_fg": "#1a1a1a",
        "scrollbar": "#cccccc",
    },
}


class AtlasGUI:
    def __init__(self):
        self.config = load_config()
        self.brain = AIBrain()
        self.voice = VoiceEngine()
        self.is_listening = False
        self.theme = THEMES.get(self.config.get("theme", "dark"), THEMES["dark"])

        self.root = tk.Tk()
        self.root.title(f"{APP_NAME} v{VERSION}")
        self.root.geometry("800x700")
        self.root.minsize(600, 500)
        self.root.configure(bg=self.theme["bg"])

        # Try to set icon
        try:
            icon_path = os.path.join(os.path.dirname(__file__), "..", "assets", "icon.png")
            if os.path.exists(icon_path):
                icon = tk.PhotoImage(file=icon_path)
                self.root.iconphoto(True, icon)
        except Exception:
            pass

        self._build_ui()
        self._add_welcome_message()

    def _build_ui(self):
        """Build the main UI."""
        t = self.theme

        # --- Top bar ---
        top_frame = tk.Frame(self.root, bg=t["bg_secondary"], height=50)
        top_frame.pack(fill="x", padx=0, pady=0)
        top_frame.pack_propagate(False)

        title_label = tk.Label(
            top_frame,
            text=f"  {APP_NAME}",
            font=("Segoe UI", 16, "bold"),
            bg=t["bg_secondary"],
            fg=t["fg"],
            anchor="w",
        )
        title_label.pack(side="left", padx=10, pady=8)

        # Settings button
        settings_btn = tk.Button(
            top_frame,
            text="Settings",
            font=("Segoe UI", 10),
            bg=t["accent"],
            fg=t["button_fg"],
            activebackground=t["accent_hover"],
            activeforeground=t["button_fg"],
            relief="flat",
            cursor="hand2",
            command=self._open_settings,
        )
        settings_btn.pack(side="right", padx=10, pady=10)

        # Clear button
        clear_btn = tk.Button(
            top_frame,
            text="Clear",
            font=("Segoe UI", 10),
            bg=t["border"],
            fg=t["fg"],
            activebackground=t["bg_input"],
            activeforeground=t["fg"],
            relief="flat",
            cursor="hand2",
            command=self._clear_chat,
        )
        clear_btn.pack(side="right", padx=5, pady=10)

        # --- Chat area ---
        chat_frame = tk.Frame(self.root, bg=t["bg"])
        chat_frame.pack(fill="both", expand=True, padx=10, pady=(5, 0))

        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap="word",
            font=("Consolas", 11),
            bg=t["bg"],
            fg=t["fg"],
            relief="flat",
            state="disabled",
            cursor="arrow",
            insertbackground=t["fg"],
            selectbackground=t["accent"],
            padx=10,
            pady=10,
            borderwidth=0,
            highlightthickness=0,
        )
        self.chat_display.pack(fill="both", expand=True)

        # Configure tags for styling
        self.chat_display.tag_configure("user_name", foreground="#64b5f6", font=("Segoe UI", 11, "bold"))
        self.chat_display.tag_configure("bot_name", foreground="#ce93d8", font=("Segoe UI", 11, "bold"))
        self.chat_display.tag_configure("user_msg", foreground=t["fg"], font=("Consolas", 11))
        self.chat_display.tag_configure("bot_msg", foreground=t["fg"], font=("Consolas", 11))
        self.chat_display.tag_configure("system", foreground=t["fg_secondary"], font=("Consolas", 10, "italic"))
        self.chat_display.tag_configure("separator", foreground=t["border"])

        # --- Input area ---
        input_frame = tk.Frame(self.root, bg=t["bg_secondary"], height=60)
        input_frame.pack(fill="x", padx=10, pady=10)

        # Voice button
        self.voice_btn = tk.Button(
            input_frame,
            text="Mic",
            font=("Segoe UI", 11, "bold"),
            bg=t["accent"],
            fg=t["button_fg"],
            activebackground=t["accent_hover"],
            activeforeground=t["button_fg"],
            relief="flat",
            width=5,
            cursor="hand2",
            command=self._toggle_voice,
        )
        self.voice_btn.pack(side="left", padx=(5, 5), pady=5)

        # Text input
        self.input_entry = tk.Entry(
            input_frame,
            font=("Consolas", 12),
            bg=t["bg_input"],
            fg=t["entry_fg"],
            relief="flat",
            insertbackground=t["entry_fg"],
            selectbackground=t["accent"],
            highlightthickness=1,
            highlightcolor=t["accent"],
            highlightbackground=t["border"],
        )
        self.input_entry.pack(side="left", fill="x", expand=True, padx=5, pady=5, ipady=8)
        self.input_entry.bind("<Return>", self._on_enter)
        self.input_entry.focus_set()

        # Send button
        send_btn = tk.Button(
            input_frame,
            text="Send",
            font=("Segoe UI", 11, "bold"),
            bg=t["accent"],
            fg=t["button_fg"],
            activebackground=t["accent_hover"],
            activeforeground=t["button_fg"],
            relief="flat",
            width=8,
            cursor="hand2",
            command=self._send_message,
        )
        send_btn.pack(side="right", padx=(5, 5), pady=5)

        # --- Status bar ---
        self.status_var = tk.StringVar(value="Ready")
        status_bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Segoe UI", 9),
            bg=t["bg_secondary"],
            fg=t["fg_secondary"],
            anchor="w",
            padx=10,
        )
        status_bar.pack(fill="x", side="bottom")

        # Status indicators
        api_status = "Connected" if self.brain.client else "No API Key (keyword mode)"
        voice_status = "Available" if self.voice.stt_available else "Unavailable"
        self.status_var.set(f"AI: {api_status}  |  Voice: {voice_status}")

    def _add_welcome_message(self):
        """Add initial welcome message."""
        welcome = (
            f"Welcome to {APP_NAME}! I'm Atlas, your AI desktop assistant.\n\n"
            "I can help you control your computer with natural language. Try:\n"
            '  - "Open Chrome"\n'
            '  - "Search for Python tutorials"\n'
            '  - "What time is it?"\n'
            '  - "Take a screenshot"\n'
            '  - "Open my Documents folder"\n\n'
            'Type "help" for a full list of commands.\n'
        )
        if not self.brain.client:
            welcome += (
                '\nTip: Add your OpenAI API key in Settings for smarter,\n'
                'natural language understanding!\n'
            )
        self._append_message("Atlas", welcome, is_bot=True)

    def _append_message(self, sender, message, is_bot=False):
        """Append a message to the chat display."""
        self.chat_display.configure(state="normal")

        if self.chat_display.get("1.0", "end-1c"):
            self.chat_display.insert("end", "\n")

        name_tag = "bot_name" if is_bot else "user_name"
        msg_tag = "bot_msg" if is_bot else "user_msg"

        self.chat_display.insert("end", f"{sender}: ", name_tag)
        self.chat_display.insert("end", f"{message}\n", msg_tag)

        self.chat_display.configure(state="disabled")
        self.chat_display.see("end")

    def _on_enter(self, event=None):
        """Handle Enter key press."""
        self._send_message()

    def _send_message(self):
        """Send user message and get response."""
        message = self.input_entry.get().strip()
        if not message:
            return

        self.input_entry.delete(0, "end")
        self._append_message("You", message, is_bot=False)
        self.status_var.set("Thinking...")
        self.root.update_idletasks()

        def process():
            try:
                response = self.brain.process_message(message)
                self.root.after(0, lambda: self._show_response(response))
            except Exception as e:
                self.root.after(0, lambda: self._show_response(f"Error: {e}"))

        thread = threading.Thread(target=process, daemon=True)
        thread.start()

    def _show_response(self, response):
        """Display bot response."""
        self._append_message("Atlas", response, is_bot=True)

        # Speak response if TTS is available and enabled
        if self.config.get("voice_enabled", True) and self.voice.tts_available:
            # Only speak short responses to avoid long waits
            if len(response) < 200:
                self.voice.speak(response)

        api_status = "Connected" if self.brain.client else "No API Key (keyword mode)"
        voice_status = "Available" if self.voice.stt_available else "Unavailable"
        self.status_var.set(f"AI: {api_status}  |  Voice: {voice_status}")

    def _toggle_voice(self):
        """Toggle voice listening."""
        if not self.voice.stt_available:
            messagebox.showinfo(
                "Voice Unavailable",
                "Speech recognition is not available.\n\n"
                "Install requirements:\n"
                "  pip install SpeechRecognition pyaudio\n\n"
                "On Windows, you may also need to install PyAudio:\n"
                "  pip install pipwin\n"
                "  pipwin install pyaudio"
            )
            return

        if self.is_listening:
            self.is_listening = False
            self.voice_btn.configure(text="Mic", bg=self.theme["accent"])
            self.status_var.set("Ready")
            return

        self.is_listening = True
        self.voice_btn.configure(text="...", bg="#e53935")
        self.status_var.set("Listening... Speak now!")
        self.root.update_idletasks()

        def listen():
            text = self.voice.listen(timeout=5, phrase_time_limit=10)
            self.root.after(0, lambda: self._handle_voice_result(text))

        thread = threading.Thread(target=listen, daemon=True)
        thread.start()

    def _handle_voice_result(self, text):
        """Handle voice recognition result."""
        self.is_listening = False
        self.voice_btn.configure(text="Mic", bg=self.theme["accent"])

        if text:
            self.input_entry.delete(0, "end")
            self.input_entry.insert(0, text)
            self._send_message()
        else:
            self.status_var.set("Didn't catch that. Try again!")

    def _clear_chat(self):
        """Clear the chat history."""
        self.chat_display.configure(state="normal")
        self.chat_display.delete("1.0", "end")
        self.chat_display.configure(state="disabled")
        self.brain.clear_history()
        self._add_welcome_message()

    def _open_settings(self):
        """Open settings dialog."""
        t = self.theme
        settings_win = tk.Toplevel(self.root)
        settings_win.title("Settings")
        settings_win.geometry("500x450")
        settings_win.configure(bg=t["bg"])
        settings_win.transient(self.root)
        settings_win.grab_set()

        # Title
        tk.Label(
            settings_win,
            text="Settings",
            font=("Segoe UI", 16, "bold"),
            bg=t["bg"],
            fg=t["fg"],
        ).pack(pady=(15, 10))

        # API Key
        api_frame = tk.LabelFrame(
            settings_win,
            text="OpenAI API Key",
            font=("Segoe UI", 11),
            bg=t["bg"],
            fg=t["fg"],
            padx=10,
            pady=10,
        )
        api_frame.pack(fill="x", padx=20, pady=5)

        tk.Label(
            api_frame,
            text="Enter your OpenAI API key for smart AI responses:",
            font=("Segoe UI", 9),
            bg=t["bg"],
            fg=t["fg_secondary"],
        ).pack(anchor="w")

        api_entry = tk.Entry(
            api_frame,
            font=("Consolas", 11),
            bg=t["bg_input"],
            fg=t["entry_fg"],
            relief="flat",
            show="*",
            insertbackground=t["entry_fg"],
            highlightthickness=1,
            highlightcolor=t["accent"],
            highlightbackground=t["border"],
        )
        api_entry.pack(fill="x", pady=(5, 0), ipady=5)
        api_entry.insert(0, self.config.get("openai_api_key", ""))

        # Model selection
        model_frame = tk.LabelFrame(
            settings_win,
            text="AI Model",
            font=("Segoe UI", 11),
            bg=t["bg"],
            fg=t["fg"],
            padx=10,
            pady=10,
        )
        model_frame.pack(fill="x", padx=20, pady=5)

        model_var = tk.StringVar(value=self.config.get("model", "gpt-4o-mini"))
        models = ["gpt-4o-mini", "gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"]
        for model in models:
            tk.Radiobutton(
                model_frame,
                text=model,
                variable=model_var,
                value=model,
                font=("Segoe UI", 10),
                bg=t["bg"],
                fg=t["fg"],
                selectcolor=t["bg_input"],
                activebackground=t["bg"],
                activeforeground=t["fg"],
            ).pack(anchor="w")

        # Voice settings
        voice_frame = tk.LabelFrame(
            settings_win,
            text="Voice",
            font=("Segoe UI", 11),
            bg=t["bg"],
            fg=t["fg"],
            padx=10,
            pady=10,
        )
        voice_frame.pack(fill="x", padx=20, pady=5)

        voice_var = tk.BooleanVar(value=self.config.get("voice_enabled", True))
        tk.Checkbutton(
            voice_frame,
            text="Enable text-to-speech responses",
            variable=voice_var,
            font=("Segoe UI", 10),
            bg=t["bg"],
            fg=t["fg"],
            selectcolor=t["bg_input"],
            activebackground=t["bg"],
            activeforeground=t["fg"],
        ).pack(anchor="w")

        # Theme
        theme_frame = tk.LabelFrame(
            settings_win,
            text="Theme",
            font=("Segoe UI", 11),
            bg=t["bg"],
            fg=t["fg"],
            padx=10,
            pady=10,
        )
        theme_frame.pack(fill="x", padx=20, pady=5)

        theme_var = tk.StringVar(value=self.config.get("theme", "dark"))
        for theme_name in ["dark", "light"]:
            tk.Radiobutton(
                theme_frame,
                text=theme_name.capitalize(),
                variable=theme_var,
                value=theme_name,
                font=("Segoe UI", 10),
                bg=t["bg"],
                fg=t["fg"],
                selectcolor=t["bg_input"],
                activebackground=t["bg"],
                activeforeground=t["fg"],
            ).pack(anchor="w")

        # Save button
        def save_settings():
            self.config["openai_api_key"] = api_entry.get().strip()
            self.config["model"] = model_var.get()
            self.config["voice_enabled"] = voice_var.get()
            self.config["theme"] = theme_var.get()
            save_config(self.config)
            self.brain.update_api_key(self.config["openai_api_key"])
            self.brain.config["model"] = self.config["model"]

            api_status = "Connected" if self.brain.client else "No API Key (keyword mode)"
            voice_status = "Available" if self.voice.stt_available else "Unavailable"
            self.status_var.set(f"AI: {api_status}  |  Voice: {voice_status}")

            if theme_var.get() != self.config.get("_prev_theme"):
                messagebox.showinfo("Theme Changed", "Restart Atlas to apply the new theme.")

            settings_win.destroy()
            self._append_message("Atlas", "Settings saved!", is_bot=True)

        self.config["_prev_theme"] = self.config.get("theme", "dark")

        tk.Button(
            settings_win,
            text="Save Settings",
            font=("Segoe UI", 12, "bold"),
            bg=t["accent"],
            fg=t["button_fg"],
            activebackground=t["accent_hover"],
            activeforeground=t["button_fg"],
            relief="flat",
            cursor="hand2",
            command=save_settings,
        ).pack(pady=15)

    def run(self):
        """Start the GUI."""
        self.root.mainloop()
