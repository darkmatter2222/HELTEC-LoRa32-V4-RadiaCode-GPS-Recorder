# Revision C — compact shell and accessible LoRa bulkhead

**Status:** digital geometry and assembly checks passed. This revision has not been physically printed. The owner assembled revision B and confirmed the sled, board/GPS fit and button positions work; the LoRa connector base did not fit, and the screen aperture had excess space below and beside the pixels. The owner rejected the bulky exterior.

## What changed

| | Printed revision B | Compact revision C |
|---|---:|---:|
| Length | 91 mm | 88 mm |
| Width | 45 mm | 43 mm |
| Height | 31.5 mm | 27.2 mm |
| Bounding-box volume | 129.0 cm³ | 102.9 cm³ (20.2% reduction) |
| Shell + end-cap solid CAD volume | 46.57 cm³ | 27.90 cm³ (40.1% reduction) |

These are different quantities: the case is not 40% smaller externally. The CAD material volume does not predict slicer filament consumption. The outer cross-section now has rounded, sloped shoulders. The rear floor is 1.7 mm below the existing battery bay rather than 4.5 mm; the main roof is 1.5 mm above its cavity. End walls and internal supports remain locally thicker. The GPS stays beside the main board, with its ceramic facing out. A further large length reduction would require a different GPS/harness layout, rather than trimming this fitted arrangement.

## Preserve the physical fit evidence

- The complete **69 × 37 × 11 mm V2 battery void** is retained. This actual battery fitted V2 and the owner has now assembled revision B with it. Nothing here uses an assumed bare-cell dimension.
- Board rails, board elevation, GPS orientation and button X/Y coordinates remain unchanged. The outer cap roof is 1.5 mm lower; shorter stems retain the same 0.30 mm switch gap and 0.60 mm travel stop. Spring webs stay 0.8 mm thick and 3.6 mm wide, with flared roots and 1.6 mm button faces.
- The Wi-Fi antenna remains loose. There is no sleeve or antenna cradle.
- The existing windshield ball and split jaws are unchanged byte-for-byte. Revision C has its own device cradle with corrected support height, side clearance and keeper location. The old revision-B cradle would leave excess clearance around the smaller shell.

## Screen correction from the printed unit

The owner reported 3–4 mm blank below the pixels, the pixels flush at the top, and about 2 mm blank on either side, **with USB on the left**. The active-area datum is corrected toward +Y by 1.5 mm. The inner aperture is 22.8 × 11.8 mm, centered at X=-1.89, Y=+1.5; the outer chamfer is only 0.4 mm. Revision B's inner aperture was 25 × 14.4 mm with a much larger outer chamfer. The new border is based on approximate visual feedback, not a calibrated measurement of that unit; check that every active row/column is visible before accepting the print. The render uses the corrected active-area datum, not the stock bracket outline.

## LoRa: fit the base and its insertion path

The old 8 mm internal reservation was too narrow for the owner's connector base. The port moves to the **center of the GPS-end face, below the GPS**, with axis Y=0, Z=0.7. The threaded shank passes through a 6.4 mm hole and a 2 mm face wall. Behind it is a **12.2 mm-diameter, 10.5 mm-long base pocket**. A reinforced bridge on the sled clears this pocket and supports the GPS above it. No ceramic or PCB surface bears on the connector.

The battery rear stop is split into broad left/right pads. Their center gap lets the connector enter through the open USB end before the battery or sled is installed. The battery channel remains full-size and the pads still stop the pack on either side; the pouch is not clamped. The nominal insertion fixture is an 11.6 mm-diameter × 7.5 mm-long base with a 6.1 mm-diameter threaded neck. The generator checks both its full sampled insertion path and the populated sled passing over it afterward. This fixture is an explicit clearance target, **not a measured specification of the owner's pigtail**.

