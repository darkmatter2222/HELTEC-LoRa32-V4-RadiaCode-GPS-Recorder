"""V4 fit prototype. Millimeters. Never scale the frozen car mount to fit.
Requires trimesh, manifold3d, numpy. Run from any directory.
"""
from pathlib import Path
import json, hashlib
import numpy as np
import trimesh as tm
import manifold3d as md
R=Path(__file__).resolve().parent
P=json.loads((R/'layout.json').read_text())
O=R/'STL'; O.mkdir(exist_ok=True)
M=md.Manifold

def box(x,y,z,a,b,c): return M.cube((a-x,b-y,c-z)).translate((x,y,z))
def cyl(r,z,h,x=0,y=0): return M.cylinder(h,r,r,64).translate((x,y,z))
def mesh(m):
    a=m.to_mesh64(); return tm.Trimesh(a.vert_properties[:,:3], a.tri_verts, process=False)
def load(p):
    t=tm.load(p); return M(md.Mesh64(t.vertices.copy(),t.faces.astype('uint64')))
def save(name,m,connected=True):
    assert m.status()==md.Error.NoError and m.volume()>0,name
    if connected: assert len(m.decompose())==1,name
    t=mesh(m); assert t.is_volume,name
    t.export(O/(name+'.stl')); return t

# Proven external cross-section, including upper chamfers that clear cradle lips.
profile=md.CrossSection([np.array([[-20.5,-10],[20.5,-10],[20.5,16],
    [17.5,19],[-17.5,19],[-20.5,16]])])
outer=profile.extrude(75).rotate((90,0,90)).translate((-37.5,0,0))
# Rear tray and detachable front bezel. 2 mm rear/side walls; no battery compression.
base=(outer ^ box(-40,-25,-11,40,25,16.4))-box(-35.5,-18.5,-8,35.5,18.5,20)
bezel=(outer ^ box(-40,-25,16.4,40,25,20))-box(-24,-7.8,15,5,7.8,21)
# USB opening with room around plug overmold; position is adjustable prototype geometry.
usb=box(-39,-6,4,-34,6,11)
base-=usb
# Four M2x2x3.2 inserts supported by upper rim, above the battery.
fasteners=[(-32,-16.8),(-32,16.8),(32,-16.8),(29,16.8)]
for x,y in fasteners:
        base+=cyl(2.8,11.8,4.6,x,y)
        base-=cyl(1.45,14.1,3,x,y)
        base-=cyl(1.15,12.3,2.3,x,y) # tip relief below short insert
        bezel-=cyl(1.15,16,5,x,y)
        bezel-=cyl(2.1,17.8,3,x,y)
# Recessed reset and separate retained USER plunger. Flanges trapped below bezel.
bx,by,z=P['button_x'],P['button_y'],P['button_contact_z']
for name,y,top in [('USER',by,19.8),('RESET',-by,18.5)]:
    bezel-=cyl(1.9,16,5,bx,y)
    bezel-=cyl(3.1,16.3,1.0,bx,y)
    plunger=cyl(1.6,z+.4,top-z-.4,bx,y)+cyl(2.7,16.5,.6,bx,y)
    save('03_'+name+'_plunger',plunger.translate((-bx,-y,-z-.4)))
# Reinforced optional SMA bulkhead at GPS end. Print blank unless LoRa is used.
# External projection extends 3 mm; no torque is carried by the PCB U.FL.
port=cyl(P['lora_bore_diameter_mm']/2,0,8).rotate((0,90,0)).translate((33,14,8))
boss=cyl(5.5,0,5).rotate((0,90,0)).translate((35.5,14,8))
if P['lora_mount']: base=(base+boss)-port
# Provisional internal SMA body envelope, kept beside GPS rather than through it.
connector=cyl(4.5,0,3).rotate((0,90,0)).translate((32.5,14,8))
blank=cyl(3.0,0,4)+cyl(4.8,4,1.2)
save('04_LoRa_blank',blank)
# Removable electronics deck sits above pack; adhesive foam fixes PCB and GPS carrier.
# Keep board clear of metal. Stock display bracket + WiFi FPC stay assembled.
deck=box(-35,-18,3,35,18,4)
for x in (-34,34):
    for y in (-17,17):
        base+=box(x-1,y-1,-8,x+1,y+1,3)
