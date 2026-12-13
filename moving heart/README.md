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
| Viktor | Walker mechanical design and fabrication: Jansen legs, eleven CAD revisions, and the v11 chassis |
| Vasudha | Individual Jansen leg design and fabrication (with Viktor) |
| Demi | Thermal scanning, sensing pipeline, and data-to-servo control |

---

## Exploration of ideas

Early thinking treated the heart as a creature rather than a display object. Sketches and material tests asked:

- How does a heart look when it is also a walker?
- What materials feel vulnerable rather than industrial?
- How can walking feel intentional, not only mechanical?

The Strandbeest / Theo Jansen linkage became the gait language. A woven cage became the body language. Thermal seeking became the emotional language.

The concept storyboard also imagined the heart breaking apart and being put back together. That repair stayed a concept. The build that was presented concentrates on walking, turning, and carrying the thermal camera and display.

<p>
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/concept-storyboard.png" width="70%" alt="Concept storyboard of a walking heart and separated parts" />
</p>

Hand sketches from the team explored the sensor layout, outboard gears, motors under the electronics, bearings, a fixed leg rod, and a change from eight legs to twelve.

<p>
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/sketch-interaction.jpg" width="32%" alt="Top-down sketch of heat sensors and a person" />
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/sketch-linkage.jpg" width="32%" alt="Sketch of linkage geometry and a move from eight to twelve legs" />
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/sketch-gears.jpg" width="32%" alt="Sketch of end gears and supports" />
</p>

<p>
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/sketch-motors.jpg" width="48%" alt="Sketch of motors centered under the electronics" />
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/sketch-axles.jpg" width="48%" alt="Sketch of bearings, crankshaft, and a fixed rod" />
</p>

---

## System overview

Three subsystems meet in one sculpture:

1. **Heart cage** — the visible body (hand-woven sculpture mesh, PCB tubes, beads).
2. **Jansen linkage walker** — twelve acrylic legs on two printed wings. Each wing has its own motor, so the two sides can walk together or at different speeds.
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

1. **The mechanism** — can the legs, cranks, and chassis actually walk?
2. **The turn** — can the two wings change heading toward warmth?

### 2a. Legs and chassis

*Viktor, with Vasudha on the leg linkage. Full files, print plates, and the assembly guide are in `Viktor_ Frankenstein_Heart_GitHub/`.*

The gait started from two physical references, then became a custom chassis.

