# =============================================================
#  VIDEO CHAT — CONFIG
#  Step 1: Pick a provider and fill in ONLY that key.
#  Step 2: Set VIDEO_PATH to your video file.
# =============================================================

# ── Provider ─────────────────────────────────────────────────
#   "openrouter"  →  one key, 200+ models (recommended)
#   "openai"      →  GPT-4o
#   "gemini"      →  Gemini 1.5 Flash
LLM_PROVIDER = "openrouter"

# ── OpenRouter ───────────────────────────────────────────────
#   Get key: https://openrouter.ai  (starts with  sk-or-v1-)
OPENROUTER_API_KEY = ""
OPENROUTER_MODEL   = ""
#   Other good vision models you can paste above:
#     "openai/gpt-4o"
#     "openai/gpt-4o-mini"
#     "anthropic/claude-3.5-sonnet"
#     "meta-llama/llama-3.2-90b-vision-instruct"

# ── OpenAI ───────────────────────────────────────────────────
#   Get key: https://platform.openai.com/api-keys  (starts with sk-proj-)
OPENAI_API_KEY = ""

# ── Gemini ───────────────────────────────────────────────────
#   Get key: https://aistudio.google.com  (starts with AIza)
GEMINI_API_KEY = ""

# ── Video ────────────────────────────────────────────────────
VIDEO_PATH       = "data/sample.mp4"   # filename or full path to your video
FRAMES_PER_VIDEO = 16            # frames sampled from the video
MAX_FRAME_SIZE   = (854, 480)    # resize frames to save tokens

# ── Prompt ───────────────────────────────────────────────────
SYSTEM_PROMPT = (
    "You are a video analyst. You have been given frames sampled uniformly from a video. "
    "Analyze the visual content carefully across all frames and answer questions about "
    "what you see. Be specific and factual. Only describe what is actually visible."
)
