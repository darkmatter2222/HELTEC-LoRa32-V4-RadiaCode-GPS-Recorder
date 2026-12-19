import bpy as b,sys,math,os
from mathutils import Matrix,Vector
from pathlib import Path
from math import radians as R
root=Path(__file__).resolve().parent
def V(p):return Vector(p)
scene=b.context.scene
def mat(name,c,rough=.4,met=0):
 m=b.data.materials.new(name)
 m.use_nodes=True;bs=m.node_tree.nodes.get("Principled BSDF")
 for k,v in {'Base Color':(*c,1),'Roughness':rough,'Metallic':met}.items():bs.inputs[k].default_value=v
 return m
black=mat('Carbon',(.018,.023,.03),.38);gold=mat('Signal',(1,.64,.006),.35)
dock=mat('Graphite',(.032,.038,.048),.46)
brass=mat("Brass",(.86,.41,.075),.3,.62)
steel=mat('Steel',(.26,.29,.32),.30,.82); dark=mat('Glass',(.004,.009,.012),.2)
pcb=mat('PCB',(.009,.04,.03));rubber=mat('Pad',(.009,.011,.014),.8)
window=mat('Glass tint',(.18,.30,.42),.38,.16)
display=mat('LCD',(.04,.06,.1),.25)
nodes=display.node_tree;tex=nodes.nodes.new('ShaderNodeTexImage');tex.image=b.data.images.load(str(root/'screen_stats.png'))
bs=nodes.nodes['Principled BSDF'];nodes.links.new(tex.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=1.15;bs.inputs['Base Color'].default_value=(.001,.003,.005,1)
em=nodes.nodes.new('ShaderNodeEmission')
nodes.links.new(tex.outputs['Color'],em.inputs[0])
nodes.links.new(em.outputs[0],nodes.nodes['Material Output'].inputs[0])
def finish(m,bevel=0):
 o=b.context.object;o.data.materials.append(m)
 if bevel:
  mod=o.modifiers.new('Mould edge','BEVEL');mod.width=bevel;mod.segments=3;mod.harden_normals=True;mod.use_clamp_overlap=False;mod.angle_limit=.6
  o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
def block(p,size,m,bevel=.24):
 b.ops.mesh.primitive_cube_add(size=1,location=p);o=b.context.object;o.dimensions=size;b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return finish(m,bevel)
def cylinder(p,r,h,m,n=48,rot=0):
 b.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h,location=p,rotation=(0,R(rot),0));return finish(m,.07 if h>.2 else 0)
def screw(p,r,h,rot):
 d=Vector((int(bool(rot)),0,int(not rot)));cylinder(p,r,h,steel,64,rot);cylinder(V(p)+d*(h/2),r*.53,.055,black,6,rot)
def part(prefix,m,edge=0):
 path=next((root.parent/'STL').glob(prefix+'*.stl'))
 b.ops.wm.stl_import(filepath=str(path));o=finish(m,edge);return o
def move(objs,t):
 for o in objs:o.matrix_world=t @ o.matrix_world
def T(x,y,z):return Matrix.Translation((x,y,z))
def rx(a):return Matrix.Rotation(R(a),4,'X')
def device():
 part('01_Shell_B',black,.13);part('01_Shell_Y',gold)
 part('02_Lid_B',black,.10);part('02_Lid_Y',gold)
 for y in [16.31,-16.34]:screw((36.35,y,13),2.43,2.67,90)
 block((2.4,0,12.1),(68,25.3,1.6),pcb)
 block((4,0,14.9),(53.0,22.2,2.4),black,.35)
 block((4,0,16.16),(25,14.4,.55),dark,.22)
 b.ops.mesh.primitive_plane_add(size=2,location=(4,0,16.46));o=finish(display);o.scale=(11,5.5,1)
 for x in [-15,24]:
  block((x,0,16.18),(5,5,1),steel)
  cylinder((x,0,17.35),1.88,1.7,black)
 block((-35.25,0,14.57),(4.2,9.4,3.5),steel,.62);block((-37.38,0,14.57),(.18,8.3,2.5),dark,.08)
def cradle(opened=False):
 part('03',dock,.06)
 g=part('04',gold,.23)
 if opened:move([g],T(0,-25.2,2)@rx(90)@T(0,25.2,-2))
 cylinder((42.55,-25.2,2),3.45,.6,steel,48,90)
 screw((44.25,-25.2,2),2.65,2.8,90)
 for x in [-30.5,30.5]:block((x,0,-10.12),(4.5,26,.96),rubber,.1)
def inserts():
 for x in (-20.5,20.5):
  for y in (-9.5,9.5):
   cylinder((x,y,-26.65),3,6,brass)
   cylinder((x,y,-29.68),1.8,.1,black)
