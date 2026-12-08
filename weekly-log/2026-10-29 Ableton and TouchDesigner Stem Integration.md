# Ritual Engine: Ableton MCP and TouchDesigner Integration

**Session period:** October 23–29, 2026  
**Project:** Ritual Engine  
**Purpose:** Build an interactive audio system in which TouchDesigner controls synchronized stems produced in Ableton Live.

![](../Images/Screenshot%202026-11-04%20at%2010.57.40%20AM.png)
## Project summary

This session established a working pipeline between Ableton Live and TouchDesigner. We used the Ableton MCP connection to inspect and work with the open Live Set, developed the musical material as separate tracks, rendered synchronized stems, and replaced the earlier four-loop TouchDesigner audio system with individually addressable stem players.

The completed TouchDesigner implementation currently contains **11 stems**. The request refers to 10 tracks; the implemented set has ten principal musical layers plus `RE-11-ATMOSPHERE`. If the final installation must contain exactly ten tracks, the atmosphere layer can remain an auxiliary environmental layer or be removed after artistic review.

## Tools and connections

### Ableton Live MCP

The Ableton MCP bridge allowed the session to inspect the open Live Set and confirm its transport and track configuration.

- Host: `127.0.0.1`
- Port: `9877`
- Ableton Live: `12.4.7`
- Bridge: `1.8.1`
- Project tempo: `138 BPM`
- Source Live Set: `/Users/retochen/Desktop/1027_TrackTest Project/1101_StemsRegulated.als`

The Ableton portion of the session included:

- Understanding Session View and Arrangement View
- Launching, looping, recording, duplicating and quantizing clips
- Editing MIDI pitches and melodic patterns
- Replacing instruments and samples while retaining MIDI timing
- Developing kick, sub, percussion, lead, melodic bass, choir, texture and atmosphere layers
- Troubleshooting monitoring and headphone output
- Rendering all musical layers as synchronized stems

### TouchDesigner MCP

TouchDesigner was inspected and modified through the TouchDesigner MCP server.

- Host: `127.0.0.1`
- Port: `9981`
- TouchDesigner: `099.2025.32280`
- API server: `1.6.0`
- MCP server: `2.2.0`
- Main component: `/project1/ritual_engine`

The MCP connection was used to inspect the project hierarchy, read and update runtime logic, create operators, connect the audio network, set parameters, test stages, scan for errors and save a new project copy.

## Ableton stem set

The open Ableton project contained these 11 tracks:

1. `RE-01-Kick`
2. `RE-02-Sub`
3. `RE-03-Hats`
4. `RE-04-BELL`
5. `RE-05-GRIME-LEAD`
6. `RE-06-MELODIC-BASE`
7. `RE-07-CHOIR-BASS`
8. `RE-08-CHOIR-PAD`
9. `RE-09-CHOIR-BASE`
10. `RE-10-TEXTURE`
11. `RE-11-ATMOSPHERE`

### Export settings

All tracks were exported with the same start point, duration and audio format so that TouchDesigner could play them in sample-accurate synchronization.

- Rendered tracks: `All Individual Tracks`
- Start: `1.1.1`
- Duration: `8 bars`
- Tempo: `138 BPM`
- Include Return and Main Effects: enabled
- Render as Loop: enabled
- Sample rate: `48 kHz`
- Bit depth: `24-bit`
- Format: stereo WAV
- Analysis files: disabled
- Export prefix: `Ritual_Engine_138BPM_8bar`
- Export directory: `/Users/retochen/Documents/Codex/2026-11-01/Ritual_Engine_Ableton_Integration/assets/ableton_stems`

All 11 exported files were verified as non-silent stereo WAV files. Each file contains `667,827` frames at `48,000 Hz`, giving a duration of approximately `13.913063 seconds`.

## Original TouchDesigner audio system

The original project used four Audio File In CHOPs:

- `loop_bass`
- `loop_kick_hats`
- `loop_pressure`
- `loop_stab`

The project ran at `124 BPM` and used a four-stage cumulative structure. Camera motion was reduced to a combined charge value that selected a desired stage. The stage change was committed at a beat boundary.

The original processing path was approximately:

```text
camera
  -> raw motion
  -> energy
  -> smoothed movement and rhythm
  -> charge
  -> desired_stage
  -> active_stage on a beat boundary
  -> audio layers
```

The original charge ranges were:

| Stage | Charge range |
|---|---:|
| 0 | 0.00–0.40 |
| 1 | 0.40–1.25 |
| 2 | 1.25–2.55 |
| 3 | 2.55–3.40 |

## New TouchDesigner stem system

The four legacy audio players were replaced by 11 Audio File In CHOPs:

- `stem_01_kick`
- `stem_02_sub`
- `stem_03_hats`
- `stem_04_bell`
- `stem_05_grime_lead`
- `stem_06_melodic_bass`
- `stem_07_choir_bass`
- `stem_08_choir_pad`
- `stem_09_choir_base`
- `stem_10_texture`
- `stem_11_atmosphere`

Each player has a matching Info CHOP. All stem players connect to:

```text
/project1/ritual_engine/audio/track_mix
```

The stem control operator is:

```text
/project1/ritual_engine/audio/stem_triggers
```

It exposes one explicit channel per audio layer:

- `RE_01_Kick`
- `RE_02_Sub`
- `RE_03_Hats`
- `RE_04_Bell`
- `RE_05_Grime_Lead`
- `RE_06_Melodic_Bass`
- `RE_07_Choir_Bass`
- `RE_08_Choir_Pad`
- `RE_09_Choir_Base`
- `RE_10_Texture`
- `RE_11_Atmosphere`

