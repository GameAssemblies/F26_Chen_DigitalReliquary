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


## Ritual performance arc — v.26 (2026-11-11)
MediaPipe control now follows a slow, gated Arrival -> Gathering -> Pulse -> Peak ritual, not eleven easy independent switches. Atmosphere requires sustained presence, holds alone for at least 75 seconds, and the complete track takes several minutes of correct participation. Grime Lead requires sustained engagement plus beat-locked head motion; seeded random flailing did not reach it. Solo fallback is ON and tunable.

Authoritative design, complete rules, fallback behavior, feature definitions, verification and tuning: [docs/ritual_arc_design.md](docs/ritual_arc_design.md). Editable DATs: mediapipe_control/arc_rules and arc_settings. Progress/active/gain CHOP: mediapipe_control/stem_progress. Test code and JSON reports are retained in docs/.

The particle-embedded circular constellation lives in /project1/ritual_ring. Kick/Sub are at the bottom; Texture/Bell are on the right. Dim embers, progress coronas, illuminated nodes and beat-synced bonds inherit the existing spectral trails/bloom. Main program_out is now art-only 1920x1080; the diagnostic HUD still exists separately. Preview is visual-only and OFF. Reversible balanced performance sizes are exposed on ritual_ring: particle grid 1536, post chain 1280x720, output 1920x1080; restore 2048/1920/1080 for original fidelity at a frame-rate cost.

Audio transports, speed, cue and play states were never changed. Existing Lag/gain fade chain and LEGACY_STAGE source/expressions remain untouched; legacy still plays all eleven stems. The external camera app alone was restarted to load eight new OSC features, all observed at osc_in. Its app.py and config.json have dated backups. No subprocess was introduced into any recurring TD callback.

![Particle-embedded ritual constellation (visual-only preview)](docs/ritual_constellation_preview.png)

Final measured performance: 20 actual Perform CHOP samples averaged 58.1 fps (minimum 29 including a capture warm-up dip, maximum 60); after the first sample, average 59.6 fps, range 58-60. Ring shader mean GPU time 0.032 ms.


### 2026-11-11 fix: arc state persistence
The arc state now persists across engine module recompiles; it is stored on `mediapipe_control` as `ritual_arc_obj`. Before this, the session reset every ~4 s, so Atmosphere never activated. To reset manually, run `op('/project1/ritual_engine/mediapipe_control').unstore('ritual_arc_obj')`.


### 2026-11-11 tune: Texture ceiling
Raised `locomotion_max` in `arc_settings` from .35 to 1.0. Webcam hip jitter alone reads about .7 locomotion, which blocked Texture and every stem gated behind it.


### 2026-11-11 tune 2: robustness
`torso_speed_max` raised to 1.0, and `feature_dropout_grace_s` raised to 1.5 s. When the legs are out of frame, `leg_speed` and `leg_periodicity` fall back to vertical hip bounce. A single misdetected frame no longer clears the rhythm history.


### 2026-11-11 tune 3
`leg_speed_max` raised to 1.0. The app now holds the last rhythm readings through visibility blips of up to 1 s (`invalid_grace_s`), and `gap_reset_s` is now 1.0.


### 2026-11-11 ease: Sub and Grime Lead
engagement_threshold 0.65->0.55; engagement_hold_s 10->25; peak_other_stems 8->7; head_lock_beats 16->12; grime thr 0.72->0.62; sub hold 8->6. Sub's leg-rhythm gate uses `engagement_threshold`, so it also drops to .55.

Correction: engagement_hold_s left at 10 (it was already 10, not 40).


### 2026-11-11: stem name labels
Small stem names now appear under each light in the ring. Toggle them with `/project1/ritual_ring` **Stem Labels**; size and offset are adjustable there too. The labels are composited after bloom and feedback (`ritual_labels_over` and `ritual_labels_switch`, which feed `transform1`) so the text stays crisp. Active stems' labels brighten. Screenshot: `docs/ritual_labels.png`.


### 2026-11-11 ease: Kick
Kick threshold 0.68->0.5; Kick hold_s 10->6.


### 2026-11-11 relink
The project moved to `Documents/Codex/2026-11-11/Ritual_Engine_MediaPipe_11Control`. The stem paths are relative, so the `.toe` must sit in this folder next to `assets/`. The project is now saved here as `..._2026-11-11.36_Grok.toe`.

### 2026-11-11 session log
A narrative of today's work, with screenshots: [docs/SESSION_2026-11-11.md](docs/SESSION_2026-11-11.md).


