# V4 enclosure — compact revision C

The original top-loading tray was rejected after the owner's physical trial. Its downloadable parts have been removed. Revision C retains the V2's side-loading approach with actual board-edge guides, a separate GPS pocket, a captured battery channel, and integral flexure buttons.

**88 × 43 × 27.2 mm body**, down from revision B's 91 × 45 × 31.5 mm: 20.2% less bounding-box volume. Rounded sloping shoulders, a thinner rear floor and a lower roof replace the slab-sided profile. The proven battery channel and board/GPS layout remain. The LoRa connector now loads through the USB opening into a larger pocket below GPS. The existing ball and jaws are unchanged; use the matching revision-C device cradle.

![Same-scale comparison of printed revision B and compact revision C](rev-c/review/comparison.png)

![Revision C assembled](rev-c/review/closed.png)
![Guided board/GPS carriage and reinforced integral-button end cap](rev-c/review/carriage.png)

## Start here

- [Assembly review and evidence](rev-c/DESIGN-REVIEW.md): sources, datums, component retention, loading order and limits.
- [Interactive assembly review](rev-c/Assembly-Review.html): download and open locally; no Internet or CDN required. Orbit, explode, and step through GPS, PCB, keeper, carriage, battery and cap insertion.
- [Print-oriented STLs](rev-c/PRINT): use these rather than the assembly-coordinate meshes in `STL`.
- [3D assembly GLB](rev-c/assembly_REVIEW.glb): contains electronics envelopes for review; do not print those.
- [Recorded geometry checks](rev-c/review/checks.json).

**Print the small fit parts first.** Nominal CAD assembly checks pass, but the new parts have not been physically printed/assembled here. The owner's actual battery fit is confirmed against the V2 channel, not against a new physical print. The Wi-Fi radiator and the stock harness's flexibility are not fully specified in published drawings, so their fit is not certified by the renders.

## Printed parts

| Part | Purpose / print orientation |
|---|---|
| `01_Shell` | Side-loading shell with continuous battery channel and cartridge runners; GPS nose on the bed |
| `02_USB_cap_flexures` | Two integral button flexures, travel stops, wire gallery and end capture; button face on the bed |
| `03_Electronics_carriage` | Main-board and GPS guides, keeper seats and bridge over the LoRa base; floor on bed |
| `04_Board_GPS_keeper` | Captures exposed PCB ends without touching GPS ceramic; feet on bed, support the raised crossbar |
| `07_Device_cradle` | Replaces the device cradle only; retains original ball socket interface, jaws and keeper |
| `08_Rail_channel_020/030/040`, `09_Carriage_runner_gauge` | Real carriage profile with 0.20/0.30/0.40 mm clearance choices; establish printer fit before full-size parts |
| `11_LoRa_bulkhead_gauge` | **Print first:** 12.2 mm connector-base bore, 6.4 mm neck and 2 mm face; GPS-end face on bed |
| `10_M3_insert_coupon` | 4.0/4.2/4.4 mm pilots left-to-right; choose to match the actual insert brand |

Begin with 0.20 mm layers, a 0.4 mm nozzle, four walls, and at least five top/bottom layers for a PLA bench trial. The 0.8 mm flexures must have four sound layers and no support scars. Apply local support under the keeper crossbar. Keep supports out of slide grooves and off flexure beams. The shell's nose-down orientation keeps its long rails vertical; inspect window bridges and the battery-stop transition in the slicer. The provided orientations are geometry exports, **not a printer-specific sliced profile**.

Chamfer/deburr insertion edges gently. If the 0.30 gauge binds, correct printer flow/elephant-foot compensation or adjust the generator clearances; do not force the electronics. If it is loose, select the smaller clearance and verify on the coupon. Small captured pads on the USB-cap stop lands remove residual axial play without loading the screen or antenna; fit them to the actual printed clearance, not by crushing the battery.

The owner confirmed the revision-B board/GPS fit and button locations. Revision C keeps those datums but changes the shell, cap height, sled underside near LoRa and device cradle; print these as a matched set. [Revision B](rev-b/DESIGN-REVIEW.md) is retained only as the physical comparison baseline.

The Wi-Fi antenna stays **loose in the side space**; there is no antenna sleeve or supporting shelf. Guide the antenna and coax by hand during assembly so they do not enter the slide rails, button mechanism, GPS patch area, or cap seam.

The buttons retain 0.8 mm spring webs for compliance, widened from 2.4 to **3.6 mm**, with flared **4.8 mm roots** and **1.6 mm button faces**. Switch centers and 0.30 mm rest gaps are unchanged; mechanical stops limit travel to 0.60 mm. These dimensions improve the supporting geometry but do not establish printed fatigue life.

![Open LoRa bulkhead hole at the GPS end](rev-c/review/lora-port.png)

## Hardware

| Joint | Hardware |
|---|---|
| USB cap | Two M3 × 10 socket-head screws (M3 × 8 also checked); two M3 heat-set inserts, 4 mm long, nominal 4.6 mm OD; nominal pilot 4.2 mm, verify on coupon |
| PCB/GPS keeper | Two M3 × 5 socket-head screws; two of the same M3 inserts; **do not substitute longer screws above the battery** |
| Device cradle | Original four M4 × 16 socket heads, washers and M4 L6 D6 inserts; original upper/lower jaws and windshield ball |
| Cradle keeper | Reuse the original keeper and its M3 pivot hardware, following the [Rev02 instructions](../legacy-mount-rev02/README.md) |
| Optional LoRa | Existing SMA pigtail/nut/washer after checking `11_LoRa_bulkhead_gauge`; open 6.4 mm through-hole, no drilling required, 12.2 mm base pocket × 10.5 mm depth, below GPS; install connector before sled and battery |

Install all inserts before loading electronics. Confirm the actual screw/insert lengths before tightening. The existing V2 clamp hardware remains unchanged. Do not use the old V2 cradle print plate for the larger V4 case.

## Rebuild

```bash
python -m pip install -r hardware/v4/rev-c/requirements.txt
python hardware/v4/build.py
python hardware/v4/rev-c/make_viewer.py
python scripts/docs/render_enclosure.py
```

The generator fails on component/part collisions, obstructed sampled insertion paths, disconnected printed bodies, or changed frozen mount hashes. It records explicit checks for mated-plug reservations, screw heads, driver access, keeper movement, the whole V2 battery bay, and the selected assembly stages. It does not model flexible cable deformation or printed material fatigue. Follow the physical assembly review before trusting the enclosure in service.
