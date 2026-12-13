# The Frankenstein Heart Wants a Hug

**Mechanical design and fabrication handoff for the final project**

If you received the ZIP, extract it, then open **Open Project.html** in your browser to play the videos and download design files.

Team: Demi Hu, Jaclyn Pham, Viktor Radev, and Jaclyn Vasudha.

This draft documents my mechanical design, prototyping, and fabrication work, with AI-assisted CAD iteration and documentation. Teammates can add their own work to the shared account. The concept material and original sketches below came from the team.

![The assembled v11 prototype with its mesh heart, white chassis, and red acrylic legs](media/v11-physical.jpg)

*The v11 build we fabricated, tested, and presented. The mesh heart sits between the printed chassis wings. The camera and display sit above the leg mechanism.*

## 1. Project plan

### Big idea

We wanted a mechanical heart that would seek human warmth. The concept storyboard imagines it crawling toward heat, breaking apart, and starting again when someone puts it back together. The repair is part of the original story about vulnerability and connection. For the presentation build, we concentrated on making the heart move, getting the thermal camera and display onto the chassis, and giving people a way to engage with the moving object. The storyboard’s intentional break-apart and reassembly behavior remained a concept.

![The Frankenstein Heart Wants a Hug concept slide, showing a walking heart and parts separated beside it](media/concept-storyboard.png)

*Concept storyboard from the team’s Frankenstein Immortals deck. The renderings are concept imagery.*

### Build timeline

