# Heart Spider v11 assembly guide

Build one wing first. Fit its rods, build one pair of legs, and turn it by hand before repeating the process.

[Open the interactive assembly viewer](View_robot.html) and select **Assembly** for the full model. Tabs **01–09** match the numbered print files. Select a part in a tab to highlight its installed position. The [assembled 3MF](source/Heart_Spider_v11_anatomical_assembly.3mf) also shows the finished arrangement.

## 01 · Sort the twelve black rods

The black pieces in your photo appear to be the **fixed O-pivot rods**. The circular line near one end is a **printed groove**. Two half-collars sit in that groove and locate the acrylic legs along the rod. The rod stays still as the leg rocks around O.

1. Set the chassis down with the **OLED edge toward you**. The wings extend to your left and right. Call the three bays on either wing **Inner**, **Middle**, and **Outer**, starting at the chassis.
2. Measure the rods end to end with calipers. Sort them into three piles of four. The **shortest** go in the middle bays and the **longest** go in the outer bays.
3. Within each pile, measure from the **end nearest the groove** to the **middle of the groove**. The groove is closer to that end on Type A. Mark that end with removable tape as **IN**, then repeat for all rods. Each length should give you two Type A and two Type B.

| Bay and acrylic pattern | Rod length | Type A groove from IN end | Type B groove from IN end |
|---|---:|---:|---:|
| Inner | 24.92 mm | 7.74 mm | 10.74 mm |
| Middle | 23.20 mm | 6.02 mm | 9.02 mm |
| Outer | 26.42 mm | 6.02 mm | 9.02 mm |

These are nominal v11 dimensions. Use the differences to sort your actual prints. The photograph alone cannot identify the individual pairs reliably.

![Top-down map of all twelve rods, with bay, length, and A or B position labeled](assembly_guide/01_rod_map.png)

**Placement check.** On the left wing, put Type B at the front and Type A at the back. On the right wing, put Type A at the front and Type B at the back. Every IN end points toward the center chassis.

## 02 · Set out the printed parts and hardware

| Original plate | Where the pieces go |
|---|---|
| 01 · Center chassis | Main body between the wings |
| 02 · Motor and sensor mounts | Two motor cradles and clamps below the deck, servo bridge and sensor carrier above |
| 03 and 04 · Left and right frames | Four upright webs and two rows of three overhead rail segments per wing |
| 05 and 06 · Left and right drives | Motor coupling, three crank sections, and six fixed rods per wing |
| 07 and 08 · Left and right spacers | Sleeves, split collars, crank bushings, and outer bearing keepers |
| 09 · Leg arms | Twelve A–K and twelve D–K arms for the whole robot |

- Lay out four acrylic links per leg. Each original SVG lays them out **L1, L2, L3, L4** from left to right. Keep **Inner**, **Middle**, and **Outer** sets separate. Each bay uses two identical sets of its own pattern, one for the front and one for the back.
- Set aside **24 Chicago screw sets with 8 mm barrels** for A and D, and **24 sets with 6 mm barrels** for B and C. The final acrylic SVGs use **3.30 mm** pivot holes, as tested on the build. The printed arm eyes are **3.20 mm**. Check that your actual barrels pass through by hand. [Inner SVG](final-laser/Inner.svg) · [Middle SVG](final-laser/Middle.svg) · [Outer SVG](final-laser/Outer.svg) · [Acrylic clearance test](laser/Acrylic_Pivot_Clearance_Test.svg)
- Set aside two outer ball bearings and the chassis fasteners. The rail fasteners are **M3**, with **3.34 mm clearance holes** in the rails and **2.56 mm pilot holes** in the webs. Check screw length against the mating hole depth, especially near bearings and rotating parts.
- Remove brims and supports from mating faces, keyed sockets, rod grooves, and clip mouths. Keep the bearing seats and pivots free of loose plastic.

## 03 · Dry-fit the motor, frame, and crankshaft

1. Place each TT motor in its cradle with the output shaft aimed at its wing. Seat the clamp over the motor and fasten the cradle under the center chassis.
2. On one side, lay out four webs from the body outward. The **outermost web** has the largest circular seat on its outward face for the ball bearing and two holes for its keeper. Use **03 Left frame** or **04 Right frame** in the viewer to identify the two intermediate webs and the rails.
3. Fit the small inboard bushing in the first web and the matching intermediate bushings in the next two webs. Align each bushing’s retention recess with the screw hole below it.
4. Dry-fit the drive in this order.

   `Motor shaft → double-D coupling → crank 1 → crank 2 → crank 3 → outer ball bearing`

   Crank 1 has the long inboard stem. Crank 3 ends in the small round journal for the outer bearing. Match the shortened corner of each keyed joint to its socket. The keys set the **120° phase offsets**. If a key will not seat by hand, check its orientation and clear any support residue.
5. Fit the bearing in the outer web and place its keeper on the outside. Leave the overhead rail fasteners and keeper accessible while you fit the rods. When tightening, verify the shaft still turns freely.

## 04 · Build the acrylic legs and install the O-pivot stacks

![One front right leg showing actual link shapes and joint positions A, B, C, D, O, and K](assembly_guide/03_leg_joints.png)

| Joint | Connect these pieces | Fastener |
|---|---|---|
| A | A–K printed arm’s round eye and L1 upper triangle | 8 mm Chicago barrel |
| B | L1 upper triangle and L3 link | 6 mm Chicago barrel |
| C | L3 link and L2 foot | 6 mm Chicago barrel |
| D | D–K printed arm’s round eye, L4 rocker, and L2 foot | 8 mm Chicago barrel |
| O | The large holes in L1 and L4 | Fixed grooved rod and spacer stack |
| K | The C-shaped ends of both printed arms | Snap onto the moving crank pin |

