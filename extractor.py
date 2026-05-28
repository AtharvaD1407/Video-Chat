import cv2
import numpy as np


def extract_frames(video_path: str, n_frames: int = 16, max_size: tuple = (854, 480)) -> list:
    """
    Uniformly samples n_frames from the video.
    Resizes each frame so the long side is at most max_size.
    Returns a list of numpy BGR arrays.
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(
            f"Cannot open video: '{video_path}'\n"
            "Check that the file exists and is a valid MP4 / MOV / AVI."
        )

    total    = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps      = cap.get(cv2.CAP_PROP_FPS) or 30.0
    duration = total / fps

    print(f"  Video info: {total} frames | {fps:.1f} fps | {duration:.1f}s")

    # evenly spaced indices across the full video
    indices = np.linspace(0, total - 1, min(n_frames, total), dtype=int)

    frames = []
    for idx in indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(idx))
        ok, frame = cap.read()
        if not ok:
            continue
        # resize preserving aspect ratio
        h, w   = frame.shape[:2]
        scale  = min(max_size[0] / w, max_size[1] / h)
        if scale < 1.0:
            frame = cv2.resize(frame, (int(w * scale), int(h * scale)))
        frames.append(frame)

    cap.release()
    print(f"  Extracted {len(frames)} frames")
    return frames
