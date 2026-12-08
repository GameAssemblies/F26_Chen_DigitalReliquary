# Ritual Engine — weekly log, 12–30 November 2026

## Weekly Progress — November 2026
**Session period:** November 12–30, 2026  
**Project:** Ritual Engine  
**Open file:** `Ritual_Engine_MediaPipe_11Control_2026-11-11.38_Grok.toe` (last saved November 12, 4:22 PM ET)

This stretch of the project was about language and documentation, not new TouchDesigner changes. No new `.toe` version was saved between `.38` on November 12 and `.39` on December 1. The work went into explaining the system so that people who have never seen it can read it: a circular diagram of how the pipeline works, shared names for its parts, and a printed-style plate for the documentation.

## Highlights

- **A circular pipeline diagram** of the whole engine: the Body at the centre, the Witness (the camera) reading it, four thresholds around them, eleven voices on the outer ring, and four steps going round the outside.
- **Shared names.** The camera is **the Witness**. The person who moves is **the Body**. The eleven stems are **voices**. These names are used in the diagram and in the documentation text from here on.
- **Plate I, "The Ritual Engine"**: a one-page diagram labelled *Fig. I. The Body, the Witness, and the Eleven Voices.* The first full version (v3) is dated November 21.
- **A fact check of the stem instructions** against the arc rules, which led to two label changes in the revised plate (v3b).

## The circular diagram

The first diagram turns the pipeline into a circle you can read from the centre outward.

- **Centre:** THE BODY ("you move") and THE WITNESS ("the camera reads your gestures").
- **Four thresholds:** I Arrival ("The room learns you are here"), II Gathering ("Others are called in"), III Pulse ("The heartbeat begins"), IV Peak ("Full communion").
- **Eleven voices** sit on the ring, each with a short instruction under its name. They are coloured by threshold and joined in order.
- **Four steps** run around the outside: 1. The body offers a gesture. 2. The rite judges if it is held long enough. 3. A voice awakens, on the beat. 4. Light answers: a star is lit in the circle.
- **Footer:** "Eleven voices sleep until the body earns them. Leave, and they return to silence, last to first."

![](../Images/ritual_engine_circle_diagram.png)

*The circular diagram of the Ritual Engine.*

The four steps match what the arc already does: a gesture is measured, a hold time decides whether it counts, the stem commits on the beat or bar, and the ring shows it as a lit node. When people leave, the stems peel away in reverse order, which is the "last to first" in the footer.

## Plate I

The circle was then redrawn as **Plate I**, a single plate in a cream-paper, line-drawing style. The Witness is a sphere at the centre, the four thresholds are labelled orbits around it, and each voice is a lettered point on the orbit, **A to K** in the order the voices wake:

| Letter | Voice | Instruction on the plate (v3b) |
|---|---|---|
| A | Atmosphere | Arrive, and stay |
| B | Texture | Walk gently |
| C | Choir Bass | Bring another body |
| D | Choir Base | Draw close together |
| E | Choir Pad | Open your arms |
| F | Kick | Sway in rhythm |
| G | Sub | Step in rhythm |
| H | Melodic Bass | Come closer to the camera |
| I | Hats | Quick right hand |
| J | Bell | Raise the left hand |
| K | Grime Lead | Nod with the pulse |

The plate also carries the four steps, a small I–IV bar mark for the thresholds, the line "A → K the voices wake in order, K → A they fall silent in reverse", and the plate number `2611RE11S` ("Ritual Engine · MediaPipe").

![](../Images/plate_I_v3.png)

*Plate I, v3 (November 21).*

### Label fact check

The instructions on the plate were checked against the live arc rules from the November 11 log, so that each one describes what the system really measures. Two labels were reworded:

- **Kick (F):** "Sway to the beat" became **"Sway in rhythm"**. Kick's trigger is a periodic torso bounce or rock (`torso_rhythm`).
- **Melodic Bass (H):** "Come closer" became **"Come closer to the camera"**, because the trigger is `body_proximity`, how close the body is to the camera.

The revised plate is **v3b**.

![](../Images/plate_I_v3b.png)

*Plate I, v3b, with the two revised labels.*

## State of the project at the end of the period

- Project file: still `.38`. The original `Ritual_Engine_Ableton_11Stem_FINAL_2026-11-01.toe` was not touched.
- The arc, the ring and the stem labels are exactly as documented on November 11.
- The v3b plate files (PDF, SVG, PNG) have not been copied into the project's `docs/diagram/` folder yet. That folder still holds v3.

## Next steps

- Use Plate I and the Witness/Body/voices language in the documentation film.
- Return to the TouchDesigner project for the Perform view and recording setup (see the December 1 log).
