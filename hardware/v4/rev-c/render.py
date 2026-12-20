"""Blender CAD rendering only: no generated imagery. blender -b --python render.py"""
import bpy,math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;O=R/'review'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def material(n,col):
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);return m
materials={k:material(k,c) for k,c in {'shell':(.15,.22,.29),'cap':(.95,.60,.10),'carriage':(.34,.48,.57),'keeper':(.95,.60,.10),'guard':(.77,.40,.12),'wire':(.82,.06,.06),'connector':(.65,.56,.28),'board':(.07,.42,.25),'gps':(.79,.64,.40),'battery':(.19,.46,.66),'screen':(.02,.03,.04)}.items()}
objects={}
def add(n,p,mat):
 bpy.ops.wm.stl_import(filepath=str(p));ob=bpy.context.object;ob.name=n;ob.data.materials.clear();ob.data.materials.append(materials[mat]);objects[n]=ob;return ob
for n,filename,mat in [('shell','01_Shell','shell'),('cap','02_USB_cap_flexures','cap'),('carriage','03_Electronics_carriage','carriage'),('keeper','04_Board_GPS_keeper','keeper'),('guard','12_Battery_connector_guard','guard')]:add(n,R/'STL'/(filename+'.stl'),mat)
for n in ['board','gps','battery']:add(n,O/(n+'.stl'),n)
# Surface showing the dimensioned active area; it is not a printable part.
bpy.ops.mesh.primitive_cube_add(size=1,location=(-1.89,1.5,18.04));ob=bpy.context.object;ob.name='screen';ob.dimensions=(22,11.4,.06);ob.data.materials.append(materials['screen']);objects['screen']=ob
scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True;scene.display.shading.cavity_type='BOTH'
scene.render.resolution_x=1500;scene.render.resolution_y=1050;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False;scene.world.color=(.94,.95,.97)
scene.display.shading.background_type='WORLD';scene.view_settings.view_transform='Standard'
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO'
def render(name,view):
 bpy.context.view_layer.update();obs=[o for o in objects.values() if not o.hide_render]
 pts=[o.matrix_world@Vector(c) for o in obs for c in o.bound_box];center=sum(pts,Vector())/len(pts)
 cam.location=center+Vector(view).normalized()*300;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();bpy.context.view_layer.update()
 iv=cam.matrix_world.inverted();p=[iv@v for v in pts];lx=min(v.x for v in p);hx=max(v.x for v in p);ly=min(v.y for v in p);hy=max(v.y for v in p)
 cam.location+=cam.rotation_euler.to_matrix()@Vector(((lx+hx)/2,(ly+hy)/2,0));cam.data.ortho_scale=max((hy-ly)*(1500/1050),hx-lx)*1.20
 scene.render.filepath=str(O/(name+'.png'));bpy.ops.render.render(write_still=True)
render('closed',(-1.3,-1.8,1.6))
render('rear',(1.4,-1.8,-1.6))
render('lora-port',(2.2,1.2,1.0))
objects['shell'].hide_render=True;objects['cap'].location.x=-25
render('carriage',(-1.0,-1.4,1.6))
objects['shell'].hide_render=False;objects['shell'].location.y=70
objects['board'].location.z=20;objects['screen'].location.z+=20;objects['gps'].location.z=27;objects['keeper'].location.z=36;objects['guard'].location.z=-12;objects['battery'].location.z=-25
render('exploded',(-1.2,-2.0,1.5))
for n in ['shell','board','screen','gps','keeper','guard','battery']:objects[n].location=(0,0,0)
# Restore screen's mesh-object transform separately.
objects['screen'].location=(-1.89,1.5,18.04)
objects['cap'].location=(0,0,0)
objects['shell'].hide_render=True
for n in ['board','screen','gps','keeper','guard','battery','carriage']:objects[n].hide_render=True
render('buttons',(-1,-1,1.4))

# Isolated cap interior and nominal cable path; red is the paired-wire envelope.
for ob in objects.values():ob.hide_render=True
objects['cap'].hide_render=False
add('wire',O/'power-cable-fixture.stl','wire')
render('power-routing',(1.8,-1,.6))
for ob in objects.values():ob.hide_render=True
for n in ['carriage','guard','gps']:objects[n].hide_render=False
add('connector',O/'lora-connector-fixture.stl','connector')
add('coax',O/'coax-routing-fixture.stl','wire')
render('battery-guard',(1.5,1.8,-1.2))
for n,ob in objects.items():ob.hide_render=n in ['wire','connector','coax']
for n,f in [('dock','07_Device_cradle')]:add(n,R/'STL'/(f+'.stl'),'shell')
legacy=R.parents[1]/'legacy-mount-rev02/STL'
for n in ['05_Jaw_upper','06_Jaw_lower','07_Windshield']:add(n,legacy/(n+'.stl'),'shell')
ob=add('mount_keeper',legacy/'04_Keeper.stl','cap');ob.location=(11,-1,0)
render('mount',(-1.3,-1.8,1.3))
