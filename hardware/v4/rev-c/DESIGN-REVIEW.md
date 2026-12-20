# Revision C.1 — battery-wire channel and connector isolation

**Status:** nominal CAD checks passed; this correction is not physically printed here. The owner confirmed most revision-C parts fit, but the battery pressed on the pigtail and its sideways lead loop prevented the cap closing. The supplied photographs show the loop across the open USB end. They do not show the complete far-end contact or establish exact wire diameters; those remain physical checks.

## What this correction changes

- **Power lead:** a 5.0 mm rounded channel, open toward the inside of the cap, reserves a route across the battery end and up to BAT. The channel is mirrored to accept either side exit; the battery still connects only to the socket labeled BAT. Side reliefs in the shell admit the leads at the seam. A local rounded cap pocket extends 3 mm forward. The USB opening, screws and button mechanism remain clear of the modeled route.
- **LoRa:** the local nose boss moves the connector mounting face outward by 6 mm. The base pocket stays 12.2 mm diameter; the 6.4 mm neck hole remains open through a 2 mm mounting face. The new nominal base location is X=40.5..52.5 with a longer 12 mm body envelope, instead of the old 7.5 mm envelope at 39..46.5. This does not assume that the owner's unmeasured connector exactly matches the fixture.
- **Battery guard:** `12_Battery_connector_guard` closes the center passage that was left open to load the connector. Its rounded battery-facing surface is at X=34.5, preserving the entire 69 × 37 × 11 mm battery bay. Side keys seat against reinforced shell stops, and the sled above limits upward movement. The guard is removable through the empty battery bay; do not omit it or use the battery to drive it into place.
- **Coax route:** a 4 mm chamfered riser in the sled, X=39, Y=12, lets the pigtail cable reach the electronics above the battery. It must not be folded underneath the pouch or trapped against the new guard. A final-position 1.6 mm coax envelope is checked around the guard and through this riser; its deformation during insertion is not simulated.
- **Mount:** only the device cradle's front stop is lowered to clear the new cable pocket. A collision check verifies that it still stops forward device travel. The original windshield ball and jaws are unchanged.

The main body remains **88 × 43 × 27.2 mm**. The 3 mm cable pocket and 6 mm connector projection make the maximum closed-case envelope **97 × 43 × 27.2 mm**, excluding the antenna. This is not an unchanged overall length. The original battery space, board/GPS positions, screen opening, buttons and loose Wi-Fi arrangement remain unchanged.

## Reprint and reuse

Reprint `01_Shell`, `02_USB_cap_flexures`, `03_Electronics_carriage` (new coax riser), and the new `12_Battery_connector_guard`. Reprint `07_Device_cradle` if using the car mount: the previous front stop obstructs the new cap pocket. Reuse `04_Board_GPS_keeper`, fasteners, ball, split jaws and cradle keeper. The small rail, insert and LoRa gauges are unchanged. Do not mix the new cap/guard with a shell lacking their reliefs and guide slots.

The guard's print export puts its broad face on the bed. It is about 0.28 cm³ of solid CAD material. Deburr its contact face and keys; there must be no sharp print burr against the pouch. Do not shorten the battery bay or force a tight guard.

## Assembly order

1. Fit the LoRa connector into the empty shell through the USB end, then secure its external washer/nut. The wide base stays inside the offset nose pocket.
2. Prepare the board/GPS sled using the existing sequence. Feed the coax's small connector through the new chamfered riser before connecting it to the board. Leave a relaxed service loop behind the guard location. The actual plug must pass without force; do not pull it through by its cable.
3. Slide the populated sled into the shell, guiding the coax and loose Wi-Fi antenna. Check the coax comes up the riser and does not run through the battery compartment. Wire stiffness and service-loop length need a hand check.
4. **Before the battery**, slide the keyed guard through the empty lower bay and seat it gently against its rear stops. The broad rounded face points toward the battery; side keys enter the shell guides. A blunt plastic tool can position it. Confirm it is seated; do not use the battery as an insertion tool.
5. Slide in the battery without pressure on the connector. Its rear end stops against the guard and side pads. There must be no pouch bowing, indentation, or connector load. If there is resistance, remove it and inspect rather than tightening the cap to force a fit.
6. Connect BAT. Lay the red/black leads together across the inside of the cap in the rounded channel, then around the curved return to the plug. The alternate channel accommodates the other lead-exit orientation; do not switch battery sockets. Keep the leads below the USB opening and out of screw bores, buttons and the closing seam. Leave excess length relaxed within the pocket rather than making a sharp fold.
7. Bring the cap to the shell by hand and inspect that it meets without pinching insulation. Only then tighten the existing cap screws gently. If the wires lift the cap, stop and reroute; the screws are not a clamp for excess cable.
8. Confirm both buttons return, USB seats and the active screen is visible. Use the corrected device cradle if mounting in the car.

Service reverses this sequence: disconnect BAT and remove the battery before withdrawing the guard or sled. Support the coax rather than pulling on it.

## Validation boundaries

The power-wire test uses a **4.0 mm circular bundle envelope** inside a **5.0 mm channel**, with nominal centerline bends of 3 mm or larger. Those are design allowances, not measurements or a supplier-approved minimum bend radius for the owner's cable. The previous cap intersects this newly modeled route; the corrected cap is checked at 49 closing positions for each exit orientation. This specifically addresses the omission in the earlier tests, which modeled the plug but not the cable loop.

The generator passes **1227 nominal checks**, including the complete battery void, connector insertion, guard insertion beneath the installed sled, guard retention by its stops and sled, final coax routing, cap closure over the wire envelope, screw and component clearance, and the corrected cradle. The board/GPS keeper and frozen ball/jaw meshes remain unchanged. A rigid fixture does not establish physical fit, flexible-wire behavior, printer tolerances, battery safety under pressure, fatigue, temperature suitability, or RF behavior. No firmware changes are included.

The routing renders show nominal clearance envelopes: the red shape is not a replacement cable or another printed part. Personal photos are not redistributed.

## Primary geometry references

Primary references:

- [Heltec V4 R2 assembly drawing, page 15](https://resource.heltec.cn/download/WiFi_LoRa_32_V4/datasheet/WiFi_LoRa_32_V4.3.1_Datasheet.pdf): PCB 51.69 × 25.40; active display 22.00 × 11.40; stock display assembly 33.00 long, 5.50 above PCB top. PCB STEP and this drawing have different completeness, not interchangeable overall envelopes.
- [Heltec V4 STEP directory](https://resource.heltec.cn/download/WiFi_LoRa_32_V4/3D/), file `HTIT-WB32LAF_V4.3.1(1).step`: actual switch/connector/PCB datums. Omits stock screen protector; includes separately supplied pin headers, which are absent in the owner's photos and excluded here. `board-components.json` records conservative component bounds, not a generic rectangular placeholder board.
- [Heltec GPS model](https://resource.heltec.cn/download/L76K/3D/GPS-Module1.STEP): carrier 18.30 × 15.90 × 1.60; ceramic 15 × 15 × 2; assembled model thickness 7.20. The 10.1 × 9.7 dimensions on the sales page describe the receiver itself, not the whole carrier.
- [Meshnology battery](https://meshnology.com/products/3-7v-3000mah-rechargeable-battery-for-arduino-esp32): identity/capacity reference; physical fit is grounded in the owner's V2 trial, not an assumed model-code size.
