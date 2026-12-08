#!/usr/bin/env python3
"""Deterministic offline checks for all eleven derived channels."""

import json
from pathlib import Path

from feature_extractor import FeatureExtractor, Point


ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "config.json").read_text())


def pose(center_x=0.5, wrist_y=0.55, scale=1.0):
    points = [Point(center_x, 0.5, visibility=1.0) for _ in range(33)]
    points[11] = Point(center_x - 0.10 * scale, 0.35, visibility=1.0)
    points[12] = Point(center_x + 0.10 * scale, 0.35, visibility=1.0)
    points[15] = Point(center_x - 0.28 * scale, wrist_y, visibility=1.0)
    points[16] = Point(center_x + 0.28 * scale, 0.55, visibility=1.0)
    points[23] = Point(center_x - 0.08 * scale, 0.68, visibility=1.0)
    points[24] = Point(center_x + 0.08 * scale, 0.68, visibility=1.0)
    return points


def main():
    extractor = FeatureExtractor(CONFIG)
    empty, diagnostics = extractor.update([], 0.0)
    assert set(empty) == {
        "presence", "body_proximity", "right_hand_speed", "left_hand_raise_event",
        "horizontal_body_position", "torso_speed", "person_count", "arm_span",
        "group_closeness", "motion_irregularity", "stillness_duration",
    }
    assert empty["presence"] == 0.0 and diagnostics["pose_count"] == 0.0

    first, diagnostics = extractor.update([pose()], 1.0)
    assert first["presence"] == 1.0
    assert first["horizontal_body_position"] == 0.5
    assert first["person_count"] == 0.25
    assert diagnostics["tracking_confidence"] == 1.0

    moved = pose(center_x=0.58, wrist_y=0.15)
    second, _ = extractor.update([moved], 1.1)
    assert second["torso_speed"] > 0.0
    assert second["right_hand_speed"] > 0.0
    assert second["left_hand_raise_event"] == 1.0

    group, diagnostics = extractor.update([pose(0.47), pose(0.53)], 1.2)
    assert group["group_closeness"] > 0.5
    assert group["person_count"] == 0.5
    assert diagnostics["pose_count"] == 2.0

    for value in group.values():
        assert 0.0 <= value <= 1.0
    print("PASS: all eleven feature channels and diagnostics are valid")


if __name__ == "__main__":
    main()

