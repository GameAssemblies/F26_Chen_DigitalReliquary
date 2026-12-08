"""OpenCV camera capture with explicit installation settings."""

import cv2


def open_camera(config: dict):
    camera = cv2.VideoCapture(int(config["camera_index"]), cv2.CAP_AVFOUNDATION)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, int(config["camera_width"]))
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, int(config["camera_height"]))
    camera.set(cv2.CAP_PROP_FPS, int(config["camera_fps"]))
    if not camera.isOpened():
        raise RuntimeError(
            "Could not open the Mac camera. Close other camera apps and grant "
            "camera permission to Terminal/Python in System Settings."
        )
    return camera

