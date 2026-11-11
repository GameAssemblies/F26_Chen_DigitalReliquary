# Ritual Engine — session log, 11 November 2026

A record of today's work on the MediaPipe 11-stem Ritual Engine for Reto Chen and the studio. Values in the tables below are the live `arc_rules` and `arc_settings` from the open project at the end of the day, not the earlier design draft.

**Open file:** `Ritual_Engine_MediaPipe_11Control_2026-11-11.38_Grok.toe`  
**Folder:** `Documents/Codex/2026-11-11/Ritual_Engine_MediaPipe_11Control/`  
(Keep the `.toe` in this folder, next to `assets/`. Relative stem paths break if it is saved one level up.)

Nothing in the audio transport was changed today: the 11 stems still play continuously, sample-synced, at 138 BPM. Only gains move. The Nov 1 `Ritual_Engine_Ableton_11Stem_FINAL` file was not touched. `.25` is preserved as the pre-arc version.

---

## Overview

The MediaPipe path was redesigned as a slow-building ritual instead of eleven independent, easy switches. Progress is shown in the particle field itself: the 11 stems sit in a circle, active ones light up, and neighboring active stems are joined by gleaming strokes. Small name labels can be toggled under each light.

The work fell into six parts:

1. The gated performance arc and new motion features
2. The circular constellation visual
3. A session-reset bug that kept Atmosphere from ever turning on
4. Live threshold and robustness tuning while Reto was in front of the camera
5. Stem name labels with an on/off toggle
6. Relinking the stem audio files after the project folder moved

---

## The ritual arc

Four stages — Arrival, Gathering, Pulse, Peak — unlock in order. Each stem has its own metric, hold time, beat or bar quantization, fade-in, fade-out, and decay delay. Later stems are gated on earlier ones, so the piece has to be earned rather than triggered all at once.

The state machine lives in `mediapipe_control/arc_core`. Editable tables are `arc_rules` (per stem) and `arc_settings` (dwells, solo fallback, engagement, peak gates). Live signals come out of `stem_progress` (progress, active, and gain for each stem) and `arc_status` (stage, engagement, session time, stale, solo fallback). The older `calibration` table is kept as a v.25 reference and no longer gates MediaPipe audio.

The original design asked for a long ritual: 75 seconds of Atmosphere before Texture, 30 seconds of Texture before the choirs, and 3.5 minutes of session time before Grime Lead. After live rehearsal those three timers were shortened so a single performer can reach the later stages in one sitting. The current values are in the tables below.

### How to play each stage

