"""
LLM client — supports OpenRouter, OpenAI, and Gemini.
Switch providers by changing LLM_PROVIDER in config.py.
"""
import base64
import config


class VideoChat:
    """
    Holds conversation state across multiple questions about the same video.
    Frames are sent only on the FIRST turn. Follow-up questions cost far less.
    """

    def __init__(self, frames_b64: list[str]) -> None:
        self.frames_b64  = frames_b64
        self.history: list[dict] = []
        self._first_turn = True
        self.provider    = config.LLM_PROVIDER.lower()
        self._gemini_chat = None  # lazy-init for Gemini

    # ── Public entry point ────────────────────────────────────────────

    def chat(self, question: str) -> str:
        if self.provider in ("openai", "openrouter"):
            return self._chat_openai(question)
        elif self.provider == "gemini":
            return self._chat_gemini(question)
        else:
            raise ValueError(
                f"Unknown provider: '{self.provider}'\n"
                "Set LLM_PROVIDER to 'openrouter', 'openai', or 'gemini' in config.py"
            )

    # ── OpenAI / OpenRouter ───────────────────────────────────────────

    def _make_openai_client(self):
        from openai import OpenAI
        if self.provider == "openrouter":
            if not config.OPENROUTER_API_KEY:
                raise ValueError("OPENROUTER_API_KEY is empty in config.py")
            return OpenAI(
                api_key=config.OPENROUTER_API_KEY,
                base_url="https://openrouter.ai/api/v1",
                default_headers={"X-Title": "VideoChat"},
            ), config.OPENROUTER_MODEL
        else:
            if not config.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY is empty in config.py")
            return OpenAI(api_key=config.OPENAI_API_KEY), "gpt-4o"

    def _build_frame_content(self, question: str) -> list:
        """First-turn content: all frames + question."""
        content = []
        for i, b64 in enumerate(self.frames_b64):
            content.append({"type": "text", "text": f"Frame {i + 1} of {len(self.frames_b64)}:"})
            content.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{b64}",
                    "detail": "low",  # cheaper; use "high" if you need fine detail
                },
            })
        content.append({"type": "text", "text": question})
        return content

    def _chat_openai(self, question: str) -> str:
        client, model = self._make_openai_client()

        # First turn → include all frames; follow-ups → just text
        if self._first_turn:
            user_content = self._build_frame_content(question)
            self._first_turn = False
        else:
            user_content = question

        self.history.append({"role": "user", "content": user_content})

        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": config.SYSTEM_PROMPT},
                *self.history,
            ],
            max_tokens=1024,
        )

        answer = response.choices[0].message.content or ""
        self.history.append({"role": "assistant", "content": answer})
        return answer

    # ── Gemini ────────────────────────────────────────────────────────

    def _chat_gemini(self, question: str) -> str:
        import google.generativeai as genai
        import PIL.Image
        import io

        if not config.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is empty in config.py")

        genai.configure(api_key=config.GEMINI_API_KEY)
        model = genai.GenerativeModel(
            "gemini-1.5-flash",
            system_instruction=config.SYSTEM_PROMPT,
        )

        if self._first_turn:
            # Decode base64 frames back to PIL images for the Gemini SDK
            pil_images = []
            for b64 in self.frames_b64:
                img_bytes = base64.b64decode(b64)
                pil_images.append(PIL.Image.open(io.BytesIO(img_bytes)))

            self._gemini_chat = model.start_chat()
            response = self._gemini_chat.send_message(pil_images + [question])
            self._first_turn = False
            return response.text

        # Follow-up: Gemini session remembers frames from the first turn
        response = self._gemini_chat.send_message(question)
        return response.text