Print `11_LoRa_bulkhead_gauge.stl` first. It duplicates the 12.2 mm base bore, 6.4 mm neck hole and 2 mm mounting face. Try the actual connector with its nut and washer; the base must seat without force and enough thread must remain for secure engagement. The gauge does not prove cable-bend clearance inside the full case. Do not enlarge the small threaded hole merely to force the wide base through it.

## Assembly and service order

1. Check the bulkhead gauge and existing rail gauges before a full print. Install heat-set inserts with all electronics removed.
2. With the shell empty and cap removed, feed the SMA connector in through the USB opening. Slide its base along the center passage, seat its threaded neck through the GPS-end hole, and install the exterior washer/nut. The wide base stays inside. Leave the coax accessible at the USB opening.
3. Outside the shell, load GPS into its existing guides, then slide the main board in from the USB end. Connect the GPS harness and fit the two-screw keeper. The ceramic remains up; do not fold it against the MCU.
4. Connect the LoRa coax to the board with the sled outside. Guide the populated sled in over the connector pocket; keep the service loop and loose Wi-Fi antenna clear of rails, switches, the GPS ceramic and end stops. Actual cable stiffness, loop shape and reach require a hand assembly check.
5. Slide the battery into the separate lower bay, route the sideways leads through the front gallery and connect BAT. Do not bow or compress the pouch.
6. Install the new shorter cap. The existing M3 × 10 cap screws fit the modeled bores; M3 × 8 also clears them. Check both buttons return freely, the USB plug seats and the complete active display is visible.
7. Use the revision-C device cradle and reuse the original ball, jaws and keeper hardware. To service, remove cap and battery before withdrawing the sled, supporting the coax so it is never used as a pull handle. Remove the LoRa nut only when the shell is accessible and empty enough to withdraw the connector.

## Evidence and limitations

Primary references:

- [Heltec V4 R2 assembly drawing, page 15](https://resource.heltec.cn/download/WiFi_LoRa_32_V4/datasheet/WiFi_LoRa_32_V4.3.1_Datasheet.pdf): PCB 51.69 × 25.40; active display 22.00 × 11.40; stock display assembly 33.00 long, 5.50 above PCB top. PCB STEP and this drawing have different completeness, not interchangeable overall envelopes.
- [Heltec V4 STEP directory](https://resource.heltec.cn/download/WiFi_LoRa_32_V4/3D/), file `HTIT-WB32LAF_V4.3.1(1).step`: actual switch/connector/PCB datums. Omits stock screen protector; includes separately supplied pin headers, which are absent in the owner's photos and excluded here. `board-components.json` records conservative component bounds, not a generic rectangular placeholder board.
- [Heltec GPS model](https://resource.heltec.cn/download/L76K/3D/GPS-Module1.STEP): carrier 18.30 × 15.90 × 1.60; ceramic 15 × 15 × 2; assembled model thickness 7.20. The 10.1 × 9.7 dimensions on the sales page describe the receiver itself, not the whole carrier.
- [Meshnology battery](https://meshnology.com/products/3-7v-3000mah-rechargeable-battery-for-arduino-esp32): identity/capacity reference; physical fit is grounded in the owner's V2 trial, not an assumed model-code size.


The original V2 shell/lid meshes supply the battery-channel datum; Heltec STEP/drawing data supply component envelopes. The new screen offset comes from the owner's physical report and supersedes the previous assumed active-area center.

The generator records **1045 nominal checks**: watertight connected parts, component/plug/screw clearances, the complete V2 battery void, sampled GPS/board/sled/battery/cap paths, wide LoRa-base insertion, sled clearance over the mounted connector, and mount-keeper movement. It also verifies the frozen ball/jaw hashes and the new case envelope. Sampling is not a continuous collision proof; it does not predict flexible-wire motion, printed strength, vibration, RF performance, or PLA heat/fatigue behavior. All eight offline viewer stages and their travel sliders were exercised in headless Chromium without JavaScript errors. No firmware changes are included.
