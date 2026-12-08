# Ritual Engine: MediaPipe 11-Control
## Overview
Ritual Engine is an interactive installation. **11 synchronized stems** (48 kHz/24-bit, 8 bars, 667827 samples, **138 BPM**) in `/project1/ritual_engine/audio` (`stem_01_kick` … `stem_11_atmosphere`) play continuously. Only their gains change, and files are never restarted. Gains come from `audio/stem_triggers`, which routes by control mode.

## Control Mode (`/project1/ritual_engine` → par **Controlmode**)
| Menu | control_mode channel | Stem gains from | Camera |
|---|---|---|---|
| legacy | LEGACY_STAGE | original 4-stage charge expressions (unchanged) | TD `vision/camera` on |
| mediapipe | MEDIAPIPE_11 | `mediapipe_control/track_controls` | owned by the external MediaPipe app |
| manual | MANUAL_TEST | `mediapipe_control/manual_test` (0/1 per stem, still quantized) | TD camera on |

**Tracker auto start/stop:** `mediapipe_control/controlmode_exec` (Parameter Execute DAT).
- Switching **to mediapipe** launches `mediapipe_app/app.py` in a Terminal window via `osascript`, so it keeps Terminal's camera permission. It skips the launch if the app is already running and writes the PID to `~/.grokbot/p4/mediapipe_app.pid`.
- Switching **away** sends SIGTERM.
- The app is detected with `~/.grokbot/p4/mp_pids.sh` (Python `app.py` processes whose working directory is `mediapipe_app`). This is polled once per second, without blocking the cook, into `app_status/alive`.
- The TD camera turns back on only after `alive` = 0.

**Important:** MediaPipe pose tracking needs your **hips visible** in frame. With only head and shoulders visible, `pose_count` stays 0 and every feature stays 0.

## mediapipe_control layout (`/project1/ritual_engine/mediapipe_control`)
- `osc_in`: OSC In CHOP on UDP 9000, receiving `/ritual/*` from `mediapipe_app`.
- `raw_features`: 11 features plus `tracking_confidence`, `pose_count`, `camera_fps`, `frame_age_ms`, `heartbeat`, `heartbeat_age_s` and `stale`.
- `processed_features`: calibrated values (`in_lo`/`in_hi`) with attack/release smoothing.
- `track_state`: requested state (hysteresis, confidence gate, minimum on-time, cooldown) and committed state (quantized) for each stem.
- `track_controls`: faded gain for each stem, which feeds `audio/stem_triggers` in mediapipe/manual mode.
- `calibration` (Table DAT, editable live), one row per feature: `in_lo, in_hi, conf_min, on_th, off_th, attack_s, release_s, min_on_s, cooldown_s, level, quant_beats, fade_s`.
- `global_settings`: `stale_timeout_s` = 1, `stale_fade_s` = 1.
- `manual_test`: 0/1 for each stem.
- `diagnostics` (+ `diagnostics_view`, `calibration_view` TOPs): raw, processed, confidence, requested, committed and gain per stem, plus mode, stale state and OSC update count.
- `engine` (module) and `engine_exec` (runs every frame).
- `visual_drive`, `nan_probe`, `app_status`, `controlmode_exec`, `rollback_expressions`.

| Stem | Feature | Quantization |
|---|---|---|
| Kick | presence | beat |
| Sub | body_proximity | bar |
| Hats | right_hand_speed | beat |
| Bell | left_hand_raise_event (pulse) | eighth note |
| Grime Lead | horizontal_body_position | bar |
| Melodic Bass | torso_speed | bar |
| Choir Bass | person_count (/4) | 2 bars |
| Choir Pad | arm_span | 2 bars |
| Choir Base | group_closeness | 2 bars |
| Texture | motion_irregularity | bar |
| Atmosphere | stillness_duration | 2 bars |

Quantization uses the legacy runtime clock (`runtime.EPOCH`/`BEAT`), so stem changes stay on the audio grid. Gain changes use short fades (`fade_s` 0.05) to avoid clicks.

