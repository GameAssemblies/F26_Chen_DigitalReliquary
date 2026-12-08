"""MediaPipe Tasks Pose Landmarker adapter."""

from __future__ import annotations

import time
from pathlib import Path

import mediapipe as mp

from feature_extractor import Point


class PoseTracker:
    def __init__(self, config: dict, base_dir: Path):
        model_path = (base_dir / config["model_path"]).resolve()
        if not model_path.exists():
            raise FileNotFoundError(
                f"Pose model not found: {model_path}. Run ./setup.sh first."
            )
        base_options = mp.tasks.BaseOptions(model_asset_path=str(model_path))
        options = mp.tasks.vision.PoseLandmarkerOptions(
            base_options=base_options,
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_poses=int(config["num_poses"]),
            min_pose_detection_confidence=float(config["min_pose_detection_confidence"]),
            min_pose_presence_confidence=float(config["min_pose_presence_confidence"]),
            min_tracking_confidence=float(config["min_tracking_confidence"]),
            output_segmentation_masks=False,
        )
        self.landmarker = mp.tasks.vision.PoseLandmarker.create_from_options(options)
        self.started = time.perf_counter()
        self.last_timestamp_ms = -1

    def detect(self, rgb_frame):
        timestamp_ms = max(self.last_timestamp_ms + 1, int((time.perf_counter() - self.started) * 1000))
        self.last_timestamp_ms = timestamp_ms
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        result = self.landmarker.detect_for_video(image, timestamp_ms)
        return [
            [Point(lm.x, lm.y, lm.z, lm.visibility) for lm in pose]
            for pose in result.pose_landmarks
        ], result.pose_landmarks

    def close(self):
        self.landmarker.close()

