<p align="center">
  <img src="docs/assets/hero.png" alt="Heltec V4 RadiaCode GPS Recorder — compact enclosure CAD render" width="100%">
</p>

<p align="center">
  <a href="https://github.com/darkmatter2222/HELTEC-LoRa32-V4-RadiaCode-GPS-Recorder/actions/workflows/validate.yml"><img src="https://github.com/darkmatter2222/HELTEC-LoRa32-V4-RadiaCode-GPS-Recorder/actions/workflows/validate.yml/badge.svg" alt="V4 validation workflow"></a>
  <img src="https://img.shields.io/badge/target-V4.3_R2-34516b" alt="Target V4.3 R2">
  <img src="https://img.shields.io/badge/flash-16_MiB-34516b" alt="16 MiB flash">
  <img src="https://img.shields.io/badge/PSRAM-2_MiB-34516b" alt="2 MiB PSRAM">
  <img src="https://img.shields.io/badge/status-fit_prototype-e8b74f" alt="Pre-release fit prototype">
</p>

# HELTEC V4 · RadiaCode GPS Recorder

A compact, battery-powered recorder for **RadiaCode measurements and GPS tracks**. Capture over BLE, keep recordings locally, and upload them when Wi-Fi is available. Review the resulting sessions in the included map viewer. The V4 port adds a monochrome OLED, more flash, PSRAM, and an experimental native Tailscale-compatible upload path while retaining the existing windshield ball mount.

<p align="center">
  <a href="#see-the-build">Renders</a> ·
  <a href="#the-viewer">Viewer</a> ·
  <a href="#connections-and-antennas">Wiring</a> ·
  <a href="#build-the-firmware">Build</a> ·
  <a href="#native-tailnet-uploads">Tailnet</a> ·
  <a href="#validation-and-next-milestones">Validation</a>
</p>

> [!IMPORTANT]
> **Pre-release firmware and enclosure fit prototype.** Local firmware builds and simulated checks pass. Physical board operation, live tailnet uploads, antenna reception, battery dimensions, and printed fit still require qualification. The renders show real CAD with placeholder electronics—not a completed hardware build.

## What this project does

| Capability | Implementation |
|---|---|
| **Record without Wi-Fi** | BLE measurements and GPS data go to local CSV storage; pending recordings remain available for later delivery. |
| **Resume interrupted uploads** | Whole-row chunks, confirmed offsets, and final-file receipts preserve the existing `file-v1` ingest contract. |
| **Keep controls responsive** | Input, recording, uploads, and OLED transfers use separate paths; the OLED worker has queued frame buffers. |
| **Use the larger V4 memory** | Dedicated 16 MiB flash / 2 MiB PSRAM target; startup checks the detected configuration. |
| **Explore recorded sessions** | Map tracks, dose-rate colors, time controls, and session statistics in the included React viewer. |
| **Keep the installed mount** | Original Rev02 windshield ball and clamp jaws are preserved byte-for-byte. |
| **Try native tailnet uploads** | Opt-in MicroLink transport to one configured tailnet peer; on-device qualification is pending. |

## See the build

![Assembled V4 case, exploded packing layout, and case on the original windshield mount](docs/assets/enclosure-gallery.png)

**Body: 75 × 41 × 29 mm. With optional LoRa boss: 78 × 41 × 29 mm.** Dimensions exclude the external antenna and car dock. Gold is the bezel/GPS envelope, green the board envelope, and blue the battery envelope. Colors illustrate parts; they are not a required print scheme.

The back is flush, with a continuous 2 mm rear wall. The case adds a captive **USER plunger**, recessed **RESET plunger**, removable electronics deck, battery space, and an optional SMA bulkhead opening with a blanking plug. The stock display bracket and Wi-Fi/BLE FPC antenna remain assembled.

| Explore the CAD | Contents |
|---|---|
| [V4 case and assembly guide](hardware/v4/README.md) | Placement, clearances, fasteners, print cautions, and rebuild instructions |
| [Printable prototype parts](hardware/v4/STL) | Tray, bezel, USER/RESET plungers, deck, and LoRa blank |
| [3D assembly model](hardware/v4/assembly_PROTOTYPE.glb) | GLB layout model; electronics are sizing blocks, not printable parts |
| [Parametric dimensions](hardware/v4/layout.json) · [CAD generator](hardware/v4/build.py) | Adjust measured envelopes and regenerate the geometry |
| [Original Rev02 mount](hardware/legacy-mount-rev02) | Preserved ball, jaws, slide, keeper, source, and original print plates |

