# 🎬 VideoChat

> Upload a video. Ask anything about it. Chat naturally.

VideoChat is a Python CLI tool that samples frames from any video, sends them to a multimodal AI, and lets you have a full multi-turn conversation about what's in the video — scenes, people, actions, objects, time of day, and more.

---

## How it works

```
Your video  →  16 frames extracted  →  Sent to LLM  →  You chat about it
```

Frames are only sent **once** on the first message. Every follow-up question uses conversation history — so it's fast and cheap after the first turn.

---

## Demo

```
====================================================
  VIDEO CHAT  |  Provider: OPENROUTER
  Video: beach_walk.mp4  |  120.0s  |  30fps
====================================================

Extracted 16 frames. Ready!
Type your question, or 'quit' to exit.

----------------------------------------------------

You: What is in this video?

Thinking...

AI: The video shows a sandy beach during golden hour. Across the
    16 sampled frames I can see a shoreline, gentle ocean waves,
    and a warm sunset sky. Two people are walking along the
    waterline in frames 5 through 9.

----------------------------------------------------

You: What time of day is it?

AI: Based on the low sun angle and warm orange lighting, this
    appears to be late afternoon — roughly 30–60 minutes before
    sunset.

----------------------------------------------------

You: quit
Goodbye!
```

---

## File Structure

```
videochat/
├── config.py        ← START HERE — your API key + settings
├── main.py          ← entry point, run this
├── llm.py           ← talks to the AI (all 3 providers)
├── extractor.py     ← samples frames from the video via OpenCV
├── encoder.py       ← converts frames to base64 for the API
└── requirements.txt ← pip dependencies
```

---

## Quickstart

### 1. Clone or download

