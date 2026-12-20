> Implementation update: the destination repository now exists. Ryan confirmed the kit includes GPS and requests reuse of the approximately 3000 mAh / 3.7 V / 11.1 Wh battery. Battery dimensions, GPS carrier dimensions and button positions remain unconfirmed. Source port and fit prototypes have been merged into `main`; see README and QUALIFICATION.md for current status. The review below records the initial research and is not a hardware qualification result.

# Heltec V4 RadiaCode recorder — migration plan

Prepared for Ryan Susman • December 19, 2026

**Proposed repository: `HELTEC-LoRa32-V4-RadiaCode-GPS-Recorder`**

The port is feasible enough to proceed to a hardware proof. Native tailnet operation, final enclosure fit, and battery runtime are not yet demonstrated. This review made no changes to the existing repository, deployed services, or devices.

## 1. Baseline and evidence

Use the existing repository's `main` snapshot at **f62fbaec112f8583b442f96c1301152241352b2a** as the reviewed baseline. It identifies firmware 3.0.0 and ingest API 0.10.0. Recheck the source branch for changes before import. Preserve the RC4-derived resumable uploader, storage recovery, asynchronous input/recording/display separation, diagnostics, and tests. The existing release explicitly leaves vehicle qualification pending; the new board must earn its own hardware qualification.

Reviewed: repository tree and branches, build configuration, partition table, board configuration, GPS implementation, display/input implementation, recording and upload paths, RadiaCode integration points, delivery helpers, API route/receipt contract, release workflow, agent instructions, and car acceptance runbook. This is a migration assessment, not a line-by-line security audit or a completed firmware build.

**The car mount files were found.** The repository retains the older V2 case/lid reference meshes, with a flush rear face. The later windshield mount is in the saved **Tracker-Rev02.zip** package, including editable `Source/build.py`, assembly documentation, STL parts, and 3MF print plates. That package was downloaded and inspected; its relevant STL bounds were checked directly.

## 2. Hardware facts and remaining identification

| Item | Existing Tracker V2 | New target / consequence |
|---|---|---|
| Processor | ESP32-S3FN8 | Photo appears to show ESP32-S3R2 and PCB V4.3; verify electronically at bring-up |
| Flash | 8 MB; current partition table uses that capacity | R2 V4 has 16 MB; firmware, OTA and recorded data share it |
| PSRAM | No PSRAM in the configured V2 target | R2 has 2 MB; the separately sold R8 has 8 MB. Do not configure R8 from the V4 name alone |
| Internal SRAM | ESP32-S3 internal memory | Remains a separate constrained resource; PSRAM does not replace all internal allocations |
| Display | 160 × 80 color ST7735 | Plan for the V4's 128 × 64 monochrome OLED; replace driver and layouts |
| GPS | Onboard UC6580 | Separate receiver plus antenna and cable required |
| Controls | GPIO0 user input | USER is GPIO0; RESET is hardware reset, not a second menu input |
| Wi-Fi / BLE | Shared 2.4 GHz radio | Preserve the V4 screen-bracket FPC antenna and its clearance |
| LoRa | Not part of current recorder application | Reserve case provision; keep the radio disabled in the initial port |

Memory facts are from Heltec's R2 documentation and V4.3 schematic [S2–S4]. Final board configuration must log the detected chip, flash and usable PSRAM rather than trusting a shopping listing. A board without working PSRAM must report that condition explicitly.

Heltec lists its L76K accessory as V4-compatible [S5]. It is the provisional mechanical reference, not confirmation that Ryan owns that exact receiver. The product's approximately 10 mm dimension describes the receiver module; it must not be treated as the complete carrier, ceramic antenna and connector envelope. Measure the assembled accessory and cable. The accessory page includes pin illustrations for other carriers; use the V4.3 schematic for this board.

## 3. Electrical port map

Use a dedicated V4.3-R2 board definition. The following mapping is based on the V4.3 schematic and cross-checked against Meshtastic's V4 implementation [S4, S7]. Confirm it on the actual board during bring-up.

| Function | V4.3-R2 GPIO / behavior |
|---|---|
| OLED SDA / SCL / reset | 17 / 18 / 21 |
| OLED supply control | 36, active low |
| ESP UART RX, from GPS TX | 39 |
| ESP UART TX, to GPS RX | 38 |
| GPS power / wake / reset / PPS | 34 active low / 40 / 42 / 41 |
| Battery ADC / divider enable | 1 / 37, enable high |
| USER | 0, active low |
| LoRa CS / SCK / MOSI / MISO | 8 / 9 / 10 / 11 |
| LoRa reset / busy / DIO1 | 12 / 13 / 14 |
| V4.3 RF front end | Reserve 2, 5 and 7; use revision-specific driver if enabled |