<details>
<summary><strong>Flush back, packing plan, fit assumptions, and fasteners</strong></summary>

![Continuous flush rear face of the case](docs/assets/case-rear.png)

![Dimensioned internal packing study](docs/assets/packing-plan.png)

| Item | Current model | Required before final print |
|---|---|---|
| Battery | Reported 3000 mAh, 3.7 V, 11.1 Wh; **65 × 36 × 10 mm placeholder** | Measure pack, lead exit, connector, polarity, and charging limits |
| Supplied GPS assembly | **18 × 18 × 8 mm placeholder** | Measure complete carrier, antenna, plug, and cable bend |
| Wi-Fi/BLE FPC | Stock bracket and antenna retained | Verify clearance from battery foil, inserts, and wiring; test reception with lid on |
| Buttons | Captive USER and recessed RESET; nominal 0.4 mm switch gap | Measure positions/heights and confirm reliable release |
| LoRa bulkhead | 6.4 mm round bore; optional 3 mm case projection | Confirm pigtail body, nut/thread dimensions, cable exit, and keeper clearance |
| Existing ball mount | 25 mm ball; original jaws retained | Verify installed Rev02 parts and full insertion/keeper motion |

| Joint | Hardware |
|---|---|
| New case bezel | Four M2 × 5 screws and M2 × 2 mm long × 3.2 mm OD inserts |
| Existing ball clamp | Original M4 × 16 screws, 0.8 mm washers, and M4 L6 D6 inserts |
| Existing keeper | Original M3 hardware |

The case generator checks closed meshes, provisional component clearance, static cradle clearance, and frozen mount hashes. It does not establish real-world fit, cable routing, RF reception, or parked-car thermal performance. See the [complete mechanical guide](hardware/v4/README.md).

</details>

## The viewer

![Actual map viewer displaying a clearly labeled synthetic demonstration session](docs/assets/viewer-demo.png)

*Screenshot of the real local React application with synthetic API data and an explicitly labeled schematic grid in place of online map tiles. It demonstrates session statistics, dose-colored tracks, and playback controls; it is not a V4 field recording, street map, or live radiation survey.*

Select sessions, color tracks by dose rate or other recorded channels, scrub through time, and inspect visible-window statistics. The API and viewer are carried forward with the recorder so the complete data path lives in one repository.

[Viewer source and setup](web/vega-tracker-viewer) · [Ingest API](api)

```mermaid
flowchart TB
    D["RadiaCode · BLE"] --> R["V4 recorder"]
    G["GPS accessory · UART"] --> R
    R --> F["Local CSV queue"]
    F --> U["Upload worker"]
    U -->|"Direct LAN / HTTPS"| A["Ingest API"]
    U -->|"Optional MicroLink tunnel"| A
    A --> V["Session map viewer"]
    A -. "Verified receipt" .-> F
```

Files are removed only after complete, verified acceptance. A missing network or failed tunnel leaves pending recordings queued. Filesystem mount errors do **not** trigger automatic formatting.

## Connections and antennas

![V4.3 R2 GPS, power, OLED, controls, BLE and antenna logical connection map](docs/assets/wiring-map.png)

[Open the scalable diagram](docs/assets/wiring-map.svg). This is a **logical signal map**, not the physical order of a cable connector. Confirm the V4.3 schematic and accessory labels before plugging in a cable; do not use wire colors as a polarity guide. The onboard OLED and switches are already wired.

| Signal | V4.3 R2 assignment | Direction / behavior |
|---|---|---|
| GPS data into ESP32 | GPIO39 | GPS **TX → ESP RX** |
| GPS data out of ESP32 | GPIO38 | ESP **TX → GPS RX** |
| GPS supply control | GPIO34 | LOW enables the rail |
| GPS wake / reset | GPIO40 / GPIO42 | Firmware drives these high at initialization |
| GPS PPS | GPIO41 | Reserved; not used by this recorder |
| OLED SDA / SCL / reset | GPIO17 / GPIO18 / GPIO21 | Built-in 128 × 64 display |
| OLED rail control | GPIO36 | LOW enables the rail |
| USER | GPIO0 | Active-low input; also affects boot mode |
| RESET | Hardware reset | A reset switch, not a second menu input |
| Battery sensing | ADC GPIO1; enable GPIO37 | Enable HIGH; nominal divider factor 4.9 requires calibration |