# Deck screw clearance around bezel supports and USB cable.
for x,y in fasteners: deck-=cyl(3.1,2,3,x,y)
if P['lora_mount']: deck-=box(32,9.5,2,36,19,5)
deck-=box(-36,-6,2,-31,6,5)
# Wire slots at sides. No sharp cable bends under the board.
for y in (-15,15): deck-=box(-10,y-1.5,2,10,y+1.5,5)
deck=max(deck.decompose(),key=lambda m:m.volume())
save('05_Electronics_deck',deck)
# Fixed envelopes are validation fixtures, not parts to print.
bL,bW,bH=P['battery_mm']; battery=box(-bL/2,-bW/2,-8,bL/2,bW/2,-8+bH)
board=box(-35,-12.7,4,16.7,12.7,14.7)
gL,gW,gH=P['gps_carrier_mm']; gps=box(17,-gW/2,4,17+gL,gW/2,4+gH)
assert (battery^base).volume()<.001,'Battery collides with tray supports; revise dimensions/layout'
assert (battery^deck).volume()<.001,'Battery too thick for deck'
assert (board^base).volume()<.001,'PCB envelope collides with shell'
assert (gps^base).volume()<.001,'GPS envelope collides with shell'
if P['lora_mount']:
    assert (connector^gps).volume()<.001,'SMA body intrudes into GPS'
    assert (connector^battery).volume()<.001,'SMA body intrudes into battery'
    assert (connector^deck).volume()<.001,'SMA body intrudes into deck'
    assert (connector^base).volume()<.001,'SMA body intrudes into tray support'
# Compare frozen mount and retention lips against new enclosure geometry.
legacy=R.parent/'legacy-mount-rev02/STL'
for filename,expected in {
 '07_Windshield.stl':'f99c6b24aee919efd4b6737045b679ab43d05c519c9c34d67d2ddb1e1c92523b',
 '05_Jaw_upper.stl':'7e78948ff5b0e9c458962279f8a2f03a0f6d8186ac567951f116e2eb9a0aee3e',
 '06_Jaw_lower.stl':'67b6fc265bd9c6728d6ecca37471f2f3032e0789a583e10e7435ce13ac7bced2'
}.items(): assert hashlib.sha256((legacy/filename).read_bytes()).hexdigest()==expected,filename
# The LoRa boss is on insertion end. Keeper clearance is tested closed; insertion
# with an antenna attached is a hardware check, not assumed here.
for f in ('03_Slide.stl','04_Keeper.stl'):
    assert ((base+bezel)^load(legacy/f)).volume()<.001,'Cradle collision: '+f
# Continuous 2 mm rear wall: no pockets or protrusions on the case back.
assert (box(-37.5,-20.5,-10,37.5,20.5,-8)-base).volume()<1e-5, 'Rear wall is not flush'
save('01_V4_tray_PROTOTYPE',base)
save('02_V4_bezel_PROTOTYPE',bezel)
scene=tm.Scene()
for name,m,color in [('tray',base,[40,45,48,255]),('bezel',bezel,[220,175,30,255]),
 ('battery_placeholder',battery,[60,120,200,150]),('board_placeholder',board,[40,130,60,170]),
 ('gps_placeholder',gps,[210,150,30,160]),('deck',deck,[70,70,80,255])]:
    t=mesh(m);t.visual.face_colors=color;scene.add_geometry(t,geom_name=name)
scene.export(R/'assembly_PROTOTYPE.glb')
print('Watertight parts and frozen mount hashes passed. Fit remains UNCONFIRMED.')