The old `config.h` uses GPIO38–42 for TFT, GPIO33/34 for GPS, GPIO2 for battery sensing enable, and GPIO21 for backlight. Those assignments must not run on the V4. The old fallback also silently selects V1.2 when no known target is defined; replace that with an explicit target requirement. Remove the legacy SD probing path from the new default.

Heltec's documents contain inconsistent labels: one GNSS connector drawing identifies a different supply-control GPIO, and the ADC formula is inverted in the text. Use the V4.3 circuit as the reference: nominal divider factor is 4.9, then calibrate against a meter. Never transfer the old empirical calibration blindly.

## 4. Tailscale approach and feasibility gate

MicroLink is an **unofficial, beta Tailscale-compatible ESP-IDF component**, not the desktop client [S8]. It requires IDF 5.3+ and strongly recommends PSRAM. Its documented limitations include bounded peer tracking, no Tailscale SSH/Taildrop, and no use of other nodes' subnet routes. Its maintainers' tests do not establish this recorder's combined workload.

Use a directly reachable tailnet peer for the ingest server, prioritize that peer, and test both direct and DERP-relayed uploads. Measure internal heap, largest free block, task stack margins and PSRAM during registration and transfer. Validate actual HTTP transport integration; a successful ping does not prove uploads. Keep offline recording independent of tunnel availability. Preserve TLS verification and application authentication. Review node identity persistence, key expiry and peer changes. [S8]

The current project pins PlatformIO espressif32 6.13.0, Arduino and NimBLE-Arduino 1.4.3. The proposed destination is a pinned ESP-IDF build with Arduino as a component, retaining reusable Arduino code. Espressif documents that arrangement [S9]. Select and lock a compatible Arduino/IDF/NimBLE combination after a compile experiment; do not upgrade everything to an unpinned latest version.

First implementation experiment:

1. Boot the exact board, verify flash/PSRAM, display, both switches and GPS bytes/fixes.
2. Connect RadiaCode BLE and record locally at the existing cadence.
3. Join the tailnet while those tasks continue.
4. Deliver a sealed multi-chunk recording through the same file-v1 API and verify its final receipt.
5. Interrupt the hotspot, recover over home Wi-Fi, and resume without losing recordings or stalling buttons.

The existing uploader disconnects Wi-Fi between cycles. Introduce a network manager that owns Wi-Fi and tunnel lifecycle; the upload worker must not tear down an active tunnel unexpectedly. Keep the powered/always-reachable mode and any battery-saving behavior explicit. If native integration fails qualification, report the blocker before changing architecture. A gateway is a possible alternative, not an assumed substitute for the requested native client.

## 5. Firmware and service migration

| Area | Preserve | Change |
|---|---|---|
| RadiaCode | Device selection, protocol, polling, reconnect logic | Adapt NimBLE APIs/configuration to the pinned new framework; retest the actual detector |
| GPS | NMEA parser, freshness, epoch/bearing and gap behavior | New UART/rail pins, receiver-specific startup and baud handling |
| Input | Debounce, short/long press and independent capture | Physical button geometry; retain bootloader access and reset behavior |
| UI | Stats, GPS, storage, dose and device picker | Legible 128 × 64 monochrome pages and compact network status |
| Storage | Daily files, immutable pending files, recovery and receipt-based removal | 16 MB partitions, metadata sizing and measured capacity |
| Upload | Whole-row chunks, confirmed offsets, final-file receipt | Transport adapter, tunnel state and connection lifecycle |
| Diagnostics | Trace IDs, failures, queue/drop counters | Add internal/PSRAM memory, tunnel stage, peer/path and reconnect metrics |
| API / viewer | Existing schema, file-v1 archive and map behavior | Board/firmware identification as needed; avoid breaking existing V2 units |
| Tooling | Host logic tests and useful serial acceptance tools | Correct target names, build/flash workflow and OLED rendering fixtures |

Start with a provisional flash budget of **two 3 MiB application slots**, approximately **9.5 MiB LittleFS**, and the remaining space for boot/partition metadata, NVS and diagnostics. Produce the actual CSV only after checking alignment and built-image size. At 70–160 bytes per second, 9.5 MiB with a 15% reserve represents roughly **15–34 hours** before filesystem and diagnostic overhead. Measure real rows rather than promising doubled retention. OTA rollback and power-loss tests must pass before enabling unattended updates.

OLED frames are only 1,024 bytes at 1 bit per pixel. Retain asynchronous presentation and physical-input timing measurements; move larger noncritical buffers to PSRAM selectively. Network and radio allocations may still need internal SRAM.

Copy the API and viewer source for project completeness, but continue using the existing compatible service during initial qualification. Do not deploy a second database or overwrite production configuration as a side effect of creating the repository. Give the V4 its own device identity and test coexistence with V2 recordings.