```bash
git clone https://github.com/yourname/videochat.git
cd videochat
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure

Open `config.py` and fill in **two things** — your provider and your API key:

```python
LLM_PROVIDER       = "openrouter"           # pick one: openrouter | openai | gemini
OPENROUTER_API_KEY = "sk-or-v1-..."         # paste your key here
VIDEO_PATH         = "your_video.mp4"       # path to your video
```

### 5. Run

```bash
python main.py
```

---

## Configuration

All settings are in `config.py`. Here's what each one does:

| Setting | Default | Description |
|---|---|---|
| `LLM_PROVIDER` | `"openrouter"` | Which AI backend to use — `"openrouter"`, `"openai"`, or `"gemini"` |
| `OPENROUTER_API_KEY` | `""` | Key from [openrouter.ai](https://openrouter.ai) — starts with `sk-or-v1-` |
| `OPENROUTER_MODEL` | `"google/gemini-flash-1.5"` | Any vision model on OpenRouter |
| `OPENAI_API_KEY` | `""` | Key from [platform.openai.com](https://platform.openai.com/api-keys) — starts with `sk-proj-` |
| `GEMINI_API_KEY` | `""` | Key from [aistudio.google.com](https://aistudio.google.com) — starts with `AIza` |
| `VIDEO_PATH` | `"video.mp4"` | Filename or full path to your video |
| `FRAMES_PER_VIDEO` | `16` | How many frames to sample — more = richer context but higher cost |
| `MAX_FRAME_SIZE` | `(854, 480)` | Max frame resolution — smaller = cheaper API calls |
| `SYSTEM_PROMPT` | *(see file)* | Instructions given to the AI at the start of every session |

> **Only fill in the key for the provider you chose.** Leave the others as empty strings.

---

## Providers

### Option A — OpenRouter *(recommended)*

One API key, access to 200+ models including Gemini, GPT-4o, Claude, and Llama.

Get a key at **[openrouter.ai](https://openrouter.ai)** — starts with `sk-or-v1-`

```python
LLM_PROVIDER       = "openrouter"
OPENROUTER_API_KEY = "sk-or-v1-your-key-here"
OPENROUTER_MODEL   = "google/gemini-flash-1.5"   # change this to any model below
```

**Recommended vision models on OpenRouter:**

| Model ID | Speed | Cost | Best for |
|---|---|---|---|
| `google/gemini-flash-1.5` | ⚡ Fast | $ | General use — good default |
| `google/gemini-pro-1.5` | Medium | $$ | Complex analysis |
| `openai/gpt-4o` | Medium | $$$ | Best reasoning quality |
| `openai/gpt-4o-mini` | ⚡ Fast | $ | Quick questions |
| `anthropic/claude-3.5-sonnet` | Medium | $$$ | Detailed descriptions |
| `meta-llama/llama-3.2-90b-vision-instruct` | Medium | $ | Open-source option |

> Browse all vision-capable models at [openrouter.ai/models](https://openrouter.ai/models) — filter by **Vision**.

---

### Option B — OpenAI directly

Get a key at **[platform.openai.com/api-keys](https://platform.openai.com/api-keys)** — starts with `sk-proj-`

```python
LLM_PROVIDER   = "openai"
OPENAI_API_KEY = "sk-proj-your-key-here"
# Uses gpt-4o automatically
```

> Requires billing to be enabled at [platform.openai.com/settings/organization/billing](https://platform.openai.com/settings/organization/billing).

---

### Option C — Google Gemini

Get a key at **[aistudio.google.com](https://aistudio.google.com)** — starts with `AIza`. Has a free tier.

```python
LLM_PROVIDER   = "gemini"
GEMINI_API_KEY = "AIzaSy-your-key-here"
# Uses gemini-1.5-flash automatically
```

---

## Supported Formats

`.mp4` `.mov` `.avi` `.mkv` `.webm` — any format OpenCV can open.

---

## How It Works (In Detail)

1. **Load** — OpenCV opens the video and reads its frame count, FPS, and duration.
2. **Sample** — `extractor.py` picks 16 evenly-spaced frames across the full video length.
3. **Resize** — Each frame is scaled down to `854×480` to reduce token costs.
4. **Encode** — `encoder.py` converts each frame (numpy array) to a base64 JPEG string.
5. **First question** — Your question is bundled with all 16 frames into a single API call. The LLM now "sees" the whole video.
6. **Follow-ups** — Subsequent questions send only text. The conversation history keeps the frame context alive — no re-uploading.
7. **Answer** — The AI's reply is printed and added to history for the next turn.

```
Turn 1:  [frame 1][frame 2]...[frame 16] + "What is this video?"   → full cost
Turn 2:  "What time of day is it?"                                  → text only, cheap
Turn 3:  "Are there any people?"                                    → text only, cheap
```

---

## Troubleshooting

<details>
<summary><b>API key not valid / InvalidArgument 400</b></summary>

**Cause:** You set `LLM_PROVIDER = "gemini"` but pasted an OpenAI or OpenRouter key into `GEMINI_API_KEY`.

**Fix:** Keys have distinct prefixes — make sure the key matches the provider:

| Provider | Key starts with |
|---|---|
| OpenRouter | `sk-or-v1-` |
| OpenAI | `sk-proj-` |
| Gemini | `AIza` |

</details>

<details>
<summary><b>AuthenticationError: Incorrect API key / 401</b></summary>

**Cause:** The key is wrong, expired, or billing is not enabled.

**Fix:**
1. Go to your provider's dashboard and create a **new** key.
2. For OpenAI specifically, make sure billing is set up — even a valid key returns 401 with no credits.
3. Double-check there are no spaces before or after the key in `config.py`.

</details>

<details>
<summary><b>ValueError: Cannot open video</b></summary>

**Cause:** The file doesn't exist at the path in `VIDEO_PATH`.

**Fix:** Either:
- Move your video into the `videochat/` folder and set `VIDEO_PATH = "yourfile.mp4"`, or
- Use the full absolute path: `VIDEO_PATH = "/Users/you/Downloads/clip.mp4"`

</details>

<details>
<summary><b>ModuleNotFoundError: No module named 'cv2'</b></summary>

**Cause:** Dependencies aren't installed, or you're using the wrong Python environment.

**Fix:**
```bash
source .venv/bin/activate       # activate the venv first
pip install -r requirements.txt
```

</details>

<details>
<summary><b>Extracted 0 frames / video won't load</b></summary>

**Cause:** The video file is corrupted, truncated, or uses an unsupported codec.

**Fix:** Try repairing it with ffmpeg:
```bash
ffmpeg -i broken.mp4 -c copy fixed.mp4
```
Then use `fixed.mp4` as your `VIDEO_PATH`.

</details>

<details>
<summary><b>RateLimitError / 429</b></summary>

**Cause:** You've hit the provider's rate limit or run out of credits.

**Fix:** Wait a minute and try again. For Gemini free tier the limit resets per minute. For paid tiers, add more credits to your account.

</details>

---

## Dependencies

| Package | Purpose |
|---|---|
| `opencv-python` | Video loading and frame extraction |
| `openai` | OpenAI and OpenRouter API client |
| `google-generativeai` | Gemini API client |
| `Pillow` | Image handling for Gemini |
| `numpy` | Frame index calculation |

Install all at once:

```bash
pip install -r requirements.txt
```

---

## Ideas for Extending This

- **More frames** — Raise `FRAMES_PER_VIDEO` to 32+ for longer or more detail-rich videos
- **Keyframe extraction** — Replace uniform sampling with scene-change detection in `extractor.py`
- **Save conversations** — Write chat history to a `.txt` or `.json` file in `main.py`
- **Web UI** — Wrap `VideoChat` in a Flask or FastAPI server with a frontend
- **Batch analysis** — Loop over a folder of videos and generate summaries for each

---

## License

MIT — do whatever you want with it.