A yellow Strandbeest-style toy showed how one crank and repeated linkages make a step. A printed [Spider Robot from MakerWorld](https://makerworld.com/en/models/1265317-spider-robot) was the second reference, for joints, frame layout, and how a crank couples to the legs. Laser-cut clips were tried on the leg parts and snapped, so the moving arms went back to printed C-clips. The acrylic links stayed.

[Yellow walker floor test](Viktor_%20Frankenstein_Heart_GitHub/videos/early-walker-floor-test.mp4) · [early chassis on the bench](Viktor_%20Frankenstein_Heart_GitHub/videos/early-walker-bench-test.mp4) · [motor bench test](Viktor_%20Frankenstein_Heart_GitHub/videos/motor-bench-test.mp4)

The custom body then went through eleven CAD revisions in Python with build123d. Left and right drives were split at v2. The leg count went from eight to twelve at v3, with three crank stations on each wing, phased 120° apart, so footfalls are spread out instead of landing in two groups. Later revisions opened the center for the mesh heart, shortened the station pitch from 100 mm down to 25 mm, and gave the inner, middle, and outer bays different acrylic outlines that still share the same pivot geometry.

| Revision | What changed |
| :--- | :--- |
| v1 | Custom body around the working linkage |
| v2 | Separate left and right drives on the eight-leg layout; pivot rods and collars to limit side play |
| v3 | Twelve legs. Three crank stations per wing, 120° apart, 100 mm pitch |
| v4 | Body opened for the mesh heart. Stations moved in to 80 mm |
| v5 | Narrower electronics tray, boards stacked over the motors, camera raised, 72 mm pitch |
| v6 | Frame webs and rails reshaped. Modeled chassis volume about 23% lower than v5 |
| v7–v8 | Station pitch to 57.80 mm, then 50.50 mm, with less play at the fixed pivot |
| v9–v10 | Left and right frames differentiated. Inner, middle, and outer legs get different outlines |
| **v11** | 25 mm station pitch. Revised rods, cranks, rails, and spacer stacks. Printed drive arms sit on opposite faces of each leg. This is the version that was printed, laser-cut, assembled, and presented |

<p>
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/v5-cad.png" width="32%" alt="v5 CAD with straight rails" />
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/v6-cad.png" width="32%" alt="v6 CAD with a more anatomical frame" />
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/v10-cad.png" width="32%" alt="v10 CAD with different leg outlines per bay" />
</p>

<p>
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/v11-cad.png" width="70%" alt="v11 CAD of the compact frame, camera mount, and twelve legs" />
</p>

**The presented walker.** Twelve red acrylic legs on two white printed wings. Each wing has three crank stations. Each station drives a front-and-back pair. The links pivot on fixed grooved rods. White printed arms clip onto the moving crank pins. Two DC gear motors, one per wing, can be run at different speeds. The thermal camera and OLED sit above the chassis. The mesh heart sits between the wings.

<p>
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/v11-physical.jpg" width="70%" alt="Assembled v11 walker with the mesh heart, white chassis, and red legs" />
</p>

[V11 floor test](Viktor_%20Frankenstein_Heart_GitHub/videos/v11-chassis-floor-test.mp4) — the assembled chassis walking on a hard floor, 24 seconds.

**What changed once it was in parts, not only in CAD.**

- Legs wobbled, shifted sideways, or caught. Sleeve and collar stacks on the fixed rods were adjusted, and the crank-clip order was changed so a joint would clear the frame. The A and B rod lengths, and which stack is mirrored, are assembly checks.
- Screws and nuts stuck into neighboring parts. Chicago screws gave a flatter pivot, but some loosened, and one mixed acrylic-and-printed stack was thicker than the posts on hand. Printed pins fit the stack more closely. Caps could still come off after gluing.
- Some printed arms had incomplete first layers. Brims, a slower first layer, and a flat 2 mm arm were tried. Acrylic pivot holes were opened to 3.30 mm after a fit trial. The laser files are separate for the inner, middle, and outer bays.
- The web and rail parts were hard to hold parallel, and some drilled holes split the print. Heat-shrink on the acrylic feet improved grip. A later version could use continuous tie rods or a one-piece frame.

<p>
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/v11-assembly.jpg" width="48%" alt="Acrylic leg sets and printed rods laid out for assembly" />
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/first-layer.jpg" width="48%" alt="Printed drive arms with incomplete first layers" />
</p>

Build notes, rod lengths, and clip order are in the [v11 assembly guide](Viktor_%20Frankenstein_Heart_GitHub/design/v11/ASSEMBLY_GUIDE.md). The [offline viewer](Viktor_%20Frankenstein_Heart_GitHub/design/v11/View_robot.html) shows the assembly. Final laser files are [Inner](Viktor_%20Frankenstein_Heart_GitHub/design/v11/final-laser/Inner.svg), [Middle](Viktor_%20Frankenstein_Heart_GitHub/design/v11/final-laser/Middle.svg), and [Outer](Viktor_%20Frankenstein_Heart_GitHub/design/v11/final-laser/Outer.svg): four leg sets in each file, 48 acrylic pieces, cut at 100% scale.

### 2b. Turning the model (all legs together)

*Jaclyn*

The walker that was built is the v11 chassis above: two wings, each with its own motor. This section is what that split is for. It is not another leg redesign. It is how the assembled walker turns toward a person.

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

*Demi — sensing code still to add*

This section covers the thermal sensing path: how heat is scanned, how direction is chosen, how that data is sent to the motors, and how the closed loop was tested.

The electronics that ride the v11 chassis, documented with the mechanical handoff, are an ESP32, a DRV8833 driver, two DC gear motors, a pan servo, a thermal camera, an OLED, and a power bank at the rear. The wiring diagram below is the team reference. It labels the OLED as 128×64, while the earlier archived firmware initializes a 128×32 panel, so the panel that actually ran should be confirmed against the sketch.

<p>
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/frankenstein-wiring.png" width="70%" alt="Team wiring diagram for the Frankenstein Heart" />
</p>

Related files pulled into this repo for reference live under `Demi code /` (including `heatseek.py`, `heattest.py`, `calibrate.py`, and the Arduino sketches).

<!-- DEMI: add sensor choice, firmware / Python roles, MQTT or serial if used, calibration, failure modes -->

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
| `Viktor_ Frankenstein_Heart_GitHub/` | Mechanical handoff: process writeup, floor-test videos, sketches, and v11 CAD |
| `Viktor_ Frankenstein_Heart_GitHub/design/v11/ASSEMBLY_GUIDE.md` | Rod sort, leg joints, clip order, and first powered steps |
| `Viktor_ Frankenstein_Heart_GitHub/design/v11/final-laser/` | Inner, middle, and outer acrylic patterns, 3.30 mm pivot holes |
| `Viktor_ Frankenstein_Heart_GitHub/design/v11/downloads/` | CAD source, numbered print plates, and the H2D print pack |
| `strandbeest_leg.py` | Keyboard / H-bridge test for crank direction (stop, clockwise, counterclockwise) |
| `Demi code /` | Thermal seek, calibration, servo tests, ESP / Arduino sketches |
| `../TeleAbsence solo ed./` | Multi-servo pHAT sweep tests used while bringing up actuation |
| `../Lab 4/` | Servo pHAT and motor bring-up scripts from earlier lab work |

Rebuild standard: another person should be able to recreate sensing, dual-motor turning, and the cage attachment from this page plus the linked code and photos.

---

## Iteration and reflection

**What changed**

- A working single leg was not enough. The chassis went through eleven revisions, from an eight-leg toy study to the twelve-leg v11 walker with two motors.
- Turning the whole model uses those two motors, one per wing of legs.
- The cage was not decoration last. It was built as the emotional body that makes the walk read as a heart seeking a hug.
- Sensing and mechanics had to meet in one loop, so ownership split by subsystem (cage / legs / heat) while the creature stayed singular.
- On the floor, the v11 chassis walks and changes heading. In one hard-floor take it tips at about 0:05–0:06. Carpet trials are in the same handoff for comparison.

**What we wish we knew earlier**

- How hard straight-line linkages fight a turn, and how early a split chassis should enter the design.
- How much side play, clip order, and rod length decide whether a leg steps or catches.
- How much public space heat noise affects a “hug” seeker.
- How attachment between a soft woven cage and a walking base needs margin for vibration and yaw.

**What the making taught**

Engineering made the longing possible. Craft made it feel like a heart. The piece only works when both stay in the same body.

---

## Work distribution

| Area | Who |
| :--- | :--- |
| Heart cage (mesh, PCB tubes, beads) | Jaclyn |
| Jansen legs and the v11 walker (CAD, laser-cut links, printed chassis, assembly) | Viktor, with Vasudha on the leg linkage |
| Turning the full model (two motors, one per wing) | Jaclyn, on the v11 chassis |
| Thermal scan → data → drive | Demi |
| Documentation (this page) | Jaclyn (teammates fill their sections) |

Group work distribution questionnaire: submit with the class form as required.

---

## Class brief (reference)

Using the tools and techniques from this class, design, prototype, and test an interactive device with people. Deliverables include concept, functioning project, process documentation, code archive, user-test video, reflections, and the group work questionnaire. The functional bar is a closed technical loop; this project’s loop is warmth seeking through a turning, walking heart.