| Stage | Stem | How it unlocks (current values) |
|---|---|---|
| I Arrival | **Atmosphere** | Be present in frame (`pose_count` ≥ 1 and `presence` ≥ 0.5) for 2 s. Commits on the next bar. An empty room stays silent. After it turns on, wait `arrival_dwell_s` (10 s) before anything else can unlock. |
| I Arrival | **Texture** | Move enough for `locomotion` ≥ 0.06 and hold it 10 s. The upper bound is now 1.0, so ordinary walking or even laptop-webcam hip motion will do. |
| II Gathering | **Choir Pad** | After Texture has been on for 5 s, spread both arms (`arm_span` ≥ 0.65) and hold 4 s. Always required, even when performing alone. Choir entries are staggered by at least 8 beats. |
| II Gathering | **Choir Bass** | Two or more tracked people (`pose_count` ≥ 2) held 8 s. Solo fallback: stay present for 120 s, then the same 8 s hold. |
| II Gathering | **Choir Base** | `group_closeness` ≥ 0.60 for 8 s. Solo fallback: slow, steady lateral sway ≥ 0.68 held 16 s. |
| III Pulse | **Kick** | At least two choirs must already be on. Bounce or rock the upper body on the beat (`torso_rhythm` ≥ 0.5, `torso_speed` between 0.1 and 1.0) and hold 6 s. Brief dropouts up to 1.5 s no longer restart the hold. |
| III Pulse | **Sub** | After Kick, keep a steady leg rhythm: `leg_speed` ≥ 0.16 with `leg_periodicity` ≥ 0.55, held 6 s. If the knees and ankles are out of frame, leg rhythm falls back to vertical hip bounce. |
| III Pulse | **Melodic Bass** | After Kick, move closer to the camera (`body_proximity` ≥ 0.65) and hold 12 s. This is proximity, not another speed trigger. |
| III Pulse | **Hats** | After Kick, keep the right hand moving (`right_hand_speed` ≥ 0.35) for 2 s. Quantized to 1 beat. |
| III Pulse | **Bell** | After Kick, raise the left hand clearly above the left shoulder and hold it about 0.8 s (`left_hand_held`). Rings on the next half-beat. MediaPipe uses the body's own left; if the camera image is mirrored, try the other hand. |
| IV Peak | **Grime Lead** | At least 7 other stems on, at least 30 s into the session, engagement ≥ 0.55 held 10 s, then a beat-locked head nod (`head_beat_lock` ≥ 0.62 and `head_nod_energy` ≥ 0.12) for 12 beats (~5.2 s at 138 BPM). Engagement is a smoothed mix of torso rhythm (0.45), head beat lock (0.30), and leg periodicity (0.25). Nod from the nose relative to the shoulders, on the beat, half-time, or double-time, within ±18%. The peak releases after engagement has been low for 8 bars. |

Set `solo_fallback` to 0 in `arc_settings` for a strictly collective performance (Choir Bass and Choir Base then require a group).

When presence is lost, a 1.5 s grace is followed by a reverse-order peel: Lead first, then Bell / Hats / Melodic / Sub / Kick, then the choirs, Texture, and Atmosphere last. Fade-outs are 8–16 s; an empty room settles to silence in about 45 s. The session itself resets only after `empty_reset_s` (46 s) of silence. Stale OSC (heartbeat unchanged for 1 s) starts the same decay.

### `arc_rules` — per-stem values now in the project

| Stem | Feature | Stage | Threshold | Hold (s) | Off-hold (s) | Quant (beats) | Fade in | Fade out | Decay delay |
|---|---|---|---|---|---|---|---|---|---|
| Atmosphere | presence | 1 | 0.5 | 2 | 0 | 4 | 8 | 16 | 28 |
| Texture | locomotion | 1 | 0.06 | 10 | 60 | 4 | 6 | 12 | 24 |
| Choir Bass | pose_count | 2 | 2 | 8 | 45 | 8 | 8 | 12 | 20 |
| Choir Base | group_closeness | 2 | 0.6 | 8 | 45 | 8 | 8 | 12 | 18 |
| Choir Pad | arm_span | 2 | 0.65 | 4 | 45 | 8 | 8 | 12 | 16 |
| Kick | torso_rhythm | 3 | 0.5 | 6 | 18 | 4 | 4 | 10 | 12 |
| Sub | leg_speed | 3 | 0.16 | 6 | 18 | 4 | 6 | 12 | 10 |
| Melodic Bass | body_proximity | 3 | 0.65 | 12 | 24 | 4 | 6 | 12 | 8 |
| Hats | right_hand_speed | 3 | 0.35 | 2 | 12 | 1 | 2 | 8 | 6 |
| Bell | left_hand_held | 3 | 0.5 | 0.8 | 12 | 0.5 | 2 | 8 | 4 |
| Grime Lead | head_beat_lock | 4 | 0.62 | 6.96* | 13.91 | 4 | 8 | 14 | 0 |

\*The Grime Lead *nod* duration is taken from `head_lock_beats` in `arc_settings` (12 beats, about 5.2 s). The 6.96 s figure in `arc_rules` is 16 beats, leftover from the original design.

Sub also requires `leg_periodicity` ≥ `engagement_threshold` (0.55). Kick also requires `torso_speed` in the 0.1–1.0 band.

