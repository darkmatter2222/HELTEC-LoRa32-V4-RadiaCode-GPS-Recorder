# V4 enclosure — clean-sheet revision B

The original top-loading tray was rejected after the owner's physical trial. Its downloadable parts have been removed. Revision B restores the V2's side-loading approach with actual board-edge guides, a separate GPS pocket, a captured battery channel, and integral flexure buttons.

**91 × 45 × 31.5 mm body.** Compared with the V2's 75 × 41 × 29 mm shell, the extra space accommodates the GPS outside the main-board footprint, the separate Wi-Fi radiator, plugged-in connectors and wire bends. The rear remains flush. No change to the installed windshield ball or split jaws; print the new device cradle.

![Revision B assembled](rev-b/review/closed.png)
![Guided board/GPS carriage and reinforced integral-button end cap](rev-b/review/carriage.png)

## Start here

- [Assembly review and evidence](rev-b/DESIGN-REVIEW.md): sources, datums, component retention, loading order and limits.
- [Interactive assembly review](rev-b/Assembly-Review.html): download and open locally; no Internet or CDN required. Orbit, explode, and step through GPS, PCB, keeper, carriage, battery and cap insertion.
- [Print-oriented STLs](rev-b/PRINT): use these rather than the assembly-coordinate meshes in `STL`.
- [3D assembly GLB](rev-b/assembly_REVIEW.glb): contains electronics envelopes for review; do not print those.
- [Recorded geometry checks](rev-b/review/checks.json).

**Print the small fit parts first.** Nominal CAD assembly checks pass, but the new parts have not been physically printed/assembled here. The owner's actual battery fit is confirmed against the V2 channel, not against a new physical print. The Wi-Fi radiator and the stock harness's flexibility are not fully specified in published drawings, so their fit is not certified by the renders.

## Printed parts

| Part | Purpose / print orientation |
|---|---|
| `01_Shell` | Side-loading shell with continuous battery channel and cartridge runners; GPS nose on the bed |
| `02_USB_cap_flexures` | Two integral button flexures, travel stops, wire gallery and end capture; button face on the bed |
| `03_Electronics_carriage` | Main-board and GPS guides and keeper seats; floor on bed |
| `04_Board_GPS_keeper` | Captures exposed PCB ends without touching GPS ceramic; feet on bed, support the raised crossbar |
| `07_Device_cradle` | Replaces the device cradle only; retains original ball socket interface, jaws and keeper |
| `08_Rail_channel_020/030/040`, `09_Carriage_runner_gauge` | Real carriage profile with 0.20/0.30/0.40 mm clearance choices; establish printer fit before full-size parts |
| `10_M3_insert_coupon` | 4.0/4.2/4.4 mm pilots left-to-right; choose to match the actual insert brand |

Begin with 0.20 mm layers, a 0.4 mm nozzle, four walls, and at least five top/bottom layers for a PLA bench trial. The 0.8 mm flexures must have four sound layers and no support scars. Apply local support under the keeper crossbar. Keep supports out of slide grooves and off flexure beams. The shell's nose-down orientation keeps its long rails vertical; inspect window bridges and the battery-stop transition in the slicer. The provided orientations are geometry exports, **not a printer-specific sliced profile**.

Chamfer/deburr insertion edges gently. If the 0.30 gauge binds, correct printer flow/elephant-foot compensation or adjust the generator clearances; do not force the electronics. If it is loose, select the smaller clearance and verify on the coupon. Small captured pads on the USB-cap stop lands remove residual axial play without loading the screen or antenna; fit them to the actual printed clearance, not by crushing the battery.

The Wi-Fi antenna stays **loose in the side space**; there is no antenna sleeve or supporting shelf. Guide the antenna and coax by hand during assembly so they do not enter the slide rails, button mechanism, GPS patch area, or cap seam.

The buttons retain 0.8 mm spring webs for compliance, widened from 2.4 to **3.6 mm**, with flared **4.8 mm roots** and **1.6 mm button faces**. Switch centers and 0.30 mm rest gaps are unchanged; mechanical stops limit travel to 0.60 mm. These dimensions improve the supporting geometry but do not establish printed fatigue life.

![Open LoRa bulkhead hole at the GPS end](rev-b/review/lora-port.png)

## Hardware

| Joint | Hardware |
|---|---|
| USB cap | Two M3 × 10 socket-head screws; two M3 heat-set inserts, 4 mm long, nominal 4.6 mm OD; nominal pilot 4.2 mm, verify on coupon |
| PCB/GPS keeper | Two M3 × 5 socket-head screws; two of the same M3 inserts; **do not substitute longer screws above the battery** |
| Device cradle | Original four M4 × 16 socket heads, washers and M4 L6 D6 inserts; original upper/lower jaws and windshield ball |
| Cradle keeper | Reuse the original keeper and its M3 pivot hardware, following the [Rev02 instructions](../legacy-mount-rev02/README.md) |
| Optional LoRa | Existing SMA pigtail/nut/washer only after gauge check; open 6.4 mm through-hole, no drilling required, nominal internal body allowance 8 mm diameter × 4.5 mm long |

Install all inserts before loading electronics. Confirm the actual screw/insert lengths before tightening. The existing V2 clamp hardware remains unchanged. Do not use the old V2 cradle print plate for the larger V4 case.

## Rebuild

```bash
python -m pip install -r hardware/v4/rev-b/requirements.txt
python hardware/v4/build.py
python hardware/v4/rev-b/make_viewer.py
python scripts/docs/render_enclosure.py
```

The generator fails on component/part collisions, obstructed sampled insertion paths, disconnected printed bodies, or changed frozen mount hashes. It records explicit checks for mated-plug reservations, screw heads, driver access, keeper movement, the whole V2 battery bay, and the selected assembly stages. It does not model flexible cable deformation or printed material fatigue. Follow the physical assembly review before trusting the enclosure in service.
