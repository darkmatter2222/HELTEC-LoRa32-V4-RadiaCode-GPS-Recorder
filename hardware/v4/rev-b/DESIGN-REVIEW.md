# V4 revision B — design and assembly review

Status: clean-sheet mechanical design, digital assembly checks passed. Not a physically qualified production enclosure. Supersedes the rejected top-loading revision A. Do not print the old tray, deck, bezel, or loose plungers.

## Evidence and datums

The five supplied photographs were reviewed together. They show: (1) complete hardware and sideways battery lead exit; (2) the battery cannot seat between the old corner posts; (3) screen and switch positions do not match the old face; (4) the GPS ceramic is on the opposite face from its receiver and connector, and the separate Wi-Fi antenna plugs into the back of the V4; (5) the loose deck offers no positive capture for these parts. The photographs establish arrangement and failure modes, not caliper-grade measurements.

The owner subsequently confirmed that this actual battery slides perfectly into the V2 case. That is stronger fit evidence than interpreting the battery model number. The V2 shell and lid meshes give a **69 × 37 × 11 mm unobstructed battery channel**, x=-34.5..34.5, y=-18.5..18.5, z=-5.5..5.5. Revision B preserves the complete volume and keeps fasteners outside it. It does not assume that an unwrapped 65 × 36 × 10 cell describes the wrapped pack.

Primary references:

