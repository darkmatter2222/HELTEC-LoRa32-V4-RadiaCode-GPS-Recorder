# Charging-aware upload gate — 2026-12-19

Firmware: **4.0.0-alpha.2**. This is a software policy change, not a new external-power sensor.

## Behavior

- Upload eligibility is the battery-only hysteresis latch OR qualified charging inference.
- Charging requires two consecutive voltage increases of at least 10 mV. The current sample is evaluated before deciding whether to upload.
- The battery-only latch remains independent: open at >=3.60 V, close at <=3.45 V. A charging-only upload cannot prime that latch.
- Flat/falling voltage revokes charging eligibility on the next cycle. Invalid, nonpositive or nonfinite voltage blocks uploading and clears inference/latch state.
- Queue preservation and receipt-based deletion are unchanged. Charging-run counting saturates instead of wrapping.
- `WIFISTAT` reports `chgSource=trend` to avoid implying direct USB detection.

## Validation

- **250 native cases / 18 suites: pass.** Eight additional cases cover low-voltage charging eligibility, falling/flat samples, independent battery hysteresis, requalification, noise, invalid samples, counter saturation, and simulated upload followed by disconnect/queue retention.
- The upload-cycle simulator now calls the same `UploadPowerGate` used in production. Its obsolete assumption that an unmeasured ADC allowed uploads was corrected to match production's fail-closed behavior.
- **23 mocked ingest tests: pass**, including firmware-generated delivery-fixture replay, no skips.
- **14 qualification-helper tests: pass.** Viewer trace/privacy checks pass.
- **V4 firmware build: pass**, `pio run -e heltec_v4_r2`, default tailnet-disabled configuration. The changed gate is shared by both transport paths; live tailnet and board tests remain outstanding.
- Diff whitespace checks pass. No geometry changed; mechanical validation was not rerun.

## Physical limits

Charging is inferred from battery voltage, not a USB/VBUS or charger-status input. Three observations are needed for two rises (about two minutes at the default 60-second cycle interval; retries and long uploads can extend that). Flat or slowly rising charging may fail to qualify. Load-removal voltage recovery can resemble charging. No guarantee of USB detection or immediate unplug detection is made.

An in-progress upload is not interrupted by a charger removal; the gate is reevaluated at the next upload-cycle check, as in the existing design. Validate the actual board, supply, battery calibration and voltage behavior under BLE/GPS/upload load before treating this inference as a reliable power-source indicator. Follow the charging section of `docs/QUALIFICATION.md`.
