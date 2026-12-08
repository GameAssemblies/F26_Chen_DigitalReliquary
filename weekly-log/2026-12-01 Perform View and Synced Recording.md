# Ritual Engine — weekly log, 1 December 2026

## Weekly Progress — December 2026
**Session period:** December 1, 2026  
**Project:** Ritual Engine  
**Open files:** `.38` at the start; `.39`, `.40`, `.41`, `.42` and `.43` saved through the afternoon  
**Folder:** `Documents/Codex/2026-11-11/Ritual_Engine_MediaPipe_11Control/`

One long working session turned the project from something that runs into something that can be performed and recorded. The network was tidied, a 2:1 frame was added for the film, and a Perform window with one-key synced recording was built. MediaPipe was tested and relaunched along the way.

Constraints that held all session: the audio transport was never touched (the 11 stems stay sample-synced, gains only), the legacy path was kept, the fades were kept, nothing runs as a per-frame or per-second subprocess, and the November 1 `FINAL` file was not modified.

## Highlights

- **/project1 reorganized** into the five numbered groups plus a new Ritual Ring row. Layout only: 82 signal operators and 79 connections, unchanged. Saved as `.39` (4:49 PM ET).
- **2:1 export frame** (2048×1024) for the documentation film, with the ring kept circular. Saved as `.40`, then corrected in `.41`.
- **Synced recording** in the Perform window: **Shift+R** starts and stops it. ProRes 422 HQ, 2048×1024 at 60 fps, with the stereo mix recorded into the same file.
- **Full-screen Perform** on the 4K display, letterboxed so the 2:1 frame is never stretched.
- **Shift+R fix** (`.42`/`.43`) so the record key works.
- **MediaPipe** tested and relaunched through Terminal when it dropped out.

## 1. /project1 organized

The network view of `/project1` had grown messy: the `nan_guard` helper tables overlapped the particle chain, and the Ritual Ring nodes sat on top of other rows. Only node positions were changed, plus two new annotation boxes:

- **RITUAL RING / CONSTELLATION** is a new row for `ritual_ring`, `ritual_particle_fit` and `ritual_ring_mix`, between the particle field and the render and trails rows.
- **TDMCP / MCP WEBSERVER** is a header beside START HERE / RITUAL ENGINE.
- The existing 01–05 guide bars were kept. The render, trails and colour rows moved down to make room.
- `nan_guard`'s docked tables now sit beside their host.

Nothing was deleted, and no connection, parameter or expression was changed.

![](../Images/project1_layout_before.png)

*Before: 89 nodes (82 signal operators and 7 annotation bars), 79 connections. Ritual Ring nodes overlap other rows.*

![](../Images/project1_layout_after.png)

*After: 91 nodes (82 signal operators and 9 annotations), the same 79 connections.*

### Two quick answers from the session

- **Stem captions** (the names under each light): select `/project1/ritual_ring` and toggle **Stem Labels**. Label Size and Label Offset sit next to it.
- **The rainbow / RGB-fringe effect** comes from the RGB delay after the bloom (`rgbaDelay1` follows `bloom1`). That is where a saturation control would go. It has not been added yet; an HSV saturation control was offered.

## 2. A 2:1 Perform and export frame

`/project1/export_2to1` is a Transform TOP after `transform1`, 2048×1024. `moviefileout1` now reads it, and the Perform window shows it. The HUD output and `program_out` (still 1920×1080) were not changed.

The first version (`.40`) stretched the 16:9 picture to 2:1. Fill Viewer only affects the viewer, not the pixels. In `.41` it uses **Scale Y 1.125** for a true centred crop, so the ring is a circle and all 11 stem labels stay in frame.

![](../Images/perform_2to1_labels.png)

*The corrected 2:1 frame with stem labels on.*

## 3. Perform view, full screen and recording

- **Perform window:** `/perform` shows `perform_fit`, a 3840×2160 letterbox of the 2:1 frame. It fills display 0 (the 4K HDMI display) with borders off.
- **Entering Perform:** on this Mac **F1** controls screen brightness, so use **fn+F1** or the **Perform** button in the editor's top bar.
- **Record:** in Perform, **Shift+R** starts recording and **Shift+R** again stops it. A red dot at the top right shows while recording. It is in the Perform window only, not in the recorded file.
- **File:** `recordings/ritual_session.mov` in the project folder. Unique Suffix is on, so new takes get numbered suffixes instead of overwriting.
- **Format:** Apple ProRes (written as 422 HQ, 10-bit), 2048×1024 at 60 fps, with 24-bit 48 kHz stereo PCM audio taken from `ritual_engine/audio/track_mix`. Video and audio go into the same file from the same TouchDesigner movie-out node. It is about 2.4 GB per minute.
- **Tests:** recordings of 6.25 s and 3.70 s had matching video and audio durations. Frame rate stayed at 58–60 fps while recording, with a dip of about a second when Record first turned on.
- **Always stop recording before quitting TouchDesigner.** Otherwise the .mov is unfinished.
- New nodes in `/project1`: `rec_key`, `rec_key_exec`, `rec_dot`, `rec_dot_gate`, `perform_view`, `perform_fit`.

![](../Images/perform_fullscreen_4k.png)

*The Perform window on the 4K display, with the 2:1 frame letterboxed.*

![](../Images/perform_recording_dot.png)

*While recording: the red dot at the top right.*

### Shift+R fix

Shift+R did nothing at first. The key node `rec_key` now outputs the channel `kr`, and `rec_key_exec` matches that channel. Saved as `.42` at 5:48 PM ET, followed by `.43`. TouchDesigner's `project.save()` raises the version number on every save, which is why numbers sometimes skip.

## 4. MediaPipe test and relaunch

MediaPipe was started (its debug window ran at about 30 fps), its path into TouchDesigner was checked, and the audio output chain was traced: `track_mix` (gain 0.75) → `track_audio_out` on the MacBook Pro speakers at 48 kHz stereo.

The camera app dropped out during the evening and was relaunched. The cause of the exits was not found. What is known:

- Launching it the way the engine expects keeps Terminal's camera permission: switch **Controlmode** away from mediapipe and back, or run it by hand:

  ```bash
  cd ~/Documents/Codex/2026-11-11/Ritual_Engine_MediaPipe_11Control/mediapipe_app
  .venv/bin/python app.py
  ```

- The Terminal window must stay open, and only one copy should run, or two copies fight over the camera.
- Pressing **Q** in the debug window, or closing it, quits the app. Ctrl+C in Terminal also quits it.
- By design, in mediapipe mode every stem gain starts at 0, and the sound only comes up after the Witness has seen a person for about 2 seconds.

## Files and versions

| Version | What changed |
|---|---|
| `.38` | Starting point (November 11 state) |
| `.39` | /project1 layout organized |
| `.40` | 2:1 export frame (stretched) |
| `.41` | Synced recording, full-screen Perform, 2:1 crop fix |
| `.42`, `.43` | Shift+R record key fixed |

The README DATs (`/project1/ritual_engine/README`, `mediapipe_control/README`) and `README.md` were updated after each change.

## Next steps

- Make the pacing faster. The arc took about a minute of correct participation to reach the peak (see the next log).
- Add a saturation control after the RGB delay if the rainbow fringing should be toned down.
