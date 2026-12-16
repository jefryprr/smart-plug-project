# Engineer Assembly Instructions — Mechanical Only

**Design:** REV_D_CORE_ONLY / MECH_R2  
**Enclosure:** 220 × 120 × 70 mm FDM prototype  
**Status:** PROVISIONAL — MEASUREMENT REQUIRED  
**Safety:** zero-volt mechanical assembly only. Mains work is restricted to competent personnel with a lab procedure. Do not energize.

## 0. Read this first

1. Read `07_PDF_GUIDE/SMART_PLUG_MECHANICAL_ASSEMBLY_AND_PLACEMENT_GUIDE.pdf`.
2. Use `COMPONENT_PLACEMENT_TABLE.csv`, `MOUNTING_HOLE_COORDINATES.csv`, and the 16 A3 drawings.
3. Do not scale dimensions from the PDF. Use the stated millimetres.
4. Print the **socket test coupon** before the final body if the socket has not been measured.
5. Record all measured values in `11_ENGINEER_HANDOFF/MEASUREMENT_REQUEST.md`.

## 1. Tools and consumables

- Digital caliper (0.01 mm), steel rule, small square.
- Hex drivers for M3 and M4; torque controlled driver preferred.
- Heat-set insert tool with temperature control.
- Deburring tool, 3.2/4.2/4.5 mm drill bits for cleanup only if measured.
- Silicone sheet 1.0 mm, scissors/cutting template for gasket.
- Cable ties 2.5 × 100 mm, four.
- Isopropyl alcohol, lint-free cloth.
- PPE: safety glasses. Mains work is out of scope for this procedure.

## 2. Incoming inspection

Measure and record:

| Item | Required value | Action |
|---|---|---|
| Socket can diameter | 45.4 mm nominal, 45.6 max | If >45.6, revise cutout/position |
| Socket can depth | 45 mm nominal | If >45, check rear-wall clearance |
| Socket flange | 50 × 50, 38 × 38 fixing | Verify against drawing |
| Relay body | 50 × 41 × 18.5 mm | Measure terminal block height |
| PZEM V4 | 31 × 74 × 18 mm, holes ~65 × 23 | Verify batch and hole spacing |
| BLX-A holder | 22 × 9.5 mm, height/cover swing | Check under shelf |
| M16 gland | thread 16.3, 5-10 mm cable | Verify nut/thread length |
| Gasket sheet | 1.0 mm | Verify compression |
| PCB | 100 × 70 × 1.6 mm | Verify hole pattern 93 × 63 |

If any value differs, stop and update `hardware/mechanical/parameters.yaml` and `source/components.py`; regenerate the fit check and drawings.

## 3. Print and prepare parts

1. Print body, lid, USB cover, DevKit key, button plunger, RGB light pipe, relay shelf, PZEM bracket, PSU bracket, and four M3 spacers.
2. Print the socket test coupon first. Test the socket can, flange, 38 × 38 M4 pattern, one M3 insert, and one M3 pilot.
3. Remove supports and deburr. Do not enlarge holes by force; measure and ream only if required.
4. Verify the body and lid are not warped. A 0.5 mm feeler gauge should not pass under the lid land at any corner.

## 4. Heat-set inserts

Install **10 × M3 × 5 mm** inserts:

- 4 lid: `(10,10)`, `(210,10)`, `(10,110)`, `(210,110)`, Z=60.
- 4 carrier: `(8.5,28.5)`, `(101.5,28.5)`, `(8.5,91.5)`, `(101.5,91.5)`, Z=2.5.
- 2 USB cover: `(52,0,30)`, `(84,0,30)`, axis Y.

Acceptance: insert is flush, no melted boss, depth 5.5 mm, M3 screw threads freely by hand. Common error: too much heat closes the insert; stop and replace the boss or use a larger insert only after review.

## 5. PE stud

1. Insert the M4 screw from below through the 9 × 2.5 mm counterbore at `(155,110)`.
2. Add the 1 mm silicone sealing washer under the head.
3. Inside: ring terminal, star washer, M4 nut.
4. Tighten to hold the ring terminal without crushing the plastic boss.

Acceptance: PE path is metal-to-metal from the external screw head through the ring terminal; the plastic boss is not the conductor. Continuity/fault current is **UNVERIFIED**; this is a mandatory competent-person test before mains.

## 6. Carrier PCB

1. Place four 1.0 mm printed spacers on the carrier bosses at `(8.5,28.5)`, `(101.5,28.5)`, `(8.5,91.5)`, `(101.5,91.5)`.
2. Lower the PCB with the USB end toward the front USB opening (Y=0).
3. Install 4 × M3×8 through the PCB into the inserts. Tighten evenly; the spacer prevents bottoming in the 5 mm insert.
4. Verify the PCB is flat and the USB connectors align with the front opening.

