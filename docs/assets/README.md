# README visual assets

All case images are rendered from this repository's actual meshes. They show the fit prototype, with simplified board, battery and GPS envelopes. They do not depict a physically validated assembly. Gold/gray colors distinguish parts and are illustrative.

| Asset | Source |
|---|---|
| `case-rear.png` | Rear view showing the continuous flush V4 back wall |
| `hero.png`, `case-render.png` | Blender orthographic render of V4 tray, bezel, plungers and electronics envelopes |
| `enclosure-gallery.png` | Closed, exploded, and original-mount views; existing Rev02 mount meshes unchanged |
| `packing-plan.png` | Dimensioned study from `hardware/v4/render_layout.py` |
| `wiring-map.png`, `wiring-map.svg` | Logical signal diagram based on `src/config.h`, initialization and documented V4.3 references; not physical connector order |
| `viewer-demo.png` | Actual local React viewer, captured in Chromium with fully synthetic API fixtures and a visible demo label; offline schematic grid used instead of external basemap tiles |

No user recordings, private locations, credentials or live backend access were used for the screenshot. The synthetic path is an illustration of viewer rendering, not a measured route or a radiation survey.

## Regenerate

Run from the repository root. Install `hardware/v4/requirements.txt` and Blender for CAD rendering. The visual scripts do not change firmware or mechanical geometry.

```bash
python scripts/docs/render_enclosure.py
python scripts/docs/render_diagrams.py
python hardware/v4/render_layout.py
python -c "import shutil; shutil.copyfile('hardware/v4/layout_PROTOTYPE.png', 'docs/assets/packing-plan.png')"
```

For the real application screenshot, install the viewer's locked npm dependencies, then Playwright 1.56.0 and its Chromium browser. Run `python scripts/docs/capture_viewer.py` from a POSIX environment. It starts and stops its own local Vite process, intercepts API calls with fixtures, and supplies a local schematic tile grid, explicitly labeled in the screenshot and README. CARTO returned API-key-required tiles and OpenStreetMap blocked the capture environment, so no online map tiles are included. `CHROMIUM_PATH` can select an existing compatible Chromium executable. No online basemap connectivity is required. No production API is used.

The diagram labels preserve the distinction between onboard wiring, external accessory signals, and unmeasured mechanical envelopes. Keep that distinction when updating the assets.
