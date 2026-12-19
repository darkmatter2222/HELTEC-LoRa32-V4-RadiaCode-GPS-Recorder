# V4 enclosure — FIT PROTOTYPE

Do not order a final print from these files yet. The battery rating is confirmed only as approximately 3000 mAh / 3.7 V / 11.1 Wh. **65 × 36 × 10 mm is a provisional packing envelope, not a decoded or measured battery model.** GPS carrier 18 × 18 × 8 mm and button positions are also unconfirmed. Edit `layout.json` after measurement and rerun `build.py`.

The main enclosure retains the previous 75 × 41 × 29 mm envelope and chamfered front edges so the existing Rev02 slide cradle can be reused. The LoRa boss is enabled by default; set `lora_mount` false for the version without it. It adds 3 mm at the insertion end (78 mm maximum length including boss), excluding the actual antenna. The ball remains 25 mm; socket 25.3 mm; clamp holes 41 × 19 mm. Frozen windshield and jaw STL hashes are checked by the generator. Do not scale them.

The rear face is a continuous, flat 2 mm wall with no four-square mounting features. The generator verifies that wall. The installed ball and jaws remain unchanged.

![Flush rear face of the V4 enclosure](../../docs/assets/case-rear.png)

## Packaging

- Battery at the rear, below a removable 1 mm deck. Keep leads out of clamp and screw paths. Nominal pack has 1 mm vertical space to the deck; this is not enough to excuse an oversized or swollen pack.
- Board and stock display bracket sit above the deck; preserve the stock Wi-Fi/BLE FPC and its cable. Use insulating foam to locate the board after verifying actual bracket dimensions. Do not peel or fold the antenna against the battery or a metal insert.
- GPS carrier sits at the opposite end from USB, ceramic patch facing outward through plastic. Confirm carrier, plug and cable dimensions, sky-facing orientation in the car, and clearance from the Wi-Fi antenna before printing final hardware.
- USER is a separate captive plunger. RESET is recessed. Both have a nominal 0.4 mm gap to the assumed switch surface. Validate at least that gap with the real board; neither switch may remain pressed when assembled.
- Optional LoRa SMA bulkhead uses a short U.FL-to-SMA pigtail. Verify the actual bulkhead diameter, thread length and flats; the prototype has a 6.4 mm round bore and a provisional 9 mm diameter × 3 mm internal body envelope alongside the GPS. One bezel fastener is offset to clear it. Confirm this envelope and cable exit against the real pigtail. Tighten with a wrench holding the connector, not by twisting its cable. A friction blank is included. Confirm keeper swing and insertion with your chosen antenna/pigtail.
- USB opening and display window are provisional. The model represents envelopes, not a reverse-engineered production board.

## Parts and fasteners

`STL/01_V4_tray_PROTOTYPE.stl`, `02_V4_bezel_PROTOTYPE.stl`, two `03_*_plunger.stl` files, `04_LoRa_blank.stl`, and `05_Electronics_deck.stl`.

Bezel: four M2 × 2 mm long × 3.2 mm OD heat-set inserts (2.9 mm pilot, tune with a coupon), and M2 × 5 mm screws with head diameter <=4 mm. Check actual engagement before tightening. Insert heat must not touch battery or electronics; install them with everything removed.

Existing mount: preserve the original M4 × 16 clamp screws, 0.8 mm washers, and M4 L6 D6 inserts; do not substitute the smaller bezel inserts. Existing keeper uses its original M3 hardware. Original mount source and print files live in `../legacy-mount-rev02` and are unchanged references, not V4 case parts.

Use a heat-tolerant automotive material whose printing requirements you can meet. PETG still needs parked-car heat testing; PLA is not a final windshield enclosure material. Battery temperature and safe charging limits come from the pack manufacturer, not capacity alone.

## Rebuild and qualification

`python -m pip install -r requirements.txt`

`python hardware/v4/build.py`

Generator checks closed volumes, one connected body per part, battery/PCB/GPS placeholder clearance, frozen mount hashes, and static closed cradle/keeper clearance. It does **not** prove assembly, full insertion sweep, cable bend radius, RF performance, heat resistance or real part dimensions. The GLB is a layout preview; do not print its electronics placeholders.
