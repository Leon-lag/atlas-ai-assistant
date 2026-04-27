from setuptools import setup, find_packages

setup(
    name="atlas-ai-assistant",
    version="1.0.0",
    description="AI desktop assistant that controls your computer with natural language",
    author="Legacy Studios",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "openai>=1.0.0",
    ],
    extras_require={
        "voice": [
            "pyttsx3>=2.90",
            "SpeechRecognition>=3.10.0",
        ],
        "full": [
            "pyttsx3>=2.90",
            "SpeechRecognition>=3.10.0",
            "pyaudio>=0.2.11",
        ],
    },
    entry_points={
        "console_scripts": [
            "atlas=main:main",
            "atlas-cli=main:cli",
        ],
    },
)
