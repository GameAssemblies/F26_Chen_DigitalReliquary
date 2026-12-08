# Ritual performance arc — v.26, 2026-11-11

This supersedes the independent 1:1 MediaPipe gates in v.25. LEGACY_STAGE runtime and vision code are preserved; its stem expressions still play all eleven files. The audio files continue playing sample-synchronously: no restart, pause, re-cue or speed adjustment was made. Only gains change through track_controls -> stem_triggers -> stem_triggers_smooth (existing .08s Lag) -> volume. Per-stem gain ramps are now intentionally longer.

## I Arrival
A real tracked pose (pose_count >= 1 plus presence) sustained 2 seconds unlocks Atmosphere on the next bar. Empty room is silent, not a stillness trigger. After Atmosphere activates, a minimum 75-second dwell must elapse before any further layer can unlock. Texture then needs 10 seconds of gentle hip locomotion in the .06-.35 band; frantic movement fails its upper bound. Nothing shortens this dwell by waving.

## II Gathering
Choirs cannot unlock until Texture has been active 30 seconds. Each needs its own held metric; committed choir entries are staggered by at least eight beats (two bars). Choir Bass: >=2 actual tracked poses for 8 seconds. Choir Base: group_closeness >=.60 for 8 seconds. Choir Pad: arm_span >=.65 for 4 seconds.

Solo fallback is ON by default (arc_settings/solo_fallback). One visitor can earn Choir Bass after >=120 seconds continuously present, then the same 8-second hold; Choir Base instead requires steady slow lateral sway >=.68 held for 16 seconds. Choir Pad still requires open arms. Set fallback 0 for a strictly collective performance. Person_count remains the original normalized channel; the gates correctly use integer pose_count instead.

## III Pulse
At least two choirs must be active. Kick requires periodic torso movement with rhythm score >=.68 and moderate torso_speed .10-.75 for 10 seconds, not a spike. Sub then requires leg_speed .16-.85 with leg_periodicity >=.65 for 8 seconds. Melodic Bass has its own distinct metric: body_proximity >=.65 held 12 seconds after Kick (approach the camera rather than triggering another movement-speed stem). Hats require sustained right-hand speed >=.35 for 2 seconds after Kick. Bell requires the left wrist above its shoulder for .8 seconds after Kick; the original upward-event OSC channel is retained but the gate uses left_hand_held, so a single noisy spike is insufficient.

## IV Peak
Grime Lead requires >=8 other active stems, >=210 seconds of continuous session time, engagement >=.65 held 40 seconds after Kick, then head_beat_lock >=.72 with head_nod_energy >=.12 sustained for 16 beats (~6.96 seconds). Engagement is a smoothed weighted combination of torso rhythm (.45), head beat lock (.30), and leg periodicity (.25), with an 8-second time constant. Head motion is nose relative to shoulders, not whole-body translation. Autocorrelation checks periods at 138 BPM, half or double, within +/-18 percent; the motion must have measurable amplitude. This measures period lock rather than absolute musical phase, so early/late but rhythmically consistent nodding qualifies. Peak releases after engagement has been low for eight bars (32 beats, ~13.91 seconds).

## Retention and graceful decay
Off-hold times prevent transient gesture changes from flickering the music. All switches are still beat/bar quantized. When presence is lost, a 1.5-second grace is followed by reverse-order peel-away; stale OSC is detected after 1 second and starts this decay without waiting for fresh tracking. Lead goes first, then Bell/Hats/Melodic/Sub/Kick, choirs, Texture, Atmosphere last. Stems have 8-16 second fade-outs; a completely empty room settles to zero gain in about 45 seconds after loss. The session resets only after silence. Re-entry during the grace/decay may resume the current arc rather than hard-restarting it.

