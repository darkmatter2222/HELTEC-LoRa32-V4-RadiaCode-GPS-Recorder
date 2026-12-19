"""Render the actual CAD through Blender; rebuild the README gallery.
Dependencies: hardware/v4/requirements.txt plus Blender on PATH.
"""
from pathlib import Path
import subprocess, shutil, runpy
import trimesh
ROOT=Path(__file__).resolve().parents[2]
work=ROOT/'docs/assets/.render-work';work.mkdir(parents=True,exist_ok=True)
scene=trimesh.load(ROOT/'hardware/v4/assembly_PROTOTYPE.glb')
for name,mesh in scene.geometry.items(): mesh.export(work/f'render-{name}.stl')
subprocess.run(['blender','-b','-t','4','--python',str(ROOT/'scripts/docs/render_blender.py')],check=True)
shutil.copyfile(work/'v4-closed.png',ROOT/'docs/assets/case-render.png')
shutil.copyfile(work/'v4-rear.png',ROOT/'docs/assets/case-rear.png')
runpy.run_path(str(ROOT/'scripts/docs/compose_gallery.py'),run_name='__main__')
