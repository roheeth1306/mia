"""Small smoke test for the local voice model.

Run from the project folder:
    python examples/test_voice.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import torchaudio as ta  # noqa: E402

import config  # noqa: E402
from chatterbox.tts_turbo import ChatterboxTurboTTS  # noqa: E402

print("Loading voice model... (first run downloads it, be patient)")
model = ChatterboxTurboTTS.from_pretrained(device=config.TTS_DEVICE)

text = "Hey, it's MIA. [chuckle] I finally have a voice."
wav = model.generate(text, audio_prompt_path=str(config.VOICE_FILE))
out = Path(__file__).resolve().parent / "sample_output.wav"
ta.save(str(out), wav, model.sr)
print("Done! Saved", out)