### `arc_settings` — current values

| Key | Value | What it does |
|---|---|---|
| bpm | 138 | Musical clock; must match the stems and the camera app |
| arrival_dwell_s | 10 | Minimum time Atmosphere stays alone (original design: 75) |
| texture_choir_dwell_s | 5 | Texture must be on this long before choirs (original: 30) |
| choir_stagger_beats | 8 | Minimum spacing between choir entries |
| choirs_for_pulse | 2 | Choirs required before Kick and the rest of Pulse |
| solo_fallback | 1 | On. Set to 0 to require a group for Choir Bass and Choir Base |
| solo_bass_presence_s | 120 | Solo path for Choir Bass |
| solo_base_sway_hold_s | 16 | Solo sway hold for Choir Base |
| solo_base_sway_threshold | 0.68 | Solo sway level for Choir Base |
| locomotion_max | 1.0 | Texture upper bound (was 0.35; webcam jitter was blocking it) |
| confidence_min | 0.45 | Tracking confidence gate |
| feature_dropout_grace_s | 1.5 | Hold does not reset if a feature blips off this long (was 0.25) |
| engagement_threshold | 0.55 | Engagement gate for Grime, and Sub's periodicity gate (was 0.65) |
| engagement_hold_s | 10 | How long engagement must stay up before the nod |
| engagement_tau_s | 8 | Smoothing time constant for engagement |
| peak_other_stems | 7 | Other stems that must be on for Grime Lead (was 8) |
| peak_min_session_s | 30 | Minimum session time before Grime Lead (original design: 210) |
| head_lock_beats | 12 | Beat-locked nod length (was 16) |
| peak_release_beats | 32 | Engagement must stay low this long to release the peak |
| head_energy_min | 0.12 | Minimum nod amplitude |
| torso_speed_min / max | 0.1 / 1.0 | Kick's speed window (max was 0.75) |
| leg_speed_max | 1.0 | Sub's speed ceiling (was 0.85) |
| stale_timeout_s | 1 | OSC heartbeat timeout |
| absence_grace_s | 1.5 | Grace after presence is lost, before decay starts |
| empty_reset_s | 46 | Silence required before a full session reset |
| beat_lock_tolerance | 0.18 | Allowed deviation from 138 BPM, half, or double |

Edit the tables live; they reload about twice a second without clearing current progress. Do not rename or remove the eleven stem rows. Detector scales live in `mediapipe_app/config.json` under `ritual_features` — restart the camera app after changing those.

### New camera features

`mediapipe_app/app.py` still sends the original `/ritual/*` OSC features on UDP 9000, plus eight new ones used by the arc:

| OSC address | What it measures |
|---|---|
| `/ritual/locomotion` | Hip displacement relative to shoulder size |
| `/ritual/leg_speed` | Knee and ankle movement relative to the hips; falls back to vertical hip bounce when the legs are out of frame |
| `/ritual/leg_periodicity` | How regularly that leg (or hip) motion repeats |
| `/ritual/torso_rhythm` | Periodic torso bounce or rock |
| `/ritual/sway_steadiness` | Slow, steady lateral sway (solo Choir Base) |
| `/ritual/head_nod_energy` | Nod amplitude, nose relative to the shoulders |
| `/ritual/head_beat_lock` | How well that nod locks to 138 BPM, half, or double |
| `/ritual/left_hand_held` | Left wrist held above the left shoulder (not a single upward spike) |

The app is launched from `mediapipe_app/.venv`. After today's tracking changes it needs that environment, not the system Python. Liveness is still checked with `os.kill(pid, 0)` — no per-frame or per-second subprocess calls in TouchDesigner.

