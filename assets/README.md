# Assets

## `voice.wav`

A 28-second, 48 kHz mono reference WAV used by Chatterbox Turbo TTS to give MIA a consistent voice.

**Provenance:** generated from an ElevenLabs **premade / stock voice**, ID `tgkNj6krX4qIUNYOcEVg`, then used as the reference for local Chatterbox voice cloning.

**Before redistributing:** check the ElevenLabs license attached to your plan and to that voice. Paid plans generally allow commercial use of generated audio, but terms differ, and a voice sample intended for cloning may be treated differently from a finished audio file. If in doubt, delete this file and create your own short, clean recording (10–30 seconds, 44.1/48 kHz WAV, one speaker, no music). MIA will work with any reference WAV you place here.

## `mia.vrm` — not included

The avatar model used during development was created by **`mahi`** and declares the [VRM License 1.0](https://vrm.dev/licenses/1.0/) with:

- `allowRedistribution: false`
- `avatarPermission: onlyAuthor`
- `commercialUsage: personalNonProfit`
- `creditNotation: required`
- `modification: prohibited`

Because redistribution is not allowed, that file is **not** part of this repository. It stays only on the original author's machine.

### To use your own avatar

1. Get a VRM model you created yourself, or one whose license explicitly allows your intended use and redistribution.
2. Save it as `assets/mia.vrm` (or change `AVATAR_FILE` in `config.py`).
3. Run MIA — `avatar.py` serves it to the Three.js page at `http://localhost:8010`.

If you use someone else's model, credit the author as their license requires.

### Want the original model back locally?

The original `mia.vrm` is still on the machine where this project was built — it is simply git-ignored now. Nothing was deleted from disk.
