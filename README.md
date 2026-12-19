# HELTEC LoRa32 V4 RadiaCode GPS Recorder

V4.3 **R2** migration of the Tracker V2 recorder: BLE RadiaCode measurements, supplied GPS, battery operation, offline CSV recording, resumable verified uploads, and a 128×64 OLED. Experimental native Tailscale-compatible transport uses MicroLink; it is not the official Tailscale Linux client.

**Pre-release / fit prototype. No hardware qualification has been performed.** Target is 16 MiB flash and 2 MiB PSRAM; the separate R8 board is not assumed. Startup refuses an unexpected memory configuration before mounting storage. Do not flash the old Tracker V2 image or its partition table onto this board.

## Build

Install PlatformIO, copy `src/secrets.h.example` to ignored `src/secrets.h`, then run:

```
pio run -e heltec_v4_r2
pio test -e native
python -m pip install -r scripts/requirements-qualify.txt
python scripts/check_ingest.py
```

The V4 environment uses Arduino 3.3.7 as an ESP-IDF component and NimBLE 2.3.7. ESP-IDF provides the Bluetooth controller; the Arduino NimBLE library provides the single host stack. Legacy environments remain source references. The partition table reserves two 3 MiB application slots, 9.5 MiB LittleFS, 84 KiB NVS and a coredump partition. Reserved OTA slots do not implement an OTA update workflow.

The backend and viewer retain the existing `file-v1` upload contract: immutable pending files, whole-row chunks, digest receipts, and deletion only after complete verified acceptance. Filesystem mount failures do not trigger automatic formatting. This is a new device; provision its blank filesystem deliberately after the initial board checks and do not overwrite storage containing recordings.

## Tailscale-compatible networking

See [docs/TAILNET.md](docs/TAILNET.md). Disabled until explicitly configured. Uses the existing MicroLink component's encrypted TCP transport, including DERP fallback. Ordinary Arduino sockets do not automatically use the tunnel. The adapter pins one numeric tailnet peer and port; failure retains queued files without falling back to a public endpoint. Existing direct-LAN and verified-HTTPS profiles remain available when tailnet mode is disabled.

The 2 MiB PSRAM budget, simultaneous BLE/GPS/upload load, Wi-Fi handover and DERP path require real-device soak testing before this replaces the car tracker.

## Enclosure and existing mount

[hardware/v4](hardware/v4) contains parametric source, prototype STLs, layout configuration and a GLB preview. Main case: **75 × 41 × 29 mm**, same envelope as the old case; optional LoRa boss extends overall length to 78 mm. Includes captive USER and recessed RESET plungers, battery space and a removable electronics deck.

The existing 25 mm windshield ball, jaws and slide cradle are recovered under [hardware/legacy-mount-rev02](hardware/legacy-mount-rev02). Ball and jaw STL hashes are frozen and checked by the new generator. No car-mount replacement is planned.

Battery is reported as 3000 mAh, 3.7 V, 11.1 Wh. Its **physical dimensions are unconfirmed**; 65 × 36 × 10 mm is only an adjustable placeholder. Supplied GPS carrier dimensions, stock Wi-Fi FPC placement, USB opening and switch heights also need measurement before final printing. See the hardware README for assembly, insert sizes and fit checks.

## Provenance

Application, API, viewer and native tests originate from [HELTEC-Wireless-Tracker-2.0-Rediacode-GPS-Recorder](https://github.com/darkmatter2222/HELTEC-Wireless-Tracker-2.0-Rediacode-GPS-Recorder), commit `f62fbaec112f8583b442f96c1301152241352b2a`. This repository uses a clean source import, not a copy of old local secrets or operational credentials. The original repository has not been modified.

[Board facts and migration plan](docs/MIGRATION.md) · [Qualification checklist](docs/QUALIFICATION.md)

[Local validation results](docs/validation/2026-12-19.md)
