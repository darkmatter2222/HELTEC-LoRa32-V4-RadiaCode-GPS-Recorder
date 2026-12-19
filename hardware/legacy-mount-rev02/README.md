# Darkmatter 2222 • Heltec Wireless Tracker V2 • Mechanical Rev 02

Read Tracker-Rev02.pdf for exploded views and the screw section. Open Tracker-Rev02-3D.html locally in a WebGL browser to rotate and disassemble. Assembly_reference_only.3mf shows fit. Print the separate plates in Print/ at 100% scale in millimeters. The PCB, cable and hardware in the illustrations are for orientation.

## First print

Start with 00_Fit_samples.3mf using the intended material and settings. For a solid PLA bench prototype use six walls, 0.16 mm layers and 100% rectilinear infill. Set these in the slicer. The files carry geometry, not a printer profile. Check the channel on your case without the cable. Reject a binding or excessively loose fit.

Check the insert maker's pilot recommendation. The dots on the coupon indicate 5.3 mm (one), 5.5 mm (two) and 5.7 mm (three). Use separate M4 L6 D6 inserts. Check for bulging, cracking, rotation or pullout after cooling. Stop if none fits. Plate 02 uses 5.5 mm. For another size replace only the slide with the selected Alternate_pilots STL, keeping the keeper and matching the plate orientation.

## Build

1. Load 01_Pocket_case as multipart geometry and map black and yellow to the CFS. Inspect text and logo layers. Use aligned Black/Yellow STL pairs as one object per pair if necessary. Retain both original M3 lid inserts and M3 × 10 screws. Install inserts before electronics. The rear face is continuous and flush.
2. Print 02_Cradle, 03_Split_clamp and 04_Ball_and_pad. Use local supports per the PDF. Clear the slides and screw passages. Fit a 5 mm long M3 insert suitable for the keeper's 4 mm pilot. Use a 0.3 mm nylon spacer, keeper, 0.6 mm washer and M3 × 10 screw. Check rotation and retention.
3. Heat-set four M4 L6 D6 inserts flush into the cradle from the glass side. Allow to cool. Capture the 25 mm ball with the upper and lower jaws. From the glass side pass four M4 × 16 socket heads with 0.8 mm flat washers through the jaws into the inserts. Each bore has a 7 mm seat and further tip relief to 10.5 mm. Tighten gradually in a cross pattern. Stop if the gap disappears or the material deforms. Use a short hex key and set the angle before bonding to glass.
4. Slide the tracker USB end first to the left stop, close the yellow keeper and plug in. Unplug before opening. Test retention over a soft surface with a dummy load. Verify driver clearance, cable slack, glass curvature, adhesive compatibility and independent tether before use. Keep clear of sightlines, airbags and controls.

## Limits

CAD checks cover nominal geometry only. No physical, road, thermal, adhesive or vibration qualification. Do not rely on solid PLA in a hot car. Retest fit with a heat-resistant material and test the mount with a dummy load before use. Remove the battery-powered tracker when parked in heat. Respect battery and charging limits.

## Rebuild

Use a working copy. Install Source/requirements.txt and run python Source/build.py, python Source/plates.py and python Source/viewer.py in order. The build overwrites STL output. PILOT can be set to 5.3, 5.5 or 5.7 for a custom build. Source/render.py is for Blender. Documentation and alternate exports are separate snapshots.

Reference meshes in Source/ are V2 geometry, with the rear shell made flush. Do not use them for the V4; use hardware/v4/rev-b/PRINT. Source repository https://github.com/darkmatter2222/HELTEC-Wireless-Tracker-2.0-Rediacode-GPS-Recorder/tree/main/hardware/stl
Case blob 1d3fbbfdebb3b358d43b3b9608cee2d665566f8a
Lid blob 6926751098d84f06047df707c699423ddd8eed45
Font license in Source/OFL.txt.
