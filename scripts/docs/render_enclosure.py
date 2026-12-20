"""Render revision C CAD and rebuild the README gallery (requires Blender)."""
from pathlib import Path
import subprocess,shutil,runpy
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
rev=ROOT/'hardware/v4/rev-c'
subprocess.run(['blender','-b','-t','4','--python-exit-code','1','--python',str(rev/'render.py')],check=True)
subprocess.run(['blender','-b','-t','4','--python-exit-code','1','--python',str(rev/'compare.py')],check=True)
for p in (rev/'review').glob('*.png'):
    im=Image.open(p).convert('RGB');im.quantize(colors=256).save(p,optimize=True)
for name,dest in [('closed','case-render'),('rear','case-rear')]:
    shutil.copyfile(rev/'review'/f'{name}.png',ROOT/'docs/assets'/f'{dest}.png')
runpy.run_path(str(ROOT/'scripts/docs/compose_gallery.py'),run_name='__main__')