**Stale handling:** if the OSC heartbeat stops changing for more than 1 s, new triggers are blocked. In mediapipe mode all gains then fade to 0 over 1 s.

## Visuals and HUD integration
`mediapipe_control/visual_drive` is a mode-aware CHOP with channels `movement, rhythm, state, progress, charge, active_stage, beat_phase, active_count, mp_mode`.
- **Legacy mode:** passes through `vision/ritual_controls`, `vision/stage_metrics` and `audio/audio_sync`, sanitized: non-finite values become 0 and values are clamped to 0–10.
- **MediaPipe/manual mode:**
  - movement = the maximum of the processed right_hand_speed, torso_speed and motion_irregularity
  - rhythm = the average of irregularity and hand speed
  - charge = 3.4 × the mean stem gain
  - progress = active stems / 11
  - state and active_stage = round(3 × progress)
  - beat_phase still comes from `audio_sync`

`noise2.amp`, `pointtransform1.scale`, `level10.brightness1` and the HUD stage ticks use the same formulas and scale as before, now reading `visual_drive`. In mediapipe/manual mode:
- `hud_text` shows the mode, confidence, pose count and OSC live/stale state, plus an 11-row list (stem, feature, processed value, ON/off, gain).
- The progress bar shows active stems / 11.
- The stage labels show a MediaPipe summary.

In legacy mode the HUD is the original.

**NaN safeguard:** `nan_probe` is an Analyze TOP (average) on `output/program_out`, sampled once per second. If it contains NaN or Inf, the engine pulses `resetpulse` on every feedback TOP in `/project1` except TDMCP's, and counts the event in `app_status/nan_resets`. Note: legacy `ritual_controls/rhythm` was found to be `inf`; `visual_drive` now zeroes it.

## Rollback
`mediapipe_control/rollback_expressions` stores the original expressions and values for `noise2.amp`, `level10.brightness1`, `pointtransform1.scale`, `hud_text.text`, `progress_fill.sizex`, `vision/camera.active`, the stage ticks and the stage labels. To restore them, run:
```python
rb = op('/project1/ritual_engine/mediapipe_control/rollback_expressions')
for r in rb.rows()[1:]:
    p = op(r[0].val).par[r[1].val]
    if r[2].val == 'EXPRESSION': p.expr = r[3].val
    else: p.mode = ParMode.CONSTANT; p.val = r[3].val
```
To fully fall back to the original behaviour, set Controlmode to **legacy**: stem gains use the untouched legacy expressions. Earlier project versions (`…_2026-11-04.3_Grok.toe` and up) remain on disk, and the source `…_2026-11-04.toe` was never modified.

## Screenshots
Perform output, MediaPipe mode (`output/program_out`):
![perform mediapipe](docs/screenshots/perform_mediapipe.png)

Perform output, legacy mode:
![perform legacy](docs/screenshots/perform_legacy.png)

HUD (`hud/final_out`), MediaPipe and legacy:
![hud mediapipe](docs/screenshots/hud_mediapipe.png)
![hud legacy](docs/screenshots/hud_legacy.png)

Diagnostics table:
![diagnostics](docs/screenshots/diagnostics_table.png)

Calibration table:
![calibration](docs/screenshots/calibration_table.png)

No full-screen capture of the TouchDesigner network and the MediaPipe debug window is included: macOS Screen Recording permission isn't granted to the shell, so `screencapture` only captured the desktop wallpaper.

## Running the tracker manually
```bash
cd mediapipe_app && MPLCONFIGDIR=$PWD/.matplotlib .venv/bin/python app.py   # Q/Esc to quit
.venv/bin/python test_features.py   # offline tests
```

## Particle NaN guard (fix for the recurring black screen)

**Symptom:** the perform window went black while everything kept running and no errors were reported.