| Stage | What we did |
|---|---|
| Concept and sketches | Explored warmth as the interaction and drew the sensor layout, motors, supports, bearings, and leg pivots. |
| First physical prototype | Started with a yellow plastic Strandbeest-style toy to see how a crank and repeated linkages produce a walking gait. Tried carrying the mesh heart on the early mechanism. |
| Printable reference | Printed a [Spider Robot from MakerWorld](https://makerworld.com/en/models/1265317-spider-robot) to study printable joints, frame layout, and how the crank couples to the legs. |
| Custom design | Used lessons from both builds to design our own mechanism and chassis. The CAD went through 11 revisions. We added independent left and right drives, adjusted stance and spacing, and developed a frame that fits the sculpted heart. |
| Fabrication and presentation | Selected v11 to print, laser-cut, assemble, and test. Presented the assembled build and collected floor and hallway footage. |

**Parts needed.** Yellow walking toy and MakerWorld prints for the early studies. For v11, use PLA, nominal 3 mm red acrylic, printed drive arms and pivot hardware, bearings, fasteners, two DC gear motors, a DRV8833 motor driver, ESP32, thermal camera, pan servo, OLED, wiring, and an external supply. The shell uses hand-shaped mesh. See the [assembly guide](design/v11/ASSEMBLY_GUIDE.md) for part counts and locations.

**Fallback for the updated plan.** Use the early walker to show the gait and the thermal camera and display as a separate bench demonstration if the complete robot cannot sustain a floor run. A supported chassis run can show the cranks and legs moving while the floor-load issue is investigated. This records a practical fallback for the write-up. The team can confirm whether it was part of the original plan or used in class.

## 2. Functioning project

The presented v11 build has 12 legs across two independently driven wings. Each wing has three crank stations phased 120° apart, and each station drives a pair of legs. The red acrylic links pivot around fixed rods, and white printed arms clip to the moving crank pins. This layout lets the two drives be commanded at different speeds. The thermal camera and OLED sit above the chassis so the intended warm-target behavior can be observed during a demonstration.

The strongest short clip shows a crouching person reaching toward the robot as the chassis steps and changes heading on a hard floor. The robot tips at about **0:05–0:06**. The hallway clip shows a longer run with people moving alongside and reaching toward it. The footage shows movement and human engagement. The steering trigger and any assistance during those takes still need the team’s confirmation.

[Watch the assembled v11 chassis floor test](videos/v11-chassis-floor-test.mp4). For the separate interaction run and hallway trials, see the [timestamped frame sheet](media/video-frames-1.jpg).

## 3. Documentation of the design process

### Original team sketches

The top-down storyboard sketch explored a moving heart with multiple thermal sensors, an obstacle distance sensor, and a magnetic break-apart idea. Separate hand drawings explored outboard gears, motors nested under the electronics, end bearings, a fixed leg rod, and the change from eight to twelve legs. These drawings capture the ideas we explored before settling on the final interfaces.

| Interaction layout | Linkage and leg count |
|---|---|
| [![Top-down hand sketch of heat sensors, distance sensing, and a person](media/sketch-interaction.jpg)](media/sketch-interaction.jpg) | [![Hand sketch exploring leg linkage geometry and moving from eight to twelve legs](media/sketch-linkage.jpg)](media/sketch-linkage.jpg) |

| End gears and supports | Centered motors and electronics | Crank, bearings, and fixed rod |
|---|---|---|
| [![End gears, supports, and inboard motors](media/sketch-gears.jpg)](media/sketch-gears.jpg) | [![Centered motors beneath an early Pi layout](media/sketch-motors.jpg)](media/sketch-motors.jpg) | [![Outer bearings, central heart envelope, crankshaft, and parallel fixed rod](media/sketch-axles.jpg)](media/sketch-axles.jpg) |

### From the toy to our own chassis

The toy gave us a working physical gait to study. The MakerWorld print gave us a second reference for the crank and the clip joints. We carried forward the linkage geometry, tried laser-cutting the leg parts, and returned to printed C-clip arms after the acrylic clips snapped. We then developed a custom center body with two independent motor-to-crank paths so one side could slow relative to the other. The earlier two-phase drive used 180° spacing. The custom three-station drive used 120° phasing to distribute footfalls.

[Watch the yellow walker floor test](videos/early-walker-floor-test.mp4) and the [bench test of the early chassis](videos/early-walker-bench-test.mp4). The [early prototype frame sheet](media/video-frames-3.jpg) also shows the yellow walker carrying the mesh heart in IMG_8440.

### Eleven CAD revisions

| Revision | Mechanical decisions and results |
|---|---|
| v1 | Early custom-body exploration built around the working linkage. The subsequent saved checkpoints give the clearest geometry record. |
| v2 | Split the left and right drives around the existing eight-leg layout. Introduced pivot rods and captured collars to control side play. |
| v3 | Moved to 12 legs and three 120° crank stations per wing. Station pitch was 100 mm in the saved model. |
| v4 | Opened the body for the hand-sculpted mesh heart and moved stations inward to 80 mm pitch. |
| v5 | Narrowed the electronics tray, stacked boards over the motors, and raised the camera. Tightened station pitch to 72 mm. [v5 CAD view](media/v5-cad.png) |
| v6 | Shaped the webs and rails around an anatomical visual language. Modeled solid chassis volume dropped by about 23% compared with v5. [v6 CAD view](media/v6-cad.png) |
| v7 | Shortened the wings to a 57.80 mm station pitch. Kept separate rails, webs, crank sections, and rod sleeves. [v7 CAD view](media/v7-cad.png) |
| v8 | Reached 50.50 mm station pitch and reduced nominal axial play at the fixed pivot. [v8 CAD view](media/v8-cad.png) |
| v9 | Differentiated the left and right webs and rails with different ribs and openings. [v9 CAD view](media/v9-cad.png) |
| v10 | Developed different acrylic outlines for the inner, middle, and outer legs while keeping their pivot geometry. [v10 CAD view](media/v10-cad.png) |
| **v11** | Reached 25 mm nominal station pitch, revised the rods, cranks, rails, and spacer stacks, and put the two printed drive arms on opposite faces of each leg. **Selected, fabricated, tested, and presented.** |

| v5 · Frame before the anatomical redesign | v6 · Anatomical frame | v10 · Different leg profiles by bay |
|---|---|---|
| [![v5 CAD with straight rails and flat frame supports](media/v5-cad.png)](media/v5-cad.png) | [![v6 CAD with contoured ribs and forked supports](media/v6-cad.png)](media/v6-cad.png) | [![v10 CAD with distinct leg outlines for each bay](media/v10-cad.png)](media/v10-cad.png) |

![Final v11 CAD showing the compact frame, camera mount, and twelve-leg linkage](media/v11-cad.png)

*V11 CAD before adding the mesh shell. The 25 mm station pitch and 0.80 mm minimum sampled CAD frame clearance are model results. Real builds still depend on tolerances, fasteners, flex, and fit.*

### What changed during fabrication

- **Legs wobbled, shifted sideways, or caught.** We adjusted the sleeve and collar stacks on the fixed rods and changed the order of the crank clips to move a joint away from the frame. The A/B rod lengths and mirrored stacks became important assembly checks.
- **The pivot needed to hold together and spin.** Screws and nuts projected into nearby parts. Chicago screws gave a flatter profile and smooth running surface, but some loosened and one mixed acrylic-and-printed stack was too thick for the posts on hand. Printed pins fit the stack more closely, but caps could come off even when glued.
- **The first layers on some printed arms were incomplete.** We experimented with brims, slower first layers, and a flat 2 mm arm variant. For the acrylic pivots, a physical fit trial led to 3.30 mm holes. The final laser files are separated by bay, with black marking for etching and red contours for cutting.
- **Frame alignment and floor grip mattered.** The separate web and rail parts were difficult to hold parallel. Some drilled holes split the print. Heat-shrink socks gave the acrylic feet a grippier contact surface. A future version could use continuous tie rods or a one-piece frame, and a hand-crank access point would make setup easier.

| Sorting and assembly | First-layer failure |
|---|---|
| ![Red acrylic leg sets and printed rods sorted on a labeled bench layout](media/v11-assembly.jpg) | ![Red drive arms with incomplete spans on a textured build plate](media/first-layer.jpg) |

## 4. Archive of code and design patterns

### Tools used

- **Python and build123d** for parametric CAD. The [v11 source ZIP](design/v11/downloads/v11-cad-source.zip) includes the chassis, crank, and linkage geometry and the scripts for exporting STEP and 3MF files.
- **NumPy and SciPy** for assembly poses, linkage motion, clearance, and stance checks. **lib3mf** was used to verify the exported print plates.
- **Bambu Studio** for arranging and slicing the 3MF print plates. **SVG** files supplied the acrylic laser-cut and etch patterns.
- **Cirkit Designer** for the team wiring diagram.

### Final mechanical design — v11

| Item | File |
|---|---|
| Full assembly and placement | [Illustrated assembly guide](design/v11/ASSEMBLY_GUIDE.md), [animated offline viewer](design/v11/View_robot.html), [assembled inspection 3MF](design/v11/source/Heart_Spider_v11_anatomical_assembly.3mf) |
| Editable geometry | [Chassis STEP](design/v11/CAD/Heart_Spider_v11_chassis.step), [parametric CAD and validation files ZIP](design/v11/downloads/v11-cad-source.zip), [main chassis script](design/v11/source/heart_chassis.py) |
| Final laser patterns | [Inner](design/v11/final-laser/Inner.svg), [Middle](design/v11/final-laser/Middle.svg), [Outer](design/v11/final-laser/Outer.svg). Four complete leg sets per file, 48 acrylic pieces total. Use 100% scale and check fit on the actual material. |
| Printer projects | [Numbered 3MF plates ZIP](design/v11/downloads/v11-numbered-print-plates.zip), [H2D color-grouped print pack ZIP](design/v11/downloads/v11-h2d-print-pack.zip), [plate manifest CSV](design/v11/plate_manifest.csv), [X2D flat arms](design/v11/Heart_Spider_v11_X2D_AK_DK_2mm_Holes_3p30mm.3mf), [replacement spacers](design/v11/Heart_Spider_v11_X2D_Replacement_Spacers.3mf), [A/B pivot rods](design/v11/Heart_Spider_v11_X2D_AB_Pivot_Rods_Only.3mf) |
| Electronics reference | [Team wiring diagram](media/frankenstein-wiring.png). Confirm the physical OLED model and supply wiring with the final sketch. The diagram labels the OLED 128×64 while the earlier archived firmware initializes a 128×32 panel. |

**Build order.** Cut and sort the acrylic by bay. Print the chassis, mounts, wings, crank sections, rods, spacers, and arms. Fit one wing and hand-turn it through a full revolution before repeating on the other side. Mount and wire the motors, servo, sensor, and OLED, then fit the mesh heart and check that it clears the drivetrain and the camera sweep.

Use the final-laser files linked above for the tested 3.30 mm variant. The original laser and fit samples remain in the design folder for reference. The optional X2D flat arms change the fastener stack, so measure the assembled pivot before choosing barrel length.

**Firmware handoff for Demi.** The team used Demi’s code for the presentation. Add or confirm the exact sketch and commit flashed at the demo, the board and library versions, pin assignments, power routing, and how the demonstrated mode handled motor startup and scanning. The [shared team code folder](https://github.com/bydemihu/Interactive-Lab-Hub/tree/Fall2026/Final) is a reference until the presentation version is confirmed. The separate diagnostic sketch made during troubleshooting is not evidence of what ran during the presentation.

## 5. Video demonstrating project testing

After extracting the ZIP, open the links below to play the bundled clips.

| Video | Test shown |
|---|---|
| **[V11 chassis floor test](videos/v11-chassis-floor-test.mp4)** | The assembled red-and-white chassis is set down and walks across the floor. Source clip IMG_2296.MOV, 24 seconds. |
| [Yellow walker floor test](videos/early-walker-floor-test.mp4) | Walk and turn test with the early yellow chassis and exposed wiring. Source clip IMG_8467. |
| [Early chassis bench test](videos/early-walker-bench-test.mp4) | Hands-on adjustments to the yellow walker and its electronics. Source clip IMG_2149. |
| [Motor bench test](videos/motor-bench-test.mp4) | Close view of the yellow gear motors and wiring on the bench. Source clip IMG_2147. |

### Additional v11 test evidence

| Clip | What to look for |
|---|---|
| **IMG_2323.mov** · Human interaction on the floor | **0:00–0:08.** A crouching person reaches toward the walking robot. It changes heading and tips around 0:05–0:06. |
| **IMG_8621.mov** · Hallway interaction | **0:05–0:20.** A person walks beside the robot and reaches toward it. Several floor positions and orientations are visible. |
| **IMG_2320.MOV** · Presentation floor run | **0:00–0:16.** Someone gets the robot in position while others watch. Later in the take the camera shows the chassis stepping. |
| **IMG_8639.mov** · Carpet trial | **0:09–0:35.** Low-angle footage of the assembled robot in several poses and positions on carpet. Use it alongside the hard-floor footage when discussing stability. |
| **IMG_8440.MOV** · Early yellow walker | **0:01–0:18.** Earlier prototype with the mesh heart and exposed motor. Use it for the process section. |

The [floor and hallway frames](media/video-frames-1.jpg) and [interaction and carpet frames](media/video-frames-2.jpg) show additional v11 trials. The test setup and any assisted control in these takes still need confirmation. The cause of the tip remains unconfirmed.

### Individual submission

Each teammate needs a copy of the final project deliverables in their own lab GitHub repository. Copy this folder into the individual repo, merge in teammates’ material and Demi’s confirmed firmware, then submit the GitHub link to the page containing this README. Check the selected video links from that page before submitting.