def joint(exp=False,glass=False):
 inserts()
 for i,k in enumerate((1,-1)):
  d=24*k if exp else 0
  o=part('0'+str(5+i),dock,.09);o.location.y+=d
  for x in (-20.5,20.5):
   y=9.5*k+d
   z=-38-(19 if exp else 0)
   cylinder((x,y,z+7.2),2,16,steel)
   cylinder((x,y,z-.4),4.5,.8,steel)
   cylinder((x,y,z-2.8),3.5,4,steel)
   cylinder((x,y,z-4.81),1.72,.065,black,6)
 m=part('07',dock,.11)
 # foam adhesive shown slightly inset
 a=block((0,0,-5.6),(66,44,1.2),rubber,.5)
 move([a],T(0,14,-84)@rx(50))
 if glass:
  gl=block((0,0,-7.85),(320,360,3.2),window,.4);move([gl],T(0,14,-84)@rx(50))
 if exp: move([m,a],T(0,0,-22))
def cable():
 block((-46,0,14.15),(17,11.4,6.6),black,1.15)
 cylinder((-57,0,14.15),2.5,7,rubber,48,90)
 c=b.data.curves.new('Cable','CURVE');c.dimensions='3D';c.bevel_depth=1.75;c.bevel_resolution=5;c.resolution_u=20
 sp=c.splines.new('BEZIER');pts=[(-57,0,14),(-71,-3,14),(-81,-24,15),(-84,-57,24),(-85,-130,28)]
 sp.bezier_points.add(len(pts)-1)
 for p,v in zip(sp.bezier_points,pts):p.co=v;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
 ob=b.data.objects.new('USB',c);b.context.collection.objects.link(ob);c.materials.append(black)
def render(name,direction,up,center,width,ratio=1.55):
 b.ops.object.camera_add();cam=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=width;cam.data.clip_end=1500
 v=V(direction).normalized();right=V(up).cross(v).normalized();u=v.cross(right);c=V(center)
 cam.matrix_world=Matrix((right,u,v)).transposed().to_4x4();cam.location=c+v*390;scene.camera=cam
 for x,y,z,power,size,col in [(-1,1.3,1.3,650000,115,(1,.95,.87)),(1,0,1,300000,105,(.78,.88,1)),(.5,1,-1,800000,75,(.82,.9,1)),(-.65,-1,.15,100000,72,(.9,.94,1))]:
  loc=c+(x*right+y*u+z*v)*106
  b.ops.object.light_add(type='AREA',location=loc)
  light=b.context.object;light.data.energy=power;light.data.shape='DISK';light.data.size=size;light.data.color=col
  light.rotation_euler=(c-loc).to_track_quat('-Z','Y').to_euler()
 # Seamless cyclorama behind orthographic subject
 b.ops.mesh.primitive_plane_add(size=1800,location=c-v*102)
 floor=finish(mat('Backdrop',(.45,.49,.53),.9))
 floor.rotation_euler=v.to_track_quat('Z','Y').to_euler()
 if name=='road' or name=='profile':floor.data.materials[0]=mat('Sky',(.25,.34,.44))
 scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.16,.19,.23,1);bg.inputs[1].default_value=.5
 scene.render.engine='CYCLES';scene.cycles.samples=int(os.getenv('SAMPLES',12));scene.cycles.use_denoising=False;scene.cycles.max_bounces=4
 scene.render.resolution_x=int(os.getenv('W',1440));scene.render.resolution_y=int(scene.render.resolution_x/ratio);scene.render.resolution_percentage=100
 scene.render.film_transparent=False;scene.render.image_settings.color_mode='RGBA'
 scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
 scene.render.filepath=str(root.parent/'Views'/(name+'.png'));b.ops.render.render(write_still=True)
for name in sys.argv[sys.argv.index('--')+1:]:
 b.ops.object.select_all(action='SELECT');b.ops.object.delete(use_global=False)
 if name=='hero':
  device();render(name,(1.1,-.91,1.55),(0,1,0),(0,0,4.5),111,1.34)
 if name=='reverse':
  device();render(name,(-.61,.7,-1.45),(0,-1,0),(0,0,4.5),110,1.44)
 if name=='road':
  device();cradle();joint(glass=True);cable();render(name,(-1.45,-.38,1.23),(0,1,0),(0,0,-24),167,1.54)
 if name=='slide':
  device();move(list(scene.objects),T(80,0,0));cradle(True);joint();render(name,(.74,-.92,1.9),(0,1,0),(37,0,-14),217,1.68)
 if name=='joint':
  cradle();joint(True);render(name,(1.56,-.53,-1.05),(0,1,0),(0,0,-40),206,1.55)
 if name=='lock':
  device();cradle();joint();render(name,(2.2,-1,.6),(0,1,0),(23,-8,-1),92,1.28)
 if name=='inserts':
  cradle();inserts();render(name,(.55,-.67,-1.63),(0,1,0),(0,0,-6),120,1.48)
 if name=='profile':
  device();cradle();joint(glass=True);render(name,(1,0,.18),(0,1,0),(0,3,-37),177,1.45)