1. Build one set of **L1–L4** for the bay you’re working on. Use the drawing to identify the joints. The **A–K** arm is the shorter printed link and has the thicker round eye. The **D–K** arm is longer and has the thinner eye.
2. Dry-fit the Chicago screws. The moving links should pivot freely with slight axial play. Confirm that the screws stay engaged and that the barrel heads clear neighboring parts as the leg moves.
3. For each rod, gather **one flanged inner sleeve**, **two half-collars**, and **one plain outer sleeve**. Slide the inner sleeve onto the IN end with its **wide, recessed lip facing the groove**. Set the two halves radially into the groove, then slide the lip over them. The halves should seat together under the lip.
4. From the outer end, slide on **both large O holes** from the leg. Use the row order below, read **from the chassis outward**. Slide the plain outer sleeve on last.

   | Rod type | Stack between the two webs |
   |---|---|
   | A | Flanged inner sleeve → collar in groove → **L4 → L1** → plain outer sleeve |
   | B | Flanged inner sleeve → collar in groove → **L1 → L4** → plain outer sleeve |

   ![O rod stack showing the inner sleeve lip capturing the split collar, the two acrylic links, and the outer sleeve](assembly_guide/02_rod_stack.png)

   [See the 3D exploded views of Type A and Type B](assembly_guide/05_spacers_exploded.png).

   If the spacer bags got mixed, use these approximate axial lengths. Measure the flanged sleeve end to end, including its lip.

   | Bay | Type A inner / outer sleeve | Type B inner / outer sleeve |
   |---|---:|---:|
   | Inner | 4.61 / 7.93 mm | 7.61 / 4.93 mm |
   | Middle | 4.81 / 7.93 mm | 7.81 / 4.93 mm |
   | Outer | 4.81 / 8.23 mm | 7.81 / 5.23 mm |

   The nearest sizes are only a few tenths apart. If they’re hard to tell apart, use the numbered **07 Left spacers** or **08 Right spacers** plate map and check the dry-fitted bay for bind or excess play.

5. Capture the two rod ends in the opposing web pockets. Work one bay at a time while the webs can still separate. The two rods in each bay run parallel to the crankshaft, one at the front and one at the back. Check that the rods stay seated and each leg rocks freely around its O rod before locking down the rail segments.

## 05 · Clip the arms onto the crank pin

Each crank pin drives the front and back leg in its bay. It has a center shoulder, with **two clip positions on each side**. Start with the legs hanging freely and gently align the clip mouths to the pin profile.

| Wing | Clip order on K, from the chassis outward |
|---|---|
| Left | Back D–K → Front A–K → **center shoulder** → Back A–K → Front D–K |
| Right | Front D–K → Back A–K → **center shoulder** → Front A–K → Back D–K |

The two **A–K** clips sit next to the center shoulder. The **D–K** clips sit at the outer ends of the pin. If the front and back arms appear to compete for the same space, recheck the O rod type and the K clip order before applying more force.

## 06 · Close the frame and test the motion

### Join the white overhead rail segments

The white pieces with stepped ends go across the tops of the upright webs. Make **four rows of three pieces**, one front row and one back row on each wing. Use the frame tabs in the viewer to match the mirrored pieces to their rows.

![The three v11 rail segments, with a side section showing the two overlaps and all five M3 screw locations](assembly_guide/04_overhead_rails.png)

| From the chassis outward | Identify the piece |
|---|---|
| **1 · Inner**, about **47 mm** | Longest piece. Its low tongue slips **under the chassis beam**. Its opposite end forms the lower half of the first overlap. |
| **2 · Middle**, about **35 mm** | One high step and one low step. Put the **high step toward the chassis**, on top of segment 1. |
| **3 · Outer**, about **36.5 mm** | Its high step faces the chassis and sits on segment 2. The full-height tip ends over the outer bearing web. |

1. Lay the three pieces over the four web tops with the **recesses for the screw heads facing up**. Line up the stepped overlaps directly over the two middle webs. The pieces should nest flat, with the holes lined up.
2. Use **M3 socket-head screws from above**, one at the chassis overlap and one into each of the four webs. At each middle web a **single screw passes through both overlapped pieces**. The screw head sits in the wide recessed opening and the shank passes through the small round hole into the pilot below. The elongated cutouts are openings in the rail.
3. Start with **M3 × 8 mm**. Check one by hand before committing to the rest. The nominal clearance bore is **3.34 mm** and the pilot is **2.56 mm**. The chassis connection has a short receiving tongue, so check that the screw seats without protruding into the mechanism. Snug the screws gently in the plastic.

### Test both wings

1. With the drive unpowered, rotate the wing through a full turn at the crank or coupling. If the motor gearbox resists being turned backward, disconnect the coupling first. Check that the rods stay fixed, all arms remain clipped, the feet clear the frame, and the pivot screws on all six legs stay engaged without binding.
2. Repeat the build on the other wing. Compare both wings from the OLED side with the viewer before powering the motors.

## 07 · Fit the electronics and take the first steps

1. Secure the bare ESP32 on the raised deck supports and the DRV8833 beside it. Fit the OLED in the front clips if used. The removable top bridge carries the servo and sensor bracket if installed.
2. Secure the single power bank at the rear. Insulate the soldered connections, provide strain relief, and keep the motor and power leads clear of the cranks and legs. Check polarity, continuity, and the verified power connections before plugging in the bank.
3. Support the robot with the feet clear, then run each motor briefly at low speed. If the legs move freely, set it down and try a short walk. Stop and investigate any repeated stall, click, or arm that begins to unclip.

[Power-bank placement reference](../Heart_Spider_5V_Power_Bank/Power_bank_placement.png)
