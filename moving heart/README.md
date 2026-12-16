# The Frankenstein Heart Wants a Hug

**Demi Hu, Jaclyn Pham, Viktor Radev, Vasudha**

A robotic heart crawls around a room looking for warmth, whether the source is a person or not. It is an art piece about how vulnerable a heart looks when a machine is the one seeking comfort.

**Core loop.** A thermal camera on top of the heart sweeps 120 degrees, finds the angle where the temperature was highest, and drives the leg motors toward that direction. It keeps scanning and updating its heading. People watch it, follow it, lead it with a warm hand, or pick it up when it falls.

[![The Frankenstein Heart Wants a Hug — watch on YouTube](https://img.youtube.com/vi/UF-X_p3PvVo/maxresdefault.jpg)](https://www.youtube.com/watch?v=UF-X_p3PvVo)

[Watch the showcase video](https://www.youtube.com/watch?v=UF-X_p3PvVo)

## Final images

<p>
  <img src="Frankenstein%20Heart%20Wants%20a%20Hug/IMG_1257.JPG" width="32%" alt="Frankenstein Heart showcase 1" />
  <img src="Frankenstein%20Heart%20Wants%20a%20Hug/IMG_1258.JPG" width="32%" alt="Frankenstein Heart showcase 2" />
  <img src="Frankenstein%20Heart%20Wants%20a%20Hug/IMG_1259.JPG" width="32%" alt="Frankenstein Heart showcase 3" />
</p>

<p>
  <img src="Frankenstein%20Heart%20Wants%20a%20Hug/IMG_1264.JPG" width="49%" alt="Frankenstein Heart showcase 4" />
  <img src="Frankenstein%20Heart%20Wants%20a%20Hug/IMG_1266.JPG" width="49%" alt="Frankenstein Heart showcase 5" />
</p>

## Team

| Name | Role |
| :--- | :--- |
| Jaclyn | Heart cage; version 1 of the model and the moving mechanism; documentation |
| Viktor | Model design, from the custom chassis through v11; final assembly with Demi and Vasudha |
| Vasudha | Assembly, including the final model with Viktor and Demi |
| Demi | System architecture, thermal scanning and drive control; final assembly with Viktor and Vasudha |

## Concept

Early thinking treated the heart as a creature rather than a display object.

- How does a heart look when it is also a walker?
- What materials feel vulnerable rather than industrial?
- How can walking feel intentional, not only mechanical?

The first concept had people putting the heart back together after it fell apart. That behavior was too hard to build on purpose. It still happened in the live demos: the robot sometimes fell, and people stopped to set it upright.

<p>
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/concept-storyboard.png" width="70%" alt="Concept storyboard of a walking heart and separated parts" />
</p>

An early idea was a servo at every joint. That would have drawn more power and made the chassis harder to model. Theo Jansen's Strandbeests were the gait we used instead. One rotating axle moves the legs in a spider-like step. Most Strandbeest designs only walk forward. We did not find one with separate left and right axles for turning, so that became part of the custom chassis.

If the linkages had been too delicate to turn, the fallback was a two-wheel drive with spider-like shapes on the wheels. If a battery could not run the motors long enough, the fallback was a corded power supply.

<p>
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/sketch-interaction.jpg" width="32%" alt="Top-down sketch of heat sensors and a person" />
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/sketch-linkage.jpg" width="32%" alt="Sketch of linkage geometry and a move from eight to twelve legs" />
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/sketch-gears.jpg" width="32%" alt="Sketch of end gears and supports" />
</p>

<p>
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/sketch-motors.jpg" width="48%" alt="Sketch of motors centered under the electronics" />
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/sketch-axles.jpg" width="48%" alt="Sketch of bearings, crankshaft, and a fixed rod" />
</p>

### Build timeline

The course scheduled concepts for November 9, team formation for November 11, working sessions for November 16 and 18, the functional check-off during the week of December 1, the showcase for December 7, and the write-up for December 14.

| Stage | What the team did |
| :--- | :--- |
| Concept and sketches | Jaclyn developed the storyboard. The team explored warmth as the interaction and drew the sensor layout, motors, supports, bearings, and leg pivots. |
| Heart cage and first physical prototype | Jaclyn built the cage and first moving mechanism. The team used a plastic Strandbeest-style toy to see how a crank and repeated linkages produce a walking gait, and tried carrying the mesh heart on the early mechanism. |
| Printable reference | Printed a [Spider Robot from MakerWorld](https://makerworld.com/en/models/1265317-spider-robot) to study printable joints, frame layout, and how the crank couples to the legs. |
| Custom design | Viktor used both builds as references for the custom chassis. Across 11 revisions, he split the left and right drives, adjusted stance and spacing, and developed a frame around the sculpted heart. |
| Electronics | Demi tested the thermal sensor and pan servo, mapped readings to the OLED, and connected the selected heat direction to the two motors. |
| Fabrication and presentation | The team selected v11 to print and laser-cut. Vasudha, Demi, and Viktor assembled the final robot. The team presented it on December 7 and collected floor and hallway footage. |

### Parts

| What | Details |
| :--- | :--- |
| Early prototypes | Yellow walking toy and MakerWorld spider prints |
| v11 frame and legs | PLA for the chassis, wings, cranks, rods, spacers, and arms. Nominal 3 mm red acrylic, four links per leg, twelve legs |
| Hardware | Two outer ball bearings, chassis fasteners, and 48 Chicago screw sets: 24 with 8 mm barrels and 24 with 6 mm barrels |
| Electronics | ESP32-S2 Mini, DRV8833, two TT gear motors, AMG8833 thermal sensor, 9g microservo, SSD1306 OLED, wiring, and an external 5 V supply |
| Heart cage | Sculpture mesh, PCB tubes, red-coated wire, and beads |

## System architecture

*Demi Hu*

The first tests ran on a Raspberry Pi 5. [`heattest.py`](Demi%20code%20/heattest.py) read the AMG8833, an 8×8 infrared array, and drew it on the OLED. The readings were interpolated so the picture was smoother than 64 pixels. The OLED is 128×32, so the scan was shown in slices, as a thermal panorama.

[`servotest.py`](Demi%20code%20/servotest.py) swept the sensor from 0 to 120 degrees. We tried different speeds, scanning one way and both ways, and locking onto the hottest angle instead of sweeping the whole time. The version we kept finishes a full sweep, then turns to face the hottest angle. The robot looks like it is looking before the legs move.

Those two tests were then combined on the Pi.

The controller then moved to an ESP32-S2 Mini. The program is local and does not need a Pi's compute, and the board is smaller and lighter. [`esp_heatseek.ino`](Demi%20code%20/esp_heatseek/esp_heatseek.ino) is the scan, the servo, and the OLED on that board.

Two DC gear motors, a DRV8833, and an external 5 V supply were added next. The electronics were first tried on the Strandbeest kit, which walked and turned. The first turn was too sharp: heat at the far left or right made the robot veer. The motor values were tuned until the turn was gradual.

[`frankensteinheart.ino`](Demi%20code%20/frankensteinheart/frankensteinheart.ino) walks a few steps, stops, scans, then walks toward the heat. The stop was meant to make the decision visible. Restarting the motors pulled a current spike. The supply voltage dropped, the ESP32 brownout-reset, and the run broke off.

The sketch used in the demonstration is [`frankensteinheart_workingdemo.ino`](https://github.com/bydemihu/Interactive-Lab-Hub/blob/Fall2026/Final/frankensteinheart_workingdemo/frankensteinheart_workingdemo.ino). Scanning and walking happen together. The motors stay running, and their relative speeds steer toward the heat. That avoided the startup spikes. The "stop and decide" moment is less obvious to watch.

<p>
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/frankenstein-wiring.png" width="70%" alt="Team wiring diagram for the Frankenstein Heart" />
</p>

| Component | Quantity | Purpose |
| :--- | :--- | :--- |
| ESP32-S2 Mini | 1 | Sensing, the scan, and motor control |
| DRV8833 | 1 | Speed and direction for the two motors |
| TT DC gear motor | 2 | Left wing and right wing |
| AMG8833 8×8 IR sensor | 1 | Where the heat is |
| 9g microservo | 1 | Turns the sensor through 120 degrees |
| SSD1306 128×32 OLED | 1 | Thermal panorama |
| External 5 V supply | 1 | Motor power |
| Wire | as needed | Connections |

The rest of Demi's code for this system is in [`Demi code /`](Demi%20code%20/), including `heatseek.py`, `calibrate.py`, and `servo2.py`. Her full folder is [Final on Fall2026](https://github.com/bydemihu/Interactive-Lab-Hub/tree/Fall2026/Final).

## Chassis

*Viktor designed the model. Jaclyn built version 1 of the model and the moving mechanism. Vasudha helped assemble. Viktor, Demi, and Vasudha assembled the final robot.*

`strandbeest_leg.py` tested one drive: stop, clockwise, and counterclockwise. A Jansen linkage on one rigid body mostly walks forward and back. Heat off to the side needs a turn, so the later model has a motor on each side.

<p>
  <img src="jansen%20linkage.gif" width="70%" alt="Walking linkage model, a Strandbeest-type mechanism" />
</p>

A yellow Strandbeest toy and the MakerWorld spider were the two physical references. Laser-cut clips snapped, so the moving arms are printed C-clips and the links stayed acrylic. Demi also printed threaded connectors for the leg joints, because the Chicago screws loosened as the legs moved.

[Yellow walker floor test](Viktor_%20Frankenstein_Heart_GitHub/videos/early-walker-floor-test.mp4) · [early chassis on the bench](Viktor_%20Frankenstein_Heart_GitHub/videos/early-walker-bench-test.mp4) · [motor bench test](Viktor_%20Frankenstein_Heart_GitHub/videos/motor-bench-test.mp4)

Viktor took the chassis through eleven CAD revisions in Python with build123d. The v1 row below is his first saved CAD file, not Jaclyn's earlier physical model. Left and right drives split at v2. Twelve legs and three crank stations per wing, 120 degrees apart, arrived at v3. Later revisions opened the center for the mesh heart and brought the station pitch from 100 mm down to 25 mm.

| Revision | What changed |
| :--- | :--- |
| v1 | Custom body around the working linkage |
| v2 | Separate left and right drives on the eight-leg layout; pivot rods and collars |
| v3 | Twelve legs. Three crank stations per wing, 120° apart, 100 mm pitch |
| v4 | Center opened for the mesh heart. Pitch 80 mm |
| v5 | Narrower electronics tray, boards over the motors, camera raised, 72 mm pitch |
| v6 | Webs and rails reshaped. Modeled volume about 23% lower than v5 |
| v7–v8 | Pitch 57.80 mm, then 50.50 mm, with less play at the fixed pivots |
| v9–v10 | Left and right frames differentiated. Inner, middle, and outer legs get different outlines |
| **v11** | 25 mm pitch. Revised rods, cranks, rails, and spacers. Printed drive arms sit on opposite faces of each leg. Printed, cut, assembled, and presented |

<p>
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/v5-cad.png" width="32%" alt="v5 CAD" />
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/v6-cad.png" width="32%" alt="v6 CAD" />
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/v10-cad.png" width="32%" alt="v10 CAD" />
</p>

<p>
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/v11-cad.png" width="70%" alt="v11 CAD" />
</p>

<p>
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/v11-physical.jpg" width="70%" alt="Assembled v11 walker" />
</p>

[V11 floor test](Viktor_%20Frankenstein_Heart_GitHub/videos/v11-chassis-floor-test.mp4)

The presented walker has twelve red acrylic legs on two white wings. Each wing has three crank stations. Each station drives a front-and-back pair. Two motors can run at different speeds, so the robot walks straight or yaws.

Problems that showed up in parts, not in CAD:

- Legs wobbled, shifted sideways, or caught. Sleeve and collar stacks were adjusted, and the crank-clip order was changed so a joint cleared the frame.
- The acrylic feet skittered on smooth floors. Demi added heat-shrink socks for grip.
- Chicago screws loosened. Printed pins fit some stacks more closely, and glued caps could still come off.
- Some printed arms had incomplete first layers. Acrylic pivot holes were opened to 3.30 mm after a fit trial.
- The web and rail parts were hard to hold parallel, and some drilled holes split the print.

<p>
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/v11-assembly.jpg" width="48%" alt="Leg sets laid out for assembly" />
  <img src="Viktor_%20Frankenstein_Heart_GitHub/media/first-layer.jpg" width="48%" alt="Incomplete first layers on printed arms" />
</p>

| Resource | What it is |
| :--- | :--- |
| [Assembly guide](Viktor_%20Frankenstein_Heart_GitHub/design/v11/ASSEMBLY_GUIDE.md) | Rod lengths, joints, clip order, first powered steps |
| [Offline viewer](Viktor_%20Frankenstein_Heart_GitHub/design/v11/View_robot.html) | The assembled model |
| [Inner](Viktor_%20Frankenstein_Heart_GitHub/design/v11/final-laser/Inner.svg), [Middle](Viktor_%20Frankenstein_Heart_GitHub/design/v11/final-laser/Middle.svg), [Outer](Viktor_%20Frankenstein_Heart_GitHub/design/v11/final-laser/Outer.svg) | Acrylic, four leg sets per file, 48 pieces, cut at 100% scale in 3 mm |
| [Viktor's folder](Viktor_%20Frankenstein_Heart_GitHub/) | CAD source, print plates, and the process notes |

## Heart cage

*Jaclyn, with Demi on the electronics mounts*

The cage is the surface that makes the walker read as a heart. It is hand-woven sculpture mesh, PCB tubes, red-coated wire, and beads. The mesh holds the volume. The tubes read as veins. The beads read as drops. The red wire holds the mesh together and looks like sutures.

The cage was wound and joined until it could sit on the walking base. Demi modeled and printed the connectors for the servo, the infrared camera, and the OLED, and used the same red wire to stitch those boards together.

## User testing

People who met the robot were frightened by it, fond of it, or both. Comments included:

> "Imagine how scary it would be seeing this thing run towards you at night."

> "This would be such a cute pet."

> "I don't know why I feel maternal towards it?"

> "I do feel strangely endeared towards it. Like I feel so bad for it when it falls over."

The exposed linkages and the heart shape made it uncanny. The way it searched, and the way it fell, made people want to help it.

| Video | What happens |
| :--- | :--- |
| [User test 1](https://youtu.be/9vfDk8o1nTU) | The person beckons, then gasps and laughs when the robot falls. |
| [User test 2](https://youtu.be/gmIoAz_MGvo) | The person sets the robot upright and pats its head. He described "a strange sense of endearment." |
| [User test 3](https://youtube.com/shorts/f4ossTFipJg) | One person waves. Another guides the turn with the warmth of her hand. |

## Work distribution

| Area | Who |
| :--- | :--- |
| Heart cage (mesh, PCB tubes, red wire, beads) | Jaclyn, with Demi on the sensor and display mounts |
| Version 1 of the model and the moving mechanism | Jaclyn |
| Model design through v11 | Viktor |
| Final assembly | Viktor, Demi, Vasudha |
| Thermal scan, OLED, and motor control | Demi |
| Documentation of this page | Jaclyn, from the team writeups |

Group work distribution questionnaire: submit with the class form as required.
