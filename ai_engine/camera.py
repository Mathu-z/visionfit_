"""Camera lifecycle helper with explicit device-open failure reporting."""

import cv2


def open_camera(device_index: int = 0) -> cv2.VideoCapture:
    camera = cv2.VideoCapture(device_index)
    if not camera.isOpened():
        camera.release()
        raise RuntimeError(
            f"Could not open camera {device_index}. Check camera permissions or pass --camera with another index."
        )
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 960)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 540)
    return camera