**Cause:** the particle positions live in a feedback loop (`feedback1 → over1 → noise2 → pointtransform1 → level1 → end`, with `end` fed back into `feedback1`). Once a single invalid (NaN/Inf) position got in, it was carried forward on every frame, so `render1` drew nothing. `program_out` itself never became NaN, only black, so the once-a-second `program_out` watchdog never triggered.

**Fix:** `/project1/nan_guard` is a GLSL TOP in 32-bit float placed between `level1` and `end`. On every frame it replaces any NaN/Inf position with that particle's seed position from `null4`, and it caps runaway positions at a length of 50 (the `uMaxLen` uniform). The shader is in `/project1/nan_guard_pixel`.

**Recover by hand:** pulse Reset on `feedback1` (also mapped to keyboard key 1 through `keyboardin4`).

**Remove:** wire `end` back to `level1`, then delete `nan_guard` and `nan_guard_pixel`.

## Audio noise / crackle debugging

**Symptom:** noise or crackle on the speaker output while stems are playing.

**Found:**
- TouchDesigner was running at about 30 of its 60 fps target. Dropped frames can starve the speaker buffer, which causes crackles.
- Load came from a second TouchDesigner instance (the source project), the MediaPipe tracker (about 60% CPU) and the TDMCP dialog.

**Changes:**
- `audio/track_audio_out` buffer length went from 0.15 s to 0.3 s. This adds a little latency but helps ride out frame drops.
- Clip logger: `audio/peak_abs` takes the absolute maximum of `track_mix` and feeds `audio/peak_meter`. `audio/peak_hold` writes every peak at or above 0.98 to `audio/peak_log`, with its time and the fps at that moment. Output is clamped at 1.0, so frequent entries there mean the 11-stem sum is clipping, and the `track_mix` gain (0.75) should come down.

**To check:** play the stems, then look at `audio/peak_log`. If it's empty and you still hear noise, the cause is frame drops, so reduce the load.

## Gain smoothing (2026-11-04)
Stem volumes in `/project1/ritual_engine/audio` read `stem_triggers_smooth` (Lag CHOP, 0.08 s up and down) instead of `stem_triggers`. Gain changes now ramp instead of stepping, which removes clicks between sounds.

## Audio buzz fix: output queue overflow (2026-11-04, .16_Grok)
- **Symptom:** a constant "microphone-like" buzz/crackle while stems play, in both manual and mediapipe mode.
- **Root cause:** `track_audio_out` had a 0.3 s buffer. TouchDesigner sends audio in bursts when it drops frames (up to about 0.26 s per cook), and it also produces about 1–2% more samples than the device plays. The output queue sat at about 0.58 s, right at its about 0.6 s cap, then emptied all at once (it read 0.00 in 54 of 360 frames). Each flush drops a chunk of audio, and those repeated gaps are the buzz. The stem WAVs are clean: all 48 kHz, 24-bit stereo, same length, no DC or hum. Gains and the mix don't clip (peak about 0.32).
- **Change:** `track_audio_out` bufferlength 0.3 → **1.0 s**, adjustspeed 1.0 → **2.0**. The queue now holds at 1.17–1.32 s with zero flushes over 24 s. The stems and files are untouched and nothing was restarted.
- **Tradeoff:** about 1.2 s of extra latency between a gain change and hearing it, and up to about 2% speed or pitch correction. To revert, set bufferlength 0.3 and adjustspeed 1.
- **Diagnostic:** `audio/dbg_out_info` (an Info CHOP on track_audio_out; watch `queue_length`). It's safe to delete.

## Reverted (2026-11-04)
The 1.0 s buffer and adjust speed 2 change on `track_audio_out` was reverted to 0.3 s and 1, because it did not remove the buzz and caused the stems to drift out of sync.

## Stem resync (2026-11-04)
All 11 stems were re-cued in the same frame (`cuepulse`) to realign them after the drift caused by the reverted adjust-speed change.

