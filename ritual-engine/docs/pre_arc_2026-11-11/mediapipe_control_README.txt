MediaPipe 11-control (Phase 4, Grok, 2026-11-04)
osc_in: OSC In CHOP UDP 9000 <- mediapipe_app/app.py (/ritual/*)
raw_features: 11 features + diagnostics + heartbeat_age_s + stale
processed_features: calibrated (in_lo/in_hi) + attack/release smoothed
track_state: requested (hysteresis on_th/off_th, conf_min gate, min_on_s, cooldown_s) and committed (quantized) per stem
track_controls: faded gain per stem (fade_s ramps; never restarts files)
calibration: per-feature table. quant_beats: 1=beat, .5=eighth, 4=bar, 8=two bars
manual_test: per-stem 0/1 used when controls/control_mode MANUAL_TEST=1
global_settings: stale_timeout_s (no heartbeat change -> stale: no new triggers, MEDIAPIPE gains fade out over stale_fade_s)
Router (audio/stem_triggers): MANUAL_TEST > MEDIAPIPE_11 > LEGACY_STAGE. Legacy expressions unchanged inside the router.
Camera ownership: vision/camera active only when MEDIAPIPE_11=0 (OpenCV owns camera in MEDIAPIPE_11).
diagnostics: raw, processed, confidence, requested, committed, gain per stem + mode/stale row.