## Editable tables
/project1/ritual_engine/mediapipe_control/arc_rules is the per-stem authority. arc_settings contains dwell, solo, gate counts, engagement, dropout, stale and peak timings. The old calibration table is kept as v.25 reference, but no longer gates MediaPipe audio. Edit table values, not the audio transports. Settings are reloaded twice per second without clearing current progress. Do not rename/remove the eleven stem rows. Detector thresholds/scales are in mediapipe_app/config.json/ritual_features; restart the camera app after changing those, and keep its bpm consistent with the musical tables.

| stem | feature | stage | threshold | hold_s | off_hold_s | quant_beats | fade_in_s | fade_out_s | decay_delay_s |
|---|---|---|---|---|---|---|---|---|---|
| RE_11_Atmosphere | presence | 1 | 0.5 | 2 | 0 | 4 | 8 | 16 | 28 |
| RE_10_Texture | locomotion | 1 | 0.06 | 10 | 60 | 4 | 6 | 12 | 24 |
| RE_07_Choir_Bass | pose_count | 2 | 2 | 8 | 45 | 8 | 8 | 12 | 20 |
| RE_09_Choir_Base | group_closeness | 2 | 0.6 | 8 | 45 | 8 | 8 | 12 | 18 |
| RE_08_Choir_Pad | arm_span | 2 | 0.65 | 4 | 45 | 8 | 8 | 12 | 16 |
| RE_01_Kick | torso_rhythm | 3 | 0.68 | 10 | 18 | 4 | 4 | 10 | 12 |
| RE_02_Sub | leg_speed | 3 | 0.16 | 8 | 18 | 4 | 6 | 12 | 10 |
| RE_06_Melodic_Bass | body_proximity | 3 | 0.65 | 12 | 24 | 4 | 6 | 12 | 8 |
| RE_03_Hats | right_hand_speed | 3 | 0.35 | 2 | 12 | 1 | 2 | 8 | 6 |
| RE_04_Bell | left_hand_held | 3 | 0.5 | 0.8 | 12 | 0.5 | 2 | 8 | 4 |
| RE_05_Grime_Lead | head_beat_lock | 4 | 0.72 | 6.956521739130435 | 13.91304347826087 | 4 | 8 | 14 | 0 |

## Feature app
app.py is backed up as mediapipe_app/app.py.bak_2026-11-11; config.json also has a dated backup. The existing 11 OSC features and diagnostic addresses remain. Added /ritual/locomotion (hip displacement/shoulder size), leg_speed (knee/ankle movement relative to hips), leg_periodicity, torso_rhythm, sway_steadiness, head_nod_energy, head_beat_lock, left_hand_held. All eight new channels were observed in osc_in after stopping/relaunching only the external camera app through engine.stop_app()/launch_app(). No audio app or file transport was restarted. Nearest-hip pose association and confidence checks reject identity jumps; lower-body features need visible knees/ankles. No subprocess was added to the frame or second callbacks. App liveness still uses os.kill(pid,0).

## Progress signals and constellation
stem_progress exposes 33 channels: eleven named RE_* for 0-1 unlock progress, eleven active_RE_* committed switches, eleven gain_RE_* smoothly changing gains. arc_status exposes stage (0 empty/1 Arrival/2 Gathering/3 Pulse/4 Peak), engagement, engaged_s, session_s, stale, solo_fallback. The main art is not a linear progress HUD. Diagnostic HUD remains at ritual_engine/hud/final_out, with updated metric names.

/project1/ritual_ring contains constellation (GPU GLSL), ring_pixel, palette (same ramp5_keys), stem_layout and out1. Eleven equal positions encircle the field. Semantic spatial grouping follows the sketch: Kick/Sub at the bottom, Texture/Bell on the right, choirs on the left. This deliberately prioritizes spatial grouping over a literal clockwise timeline. Dormant embers shimmer dimly, pending progress brightens a corona, and active nodes illuminate; active neighbors around the ring are joined into a closed constellation. Thus three active nodes make a triangle; eleven make a luminous polygon. Gleams travel along bonds using audio_sync beat_phase plus runtime beat count. The original RGB delay produces spectral fringes, with existing bloom, feedback and grain.

