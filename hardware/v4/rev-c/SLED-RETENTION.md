# Sled PCB retention update

Reprint **PRINT/03_Electronics_carriage.stl only**, in its supplied flat orientation. Use the existing case, USB cap, GPS keeper, battery guard and mount. No screen, button, GPS or case dimensions have moved.

The PCB's straight USB-end edge remains 0.63 mm inside the sled's main front face. This preserves the screen alignment confirmed by the printed assembly. The metal USB connector projects farther forward than the PCB edge.

## What holds the board

Two fixed rear stops now meet the actual PCB side shoulders. Those shoulders end 3.81 mm before the center nose; the previous keeper stops sat beyond them and allowed longitudinal drift. Two integral front catches capture the bare front corner bevels. Nominal axial clearance totals 0.30 mm (0.15 mm at each end), rather than several millimeters of travel. Side rails still support the board vertically and laterally.

## Assembly

1. With the sled outside the case and no battery beneath it, clear the two front spring slots of any print debris. Do not force the PCB over a rigid catch.
2. Press the two small front spring pads down approximately 1.6 mm while sliding the PCB into its edge rails from the USB end. The thin horizontal leaves flex; do not bend the tall teeth sideways.
3. Slide until the PCB side shoulders approach the rear stops. Release the pads; both catches must rise ahead of the bare PCB bevels. Confirm the board cannot slide out or continue past the stops. It should have only slight clearance, not a forced interference fit.
4. Retain the existing GPS/keeper assembly procedure, then insert the loaded sled and route the power cable in the existing gallery before closing the cap.
5. To remove the PCB, take the sled out, provide free space below the spring pads, depress both pads, and slide the PCB toward the USB end. Never flex the pads against the battery pouch.

## Verification and limits

The generator passes 1,231 nominal geometry checks, including PCB insertion with catches depressed, bidirectional axial retention, cap closure, power cable routing, battery insertion and unchanged screen clearance. The depressed catch fixture is a clearance model, not a simulation of bending or fatigue. The PCB perimeter comes from Heltec's V4.3.1 STEP model; other electronics retain conservative component envelopes.

The supplied sled is one watertight connected solid. Other printable files are byte-for-byte unchanged. PLA spring behavior, printer tolerance and actual fit still need the next physical print; test the catches before installing the battery. Print flat with 0.20 mm layers so the 0.80 mm spring leaves have four layers; avoid support or brim material fusing the spring slots.
