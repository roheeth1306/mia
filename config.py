"""Central settings for MIA.

Every value can be overridden with an environment variable, for example:
    set MIA_USER_NAME=Alex           (Windows)
    export MIA_USER_NAME=Alex        (macOS / Linux)

Edit this file to change the defaults for your own setup.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Who Mia talks to. Used by the persona and by memory extraction.
USER_NAME = os.environ.get("MIA_USER_NAME", "friend")

# Local language model (run `ollama list` to see exact model names).
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
MODEL = os.environ.get("MIA_MODEL", "qwen3.5:4b")
LLM_TIMEOUT_SECONDS = 300

# Speech recognition (local, no cloud).
WHISPER_MODEL = os.environ.get("MIA_WHISPER_MODEL", "small.en")
WHISPER_DEVICE = os.environ.get("MIA_WHISPER_DEVICE", "cpu")
WHISPER_COMPUTE = os.environ.get("MIA_WHISPER_COMPUTE", "int8")
SAMPLE_RATE = 16000

# Speech synthesis (local, voice-cloned from assets/voice.wav).
TTS_DEVICE = os.environ.get("MIA_TTS_DEVICE", "cuda")
VOICE_FILE = BASE_DIR / "assets" / "voice.wav"

# 3D avatar.
AVATAR_ENABLED = os.environ.get("MIA_AVATAR", "1") not in ("0", "false", "False")
AVATAR_FILE = BASE_DIR / "assets" / "mia.vrm"
AVATAR_PORTS = range(8010, 8016)

# Conversation modes.
HANDS_FREE = os.environ.get("MIA_HANDS_FREE", "1") not in ("0", "false", "False")
THRESHOLD_FLOOR = 0.012
THRESHOLD_FACTOR = 3.5
MAX_UTTERANCE_SECONDS = 30

# Files that store Mia's long-term memory and the current session.
MEMORY_FILE = BASE_DIR / "memory.json"
SESSION_FILE = BASE_DIR / "session.json"