- [Heltec V4 R2 assembly drawing, page 15](https://resource.heltec.cn/download/WiFi_LoRa_32_V4/datasheet/WiFi_LoRa_32_V4.3.1_Datasheet.pdf): PCB 51.69 × 25.40; active display 22.00 × 11.40; stock display assembly 33.00 long, 5.50 above PCB top. PCB STEP and this drawing have different completeness, not interchangeable overall envelopes.
- [Heltec V4 STEP directory](https://resource.heltec.cn/download/WiFi_LoRa_32_V4/3D/), file `HTIT-WB32LAF_V4.3.1(1).step`: actual switch/connector/PCB datums. Omits stock screen protector; includes separately supplied pin headers, which are absent in the owner's photos and excluded here. `board-components.json` records conservative component bounds, not a generic rectangular placeholder board.
- [Heltec GPS model](https://resource.heltec.cn/download/L76K/3D/GPS-Module1.STEP): carrier 18.30 × 15.90 × 1.60; ceramic 15 × 15 × 2; assembled model thickness 7.20. The 10.1 × 9.7 dimensions on the sales page describe the receiver itself, not the whole carrier.
- [Meshnology battery](https://meshnology.com/products/3-7v-3000mah-rechargeable-battery-for-arduino-esp32): identity/capacity reference; physical fit is grounded in the owner's V2 trial, not an assumed model-code size.

Coordinates in the design: X along the board from USB to GPS, Y across the case, Z toward the screen and GPS ceramic. PCB STEP transform: X−32, Y unchanged, Z+12.5. Switch centers x=-29.8409, y=±7.9058, top z=15.0201. The display window shares the drawing's active-area center, x≈-1.89, y=0. Stock display bracket remains installed.

## Constraints and retention

- **Battery:** continuous V2 channel, no screw bosses entering the pouch space, full rear support, rigid end stops. Leads travel through the separate upper side gallery at the USB end. No zip tie or rigid preload on the pouch. Any anti-rattle shim must fit the residual clearance without compressing the cell; the owner's existing fit is the starting point.
- **Main board:** edge grooves constrain Y and Z; a keeper at the GPS end and USB-cap stop lands constrain X. Contact is limited to the unused outer PCB edge band. Keep soldered header pins absent. Small assembly clearances are intentional; captive thin pad/shim lands permit removal of residual axial play after the rail coupon establishes printer fit. Do not tighten a screw against the PCB or display glass.
- **GPS:** separate carrier-edge grooves with ceramic up (+Z), not underneath or touching the main board. Lower supports touch the PCB edges, not the receiver can. The fixed rear lip and removable front tabs capture the exposed PCB ends with at least 0.45 mm longitudinal clearance from the ceramic. A positive far stop and removable keeper retain the module. No pressure on its central solder bump or patch surface.
- **Buttons:** two integral rounded flexure paddles in the removable USB cap; no loose plungers. Nominal beam thickness 0.8, effective length about 11.3; 0.30 rest clearance to the switch, 0.60 mechanical travel stop. Simple cantilever strain estimate 1.5*t*deflection/L²≈0.6% at full travel. This is a screening calculation, not fatigue or force qualification for printed PLA. Stop ledges carry overtravel load into the cap. Print the button bridge flat in XY; do not print the beams vertically across layer interfaces.
- **Wi-Fi antenna:** dedicated nonmetallic side sleeve, separated from the battery, with a wire relief and roof capture. The supplied heat-shrink radiator's exact dimensions are not published in the located Heltec documents; the sleeve is explicitly a fit sample and its usable opening is reported. RF performance and actual radiator fit remain checks, not claims inferred from a photograph.
- **LoRa:** optional nose bulkhead pilot, with a solid thin membrane when unused. Nut/washer load goes into the reinforced case, not the board's U.FL. Connector-body clearance is modeled separately. Check the supplied pigtail against the port gauge before opening the membrane; do not drill with electronics installed.
- **Car mount:** original 25mm ball, windshield pad and split jaws remain byte-identical. A new device cradle keeps the old socket interface, M4 insert pattern, and matching jaw parts while accommodating the longer device. Existing keeper is reused in a new location.

## Assembly review order

1. Print small fit coupons first, with the intended PLA, layer height, nozzle and extrusion settings. Deburr rails without widening them indiscriminately. Check the stock board/protector and bare battery independently. Install all heat-set inserts with electronics removed; let them cool.
2. With the carriage out and keeper removed, slide GPS into its separate edge grooves from the USB-facing entrance; ceramic faces +Z. Do this while the main board is absent. Do not drag the ceramic across anything.
3. Slide the main board into its edge grooves from the USB end. Keep the stock screen protector on. The GPS-end stop is established by the keeper; the front stops arrive with the end cap.
4. Connect the GPS harness with both modules seated and the keeper still off. Orient keyed housings correctly. Fan the wires in the open connector bay, allowing the orientation change without pulling terminals, folding the ceramic onto the MCU, or trapping the bundle between PCB and battery. Push connector housings, never wires. The stock harness length and bend stiffness must be checked physically; the rigid-body CAD cannot prove this.
5. Install the two-screw board/GPS keeper from above. Route the Wi-Fi lead through its relief, place the radiator in the side sleeve, and seat the sleeve on its carriage supports. The shell roof captures it after insertion. Keep coax off the ceramic face and away from switch flexures.
6. Optional LoRa: fit the bulkhead into the empty shell and route the pigtail in the reserved side/nose space. Connect to the board before closing, leaving a service loop. If its cable cannot reach without tension during insertion/removal, leave LoRa uninstalled until a suitable pigtail is fitted. Do not force a short cable.
7. Slide the populated carriage through the USB end into the shell. Do not plug in USB during insertion. Inspect lead routing and verify the screen is centered before adding the battery.
8. Slide the battery into its original-size lower channel; take its sideways leads into the USB-end gallery, then connect BAT. The pouch must not be squeezed, bowed, or used to push the board into position.
9. Install the USB cap horizontally. Its integral stems pass above the switch tops at rest; the front lands capture the carriage/PCB. Tighten the two M3 × 10 end screws gently against their structural shoulders. Confirm both switches click and return without preload. USB plug must reach fully without forcing its molded boot against the cap.
10. Fit the case to the new device cradle, with its keeper open; close the keeper and reuse the original ball/jaws. Remove USB and external antenna before releasing the device if they obstruct withdrawal. Reverse the above sequence for service; never pull the carriage by its wires.

## Digital versus physical evidence

The generator checks watertight connected printable bodies, the entire original battery-bay void, board/bracket/GPS envelopes, button rest clearance, and sampled translations during board, GPS, carriage, cap and device-cradle insertion. It records each check in `review/checks.json`. These are rigid-body, nominal-size checks; sampling alone is not a continuous collision proof and does not predict flexible-wire movement, printer errors, vibration, press-fit force, RF behavior, or fatigue. Physical fit coupons and assembly checks remain necessary before a full build is called validated.

PLA is suitable for the requested bench fit and flexure experiments. A printed PLA case/mount has not been qualified for a parked car's heat; a good room-temperature fit does not establish that property.

## Second-pass results

The digital review caught and corrected insertion obstructions at the USB-end screw bosses, the original proposed PCB loading direction through the GPS rails, overlapping keeper/screw-head envelopes, and an unsupported antenna sleeve location. The final sequence loads GPS first, then the PCB from the opposite end, then the keeper, then the populated carriage. Separate locators and end stops now capture the antenna sleeve. The thicker USB cap provides a plug-and-wire gallery, rather than assuming an unplugged socket represents the installed battery harness. The screen opening is chamfered to improve oblique viewing.

The final body is **91 × 45 × 31.5 mm**, with the LoRa reinforcement inside the nose rather than adding an external boss. PRINT exports put the shell nose-down and the cap button-face-down. Local supports are still needed under the carriage's antenna shelves and raised keeper bridge; they are identified in the print guide. The stock Wi-Fi radiator's dimensions and flexible-harness behavior remain unverified: neither a photo nor a bounding box can establish those.

Validation record: the final generator run passed **735 nominal geometry/assembly checks**. The offline HTML viewer was exercised in headless Chromium across all eight assembly stages and its progress slider with no JavaScript errors. These results do not replace a printed fit test or flexible-harness trial.
