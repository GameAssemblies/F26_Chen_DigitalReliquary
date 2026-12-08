# Ritual Engine MediaPipe Controller

This process reads the existing Mac camera, runs MediaPipe Pose Landmarker,
derives eleven normalized interaction features, and sends them to TouchDesigner
as OSC messages on `127.0.0.1:9000`.

## Setup

```bash
chmod +x setup.sh
./setup.sh
```

## Run

```bash
.venv/bin/python app.py
```

Press `Q` in the preview window to stop. If macOS requests camera access,
allow it for the terminal or application that launches this process.

## OSC feature addresses

- `/ritual/presence`
- `/ritual/body_proximity`
- `/ritual/right_hand_speed`
- `/ritual/left_hand_raise_event`
- `/ritual/horizontal_body_position`
- `/ritual/torso_speed`
- `/ritual/person_count`
- `/ritual/arm_span`
- `/ritual/group_closeness`
- `/ritual/motion_irregularity`
- `/ritual/stillness_duration`

Diagnostic addresses include `tracking_confidence`, `camera_fps`, `pose_count`,
`frame_age_ms`, and `heartbeat` under the same `/ritual/` prefix.