Offline tests (`docs/test_arc.py` and `docs/test_motion.py`) confirmed the original design could unlock all 11 stems in 3:37 under ideal synthetic motion, that random flailing could not reach Texture or the peak, and that a missing head lock could not trigger Grime Lead. Those timings assumed the original 75 s / 210 s dwells, so a live run with the current shorter timers will get there sooner.

---

## The constellation visual

Progress is embedded in the particle field, not a HUD. `/project1/ritual_ring` draws the 11 stems as a circle around the existing particle system, following Reto's hand sketch. Kick and Sub sit at the bottom, the choirs on the left, Texture and Bell on the right. Placement is grouped by role rather than by clockwise timeline.

![Four active stems joined by gleaming strokes (visual-only preview from earlier today)](ritual_constellation_preview.png)

*Four stems on, with gleaming bonds joining them. This preview was visual-only and did not force any audio gains. The Preview toggle on `ritual_ring` is off in the saved project.*

Dormant stems are dim embers. As a stem approaches its hold, a corona brightens. When it commits, the node illuminates. Active neighbors around the ring are joined into a closed shape — three make a triangle, eleven a luminous polygon. Gleams travel along those bonds in time with `audio_sync` beat phase. The existing RGB delay, bloom, feedback, and grain give the strokes the same spectral look as the particles.

The composition is:

`render1` → `ritual_particle_fit` → `ritual_ring_mix` → feedback / RGB delay / bloom → `ritual_labels_over` / `ritual_labels_switch` → `transform1` → `program_out`

The particle feedback loop and the NaN guard are still in the chain. `program_out` is art-only 1920×1080; the diagnostic HUD remains at `ritual_engine/hud/final_out`.

To stay near 60 fps, the ring exposes a reversible performance profile: particle grid 1536 (about 2.36M particles, down from 4.19M), post chain 1280×720, output still 1920×1080. Restore 2048 / 1920 / 1080 on those three controls for original fidelity, at a frame-rate cost. Settled Perform CHOP samples after warmup were about 58–60 fps; the ring shader itself is inexpensive (mean GPU time about 0.032 ms).

Other ring knobs: Constellation Radius 0.372, Exposure 1.8, Dormant Ember 0.3, Point Size 0.008, Central Particle Scale 0.843.

### Stem name labels

Small names sit under each light. Dormant labels are dim; a label brightens when its stem turns on. They are built from `ritual_ring/label_spec` (a Script DAT that places text from `stem_layout` and Radius) and `ritual_ring/labels` (a Text TOP using specdat), then composited *after* bloom and feedback by `ritual_labels_over` and `ritual_labels_switch` into `transform1`, so the type stays crisp instead of smearing in the trails.

To show or hide them, select `ritual_ring` in `/project1` and toggle **Stem Labels**. **Label Size** (currently 13.6 px) and **Label Offset** (0.05) are next to it. When labels are off, the composite is bypassed and costs nothing.

![Final output with stem labels on (captured at the end of the session; no stems were active, so the ring is dormant)](session_2026-11-11/program_out_labels_on.png)

![The same frame with Stem Labels turned off](session_2026-11-11/program_out_labels_off.png)

![Label layout only, for placement](session_2026-11-11/labels_top.png)

![The raw constellation: eleven equally spaced dormant embers](session_2026-11-11/constellation.png)

![Earlier capture, labels on, during a more active particle moment](ritual_labels.png)

Layout, clockwise from the top:

| Position | Stem |
|---|---|
| Top | Atmosphere |
| Upper left | Choir Bass |
| Left | Choir Base |
| Lower left | Choir Pad |
| Bottom left | Melodic Bass |
| Bottom | Kick, then Sub |
| Bottom right | Bell |
| Right | Hats |
| Upper right | Texture |
| Upper right / top | Grime Lead |

---

## Issues and fixes

### Atmosphere never turned on (session reset)

TouchDesigner showed a person in frame, and the camera app was sending `presence` 1 with high confidence, but Atmosphere's progress stuck at 0.99 and its gain stayed 0. Sampling `arc_status` showed `session_s` resetting every three or four seconds.

