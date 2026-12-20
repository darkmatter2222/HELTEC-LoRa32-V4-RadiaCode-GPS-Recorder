<p align="center">
  <img src="images/assembled-build.webp" alt="Four photos of the assembled Heltec V4 recorder with external antenna beside a yellow RadiaCode" width="100%">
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
  <a href="#real-build-and-oled-screens">Photos</a> ·
  <a href="#see-the-rebuilt-enclosure">Renders</a> ·
  <a href="#the-viewer">Viewer</a> ·
  <a href="#connections-and-antennas">Wiring</a> ·
  <a href="#build-the-firmware">Build</a> ·
  <a href="#native-tailnet-uploads">Tailnet</a> ·
  <a href="#validation-and-next-milestones">Validation</a>
</p>

> [!IMPORTANT]
> **Pre-release firmware and enclosure fit prototype.** Local firmware builds and simulated checks pass. The owner-supplied photos below show the powered printed build and its OLED pages. Live tailnet uploads, antenna performance, durability and final fit still require qualification. The renders show the rebuilt rail enclosure with documented electronics envelopes; the battery channel matches the owner-tested V2 geometry.

## Real build and OLED screens

The assembled recorder is pictured above beside a RadiaCode, with the external antenna fitted. These are photos of the physical printed build.

[![Six OLED views: live dose rate and counts, BLE device selection, accumulated dose, storage and upload status, GPS status, and another live reading](images/oled-gallery.webp)](images/oled-gallery.webp)

**OLED gallery, left to right:** top row — live readings, BLE device selection, accumulated dose; bottom row — storage/upload status, GPS fix details, live readings. The upload page displays “Upload verified”; the photo alone does not identify which network transport was used.

[Open the assembled-build gallery](images/assembled-build.webp) · [Browse all ten individual photos](images/README.md)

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

## See the rebuilt enclosure

![Same-scale comparison of printed revision B and revision C.1](hardware/v4/rev-c/review/comparison.png)

![Revision C.1 closed case, captured carriage and preserved ball mount](docs/assets/enclosure-gallery.png)

**Revision C.1 adds a real battery-wire route and isolates the pouch from the pigtail.** The main body remains 88 × 43 × 27.2 mm; local 3 mm cable pocket and 6 mm nose stand-off make the maximum envelope 97 × 43 × 27.2 mm. The cap has a rounded power-lead channel, the LoRa mounting face moves outward, and a removable keyed guard closes the battery-stop gap. A separate coax riser keeps the antenna lead out of the battery bay. The proven board/GPS positions, button and screen datums remain unchanged.

The installed windshield ball and split jaws remain byte-identical. The larger device uses a new cradle. The back stays flush; the optional LoRa port is a reinforced, closed pilot in the GPS nose.

| Explore the CAD | Contents |
|---|---|
| [Assembly and printing guide](hardware/v4/README.md) | Loading order, PLA orientations, inserts, screws and fit coupons |
| [Engineering review](hardware/v4/rev-c/DESIGN-REVIEW.md) | Photo findings, Heltec CAD/drawing sources, retention and qualification limits |
| [Interactive assembly review](hardware/v4/rev-c/Assembly-Review.html) | Download/open locally; orbit, explode and animate each loading stage |
| [Print-oriented parts](hardware/v4/rev-c/PRINT) | Shell, cap with flexures, guided carriage, keeper, new cradle and fit coupons |
| [3D assembly](hardware/v4/rev-c/assembly_REVIEW.glb) | CAD with documented electronics envelopes; not a plate of printable parts |
| [Geometry checks](hardware/v4/rev-c/review/checks.json) | Component clearances, mated-plug reservations, insertion stages, fastener/tool access and mount hashes |

<details>
<summary><strong>See the internal retention and buttons</strong></summary>

![Guided electronics carriage and integral-button cap](hardware/v4/rev-c/review/carriage.png)

![Open LoRa connector hole](hardware/v4/rev-c/review/lora-port.png)

![Power-wire routing inside the cap](hardware/v4/rev-c/review/power-routing.png)

![Integral flexure buttons](hardware/v4/rev-c/review/buttons.png)

The original downloadable tray/deck/bezel/plunger set has been withdrawn. Print the small rail and insert coupons before another full enclosure. The battery channel is grounded in the owner's successful V2 fit; actual printed V4 fit, stock cable movement, Wi-Fi radiator dimensions, flexure life and RF performance still need physical validation. These are digital assembly checks, not a claim that the new case was physically assembled here.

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
| [`hardware/v4/`](hardware/v4) | Revision C.1 rail enclosure with cable routing, fit coupons, source and assembly review |
| [`hardware/legacy-mount-rev02/`](hardware/legacy-mount-rev02) | Preserved car-mount reference |
| [`api/`](api) · [`web/`](web) | Ingest service and session viewer |
| [`test/`](test) · [`scripts/`](scripts) | Logic tests, replay checks, diagnostics and documentation tools |
| [`docs/`](docs) | Migration facts, tailnet setup, qualification and visual assets |

### Provenance

Firmware, API, viewer, and baseline tests originate from [HELTEC Wireless Tracker 2.0 RadiaCode GPS Recorder](https://github.com/darkmatter2222/HELTEC-Wireless-Tracker-2.0-Rediacode-GPS-Recorder), snapshot `f62fbaec112f8583b442f96c1301152241352b2a`. This repository is a clean source import without old local secrets or Git history. The original repository is unchanged.

[Hardware research and manufacturer references](docs/MIGRATION.md#sources) · [Visual asset provenance and regeneration](docs/assets/README.md)
