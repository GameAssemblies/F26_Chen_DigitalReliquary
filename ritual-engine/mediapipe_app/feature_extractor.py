"""Derive the eleven Ritual Engine control channels from pose landmarks.

The module has no MediaPipe dependency, which keeps its calculations testable
without a camera or model. Coordinates are normalized image coordinates.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from math import hypot
from statistics import fmean, pstdev
from typing import Mapping, Sequence


NOSE = 0
LEFT_SHOULDER = 11
RIGHT_SHOULDER = 12
LEFT_WRIST = 15
RIGHT_WRIST = 16
LEFT_HIP = 23
RIGHT_HIP = 24


@dataclass(frozen=True)
class Point:
    x: float
    y: float
    z: float = 0.0
    visibility: float = 1.0


Pose = Sequence[Point]


FEATURE_NAMES = (
    "presence",
    "body_proximity",
    "right_hand_speed",
    "left_hand_raise_event",
    "horizontal_body_position",
    "torso_speed",
    "person_count",
    "arm_span",
    "group_closeness",
    "motion_irregularity",
    "stillness_duration",
)


def clamp01(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def remap01(value: float, low: float, high: float) -> float:
    if high <= low:
        return 0.0
    return clamp01((value - low) / (high - low))


def distance(a: Point, b: Point) -> float:
    return hypot(a.x - b.x, a.y - b.y)


def midpoint(a: Point, b: Point) -> Point:
    return Point((a.x + b.x) * 0.5, (a.y + b.y) * 0.5,
                 (a.z + b.z) * 0.5, min(a.visibility, b.visibility))


class FeatureExtractor:
    def __init__(self, config: Mapping):
        self.config = config
        self.ranges = config["feature_ranges"]
        self.tracking = config["tracking"]
        self.gesture = config["gesture"]
        self.max_poses = max(1, int(config.get("num_poses", 4)))
        self.previous_time: float | None = None
        self.previous_torso: Point | None = None
        self.previous_right_wrist: Point | None = None
        self.previous_left_wrist: Point | None = None
        self.last_raise_event = -1e9
        self.last_pose_time = -1e9
        self.still_since: float | None = None
        self.motion_history: deque[tuple[float, float]] = deque()

    def _valid(self, pose: Pose, indices: Sequence[int]) -> bool:
        minimum = float(self.tracking["minimum_visibility"])
        return len(pose) > max(indices) and all(pose[i].visibility >= minimum for i in indices)

    def _torso_center(self, pose: Pose) -> Point:
        shoulder = midpoint(pose[LEFT_SHOULDER], pose[RIGHT_SHOULDER])
        hips = midpoint(pose[LEFT_HIP], pose[RIGHT_HIP])
        return midpoint(shoulder, hips)

    def _confidence(self, poses: Sequence[Pose]) -> float:
        if not poses:
            return 0.0
        indices = (LEFT_SHOULDER, RIGHT_SHOULDER, LEFT_HIP, RIGHT_HIP,
                   LEFT_WRIST, RIGHT_WRIST)
        values = [p[i].visibility for p in poses for i in indices if len(p) > i]
        return clamp01(fmean(values)) if values else 0.0

    def update(self, poses: Sequence[Pose], now: float) -> tuple[dict[str, float], dict[str, float]]:
        valid = [p for p in poses if self._valid(
            p, (LEFT_SHOULDER, RIGHT_SHOULDER, LEFT_HIP, RIGHT_HIP)
        )]
        dt = max(1e-4, now - self.previous_time) if self.previous_time is not None else 1.0 / 30.0
        self.previous_time = now

        if valid:
            self.last_pose_time = now
        grace = float(self.tracking["lost_pose_grace_seconds"])
        present = bool(valid) or (now - self.last_pose_time <= grace)

        output = {name: 0.0 for name in FEATURE_NAMES}
        output["presence"] = 1.0 if present else 0.0
        output["person_count"] = clamp01(len(valid) / self.max_poses)

        torso_speeds: list[float] = []
        if valid:
            primary = valid[0]
            torso = self._torso_center(primary)
            shoulder_width = max(0.03, distance(primary[LEFT_SHOULDER], primary[RIGHT_SHOULDER]))
            hip_center = midpoint(primary[LEFT_HIP], primary[RIGHT_HIP])
            shoulder_center = midpoint(primary[LEFT_SHOULDER], primary[RIGHT_SHOULDER])
            torso_height = distance(shoulder_center, hip_center)
            body_scale = shoulder_width + torso_height

            output["body_proximity"] = remap01(body_scale, *self.ranges["body_proximity"])
            output["horizontal_body_position"] = clamp01(torso.x)

            if self.previous_torso is not None:
                raw_torso_speed = distance(torso, self.previous_torso) / dt / shoulder_width
                torso_speeds.append(raw_torso_speed)
                output["torso_speed"] = remap01(raw_torso_speed, *self.ranges["torso_speed"])
            self.previous_torso = torso

            if self._valid(primary, (RIGHT_WRIST,)):
                wrist = primary[RIGHT_WRIST]
                if self.previous_right_wrist is not None:
                    raw_hand_speed = distance(wrist, self.previous_right_wrist) / dt / shoulder_width
                    output["right_hand_speed"] = remap01(raw_hand_speed, *self.ranges["right_hand_speed"])
                self.previous_right_wrist = wrist

            if self._valid(primary, (LEFT_WRIST,)):
                left_wrist = primary[LEFT_WRIST]
                left_speed_y = 0.0
                if self.previous_left_wrist is not None:
                    left_speed_y = (self.previous_left_wrist.y - left_wrist.y) / dt / shoulder_width
                margin = float(self.gesture["left_hand_raise_margin"])
                raised = left_wrist.y < primary[LEFT_SHOULDER].y - margin
                fast_enough = left_speed_y >= float(self.gesture["left_hand_min_upward_speed"])
                cooled_down = now - self.last_raise_event >= float(
                    self.gesture["left_hand_raise_cooldown_seconds"]
                )
                if raised and fast_enough and cooled_down:
                    output["left_hand_raise_event"] = 1.0
                    self.last_raise_event = now
                self.previous_left_wrist = left_wrist

            if self._valid(primary, (LEFT_WRIST, RIGHT_WRIST)):
                raw_span = distance(primary[LEFT_WRIST], primary[RIGHT_WRIST]) / shoulder_width
                output["arm_span"] = remap01(raw_span, *self.ranges["arm_span"])

            centers = [self._torso_center(p) for p in valid]
            if len(centers) >= 2:
                pair_distances = [
                    distance(centers[i], centers[j])
                    for i in range(len(centers)) for j in range(i + 1, len(centers))
                ]
                output["group_closeness"] = 1.0 - remap01(fmean(pair_distances), 0.08, 0.65)

        else:
            self.previous_torso = None
            self.previous_right_wrist = None
            self.previous_left_wrist = None

        motion = output["torso_speed"] + 0.5 * output["right_hand_speed"]
        self.motion_history.append((now, motion))
        history_seconds = float(self.tracking["history_seconds"])
        while self.motion_history and now - self.motion_history[0][0] > history_seconds:
            self.motion_history.popleft()
        history_values = [value for _, value in self.motion_history]
        irregularity = pstdev(history_values) if len(history_values) >= 3 else 0.0
        output["motion_irregularity"] = remap01(
            irregularity, *self.ranges["motion_irregularity"]
        )

        still = present and motion <= float(self.tracking["stillness_speed_threshold"])
        if still:
            if self.still_since is None:
                self.still_since = now
        else:
            self.still_since = None
        still_seconds = now - self.still_since if self.still_since is not None else 0.0
        output["stillness_duration"] = remap01(
            still_seconds, *self.ranges["stillness_seconds"]
        )

        diagnostics = {
            "tracking_confidence": self._confidence(valid),
            "pose_count": float(len(valid)),
        }
        return output, diagnostics

