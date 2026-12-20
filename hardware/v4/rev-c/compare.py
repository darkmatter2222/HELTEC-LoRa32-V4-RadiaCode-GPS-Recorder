"""Same-scale CAD comparison. Run with Blender; emits two temporary review images."""
from pathlib import Path
root=Path(__file__).resolve().parent
source=(root/'render.py').read_text().split("render('closed'")[0]
source=source.replace('cam.data.ortho_scale=max((hy-ly)*(1500/1050),hx-lx)*1.20','cam.data.ortho_scale=125')

# Both show the same active-pixel datum corrected from the physical unit.
for version,name in [('rev-b','comparison-old'),('rev-c','comparison-new')]:
    code=source.replace("R=Path(__file__).resolve().parent;O=R/'review'",f"R=Path({str(root.parent/version)!r});O=Path({str(root/'review')!r})")
    if version=='rev-b':code=code.replace(",('guard','12_Battery_connector_guard','guard')",'')
    exec(compile(code+f"\nrender({name!r},(-1.3,-1.8,1.6))\n",str(root/'render.py'),'exec'),{'__file__':str(root/'render.py')})
