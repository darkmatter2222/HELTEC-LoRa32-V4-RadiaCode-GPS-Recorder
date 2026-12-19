# Project instructions

Target: Heltec WiFi LoRa32 V4.3 R2 (16 MiB flash, 2 MiB PSRAM), supplied GPS, 3000 mAh battery (owner confirmed fit in original V2 battery channel).

- Work on a branch. Keep hardware qualification and fit assumptions visible; never describe a compiled image as hardware-tested.
- Preserve existing CSV/file-v1 receipt semantics, offline records, non-blocking UI and no-autoformat storage policy.
- Preserve legacy-mount-rev02 ball/jaw meshes byte-for-byte. Change case/device cradle only if justified by measurements.
- Never commit src/secrets.h, Wi-Fi passwords, tailnet keys, private logs or production data.
- Run native tests, V4 firmware build, simulated ingest tests, and enclosure generator for relevant changes.
- Pin dependencies. Integrate established networking libraries; do not write custom cryptography.