The engine DAT was creating a new `RitualArc` at module level. Each time the module recompiled, the arc object was thrown away and the session started over, so the 2-second hold plus quantization never committed.

**Fix:** persist the arc on `mediapipe_control` with `store` / `fetch` as `ritual_arc_obj`. A recompile now reuses the same object. To reset the ritual by hand:

```python
op('/project1/ritual_engine/mediapipe_control').unstore('ritual_arc_obj')
```

### Kick kept restarting its hold

Torso rhythm was reading high (up to about 0.88) but dropped to zero for a frame every few seconds, which restarted Kick's hold. `feature_dropout_grace_s` was raised from 0.25 s to 1.5 s, and `torso_speed_max` from 0.75 to 1.0, so a brief blip no longer wipes the hold.

### Sub and most of Grime Lead read zero

The laptop camera often cannot see the knees and ankles, so `leg_speed` and `leg_periodicity` stayed at 0. `app.py` now falls back to vertical hip bounce for those features when the legs are out of frame. A single misdetected frame no longer clears rhythm history. `invalid_grace_s` and `gap_reset_s` in the app config are both 1.0 s, so short visibility gaps hold the last reading instead of resetting.

### Missing audio files

After the project moved into `Documents/Codex/2026-11-11/Ritual_Engine_MediaPipe_11Control`, the `.toe` had been saved one level up, in `2026-11-11/`. Stem paths are relative to the `.toe`, so TouchDesigner looked for `assets/` in the wrong place and the files went missing.

**Fix:** save the project inside the folder, next to `assets/`. The open file is now `Ritual_Engine_MediaPipe_11Control_2026-11-11.38_Grok.toe`. Loose copies sitting in the parent `2026-11-11/` folder will keep losing the stems if they are opened — leave them or delete them, but do not work from them.

---

## Tuning log

These changes were made in order, from live tests with Reto in front of the camera.

| When | Change | Why |
|---|---|---|
| Texture blocked | `locomotion_max` 0.35 → 1.0 | Laptop-webcam hip jitter already reads about 0.7, which sat above the original 0.35 ceiling, so Texture and every stem behind it never unlocked. |
| Kick / rhythm dropouts | `torso_speed_max` 0.75 → 1.0; `feature_dropout_grace_s` 0.25 → 1.5 | A one-frame zero in torso rhythm was restarting the hold. |
| Legs out of frame | Hip-bounce fallback in `app.py`; one bad frame no longer wipes history | Knees and ankles often leave the laptop frame. |
| Visibility blips | `leg_speed_max` → 1.0; `invalid_grace_s` 1.0; `gap_reset_s` 0.3 → 1.0 | Hold the last rhythm reading through short tracking gaps. The app now runs from `mediapipe_app/.venv`. |
| Sub and Grime Lead too hard | `engagement_threshold` 0.65 → 0.55; `peak_other_stems` 8 → 7; `head_lock_beats` 16 → 12; Grime threshold 0.72 → 0.62; Sub hold 8 → 6 s | Reachable in a solo rehearsal without dropping the idea of a peak that has to be earned. |
| Kick too hard | Kick threshold 0.68 → 0.5; Kick hold 10 → 6 s | Torso rhythm was mostly landing between 0.5 and 0.8, so 0.68 never held long enough. |
| Ritual length | `arrival_dwell_s` 75 → 10; `texture_choir_dwell_s` 30 → 5; `peak_min_session_s` 210 → 30 | Current live table. Shorter than the original “several minutes to the peak” design; worth revisiting if the piece should feel slower again. |

---

## How to test or perform