The source instructions contain legacy credential-bearing setup sections. Import reviewed source with clean example configuration and scan the proposed initial commit. Do not copy credentials, private logs, data, or secret-bearing firmware/ELF files. Record the source commit and attribution; do not blindly carry old Git history into a new public repository. Rewrite the one-off V3 release workflow for the new repository.

## 6. Preserve the installed car mount

**Freeze the windshield ball/stem/pad.** Reuse its original mesh unchanged. Preserve the two clamp jaws and mating socket dimensions; redesign only the device-side carrier if a smaller body needs it.

| Rev02 interface | Verified value / source part |
|---|---|
| Ball | 25 mm diameter, `07_Windshield.stl` |
| Socket reference | 25.3 mm diameter in `Source/build.py` |
| Clamp bolt pattern | 41 × 19 mm |
| Clamp fasteners | Four M4 × 16 screws with 0.8 mm washers |
| Inserts | Four M4 L6 D6; existing pilots 5.3/5.5/5.7 mm |
| Jaws | `05_Jaw_upper.stl`, `06_Jaw_lower.stl` |
| Existing case | 75 × 41 × 29 mm combined shell/lid bounds |
| Existing slide clearance | 41.8 mm wide × 30.05 mm deep before pads |

Two compatible packaging paths remain available: retain the existing outer case interface and entire cradle, or shrink the handheld body and replace only its slide/keeper while retaining the ball and jaws. Select from the actual packing model. Either way, the adhesive pad and ball already installed in the car stay in place. Confirm that the installed mount is this recovered Rev02 version before claiming physical interchangeability.

Frozen mesh SHA-256 references:

```text
07_Windshield.stl  f99c6b24aee919efd4b6737045b679ab43d05c519c9c34d67d2ddb1e1c92523b
05_Jaw_upper.stl   7e78948ff5b0e9c458962279f8a2f03a0f6d8186ac567951f116e2eb9a0aee3e
06_Jaw_lower.stl   67b6fc265bd9c6728d6ecca37471f2f3032e0789a583e10e7435ce13ac7bced2
```

## 7. Compact enclosure specification

**Original design budget (superseded by the physical trial): 75 × 41 × 29 mm. Revision B uses 91 × 45 × 31.5 mm**, excluding the car dock and any external antenna. This is a target, not a fit claim. Board bracket, GPS carrier, ceramic patch, cable bends, USB plug and battery must be modeled as full solids with assembly clearances.

- Retain the factory screen bracket and integrated Wi-Fi/BLE FPC. Keep the antenna region free of battery foil, clamp metal, inserts and packed wiring. Use ordinary nonconductive filament around antennas. Compare reception open and enclosed. The optional external Wi-Fi socket is not an automatic antenna switch [S6].
- Place the GPS patch toward the windshield/sky with a plastic cover and suitable clearance, away from the mount block and battery. Use a keyed removable tray and cable channel. Choose position using actual receiver geometry and mounted orientation, not a generic rectangle under the battery.
- Add a captive **USER button cap** with guided motion, anti-rotation, mechanical travel stop and reliable return. Add a separate **recessed RESET cap**, accessible without removing the case. Prevent lid preload from holding either switch. Check boot with USER released, deliberate bootloader entry and use with USB connected.
- Provide a reinforced optional **LoRa bulkhead mount** with a replaceable blanking plug. Use a short U.FL-to-SMA pigtail and anti-rotation feature so antenna torque goes into the case, not the PCB connector. Put it clear of the slide path, buttons and GPS patch. Select hole, nut clearance and cable radius from the actual pigtail drawing. Radio remains disabled until intentionally configured with a suitable antenna.
- Preserve USB strain clearance and removal while docked. Keep button and antenna features outside keeper travel. Use removable service access without trapping the antenna cable across a seam.
- Keep the existing black/yellow styling as a cosmetic layer after fit is proven. Produce individual STLs, multipart 3MFs and reproducible CAD source. Do not scale the finished body to adjust fit.
- Use the existing insert sizes where practical. Print small button, rail and connector-fit samples first. Validate the final material under vehicle heat and vibration; the previous PLA prototype is not a vehicle qualification.

## 8. Work sequence and acceptance

| Stage | Deliverable | Exit condition |
|---|---|---|
| A — import | New repository, provenance and clean configuration | Reviewed source snapshot, preserved mount assets, no credentials |
| B — board support | Explicit R2 target, memory report, OLED/GPS/input | Correct hardware detected; pins and rails verified |
| C — recording | BLE + GPS + LittleFS port | Fresh samples, responsive controls and preserved pending data |
| D — tailnet | Native tunnel and upload adapter | Multi-chunk verified delivery, direct/relay and reconnect evidence |
| E — enclosure | Dimensioned packing model, buttons, antenna provision, cradle | Collision/assembly checks and printed fit samples pass |
| F — qualification | Host tests, physical tests and endurance report | Outage/resume, cold start, GPS/RF reception, eight-hour run and thermal/mechanical checks |

