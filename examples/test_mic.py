"""Small smoke test for the microphone + local speech-to-text."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import sounddevice as sd  # noqa: E402
from faster_whisper import WhisperModel  # noqa: E402

import config  # noqa: E402

SECONDS = 5

print("Loading the listening model... (first run downloads it, be patient)")
model = WhisperModel(
    config.WHISPER_MODEL,
    device=config.WHISPER_DEVICE,
    compute_type=config.WHISPER_COMPUTE,
)

input("Press Enter, then speak for 5 seconds...")
print("Listening now!")
audio = sd.rec(
    int(SECONDS * config.SAMPLE_RATE),
    samplerate=config.SAMPLE_RATE,
    channels=1,
    dtype="float32",
)
sd.wait()
print("Got it, thinking...")

segments, _ = model.transcribe(audio[:, 0], language="en", beam_size=1)
print("I heard:", " ".join(seg.text.strip() for seg in segments))