Composition: render1 -> ritual_particle_fit -> ritual_ring_mix -> feedback2/add2 -> original RGB delay/feedback/bloom -> transform1 -> program_out. No position feedback or NaN-guard shader is bypassed. program_out is art-only 1920x1080 with no HUD canvas crop. The central particle fit is .64, leaving room for the circle. Preview on ritual_ring is VISUAL ONLY; it never forces audio gains and is OFF in the saved project. It briefly illustrated four active nodes for the screenshot.

### Reversible performance profile
The new ring shader runs at 960x540 and is inexpensive. The original full-resolution 2048 particle grid plus 1920x1080 post chain measured ~40 fps; a temporary 960 post chain measured ~48-54 fps. To keep the live installation near 60, ritual_ring exposes Particlegrid=1536 (2.36M particles vs original 4.19M), Postwidth=1280 and Postheight=720, with uncropped 1920x1080 program output. Restore 2048/1920/1080 on those three controls for original fidelity, at a frame-rate cost. Particle style, ramps, trails, bloom, and NaN guard remain the same. See docs/ritual_performance.json for actual Perform CHOP fps samples (not the target project.cookRate). Captures, shader compilation or code edits can cause transient dips; settled samples were approximately 57-61 fps.

## Safe reproducible verification
arc_core.RitualArc.step(now, values, live, beatpos) accepts a synthetic clock and never calls TD or audio. The production engine also has CLOCK/SIM_VALUES hooks, both None live; don't activate them for offline tests. arc_test DAT documents the offline runner and exports current tables/core without changing live state. Tests were executed OUTSIDE TouchDesigner to avoid blocking the audio/render thread:

    python3 docs/test_arc.py
    mediapipe_app/.venv/bin/python docs/test_motion.py

No simulated audio was heard and no audio file was re-cued. Correct synthetic engagement and solo fallback both activated all eleven in 217.4 seconds (3:37.4), including bar quantization. Activation times:

- RE_11_Atmosphere: 3.50 seconds
- RE_10_Texture: 88.70 seconds
- RE_08_Choir_Pad: 125.25 seconds
- RE_07_Choir_Bass: 132.20 seconds
- RE_09_Choir_Base: 135.70 seconds
- RE_01_Kick: 142.65 seconds
- RE_04_Bell: 143.50 seconds
- RE_03_Hats: 144.80 seconds
- RE_02_Sub: 151.35 seconds
- RE_06_Melodic_Bass: 154.80 seconds
- RE_05_Grime_Lead: 217.40 seconds

Ten minutes of seeded random feature flailing activated only Atmosphere, never Texture or the peak. Ten minutes with head lock missing activated at most ten stems and never Lead. Solo fallback OFF limited a single visitor to at most three stems. Empty-room test kept every gain at zero. Absence and stale OSC tests peeled layers in reverse order and reached complete silence. These are deterministic tests, not a guarantee that every real-world movement/camera arrangement has been calibrated.

Landmark-level 30-second synthetic tests exercised the actual app.py feature detector: rhythmic head-nod lock mean 0.995 versus random-flailing mean 0.199 (maximum 0.525, below the .72 threshold). High flailing energy alone therefore does not count as rhythmic engagement.

## Human validation / tuning still needed
No visitor was visible during final installation, so physical gait, head-nod amplitudes, camera framing, and group occlusion still need a live rehearsal. Start with full body in frame for Sub; keep head/shoulders and both wrists visible. Tune locomotion/leg/head scales in config.json rather than lowering the ritual dwell first. Choir and texture off-holds are deliberately forgiving but not permanently latched; maintain a little qualifying participation to retain them. The first full track should take several minutes even for someone who knows every gesture. Existing MIDI-device and TDMCP font warnings are unrelated; no new errors remained.

![Ritual constellation, visual-only four-node preview](ritual_constellation_preview.png)

Final measured performance: 20 actual Perform CHOP samples averaged 58.1 fps (minimum 29 including a capture warm-up dip, maximum 60); after the first sample, average 59.6 fps, range 58-60. Ring shader mean GPU time 0.032 ms.
