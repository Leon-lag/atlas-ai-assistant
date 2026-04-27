"""
Atlas AI Assistant - Voice Module
Handles speech recognition (mic input) and text-to-speech (output).
"""
import threading


class VoiceEngine:
    def __init__(self):
        self.tts_engine = None
        self.recognizer = None
        self.microphone = None
        self.is_listening = False
        self._tts_available = False
        self._stt_available = False
        self._init_tts()
        self._init_stt()

    def _init_tts(self):
        """Initialize text-to-speech engine."""
        try:
            import pyttsx3
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty("rate", 175)
            voices = self.tts_engine.getProperty("voices")
            # Try to use a female voice if available
            for voice in voices:
                if "female" in voice.name.lower() or "zira" in voice.name.lower():
                    self.tts_engine.setProperty("voice", voice.id)
                    break
            self._tts_available = True
        except Exception:
            self._tts_available = False

    def _init_stt(self):
        """Initialize speech-to-text (speech recognition)."""
        try:
            import speech_recognition as sr
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            # Adjust for ambient noise
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            self._stt_available = True
        except Exception:
            self._stt_available = False

    @property
    def tts_available(self):
        return self._tts_available

    @property
    def stt_available(self):
        return self._stt_available

    def speak(self, text):
        """Convert text to speech (runs in a thread to avoid blocking)."""
        if not self._tts_available:
            return

        def _speak():
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception:
                pass

        thread = threading.Thread(target=_speak, daemon=True)
        thread.start()

    def listen(self, timeout=5, phrase_time_limit=10):
        """Listen for voice input and return recognized text."""
        if not self._stt_available:
            return None

        import speech_recognition as sr

        try:
            with self.microphone as source:
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
            text = self.recognizer.recognize_google(audio)
            return text
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            return None
        except sr.RequestError:
            return None
        except Exception:
            return None

    def set_rate(self, rate):
        """Set speech rate."""
        if self._tts_available:
            self.tts_engine.setProperty("rate", rate)

    def set_volume(self, volume):
        """Set speech volume (0.0 to 1.0)."""
        if self._tts_available:
            self.tts_engine.setProperty("volume", volume)
