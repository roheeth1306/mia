<div align="center">

# 💬 MIA

### A local AI companion that listens, remembers, talks back — and looks at you while doing it.

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![100% local](https://img.shields.io/badge/100%25-local-8B5CF6)](https://ollama.com)
[![No API key](https://img.shields.io/badge/no%20API%20key-22D3EE)](#quick-start)

<img src="docs/demo.png" alt="MIA avatar and voice pipeline" width="760">

</div>

---

## What is MIA?

MIA is a voice-first AI companion that runs entirely on your computer. Speak naturally and she listens, thinks, replies out loud, changes facial expression, moves her mouth in sync with her voice, and remembers things you told her in earlier chats.

She can also do small, safe things for you: set reminders, save notes, open a website or app, search YouTube or Google, and tell you the time — all through plain conversation.

> **No cloud. No API keys. No data leaving your machine.** Speech recognition, the language model, speech synthesis and the 3D avatar are all local.

---

## ✨ Highlights

- 🎙 **Hands-free voice loop** — voice-activity detection with a pre-roll buffer, so the start of your sentence isn't clipped.
- ⚡ **Streaming responses** — the reply is split into sentences as the model writes them; each sentence is synthesized and played immediately. The console prints first-audio and total latency for every turn.
- 🗣 **Local voice cloning** — Chatterbox Turbo TTS uses a short reference WAV to give MIA a consistent voice.
- 🧠 **Grounded long-term memory** — a local model extracts durable facts, and every fact must include evidence that really appeared in a user message before it is stored in `memory.json`.
- 🛠 **Skills, not just chat** — reminders, notes, timers, web/app launching, search and time/date, all matched with safe regex rules.
- 🧍 **3D VRM avatar** — Three.js + three-vrm renders a live avatar with seven emotions, lip sync, blinking, breathing and idle head motion. Bring your own VRM (see [assets/README.md](assets/README.md)).
- 🧩 **Cross-platform** — Windows, macOS and Linux; typed mode works even without a microphone.

---

## 🧠 How it works

```mermaid
flowchart LR
    A[Microphone] --> B[Voice activity detection]
    B --> C[faster-whisper<br/>small.en, local]
    C --> D[Skills regex layer<br/>reminders, notes, search...]
    D --> E[Ollama<br/>streaming LLM + memory]
    E --> F[Sentence splitter]
    F --> G[Chatterbox Turbo TTS<br/>voice cloning]
    G --> H[Audio playback]
    G --> I[RMS envelope]
    I --> J[Three.js VRM avatar<br/>mouth + emotion]
    E --> K[Grounded fact extraction<br/>evidence validation]
    K --> L[(memory.json)]
    L --> M[Lexical memory retrieval]
```

### Latency-by-design

Instead of waiting for a full answer, `speak_streaming()` pushes each finished sentence into a TTS worker, then an audio worker. While a sentence plays, the next one is already being generated. The mouth-opening envelope is computed from the audio RMS and polled by the browser at 25 Hz.

---

## 🚀 Quick start

**You need:** Python 3.10+, [Ollama](https://ollama.com), a microphone, and ~8 GB of free RAM (a CUDA GPU is recommended for fast speech synthesis).

### 1 · Install the model

```bash
ollama pull qwen3.5:4b
```

### 2 · Install and run

**Windows:** double-click `start_mia.bat`.

**macOS / Linux:**

```bash
chmod +x start_mia.sh
./start_mia.sh
```

Both create a virtual environment, install `requirements.txt` and launch MIA. If you place your own VRM at `assets/mia.vrm`, the 3D avatar opens at `http://localhost:8010`. Without a VRM file, MIA still works in voice/text mode — just use `--no-avatar`.

### 3 · Talk to her

- **Hands-free (default):** just speak. Say **quit** to stop and save memories.
- **Typed mode:** `python chat.py --text` — press Enter to use the mic, or type a message.
- **No avatar:** `python chat.py --no-avatar`
- **Different name:** `python chat.py --user Alex`

The first run downloads the Whisper and Chatterbox models (~1–2 GB). After that, MIA works offline.

---

## 🛠 Things you can just say

| You say | MIA does |
|---|---|
| "remind me tomorrow at 6 pm to submit the assignment" | Stores a timed reminder; speaks it when due |
| "remind me in 20 minutes to drink water" | Stores a relative reminder |
| "what are my reminders?" | Reads back the upcoming ones |
| "note that I liked the demo idea" | Saves a note to `notes.json` |
| "read my notes" | Reads back the latest notes |
| "set a timer for 5 minutes" | Starts a timer that beeps |
| "open youtube" / "open notepad" | Opens an approved site or app |
| "search youtube for lo-fi beats" | Opens YouTube results |
| "what time is it?" | Answers with the local time |

Safety rule: skills can only open allow-listed sites/apps and write to small JSON files. **Nothing in `tasks.py` can delete, move or modify your files.**

---

## 🧩 Configuration

All defaults live in `config.py`; every one can be overridden with an environment variable.

| Variable | Default | Meaning |
|---|---|---|
| `MIA_USER_NAME` | `friend` | Name MIA calls you |
| `MIA_MODEL` | `qwen3.5:4b` | Ollama model |
| `OLLAMA_URL` | `http://127.0.0.1:11434` | Ollama endpoint |
| `MIA_WHISPER_MODEL` | `small.en` | Local speech-to-text model |
| `MIA_WHISPER_DEVICE` | `cpu` | `cpu` or `cuda` |
| `MIA_TTS_DEVICE` | `cuda` | Device for Chatterbox TTS |
| `MIA_AVATAR` | `1` | Set to `0` to disable the 3D body |
| `MIA_HANDS_FREE` | `1` | Set to `0` for push-to-talk |

Avatar path: `AVATAR_FILE` in `config.py` (default `assets/mia.vrm` — supply your own).

Persona tone, emotion tags and few-shot examples are in `chat.py` (`SYSTEM_TEMPLATE` / `seed_history()`).

---

## 📁 Project structure

```text
chat.py            Main loop: audio, streaming TTS, memory, CLI
tasks.py           Skill functions (reminders, notes, timer, search, apps)
avatar.py          Local HTTP server + mouth-envelope helpers
avatar.html        Three.js / three-vrm avatar scene
config.py          All settings and environment overrides
assets/
  README.md        How to supply your own VRM and voice sample
  voice.wav        Reference voice for cloning
  mia.vrm          Your own VRM goes here (not included in the repo)
examples/
  test_mic.py      Check microphone + speech-to-text
  test_voice.py    Check the local voice model
docs/demo.png      Preview image
requirements.txt   Dependencies
start_mia.bat      Windows launcher
start_mia.sh       macOS / Linux launcher
```

Runtime files (`memory.json`, `session.json`, `reminders.json`, `notes.json`) are created next to the code and are git-ignored.

---

## 🔐 Privacy & safety

- All inference and speech processing happen locally. Ollama is contacted at `127.0.0.1`.
- The avatar server binds to `127.0.0.1` and only serves the page, the VRM file and a small JSON state endpoint.
- Memory stores short facts, not raw conversations. Private topics such as health and money are explicitly excluded in the extraction prompt.
- The avatar model used during development is **not** in this repo because its VRM license forbids redistribution. See [assets/README.md](assets/README.md) before adding one.

---

## 🧪 Why this is technically interesting

This project was built as a first end-to-end AI application, and it touches several non-trivial pieces at once:

- **Streaming pipeline design:** LLM tokens → sentence boundary detection → parallel TTS/play → audio-driven animation.
- **Voice activity detection** with pre-roll and adaptive noise calibration.
- **Retrieval of long-term facts** from a conversation using a second, low-temperature model call.
- **Function calling without an API:** deterministic regex skills with strict allow-lists.
- **Browser–Python bridge:** a tiny local HTTP state endpoint driving a WebGL/VRM avatar.
- **Cross-platform audio handling** (winsound on Windows, sounddevice elsewhere).

- **Evidence-checked memory:** facts are rejected unless their evidence appears in a user message; retrieval is currently lexical, not semantic.

---

## ✅ Testing

The memory engine comes with standard-library unit tests — no extra test dependency:

```bash
python -m unittest test_upgrade -v
```

They cover grounded facts, rejection of assistant-only claims, malformed JSON, case-insensitive evidence, merging and lexical retrieval. Running from a different folder works because the examples and config resolve paths relative to the project root.

Upgrading an older installation? See [docs/UPGRADING.md](docs/UPGRADING.md).

---

## 🛣 Roadmap

- [ ] Wake word instead of "just talk" mode
- [ ] Optional hybrid cloud model with explicit consent
- [ ] Calendar integration for reminders
- [ ] Multiple avatar outfits / scenes
- [ ] Web UI for browsing memories and notes

---

## 🙏 Credits & asset licenses

- The original 3D avatar used while building MIA was created by **mahi** under the [VRM License 1.0](https://vrm.dev/licenses/1.0/). That license declares `allowRedistribution: false` and `avatarPermission: onlyAuthor`, so the model file is **not distributed here**. Credit the author if you use it with permission, and use your own VRM otherwise.
- `assets/voice.wav` is a local voice-cloning reference generated from an ElevenLabs premade/stock voice (ID `tgkNj6krX4qIUNYOcEVg`). Verify your ElevenLabs plan and voice license permit redistribution; if in doubt, replace it with your own recording. See [assets/README.md](assets/README.md).

The source code in this repository is MIT licensed. Asset licenses are separate.

---

## 📄 License

MIT — see [LICENSE](LICENSE).

<p align="center"><sub>Built with Ollama · faster-whisper · Chatterbox TTS · Three.js · three-vrm.</sub></p>
