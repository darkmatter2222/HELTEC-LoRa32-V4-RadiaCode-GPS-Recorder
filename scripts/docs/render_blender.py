import bpy, math
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
R=ROOT/'hardware'
O=ROOT/'docs/assets/.render-work'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)

def mat(name,col):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);return m
colors={'tray':(.20,.26,.31),'bezel':(.85,.55,.12),'deck':(.37,.43,.48),'battery_placeholder':(.12,.36,.70),'board_placeholder':(.09,.46,.25),'gps_placeholder':(.78,.48,.10)}
for name,color in colors.items():
 bpy.ops.wm.stl_import(filepath=str(O/f'render-{name}.stl'));ob=bpy.context.object;ob.name=name;ob.data.materials.append(mat(name,color))
white=mat('button',(0.8,.85,.9));mountmat=mat('mount',(.2,.27,.34))
for name,y in [('USER',9.8),('RESET',-9.8)]:
 bpy.ops.wm.stl_import(filepath=str(R/f'v4/STL/03_{name}_plunger.stl'))
 ob=bpy.context.object;ob.name=name;ob.location=(-31.5,y,10.9);ob.data.materials.clear();ob.data.materials.append(white)
base=list(bpy.context.scene.objects)
for ob in base:
 if ob.type=='MESH':
  for m in ob.data.materials: m.diffuse_color=(*m.diffuse_color[:3],1)
mount=[]
for name in ['03_Slide','04_Keeper','05_Jaw_upper','06_Jaw_lower','07_Windshield']:
 bpy.ops.wm.stl_import(filepath=str(R/f'legacy-mount-rev02/STL/{name}.stl'));ob=bpy.context.object;ob.data.materials.append(mountmat);mount.append(ob);ob.hide_render=True
scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL'
scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True
scene.display.shading.cavity_type='BOTH';scene.display.shading.show_specular_highlight=True
scene.render.resolution_x=1100;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=True
scene.view_settings.view_transform='Standard'
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO'
def render(name,obs,view=(1.25,-1.8,1.5)):
 bpy.context.view_layer.update()
 pts=[o.matrix_world@Vector(c) for o in obs if o.type=='MESH' for c in o.bound_box]
 center=sum(pts,Vector())/len(pts)
 direction=Vector(view).normalized();cam.location=center+direction*250
 cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
 bpy.context.view_layer.update();iv=cam.matrix_world.inverted();q=[iv@p for p in pts]
 lx=min(p.x for p in q);hx=max(p.x for p in q);ly=min(p.y for p in q);hy=max(p.y for p in q)
 cam.location+=cam.rotation_euler.to_matrix()@Vector(((hx+lx)/2,(hy+ly)/2,0))
 cam.data.ortho_scale=max(hy-ly,(hx-lx)/1.1)*1.22
 scene.render.filepath=str(O/f'v4-{name}.png');bpy.ops.render.render(write_still=True)
render('closed',base)
render('rear',base,(1.25,-1.8,-1.5))
for ob in base:
 offset={'bezel':78,'board_placeholder':60,'gps_placeholder':60,'deck':40,'battery_placeholder':28,'USER':78,'RESET':78}.get(ob.name,0)
 ob.location.z+=offset
render('exploded',base)
for ob in base:
 offset={'bezel':78,'board_placeholder':60,'gps_placeholder':60,'deck':40,'battery_placeholder':28,'USER':78,'RESET':78}.get(ob.name,0)
 ob.location.z-=offset
for ob in mount: ob.hide_render=False
render('mount',base+mount)
