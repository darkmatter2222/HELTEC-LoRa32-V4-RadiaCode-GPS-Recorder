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

The initial migration used simulation. The [subsequent V4.3 R2 bench checks](V4-BRINGUP.md) cover boot, storage and two live connectivity paths. Complete the remaining acceptance steps before field deployment.

## Charging upload gate (4.0.0-alpha.2)

- Use a meter and serial `WIFISTAT` to check the voltage estimate against the pack.
- Below 3.60 V, confirm two consecutive >=10 mV increases permit an upload cycle.
- Stop charging before the battery-only gate ever reaches 3.60 V. On the next flat/falling sample, confirm the upload override clears and new pending recordings remain queued.
- Separately verify battery-only hysteresis: open at 3.60 V, retain eligibility above 3.45 V, close at or below 3.45 V.
- Test slow/flat charging, charge completion, load-removal voltage recovery and unplug during a long transfer. The detector is a voltage-trend inference evaluated per upload cycle; it is not proof of USB presence and does not immediately interrupt an in-progress upload.
- Confirm no unexpected resets and successful receipt verification while BLE/GPS recording continues. Direct external-power sensing remains a separate hardware integration task.