### 2026-12-01: /project1 network layout
Reorganized the `/project1` network view only (node positions, plus two new annotation boxes). No connections, parameters, or expressions were changed, and nothing was deleted. `nan_guard`'s docked DATs are now clustered beside the host; they had overlapped the particle chain. `ritual_ring`, `ritual_particle_fit` and `ritual_ring_mix` sit in a new **RITUAL RING / CONSTELLATION** row between the particle field and the render/trails rows. TDMCP and `mcp_webserver_base` have a **TDMCP / MCP WEBSERVER** header beside START HERE / RITUAL ENGINE. The existing 01–05 guide bars were kept; the render, trails and color rows were shifted down to make room. Saved as `Ritual_Engine_MediaPipe_11Control_2026-11-11.39_Grok.toe`. The `.38` file is unchanged (a copy is also in `Backup/`).


### 2026-12-01: 2:1 Perform and export frame
Added `/project1/export_2to1`, a Transform TOP after `transform1`, as the 2:1 perform and export frame (2048×1024, fill/crop centered so the ring stays circular). `moviefileout1` now reads this TOP; its type (Image / JPEG), codec, and Record state were left as they were (Record stays off). The project's Perform window `/perform` points at `export_2to1`, with size Automatic from the TOP, so F1 or Perform opens a 2:1 2048×1024 view. The HUD output and `ritual_engine/output/program_out` (still 1920×1080 from `transform1`) were not changed. Saved as `Ritual_Engine_MediaPipe_11Control_2026-11-11.40_Grok.toe`. The `.39` file is unchanged (a copy is also in `Backup/`).


### 2026-12-01: Record + Perform
**To record:** enter Perform mode (F1 / Perform) and press **Shift+R** to start, **Shift+R** again to stop. A small red dot in the top-right of the perform window shows while recording; it is not in the recorded file. Shift+R only works in Perform mode or with the `/perform` window open. Outside Perform, use `/project1/moviefileout1` > Record.

- **File:** `recordings/ritual_session.mov` in the project folder (Unique Suffix on, so existing files get a numbered suffix).
- **Format:** Movie, Apple ProRes (written by TouchDesigner as ProRes 422 HQ, 10-bit 4:2:2), 2048×1024 at 60 fps, with PCM 24-bit 48 kHz stereo audio from `ritual_engine/audio/track_mix`. About 2.4 GB per minute.
- **Always stop recording before quitting TouchDesigner**, or the .mov will be unfinished. Record is off by default.
- **New nodes in `/project1`:** `rec_key`, `rec_key_exec`, `rec_dot`, `rec_dot_gate`, `perform_view` (export + dot, perform window only), `perform_fit` (3840×2160 letterbox).
- **Perform window:** `/perform` shows `perform_fit`, Size = Fill on display 0 (the 4K HDMI display), borders off. The 2:1 frame is letterboxed, not stretched.
- **Test:** 6.25 s and 3.70 s recordings had matching video and audio durations. FPS 58–60 while recording, with a ~1 s dip when Record first turns on.
- **Correction:** the earlier `export_2to1` was stretching 16:9 to 2:1 (Fill Viewer only affects the viewer). It now uses Scale Y 1.125 for a true centered crop-fill, so the ring is a circle and all 11 labels stay in frame.

Saved as `Ritual_Engine_MediaPipe_11Control_2026-11-11.41_Grok.toe`. The `.40` file is unchanged (a copy is also in `Backup/`).


- 2026-12-01 5:48 PM ET: Fixed Shift+R record shortcut (rec_key outputs channel `kr`; rec_key_exec now matches it). Saved as .42.

### 2026-12-01: Arc Speed
The ritual arc was taking about 61 seconds of correct participation to reach Grime Lead (peak). Added `/project1/ritual_engine` **Arcspeed** (Arc Speed) on the Ritual page, default 1.4, range 0.25–4.0.

`mediapipe_control/engine` now multiplies the following times by 1/Arcspeed when it loads `arc_rules` / `arc_settings`: arrival and texture-to-choir dwells, choir stagger, solo presence/sway holds, engagement hold and smoothing tau, peak minimum session time, head-lock beats, and every stem `hold_s`. The tables themselves stay at the speed-1.0 values. Fades, thresholds, quantization, off-holds, decay delays, and stem playback were not changed.

At the default 1.4, a correct group or solo (open arms + sway) path reaches peak in about 45.3 s, 26% sooner than 60.9 s. Bar/beat quantization is unchanged, so the speedup is a little less than the raw 1/1.4 (29%) cut in the time constants. Set Arcspeed to 1.0 to restore the previous timing, 1.5 for ~29% sooner (~43.5 s), or 1.67 for ~34% sooner (~40 s).

Saved as `Ritual_Engine_MediaPipe_11Control_2026-11-11.45_Grok.toe`. Control Mode was left on mediapipe; the MediaPipe app was not restarted.