The electrical reference is [the V4 configuration](src/config.h), with schematic/source links and revision caveats in the [board facts](docs/MIGRATION.md#3-electrical-port-map). **Tracker V2 pin assignments are different and must not be reused.**

| Antenna system | How it fits this build |
|---|---|
| **Wi-Fi + BLE** | Keep the stock screen-bracket FPC antenna and cable. Do not assume the optional external Wi-Fi socket switches the antenna automatically. |
| **GPS** | Use the supplied receiver/antenna assembly and its matching connection. Place the patch toward the sky through plastic, with measured clearance. |
| **LoRa** | Case provision for a U.FL-to-SMA pigtail and bulkhead antenna. The current recorder firmware leaves LoRa disabled. |

### OLED controls

| Page | Shows | Hold USER |
|---|---|---|
| Stats | Dose rate, CPS, BLE, GPS fix/satellites, recorded samples | Open detector picker |
| GPS | Fix, satellites, coordinates, speed, HDOP | Advance to next page |
| Storage | Used space, upload queue, sent count, latest result | Request synchronization |
| Dose | Cumulative dose | Reset accumulated trip dose |
| Devices | Detected devices and Cancel | Select highlighted entry |

A short USER press advances pages or moves the picker selection. RESET restarts the board. [OLED implementation](src/ui_oled.cpp).

## Build the firmware

The explicit target is **Heltec WiFi LoRa32 V4.3 R2**, with 16 MiB flash and 2 MiB PSRAM. The separately sold R8 is not assumed. The build uses pinned PIOArduino/Arduino 3.3.7 + ESP-IDF and NimBLE-Arduino 2.3.7, with one BLE host stack.

From the repository root:

```bash
python -m venv .venv
# Activate .venv using your shell's activation command.
python -m pip install -r scripts/requirements-qualify.txt
python -c "from pathlib import Path; Path('src/secrets.h').open('xb').write(Path('src/secrets.h.example').read_bytes())"
```

Edit ignored `src/secrets.h` with your Wi-Fi and ingest settings. Keep tailnet disabled for the initial hardware bring-up. Then build:

```bash
pio run -e heltec_v4_r2
```

> [!NOTE]
> Do not overwrite an existing `src/secrets.h` when updating a configured checkout. Never commit Wi-Fi credentials, tailnet keys, NVS dumps, or credential-bearing firmware images.

Before flashing, follow the [qualification checklist](docs/QUALIFICATION.md): confirm the board revision and detected memory, then verify OLED, buttons, GPS and BLE. Do not flash the old Tracker V2 image or partition table onto the V4. Provision a blank filesystem deliberately; preserve any existing recordings.

<details>
<summary><strong>Memory layout and diagnostic commands</strong></summary>

| Region | Allocation |
|---|---|
| NVS | 84 KiB |
| Application slots | Two × 3 MiB |
| LittleFS recordings | 9.5 MiB |
| Coredump | 64 KiB |

[Partition table](hardware/partitions_v4_16mb.csv). Reserved slots do not implement an OTA update workflow. Recording retention depends on actual row size and overhead, and is not yet measured on the V4.

The serial `MEM` command reports internal free/minimum/largest-block memory, PSRAM availability, and loop stack margin. Static build RAM use is not a runtime memory budget; validate sustained BLE + GPS + storage + uploads together.

</details>

## Uploading while charging

Firmware **4.0.0-alpha.2** allows an upload cycle when charging is inferred, even below the normal 3.60 V upload threshold. Without detected charging, the battery-only gate opens at 3.60 V and closes at 3.45 V or below. Charging permission never primes that battery-only latch.

The current hardware integration infers charging from **two consecutive voltage increases of at least 10 mV**, evaluated at upload-cycle checks. At the default 60-second cadence, a steady charging ramp typically needs three observations (about two minutes). A flat/falling reading clears the override at the next check; invalid readings block uploads. This is **not direct USB detection**: slow or flat charging may not qualify, and voltage recovery after a load change can resemble charging. A USB cable alone does not guarantee the override. Hardware validation remains required.

Use serial `WIFISTAT` to inspect `gate`, `vbat`, `chg` and `skip`. A failed or blocked upload keeps its recordings queued. See [charging-gate validation](docs/validation/charging-upload-gate.md).

## Native tailnet uploads

The extra memory makes a native integration worth testing. This project uses **[MicroLink](https://github.com/CamM2325/microlink)**, a third-party Tailscale-compatible ESP-IDF component, rather than the official desktop/Linux client. It is **experimental and disabled by default**.

| Behavior | Current implementation |
|---|---|
| Destination | One configured numeric tailnet address in `100.64.0.0/10` and one port |
| Upload transport | HTTP inside the component's encrypted tunnel; no second TLS layer |
| Tunnel failure | Keep files queued; no public-endpoint fallback |
| Direct mode | Existing LAN and certificate-verified HTTPS profiles remain available with tailnet disabled |
| Still to qualify | Registration, direct/DERP delivery, hotspot handover, identity expiry, and R2 memory under combined load |

Follow [the tailnet setup guide](docs/TAILNET.md) for provisioning, endpoint configuration, and limits. A successful build is not evidence of live tailnet delivery.

## Validation and next milestones

[Detailed local validation report](docs/validation/2026-12-19.md) · [GitHub Actions](https://github.com/darkmatter2222/HELTEC-LoRa32-V4-RadiaCode-GPS-Recorder/actions) · [Hardware acceptance checklist](docs/QUALIFICATION.md)

| Check | Recorded local result |
|---|---|
| V4 firmware | Alpha.2 default configuration builds; initial port also built with tailnet enabled |
| Native logic | 250 cases across 18 suites; no failures |
| Simulated ingest | 23 tests pass, including firmware-generated CSV replay; no skips |
| Qualification helpers | 14 tests pass |
| Viewer trace checks | Success, failure, and privacy checks pass |
| CAD validation | Closed meshes, provisional clearances, and frozen mount hashes pass |
| Real board / real tailnet / printed fit | **Pending** |

The workflow badge above reflects current remote CI; this table records the local validation run. Next milestones are measured component fit, board bring-up, verified multi-chunk tailnet delivery, and an installed-car endurance test.

<details>
<summary><strong>Run the checks locally</strong></summary>

```bash
# Generate the delivery fixture during native tests, then replay it in ingest tests.
# POSIX shell (PowerShell equivalent follows below):
export TRACKER_FIXTURE="$PWD/upload-fixture.bin"
pio test -e native
python scripts/check_ingest.py
python scripts/check_qualify.py
node scripts/check_viewer_trace.mjs

python -m pip install -r hardware/v4/requirements.txt
python hardware/v4/build.py
```

In PowerShell, set `$env:TRACKER_FIXTURE = Join-Path (Get-Location) "upload-fixture.bin"` before running the checks.

If `TRACKER_FIXTURE` is unset, fixture replay can be skipped; do not report that as full replay coverage. See the [validation report](docs/validation/2026-12-19.md) for the standalone native runner and original results.

</details>

## Project guide

| Path | Purpose |
|---|---|
| [`src/`](src) | Firmware, board configuration, OLED, GPS, BLE, storage, upload and tailnet adapter |
| [`boards/`](boards) | Explicit V4 R2 board definition |
| [`hardware/v4/`](hardware/v4) | New case source, prototype meshes, and fit assumptions |
| [`hardware/legacy-mount-rev02/`](hardware/legacy-mount-rev02) | Preserved car-mount reference |
| [`api/`](api) · [`web/`](web) | Ingest service and session viewer |
| [`test/`](test) · [`scripts/`](scripts) | Logic tests, replay checks, diagnostics and documentation tools |
| [`docs/`](docs) | Migration facts, tailnet setup, qualification and visual assets |

### Provenance

Firmware, API, viewer, and baseline tests originate from [HELTEC Wireless Tracker 2.0 RadiaCode GPS Recorder](https://github.com/darkmatter2222/HELTEC-Wireless-Tracker-2.0-Rediacode-GPS-Recorder), snapshot `f62fbaec112f8583b442f96c1301152241352b2a`. This repository is a clean source import without old local secrets or Git history. The original repository is unchanged.

[Hardware research and manufacturer references](docs/MIGRATION.md#sources) · [Visual asset provenance and regeneration](docs/assets/README.md)
