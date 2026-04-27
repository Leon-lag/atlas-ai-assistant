#!/usr/bin/env python3
"""
Atlas AI Assistant - Main Entry Point
A desktop AI assistant that can control your computer through natural language.
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    """Launch Atlas AI Assistant."""
    from atlas.gui import AtlasGUI
    app = AtlasGUI()
    app.run()


def cli():
    """Run Atlas in CLI mode (no GUI)."""
    from atlas.ai_brain import AIBrain
    from atlas.voice import VoiceEngine

    brain = AIBrain()
    voice = VoiceEngine()

    print("=" * 50)
    print("  Atlas AI Assistant - CLI Mode")
    print("=" * 50)
    print('Type "help" for commands, "quit" to exit.\n')

    if not brain.client:
        print("Note: No OpenAI API key configured. Using keyword mode.")
        print('Set your key: export OPENAI_API_KEY="your-key-here"')
        print("Or set it in ~/.atlas-ai/config.json\n")
    else:
        print("OpenAI API connected!\n")

    # Check for API key in environment
    env_key = os.environ.get("OPENAI_API_KEY")
    if env_key and not brain.client:
        brain.update_api_key(env_key)
        print("API key loaded from environment variable.\n")

    while True:
        try:
            user_input = input("You: ").strip()
            if not user_input:
                continue
            if user_input.lower() in ("quit", "exit", "bye", "goodbye"):
                print("\nAtlas: Goodbye! Have a great day!")
                break

            response = brain.process_message(user_input)
            print(f"\nAtlas: {response}\n")

            # Speak short responses
            if voice.tts_available and len(response) < 200:
                voice.speak(response)

        except KeyboardInterrupt:
            print("\n\nAtlas: Goodbye!")
            break
        except EOFError:
            break


if __name__ == "__main__":
    if "--cli" in sys.argv:
        cli()
    else:
        main()