## Drone filter, stem resync and sync watchdog (2026-11-04, .20_Grok)
- **Drone/buzz filter:** Kick and Sub are almost pure 40–70 Hz tones (Kick 81% and Sub 97% of their energy), which sounded like hum. The chains are now:
  - `stem_01_kick → kick_hpf35 → kick_drone_cut → track_mix` input 0
  - `stem_02_sub → sub_hpf35 → sub_drone_cut → track_mix` input 1

  `*_hpf35` is an Audio Filter CHOP (high-pass at 35 Hz, 12 dB/oct). `*_drone_cut` is an Audio Para EQ CHOP (band 1 at 52 Hz, bandwidth 1.0: −6 dB on Kick, −8 dB on Sub). The kick's 80–200 Hz punch and the transient are untouched. The share of 40–70 Hz energy in the recorded mix fell from 0.81 to 0.47. The order of the track_mix inputs is unchanged, and playback position isn't touched. To A/B, bypass the 4 nodes.
- **Resync:** all 11 stems were cued to 0 in the same frame. The spread before was 620,627 samples (Kick and Bell were offset from the rest); after, it is 0.
- **Drift watch:** over 60 s in sequential mode the spread stayed at 0 samples, with frame drops of up to about 10%. Normal playback doesn't drift. The earlier offsets came from events such as a stem stalling for several seconds or being cued or reloaded on its own.
- **Watchdog:** `stem_sync_watchdog` (an Execute DAT that runs at frame end) reads each stem's `_info` sample. If the circular spread is over 200 samples, it waits for the Kick to wrap its loop, then cues all 11 stems in the same frame. Each resync is logged in `stem_sync_log`. Make the DAT inactive to disable it.
- **Rejected approach:** "specify index" mode driven by one clock kept the positions locked but produced sample jumps at frame boundaries (steps up to 0.53 in the audio). It was reverted to sequential. Adjust speed is not used.

## ROOT CAUSE of the buzz: once-per-second subprocess fork (2026-11-04, .23_Grok)
- **Diff against the Nov 1 source** (read-only: `toeexpand` on a copy). The audio chain is structurally the same: same audiofilein parameters (sequential, repeat on, timeslice) and same volume factors. The differences are:
  - stem_triggers: the expressions now branch on control_mode.
  - Volumes read `stem_triggers_smooth`.
  - The drone filters.
  - track_audio_out: device changed and a 0.3 s buffer.

  None of these produce audio artifacts. The new per-frame code is `mediapipe_control/engine_exec` → `engine.step()` → `supervise()`, which ran `subprocess.Popen(mp_pids.sh)` every second, even in legacy or manual mode. The source has no equivalent.
- **Evidence:** I counted Audio Device Out queue flushes (queue drops to 0, so audio is discarded) in 10 s windows:

  | Setup | Flushes per 10 s |
  |---|---|
  | engine on | 11 / 16 |
  | engine_exec off | 0 |
  | supervise off | 0 |
  | only the subprocess probe off | 0 |
  | only nan_guard off | 11 |
  | after the fix | 0 (3 windows, queue steady at about 0.3 s) |

  Forking the large TouchDesigner process disrupts the audio output queue. That produced the crackle about every second that sounded like a microphone buzz.
- **Fix:** `app_alive_async()` no longer forks. It reads the PID file written by `launch_app()` and checks it with `os.kill(pid, 0)`. `launch_app` and `stop_app` still use a subprocess, but only when the menu changes.
- **Control Mode menu reconnected:** `controls/control_mode` const0–2 expressions were stored but their mode was constant (all 0). They're set back to expression mode, so LEGACY_STAGE / MEDIAPIPE_11 / MANUAL_TEST follow `ritual_engine.par.Controlmode` (legacy / mediapipe / manual) again. With the menu on **manual**, the stems follow the `manual_test` panel.
- The stems were not cued (spread 2 samples). Adjust speed was not touched.

## Legacy plays all 11 stems (2026-11-04)
In `stem_triggers`, the legacy branch is now a constant 1 for every stem instead of the `audio_sync` stage gate, so legacy mode always plays the full 11-stem mix.