Acceptance: PCB does not rock; no screw bottoming; USB opening clear. Common error: omitting the spacer; the M3×8 bottoms in the insert.

## 7. PZEM and PSU

1. Attach the PZEM bracket with 4 × M3×8 at `(118.5,27.5)`, `(141.5,27.5)`, `(118.5,92.5)`, `(141.5,92.5)`.
2. Mount the PZEM to the bracket. Keep it on the mains side (X > 106).
3. Attach the PSU plate with 3 × M3×8 at `(157,8)`, `(201,8)`, `(170,47)`.
4. Mount the PSU board/HLK-5M05. Keep the mains terminals on the mains side.
5. Route the CT cable away from the SELV carrier.

Acceptance: brackets sit flat; no screw protrudes into a component; PZEM/PSU do not cross the barrier. The PSU 30 mm envelope is a lump; verify actual tall components.

## 8. Relay shelf and relay

1. Install the L-shelf with 2 × M3×8 at `(180,2.5,44)` and `(200,2.5,44)`.
2. Fit the relay module on the shelf.
3. Retain it with four 2.5 × 100 mm cable ties through the 3 × 8 mm slots.
4. Verify the relay top is at Z≈55.5 and the lid underside at Z=60. Keep at least 4 mm.

Acceptance: relay cannot move; cable ties do not load the terminals; the shelf does not contact the socket can (current nominal 0.55–0.8 mm, MARGINAL). Common error: overtightening the shelf screws and cracking the front-wall bosses.

## 9. Socket

1. Test-fit the socket in the printed coupon. If it does not fit, stop and revise the cutout.
2. Insert the socket can from the right wall through the 46.0 mm cutout.
3. Seat the 50 × 50 flange in the 0.8 mm recess.
4. Install 4 × M4×16 at 38 × 38 into the 12 mm bosses. Use a washer if the screw bottoms.
5. Verify the can does not hit the rear wall. Current nominal clearance is 0.3 mm; measure.

Acceptance: flange sits flat; no gap; can clear; M4 screws do not bottom. Common error: forcing the can through a rough cutout; ream/clean the cutout and re-check.

## 10. Cable gland

1. Install the M16 gland in the back-wall boss at `(130,120,18)`.
2. Verify the cable outer diameter is 5–10 mm.
3. Tighten the gland nut; provide strain relief inside.
4. Route the cable away from the relay/PZEM terminals and the SELV side.

Acceptance: cable cannot be pulled through; gland does not rotate; no sharp edge on the cable. Sealing/IP is **UNVERIFIED**.

## 11. DevKit key

1. Attach the left-wall L-key with 2 × M3×8 at `(2.5,31.5,30)` and `(2.5,88.5,30)`.
2. The arm at Z=20–23 must sit above the antenna end of the DevKit.
3. Insert the DevKit in the correct orientation. A reversed board brings the USB-C bodies into the arm.

Acceptance: correct board clears; reversed board is physically blocked. Do not use the key as an electrical connection.

## 12. Button and RGB light pipe

1. Fit the printed plunger in the 16/6.4 mm lid guide boss at `(48,88)`.
2. The plunger foot must contact the tactile switch at Z≈15.1 and the cap must move freely in the lid.
3. Fit the 5.8 mm light pipe in the 6 mm lid port at `(48.6,40.8)` if used.
4. Verify the pipe does not touch the LED or the lid thread.

Acceptance: button travel ≈0.5 mm, no binding; light pipe flush and clear.

## 13. Gasket and lid

1. Place the 3.0 × 1.0 mm gasket in the 3.2 × 0.6 mm groove on the body land.
2. Lower the lid. Do not pinch the gasket.
3. Install 4 × M3×16 counterbored screws at `(10,10)`, `(210,10)`, `(10,110)`, `(210,110)`.
4. Tighten evenly in a cross pattern. Target 0.4 mm gasket compression; do not overtighten.

Acceptance: lid sits flat; no gap; gasket visible but not extruded; button/plunger moves; no screw contacts a conductor. Leak/IP is **UNVERIFIED**.

## 14. Final inspection

- No loose screws or cable strands.
- No wire pinched between lid and body.
- PE ring terminal secure; continuity **UNVERIFIED** until tested.
- Relay, PZEM, PSU, socket, and barrier clearances as measured.
- USB cover removable; fuse shelf removable; relay ties accessible.
- Label: `PROTOTYPE — NOT FOR USE`; no CE/SNI/UL mark.

**Stop. Do not energize.** Mains review, hipot/leakage, PE continuity, thermal, and material testing are outside this mechanical procedure.