Each Audio File In CHOP's volume is the product of its mix gain and its trigger channel. This makes every layer explicitly addressable, even though the current proof of concept still derives those channels from four cumulative stages.

### Stage-to-stem mapping

| Stage | Ritual state | Newly introduced stems | Cumulative active stems |
|---|---|---|---|
| 0 | Arrival | Kick, Sub | 2 |
| 1 | Gathering | Hats, Bell, Melodic Bass | 5 |
| 2 | Synchronization | Grime Lead, Choir Bass, Texture | 8 |
| 3 | Threshold | Choir Pad, Choir Base, Atmosphere | 11 |

### Initial mix gains

| Stem | Gain |
|---|---:|
| Kick | 0.78 |
| Sub | 0.85 |
| Hats | 1.30 |
| Bell | 0.65 |
| Grime Lead | 0.85 |
| Melodic Bass | 0.70 |
| Choir Bass | 0.65 |
| Choir Pad | 0.55 |
| Choir Base | 0.55 |
| Texture | 0.60 |
| Atmosphere | 0.55 |

## Runtime changes

The TouchDesigner runtime was updated to:

- Register all 11 stem files
- Change the project tempo from `124` to `138 BPM`
- Set the loop duration to `667827 / 48000` seconds
- Accept matching 48 kHz stem files during validation
- Use `stem_01_kick_info` as the master playback clock
- Use a beat index limit of `31` for the eight-bar loop
- Update the layer-group labels and HUD stage captions
- Set the BPM channel in `/project1/ritual_engine/audio/audio_sync` to `138`
- Remove the four obsolete audio players and their Info CHOPs

## Validation performed

The completed integration was checked for:

- 11 inputs connected to `track_mix`
- 11 named trigger channels
- Successful file validation for every stem
- Identical playback positions across all players
- Sample-position spread of zero during synchronization testing
- Correct cumulative volumes at stages 0, 1, 2 and 3
- Working camera input
- No runtime errors
- Zero errors and zero warnings in the final project scan
- Correct HUD output and updated stage captions

## Saved deliverable

The original TouchDesigner project was preserved. The completed dated copy is:

```text
/Users/retochen/Documents/Codex/2026-11-01/Ritual_Engine_Ableton_Integration/Ritual_Engine_Ableton_11Stem_2026-11-01_COMPLETE.1.toe
```

Intermediate saves and TouchDesigner auto-incremented backups remain in the same project directory. The file ending in `_COMPLETE.1.toe` is the final validated build from this session.

## Present interaction model

The current proof of concept uses these live data nodes:

- `/project1/ritual_engine/vision/motion_metrics`
- `/project1/ritual_engine/vision/ritual_controls`
- `/project1/ritual_engine/audio/audio_sync`
- `/project1/ritual_engine/audio/stem_triggers`

Camera movement contributes to movement and rhythm measurements. These contribute to a combined charge value. Charge selects `desired_stage`, and `active_stage` changes on a musical beat. The active stage then enables a cumulative group of synchronized stems.

This structure proves that camera-derived interaction can control a musically synchronized multitrack composition, but it does not yet provide eleven independent sensor relationships.

## Proposed next phase: 11 independent controls

The next version should replace the single charge ladder with an eleven-channel feature vector. A proposed mapping is:

| Stem | Proposed interaction data |
|---|---|
| Kick | Person presence or occupancy |
| Sub | Distance from camera |
| Hats | Hand or limb speed |
| Bell | Upward-hand gesture event |
| Grime Lead | Horizontal body position |
| Melodic Bass | Torso movement |
| Choir Bass | Number of participants |
| Choir Pad | Arm span or body expansion |
| Choir Base | Group proximity |
| Texture | Motion irregularity |
| Atmosphere | Sustained stillness |

Each channel should include:

1. A raw physical measurement
2. Independent normalization to `0–1`
3. Attack and release smoothing
4. Separate activation and deactivation thresholds
5. Minimum-duration qualification
6. A cooldown for discrete gestures
7. Tracking confidence and lost-tracking behavior
8. Musical quantization before changing Ableton or stem playback state

## Recommended sensing technology

The MacBook camera can enter TouchDesigner through a Video Device In TOP. Body features can be extracted with MediaPipe Pose Landmarker in a separate Python process and sent to TouchDesigner through OSC.

```text
MacBook or USB camera
  -> MediaPipe Pose Landmarker
  -> OSC
  -> OSC In CHOP
  -> normalization, filtering and logic
  -> 11 independent control channels
  -> stem triggers and mix parameters
```

An additional overhead or side camera could provide room position, trajectories, group distance and occupancy zones. Microphone analysis, MIDI controllers, phones transmitting motion sensors over OSC, pressure sensors or depth cameras can provide additional independent inputs.

## Requirements for a rigorous installation version

- A calibration screen for physical and normalized ranges
- Live displays for all 11 raw and processed channels
- Independent thresholds and timing parameters
- Confidence values for tracked people and gestures
- Beat- or bar-quantized musical actions
- Timestamped logging of inputs, decisions and resulting audio states
- Recorded test scenarios for repeatable evaluation
- Measurement of latency, false triggers and missed triggers
- Correlation analysis to confirm that the control channels are meaningfully distinct
- A manual rehearsal mode for forcing every stem on and off
- Graceful behavior when a camera or sensor disconnects

The four ritual stages can remain as compositional constraints while individual tracks respond independently inside the eligible stages. This preserves the ritual progression while making each sound layer legible as an interaction response.

