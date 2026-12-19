# V4 release gates

Host compilation and geometry checks do not constitute a hardware release.

1. Confirm board silkscreen V4.3 and ESP32-S3R2, detected 16 MiB flash and 2 MiB PSRAM. Verify OLED, USER, hardware RESET, GPS bytes/fix, battery-divider calibration and charge current/pack polarity.
2. Confirm the new 84 KiB NVS / two 3 MiB app / 9.5 MiB data layout and blank-device filesystem provisioning without changing the no-autoformat-on-failure policy. Test offline recording, reboot recovery, full filesystem and refusal to delete unacknowledged data.
3. Run all native suites and mocked ingest checks. Build the exact V4 environment with pinned dependencies and record firmware hash, app size and partition table.
4. Connect RadiaCode. Exercise short/long presses during scans, reconnects, flash writes and uploads; check main-loop and event-to-paint latency. Confirm OLED orientation and readable fields.
5. Tailnet: register with restricted identity; direct and relay-only upload; hot-spot/home handover; internet loss; same-IP AP restart; server refusal; revoke key/device; retry after reboot. Verify complete digest receipts before file retirement in every path.
6. Soak BLE + GPS + recorder + tunnel on actual R2, including poor RSSI and low battery. Record free internal heap, largest block, PSRAM use, stack margins, reboots and watchdog events. Do not claim 8 MiB PSRAM results apply to R2.
7. Measure pack, GPS carrier/antenna, FPC, connectors, switch positions and stock bracket. Update layout.json. Print fit coupons first. Verify no battery pressure, switch preload, pinching or blocked antenna; insert/removal and keeper sweep with cables fitted.
8. Preserve the windshield ball/jaws. Check fastener engagement, secure retention, visibility, GPS reception and parked-car temperatures with a suitable material and battery limits.

Initial local validation outcomes are recorded in the migration pull request. No device, vehicle, real tailnet or physical print was accessible during preparation.