1. Open `Ritual_Engine_MediaPipe_11Control_2026-11-11.38_Grok.toe` from *inside* the project folder (the one that contains `assets/`).
2. Set `/project1/ritual_engine` **Controlmode** to **mediapipe**. That launches `mediapipe_app/app.py` in Terminal through the project's `.venv`. If you need to start it by hand:

   ```bash
   cd mediapipe_app && MPLCONFIGDIR=$PWD/.matplotlib .venv/bin/python app.py
   ```

   Press Q or Esc to quit.
3. Stand back until the hips are in the MediaPipe debug window. Head-and-shoulders-only will not produce a pose. For Sub, full legs help, but hip bounce is now a fallback.
4. Follow the stage table above. Solo fallback is on, so one person can reach the choirs (Choir Bass after two minutes of presence, Choir Base from a slow sway, Choir Pad from open arms).
5. Watch the ring, not the HUD, for progress. Turn **Stem Labels** on if visitors should see which lights are which.
6. To start the ritual over: leave the frame for about 46 seconds, or run the `unstore('ritual_arc_obj')` line above.
7. Offline, without touching live audio:

   ```bash
   python3 docs/test_arc.py
   mediapipe_app/.venv/bin/python docs/test_motion.py
   ```

The diagnostic HUD is still at `/project1/ritual_engine/hud/final_out` if you need numbers. `stem_progress` and `arc_status` in `mediapipe_control` are the live channels.

---

## Project files

| Path | Role |
|---|---|
| `docs/ritual_arc_design.md` | Original v.26 design write-up (some dwells there are outdated; trust the live tables) |
| `docs/ritual_arc_rules.tsv`, `docs/ritual_arc_settings.tsv` | Snapshot of the tables, matching the project at the end of today |
| `docs/test_arc.py`, `docs/test_motion.py` | Offline tests |
| `mediapipe_app/app.py` | Camera tracker (backups: `app.py.bak_2026-11-11`, `app.py.bak_2026-11-11b`) |
| `/project1/ritual_engine/README` and `README.md` | Project changelog |
| `/project1/ritual_engine/mediapipe_control/README` | Arc README DAT |
| `/project1/ritual_ring/README` | Ring README DAT |

Screenshots captured at the end of the session (no one was in frame, so the ring is dormant) live in `docs/session_2026-11-11/`:

- `program_out_labels_on.png` / `program_out_labels_off.png` — final 1920×1080 output
- `transform1_labels_on.png` / `transform1_labels_off.png` — the same frame at the 1280×720 post-FX size
- `constellation.png`, `ring_out.png` — raw 11-node ring
- `labels_top.png` — label layer only
- `labels_over.png` — labels composited over the particles

TDMCP's operator-viewer tool does not capture the network editor, and macOS has not granted the shell Screen Recording permission, so there is no network-graph screenshot of `ritual_ring` or `mediapipe_control`.

---

## Next steps

- **Live-tune Sub and Grime Lead** with a fuller body in frame and a longer run. Sub still needs a steady 0.55 leg (or hip) rhythm for 6 s; Grime still needs seven other stems, sustained engagement, and a nod locked to the beat. If either still feels out of reach, lower those two thresholds slightly rather than shortening the ritual further at first.
- **Decide on ritual length.** Arrival dwell, Texture-to-choir dwell, and peak minimum session are much shorter than this morning's design. If the piece should feel slower and less easy, put those three back up toward 75 / 30 / 210.
- **Dormant ring brightness.** The unused nodes are intentionally dim (Dormant Ember is 0.3). They are visible in a dark room; raise `ritual_ring`'s **Dormant Ember** if they disappear on a brighter display or under house lights.
- **Group rehearsal.** Choir Bass and Choir Base have only been proven on the solo fallback. A two-or-more-person run is still needed, including occlusion.
- **Framing.** Keep hips in frame. For the most reliable Sub and head-lock, stand far enough back that knees, ankles, and the head are all visible.
- Open only the `.toe` that sits in the project folder next to `assets/`.





![](../Images/labels_top.png)

![](../Images/program_out_labels_off.png)

![](../Images/program_out_labels_on.png)





