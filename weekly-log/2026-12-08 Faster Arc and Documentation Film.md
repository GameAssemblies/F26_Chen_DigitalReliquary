# Ritual Engine — weekly log, 1–8 December 2026

## Weekly Progress — December 2026
**Session period:** December 1 (evening) – December 8, 2026  
**Project:** Ritual Engine  
**Final version:** `Ritual_Engine_MediaPipe_11Control_2026-11-11.45_Grok.toe` (saved December 1, 10:30 PM ET)

The last stretch has two sides. The piece got faster: a single control now sets how quickly the arc reaches its peak. And the project was prepared for presentation: wording for the documentation film, a credits card, and the whole project pushed to GitHub.

## Highlights

- **Arc Speed**: a new control on `/project1/ritual_engine`. At the default of 1.4, the time to the peak with a performer in frame dropped from **60.9 s to 45.3 s** (about 26% sooner). Saved as `.45`.
- **Documentation film text**: three on-screen lines (beginning, middle, end) that explain the mechanics without narration, then tied to the idea of raving as a religion, using Graham St John's *Rave Culture and Religion*.
- **Credits card** for the film.
- **The project is on GitHub** in a `ritual-engine/` folder of the `F26_Chen_DigitalReliquary` repository (December 8, 12:08 AM ET).

## The faster arc

The arc was progressing too slowly for a short performance. The Arc Speed control speeds it up without touching anything that has to stay musical.

- **Where:** `/project1/ritual_engine`, Ritual page, **Arc Speed** (`Arcspeed`). Default 1.4, range 0.25–4.0. It takes effect in about half a second, and the stems do not restart.
- **How it works:** when `mediapipe_control/engine` loads `arc_rules` and `arc_settings`, it divides these times by Arc Speed: the arrival and texture-to-choir dwells, the choir stagger, the solo presence and sway holds, the engagement hold and smoothing, the minimum session time before the peak, the head-lock length, and every stem's `hold_s`. The tables themselves still hold the speed-1.0 values.
- **What does not change:** fades, thresholds, beat and bar quantization, off-holds, decay delays and stem playback. The stems stay sample-synced; only gains move.

| Arc Speed | Time to peak (correct participation) |
|---|---|
| 1.0 | about 60.9 s (previous timing) |
| **1.4 (default)** | **about 45.3 s, 26% sooner** |
| 1.5 | about 43.5 s (29% sooner) |
| 1.67 | about 40 s (34% sooner) |

The saving is a little smaller than the raw 1/1.4 (29%) because bar and beat quantization is unchanged.

Saved as `.45`. TouchDesigner skipped `.44` when it saved, so no file has that number. `.43` was not modified. Control Mode stayed on mediapipe, and the camera app kept running through the change. This answers the "decide on ritual length" item from the November 11 log: the piece is now quicker, and Arc Speed 1.0 brings back the earlier pacing.

![](../Images/perform_view_idle.png)

*The Perform view with the ring dormant. This capture is from December 1, before the Arc Speed change.*

## Documentation film: on-screen text

The film combines four kinds of footage: the TouchDesigner screen, people dancing in front of the screen, the MediaPipe camera view, and the diagram. The suggestion was that no narration is needed. The ring already shows what to do ("ARRIVE, AND STAY", "OPEN YOUR ARMS"), so short on-screen lines at three moments are enough, each held for 4–5 seconds. They reuse the Plate I wording so the film and the diagram sound like one piece, and call the camera **the Witness**.

Version tied to raving as a religion:

- **Beginning** (over the empty screen or the first dancer; works over the MediaPipe footage):
  > On a rave floor, the sacred is not believed. It is danced.  
  > Eleven voices sleep until the body earns them. The Witness reads the body, and every gesture held long enough wakes a voice, on the beat.
- **Middle, building to the peak** (as the diagram appears, so viewers can match A–K and I–IV):
  > The voices wake in order, from A to K, across four thresholds: Arrival, Gathering, Pulse, Peak.  
  > Each body that joins brings the room closer to communion.
- **End** (as people leave and the sound thins out):
  > Leave, and they return to silence, last to first.  
  > The rite ends, but the communion was real while the bodies were there.

### Link to *Rave Culture and Religion*

The lines borrow three ideas from Graham St John's edited book, read from the introduction and the chapter outline:

- **Communion and connectedness:** the rave as a place where people feel joined, which Victor Turner called "communitas". The peak is already labelled "Full communion".
- **The spirit through the body:** the introduction describes house music as keeping "that yearning we all have to celebrate the spirit through the body". That is the Body in the diagram.
- **A rite of passage made together:** in Morgan Gerard's chapter, a DJ set can replay the phases of a rite of passage through the interaction between DJ and dancers. The four thresholds work the same way, except the dancers steer them with their bodies.

![](../Images/plate_I_v3b.png)

*Plate I (v3b), the diagram used in the film.*

## Credits card

```
CREDITS

Ritual Engine, sound composition & interactive audiovisual design — Reto Chen
TouchDesigner particle tutorial — PJ Creations
Dancers — Kira Cui, Jimmy Chen, Swar Sahgal
```

"Interactive audiovisual design" replaced "audio-visual sync" as the wording for the technical role, because it says the system responds to the dancers' bodies.

## Project pushed to GitHub

On December 8 the project was added to the repository under `ritual-engine/` (about 97 MB), leaving the existing notes where they were. It contains the `.45` project file, `README.md`, `docs/`, the MediaPipe app and the 11 stem WAVs. It leaves out the recording (about 14 GB), the old `.toe` versions, the original `FINAL` file and the app's Python environment. The repository is public, so the stems and docs are public too. The weekly logs were renamed to date-and-title format the same day.

## State at the end of the period

- Latest project version: `.45`. Control Mode: mediapipe. Arc Speed: 1.4.
- The 45.3 s figure is the time for a correct run of the arc. A full performance with several dancers at the new pacing is not documented here.

## Next steps

- Add an HSV saturation control after the RGB delay if the rainbow fringing should be toned down.
- Group rehearsal: Choir Bass and Choir Base have only been proven on the solo fallback.
- Copy the v3b plate into the project's `docs/diagram/` folder.
