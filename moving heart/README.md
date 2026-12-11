# The Frankenstein Heart Wants a Hug

[![The Frankenstein Heart Wants a Hug — watch on YouTube](https://img.youtube.com/vi/UF-X_p3PvVo/maxresdefault.jpg)](https://www.youtube.com/watch?v=UF-X_p3PvVo)

[Watch the showcase video →](https://www.youtube.com/watch?v=UF-X_p3PvVo)

---

## Motivation

If a machine had a heart, what would it reach for first?

*The Frankenstein Heart Wants a Hug* is a mechanical heart that crawls toward heat, looking for warmth and connection. Most machines built for connection today are designed to give comfort to people. With this piece: what if the machine were the one looking for warmth?

**Intended experience.** A person enters the space. Thermal sensing reads where heat is. The walking heart turns and steps toward that warmth. You are the destination the heart is looking for.

**Core loop.** Heat is sensed → direction is decided → motors drive the Jansen legs → the heart walks / turns toward warmth.

---

## Showcase

<p>
  <img src="Frankenstein%20Heart%20Wants%20a%20Hug/IMG_1257.JPG" width="32%" alt="Frankenstein Heart showcase 1" />
  <img src="Frankenstein%20Heart%20Wants%20a%20Hug/IMG_1258.JPG" width="32%" alt="Frankenstein Heart showcase 2" />
  <img src="Frankenstein%20Heart%20Wants%20a%20Hug/IMG_1259.JPG" width="32%" alt="Frankenstein Heart showcase 3" />
</p>

<p>
  <img src="Frankenstein%20Heart%20Wants%20a%20Hug/IMG_1264.JPG" width="49%" alt="Frankenstein Heart showcase 4" />
  <img src="Frankenstein%20Heart%20Wants%20a%20Hug/IMG_1266.JPG" width="49%" alt="Frankenstein Heart showcase 5" />
</p>

---

## Team

| Name | Focus |
| :--- | :--- |
| Jaclyn | Heart cage fabrication; turning the full-leg model (split chassis); documentation |
| Viktor | Individual Jansen leg design and fabrication (with Vasudha) |
| Vasudha | Individual Jansen leg design and fabrication (with Viktor) |
| Demi | Thermal scanning, sensing pipeline, and data-to-servo control |

---

## Exploration of ideas

Early thinking treated the heart as a creature rather than a display object. Sketches and material tests asked:

- How does a heart look when it is also a walker?
- What materials feel vulnerable rather than industrial?
- How can walking feel intentional, not only mechanical?

The Strandbeest / Theo Jansen linkage became the gait language. A woven cage became the body language. Thermal seeking became the emotional language.

<!-- PHOTO: notebook pages / early sketches (no AI) -->
<!-- *Add photos: hand sketches and notes* -->

---

## System overview

Three subsystems meet in one sculpture:

1. **Heart cage** — the visible body (hand-woven sculpture mesh, PCB tubes, beads).
2. **Jansen linkage walkers** — individual legs for gait, plus a split chassis so the whole set of legs can turn.
3. **Thermal seek → servo / motor drive** — the sensing and actuation loop that decides where to go.

```text
Person (warmth)
    → thermal scan
    → direction / command
    → motors on split chassis
    → Jansen legs walk / turn
    → heart cage moves toward hug
```

<!-- PHOTO: full assembled sculpture -->
<!-- *Add photo: final form in the showcase* -->

---

## Iteration 1 — Heart cage fabrication

*Jaclyn*

The cage is the emotional surface of the piece. It had to read as heart and as creature: soft enough to invite closeness, structured enough to survive walking.

**Materials.** Hand weaving with sculpture mesh, PCB tubes, and beads. The mesh holds volume. The tubes give line and structure. The beads catch light and mark the hand-made labor.

**Process.** The cage was built by hand, winding and joining mesh into a chamber that could sit on the walking base. Fabrication here was iterative in the studio sense: form, density, and attachment points were adjusted until the heart sat on the mechanism without collapsing the metaphor into a box on wheels.

**What this layer carries.** Vulnerability is visible in the weave. You can see the labor. The heart does not hide behind a clean enclosure; it wears its making.

<!-- PHOTO: weaving in progress -->
<!-- *Add photos: mesh / tubes / beads process* -->

<!-- PHOTO: finished cage on / off the base -->
<!-- *Add photos: finished heart cage* -->

---

## Iteration 2 — Jansen linkage

The walking system has two different problems, so we split the work that way.

1. **One leg** — can a single Jansen linkage step cleanly?
2. **The whole model** — can all the legs together change heading toward warmth?

### 2a. Individual leg design

*Viktor & Vasudha — to add*

This is the design of **one leg**: the Theo Jansen / Strandbeest linkage as a part.

What belongs here:

- Link lengths and proportions for one leg
- Mounts, joints, print or cut choices
- Iteration of a single leg until the foot path walked instead of slipped or locked
- How many of that leg were then multiplied onto the body

The question at this scale is gait, not steering. A good leg steps. It does not yet decide where the heart faces.

<!-- VIKTOR & VASUDHA: add process notes, failed vs working leg versions, dimensions, photos -->

<!-- PHOTO: single-leg prototypes -->
<!-- *Add photos: early one-leg tests → revised leg* -->

<!-- PHOTO: leg set before / on the chassis -->
<!-- *Add photos: repeated legs as parts* -->

### 2b. Turning the model (all legs together)

*Jaclyn*

This is not another leg redesign. It is how the **assembled walker** — the model that carries every leg — turns toward a person.

**The limitation.** Even with working legs, a Jansen walker wants a straight line. The linkages move forward and back on one axis. A single rigid body of legs can crawl; it cannot freely reorient. For a heart that seeks warmth, that is a dead end: heat off-axis would leave it walking the wrong way.

**The move.** We split the housing that holds the legs into two halves. Each half has its own motor and its own set of legs. Straight walk means both sides drive together. A turn means the two sides drive at different speeds, or in opposite sense, so the whole creature yaws. The legs keep doing their local step. The split model is what chooses direction.

**Why the split matters for the piece.** A hug is not only distance; it is facing. Turning is how longing becomes navigation. Without it, the sculpture could only hope that warmth stayed in front of it.

**Control note.** `strandbeest_leg.py` was an early test of crank direction on one drive. The showcase behavior uses the dual-motor, half-chassis layout so the full set of legs can walk and turn as one body.

<!-- PHOTO: split chassis with legs mounted -->
<!-- *Add photos: two half-housings, motor on each side, legs as a set* -->

<!-- PHOTO / VIDEO: whole model turning -->
<!-- *Add media: straight crawl vs yaw toward warmth* -->

---

## Iteration 3 — Thermal scanning to servo / motion

*Demi — to add*

This section covers the thermal sensing path: how heat is scanned, how direction is chosen, how that data is sent to the motors / servos, and how the closed loop was tested.

<!-- DEMI: add sensor choice, firmware / Python roles, MQTT or serial if used, calibration, failure modes -->

Related files pulled into this repo for reference live under `Demi code /` (including `heatseek.py`, `heattest.py`, `calibrate.py`, and the Arduino sketches).

<!-- PHOTO: thermal sensor mount and wiring -->
<!-- *Add photos: heatseek hardware* -->

<!-- PHOTO: person approaching, heart turning toward them -->
<!-- *Add photos / video from showcase interaction* -->

---

## Functional interaction

**What has to work for the project to exist at all**

1. Warmth can be detected in the room.
2. That reading becomes a heading.
3. The dual-motor Jansen base can walk and turn toward that heading.
4. The heart cage rides the base as one creature.

If heat does not move the legs, the sculpture is only an object. If the legs move without heat, the metaphor of need is gone. The functional check is the closed loop: **person → warmth → turn / walk → closer.**

<!-- PHOTO or VIDEO: functional check-off / showcase demo -->
<!-- *Add media: core loop working with a person* -->

---

## Testing with people

Showcase and making are complete. Use this section to document how people met the heart.

**What to capture when you add media**

- Did people understand they were the heat the heart wanted?
- Did they lean in, step back, or offer a hug-like stance?
- Where did the seeking feel tender, and where did it feel uncanny or broken?
- What failed in public that worked on the bench?

<!-- PHOTO / VIDEO: user tests and showcase -->
<!-- *Add documentation of people interacting with the piece* -->

---

## Evidence of technical development

Code and fabrication references in this folder (and related class work):

| Path | Role |
| :--- | :--- |
| `strandbeest_leg.py` | Keyboard / H-bridge test for crank direction (stop, clockwise, counterclockwise) |
| `Demi code /` | Thermal seek, calibration, servo tests, ESP / Arduino sketches |
| `../TeleAbsence solo ed./` | Multi-servo pHAT sweep tests used while bringing up actuation |
| `../Lab 4/` | Servo pHAT and motor bring-up scripts from earlier lab work |

Rebuild standard: another person should be able to recreate sensing, dual-motor turning, and the cage attachment from this page plus the linked code and photos.

---

## Iteration and reflection

**What changed**

- A working single leg was not enough; turning the whole model required splitting the housing and driving two motors, one per side of legs.
- The cage was not decoration last; it was built as the emotional body that makes the walk read as a heart seeking a hug.
- Sensing and mechanics had to meet in one loop, so ownership split by subsystem (cage / legs / heat) while the creature stayed singular.

**What we wish we knew earlier**

- How hard straight-line linkages fight a turn, and how early a differential / split chassis should enter the design.
- How much public space heat noise affects a “hug” seeker.
- How attachment between a soft woven cage and a walking base needs margin for vibration and yaw.

**What the making taught**

Engineering made the longing possible. Craft made it feel like a heart. The piece only works when both stay in the same body.

---

## Work distribution

| Area | Who |
| :--- | :--- |
| Heart cage (mesh, PCB tubes, beads) | Jaclyn |
| Individual Jansen leg design / fabrication | Viktor, Vasudha |
| Turning the full model (split chassis, dual motors, all legs) | Jaclyn |
| Thermal scan → data → drive | Demi |
| Documentation (this page) | Jaclyn (teammates fill their sections) |

Group work distribution questionnaire: submit with the class form as required.

---

## Class brief (reference)

Using the tools and techniques from this class, design, prototype, and test an interactive device with people. Deliverables include concept, functioning project, process documentation, code archive, user-test video, reflections, and the group work questionnaire. The functional bar is a closed technical loop; this project’s loop is warmth seeking through a turning, walking heart.
