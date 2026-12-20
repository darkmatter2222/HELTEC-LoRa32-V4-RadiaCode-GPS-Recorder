# Native tailnet transport — experimental

The standard Tailscale client is not an ESP32 firmware library. This project uses the third-party [MicroLink](https://github.com/CamM2325/microlink) ESP-IDF component pinned in `src/idf_component.yml`. This is an integration, not a claim of official Tailscale support or a security audit.

`src/tailnet.cpp` wraps the component's public encrypted TCP API for Arduino HTTPClient. It accepts only the configured numeric peer inside 100.64.0.0/10 and configured port. It does not use MagicDNS, exit-node routing or an ordinary Wi-Fi socket fallback. Public HTTPS upload settings retain certificate verification when this feature is disabled.

## Configure

Copy the example secrets file to `src/secrets.h` (ignored by Git). Configure the home and/or phone Wi-Fi credentials. Tailnet mode does not require their direct ingest URLs. Set:

```
#define TRACKER_TAILNET_ENABLED 1
#define TRACKER_TAILNET_AUTH_KEY "your-provisioning-key"
#define TRACKER_TAILNET_PEER "100.x.y.z"
#define TRACKER_TAILNET_PORT 8030
#define TRACKER_TAILNET_PATH "/ingest/csv"
```

Use a Tailscale device enrollment auth key, not a node ID. For this bench setup, the operator supplied a one-off, non-ephemeral key locally. Keep it out of issue reports and logs.

Replace the example IP with the actual ingest server's tailnet address. Restrict the tracker identity in tailnet ACLs/grants to that server and port. The ingest service must listen on its tailnet interface; do not open its port to the public internet for this feature. If that endpoint requires HTTP Basic authentication, set INGEST_USER/PASS.

The explicit `http://` endpoint here is carried **inside the encrypted VPN tunnel**. It is not HTTPS and provides no second TLS layer. It is never passed to a plain Wi-Fi client in tailnet mode. A failed registration, missing peer, expired/revoked identity or TCP failure leaves data queued. Redirect handling is not enabled and the transport independently pins destination address and port.

MicroLink stores identity in NVS. Never publish the resulting NVS dump or compiled credential-bearing firmware. Provision using an appropriately scoped key; key removal/rotation and identity revocation must be validated before release.

## Check connectivity over USB

At 115200 baud, send `TAILTEST` for normal Wi-Fi selection or `TAILTEST2` to restrict the probe to the secondary SSID. The latter must report `secondary confirmed`. The probe requests `GET /health` on the configured peer and port without submitting readings. Normal queued uploads can still run after the probe. Port 8030 is the Compose default.

Look for `health HTTP 200`. Seeing an online peer alone only confirms coordination. On this installation, the board connected to relay region 9 while the ingest peer advertised 27. Peer handshakes timed out until the board also used 27. MicroLink 2.3.0 uses a single relay connection. If the server changes regions and direct connectivity is unavailable, compare the live relay and peer regions again. Match `CONFIG_ML_DERP_REGION` in both `sdkconfig.defaults` and any existing local `sdkconfig.heltec_v4_r2`, rebuild, and check the actual relay when the tunnel starts. Region 27 is specific to the tested installation. See the [bench report](V4-BRINGUP.md) for failure signatures and remaining checks.

## Lifecycle and limits

The uploader worker starts the tunnel after Wi-Fi association, waits up to 20 seconds for control-plane readiness while servicing its watchdog, and maintains the Wi-Fi link between upload cycles. On a changed BSSID/IP it requests rebind. Library tasks handle the control connection, discovery and relay; all UI composition and display transfers remain separate. A pending upload or an explicit serial probe starts the tunnel. Idle boot alone leaves it off.

Same-address access-point restart, phone hotspot reconnection, lost internet, relay-only operation, peer-table pressure and key expiration all remain hardware tests. The adapter is used only by the uploader worker and is not a general concurrent socket service. No telemetry endpoint is exposed.

Build-time buffers and peer count are reduced for R2. This is not proof of capacity: use the `MEM` serial command for internal free heap, largest free block, PSRAM and loop stack high-water mark; additionally inspect other task stacks through sustained BLE + GPS + flash + upload operation. Until that passes, keep the working V2 installation available.
