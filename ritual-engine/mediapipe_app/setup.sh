#!/bin/zsh
set -e
cd "${0:A:h}"
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
mkdir -p models
if [[ ! -f models/pose_landmarker_lite.task ]]; then
  curl -L --fail --output models/pose_landmarker_lite.task \
    'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task'
fi
.venv/bin/python test_features.py
echo 'Setup complete. Run: .venv/bin/python app.py'

