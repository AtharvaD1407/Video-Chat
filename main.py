import os
import config
from extractor import extract_frames
from encoder import encode_frames
from llm import VideoChat


def main() -> None:
    print("\n" + "=" * 52)
    print("  VIDEO CHAT")
    print(f"  Provider : {config.LLM_PROVIDER.upper()}")
    print(f"  Video    : {config.VIDEO_PATH}")
    print("=" * 52 + "\n")

    # ── 1. Validate video path ────────────────────────────────
    if not os.path.exists(config.VIDEO_PATH):
        print(f"ERROR: Video file not found: '{config.VIDEO_PATH}'")
        print("Edit VIDEO_PATH in config.py to point to your video.\n")
        return

    # ── 2. Extract and encode frames ──────────────────────────
    print("Loading video...")
    try:
        frames     = extract_frames(config.VIDEO_PATH, config.FRAMES_PER_VIDEO, config.MAX_FRAME_SIZE)
        frames_b64 = encode_frames(frames)
    except Exception as e:
        print(f"ERROR loading video: {e}\n")
        return

    print(f"  Encoded   {len(frames_b64)} frames\n")

    # ── 3. Start chat loop ────────────────────────────────────
    chat = VideoChat(frames_b64)

    print("Ready! Ask anything about the video.")
    print("Type 'quit' or press Ctrl+C to exit.\n")
    print("-" * 52)

    while True:
        try:
            question = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\nGoodbye!")
            break

        if not question:
            continue
        if question.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        print("\nThinking...\n")
        try:
            answer = chat.chat(question)
            print(f"AI: {answer}")
        except Exception as e:
            print(f"ERROR: {e}")
            print("Check your API key and internet connection.")

        print("\n" + "-" * 52)


if __name__ == "__main__":
    main()
