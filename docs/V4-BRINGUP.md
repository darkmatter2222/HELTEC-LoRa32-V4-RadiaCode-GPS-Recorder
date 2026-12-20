# V4.3 R2 dashboard and tailnet bench notes

On 19 December 2026 one ESP32-S3 board with 16 MiB flash and 2 MiB PSRAM reached the ingest service over both home Wi-Fi and a phone hotspot. Each test returned HTTP 200 from `GET /health`. Neither test sent measurement rows. Live CSV delivery and receipt verification remain open.

## Reading the display

![Enlarged monochrome simulation with synthetic values before and after GPS lock](assets/v4-dashboard.png)

The V2 used a larger color screen. The V4 uses a monochrome 128 × 64 panel. Equal-sized text made the readings difficult to pick out. The new layout reserves the top strip for status and gives each measurement its own row.

- **Top row** shows dose rate in µSv/h to three decimal places. **Bottom row** shows counts per second to one decimal place. The Dose page separately shows cumulative µSv since reset.
- **Up** counts closed session files queued for upload. **Smp** counts samples in the active file, as on V2. When that file moves to the upload queue, Smp resets even if the upload is still pending. Dashes indicate an unknown count. Values above 999,999 display in whole millions with a plus sign.
- **NO FIX** means location is unavailable. A fresh detector reading still appears. The recorder requires a valid timestamp and GPS fix for a geotagged sample. The GPS page shows satellite count during acquisition and adds coordinates, altitude, speed and accuracy information after lock.
- **RC OK** means the detector is ready with fresh data. SCAN, LINK and INIT describe connection progress. WAIT means ready without fresh data. A disconnected or stale reading changes to dashes after invalidation or five seconds. A measured zero remains a number.
- **Solid dot** appears when storage reports recording, GPS has a fix and detector data is fresh. It does not certify that an individual row reached disk or the server.
- **Storage** shows disk usage in KiB. The bar normally tracks disk usage. During an active transfer with a known file size it tracks acknowledged bytes instead. Hold USER to request sync. With no pending files, use the network probes below.

[The renderer](../src/ui_oled.cpp) samples each 5 × 7 digit into a 13 × 18 pixel box for ordinary values. A fixed three-pixel separation and narrower boxes accommodate longer values. Values exceeding eight characters switch to scientific notation. The rightmost digit ends at column 81. Columns 82–93 stay clear and the units begin at 94. This keeps the µ glyph separate even when the value changes width. The status strip uses inverse video. The main loop composes a free frame and a separate worker transfers it over I²C. If all three buffers are occupied the loop skips that refresh.

## Reproduce the connectivity checks

1. Follow [tailnet setup](TAILNET.md). Set the numeric peer and the host's published ingest port. Use distinct Wi-Fi names for the two profiles. A device enrollment key and an existing node identifier serve different purposes.
2. Open the USB console at 115200 baud. Check `MEM` for reset reason, uptime and available memory. Opening a serial connection can reset the board. Check `STATFS` for the expected storage backend and `WIFISTAT` for the battery gate.
3. Send `TAILTEST`. Confirm `profile=home` for a home test because normal selection can retry on the other profile. Wait for `health HTTP 200`.
4. Enable the phone hotspot and send `TAILTEST2`. Require both `secondary confirmed` and `health HTTP 200` in the same attempt. This verifies association with the configured second SSID. The phone determines its upstream route.

[The serial handler](../src/main.cpp) posts a request to [the uploader task](../src/wifi_uploader.cpp). The task checks the battery gate, connects Wi-Fi and starts or rebinds MicroLink. The secondary probe excludes the primary SSID and checks the associated SSID before continuing. The restriction lasts for that probe only. The normal upload cycle follows and may process real queued files.

[The adapter](../src/tailnet.cpp) checks the configured peer in the peer table, opens the pinned TCP destination and reads the health response status. The request carries no measurement payload or Basic credentials. The server's health route checks MongoDB reachability. A protected or proxied health route may return a different status. A successful health check cannot validate POST authorization, chunk handling or file retirement.

## Failure signatures observed on the bench

| Symptom | What to check |
|---|---|
| `skip=no_pending` after SYNC | The uploader avoids starting the radio for an empty queue. Use a probe. |
| Peer online, TCP reset with errno 104 | Check the host port. Port 8000 reset the connection here. The [Compose service](../api/vega-tracker-ingest/docker-compose.yml) publishes 8030 by default. |
| Peer online, WireGuard handshake timeout and errno 113 | Compare relay regions. The board used region 9 while the server advertised 27. Selecting 27 restored both paths. Each observed peer handshake took about 500 ms after coordination. This is specific to this installation. |
| TCP connects but HTTP status is 0 | The probe did not parse a status line within its read window. Check the route and service logs. |
| HTTP 503 | Check the ingest service's database connectivity. |

The board can change Wi-Fi networks without changing the ingest destination. With tailnet enabled, a failed tunnel leaves pending files queued. No public router port forward is required for this path. Disabling tailnet at build time restores direct profile behavior. Keep credentials, firmware binaries, serial logs and NVS dumps private.

## Validation scope

The application image passed flash verification and the board booted. Initial filesystem provisioning reported a transfer error on a verified blank region. LittleFS subsequently mounted with 9,961,472 bytes and retained usage across reboot. Later updates wrote the application slot only. Preserve the partition table, NVS and recordings on updates. Never format a failed mount automatically.

The live checks preceded the final digit resize. The resized build booted with LittleFS mounted. The image above is a simulated layout. Check readability on the physical panel in the intended mounting position.

The local rerun passed 250 native cases across 18 suites with GCC and Unity 2.6.1, 23 simulated ingest tests including CSV replay, 14 qualification helper tests and the viewer traces. See the [README](../README.md#validation-and-next-milestones) for commands. These results supplement the earlier simulation report.

For field acceptance, follow the [qualification checklist](QUALIFICATION.md). Capture a real GPS-tagged recording, interrupt a multi-chunk upload, verify retained data, reconnect and verify the file-v1 receipt before local retirement. Also test sustained BLE/GPS operation, hotspot handover, identity expiry and low-battery behavior. The enclosure remains a fit prototype.
