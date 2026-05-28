import cv2
import base64


def frame_to_base64(frame) -> str:
    """Convert a BGR numpy frame → base64 JPEG string."""
    _, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
    return base64.b64encode(buf).decode()


def encode_frames(frames) -> list[str]:
    """Encode a list of frames. Returns list of base64 strings."""
    return [frame_to_base64(f) for f in frames]