Retain the existing 238-case host suite as a baseline and adapt/add tests for changed logic. Run API tests against isolated storage. Treat a build as build evidence only. Require no unexplained resets, no lost pending files, no input/sample queue drops, stable memory trends, and the existing responsiveness goals: polling gap ≤30 ms and dispatch/completed display update ≤100 ms. Measure button presses physically as well as synthetically. Preserve recorded GPS gaps and prove recovery after loss of fix.

Case acceptance includes repeatable USER/RESET return, no accidental held-at-boot input, accessible USB, correct GPS cable mating, Wi-Fi/BLE performance with the lid on, GPS acquisition in installed orientation, and an antenna installed/removed without loading U.FL. Test combined mount angles and cable movement, not only single-axis CAD sweeps.

## 9. Inputs still needed before freezing hardware

1. Exact GPS accessory, including board/patch/connector measurements and cable length. L76K is only the provisional reference.
2. Battery is included by request; measured dimensions, lead exit, connector polarity and cell charging limit remain to be confirmed. The V4.3 schematic indicates about 540 mA nominal charging; a smaller battery must tolerate the actual charge configuration.
3. Confirm the recovered Rev02 mount matches the installed ball assembly. No replacement car ball is planned.
4. Electronic confirmation of R2/R8, flash and PSRAM when the board is connected.
5. Actual LoRa pigtail/antenna connector dimensions before final hole and reinforcement sizing.

These inputs block final CAD or hardware configuration where applicable; they do not block source preparation and the firmware architecture work. The destination repository now exists; implementation is on `main`.

## Sources

- **S1 — reviewed firmware:** https://github.com/darkmatter2222/HELTEC-Wireless-Tracker-2.0-Rediacode-GPS-Recorder/tree/f62fbaec112f8583b442f96c1301152241352b2a
- **S2 — R2 board overview:** https://wiki.heltec.org/docs/devices/open-source-hardware/esp32-series/lora-32/wifi-lora-32-v4/
- **S3 — V4 datasheet:** https://s.heltec.cn/download/WiFi_LoRa_32_V4/datasheet/WiFi_LoRa_32_V4.3.1_Datasheet.pdf
- **S4 — V4.3 circuit:** https://resource.heltec.cn/download/WiFi_LoRa_32_V4/Schematic/HTIT-WB32LAF_V4.3.pdf
- **S5 — GPS accessory:** https://heltec.org/project/l76-gnss-module
- **S6 — antenna instructions:** https://wiki.heltec.org/docs/devices/open-source-hardware/esp32-series/lora-32/wifi-lora-32-v4/frequently-asked-questions
- **S7 — independent board implementation:** https://github.com/meshtastic/firmware/blob/develop/variants/esp32s3/heltec_v4/variant.h
- **S8 — embedded tailnet component:** https://github.com/CamM2325/microlink
- **S9 — Arduino/IDF integration:** https://docs.espressif.com/projects/arduino-esp32/en/latest/esp-idf_component.html
- **S10 — recovered mechanical source:** https://chatgpt.com/library?file_id=libfile_fde3_f-55b193768aac819198a24149ca01c9e7_56b8f8f19e288191aec8d5b5cf8633c0&account_id=personal

Mechanical values above are from the recovered package, not inferred from photographs. Fit, runtime and combined network performance remain to be measured on the physical assembly.

## Mechanical revision B

The first V4 tray failed the owner's physical trial. It is withdrawn. See [the replacement rail enclosure](../hardware/v4/README.md) and [its assembly review](../hardware/v4/rev-b/DESIGN-REVIEW.md). The owner confirmed that the same actual battery fits the V2 channel; that channel is preserved. The new device cradle replaces the original upper slide while retaining the installed ball and split jaws.

## Physical enclosure feedback: revision C

The owner assembled revision B and confirmed board/GPS and button fit, but the SMA base failed to fit and the shell was too bulky. Revision C retains the battery/board datums with an 88 × 43 × 27.2 mm contoured body, a tighter screen aperture shifted +Y 1.5 mm (USB left), and an accessible 12.2 mm LoRa-base pocket below GPS. See [current assembly instructions](../hardware/v4/README.md). Use the complete revision-C shell/cap/sled/cradle set; the existing ball/jaws stay unchanged.

## Revision C.1 battery wiring correction

Physical feedback identified a battery/pigtail contact and an obstructing power-lead loop. Current files add a local cap pocket and rounded wire route, outward LoRa mounting offset, keyed battery guard and separate coax riser. Maximum case length is now 94 mm with local projections; width/height and the original battery bay remain. Follow the current assembly guide, and do not force the battery or use cap screws to compress a wire loop.
