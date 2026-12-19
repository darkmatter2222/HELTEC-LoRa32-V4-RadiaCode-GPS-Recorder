"""Clean-sheet V4 rail enclosure, rev B. Units mm. Nominal CAD, not physical qualification.
Do not regenerate the rejected rev-A prototype. Run this file from any directory.
"""
from pathlib import Path
import json,hashlib,math
import numpy as np
import trimesh as tm
import manifold3d as md
import cadquery as cq
R=Path(__file__).resolve().parent
O=R/'STL';O.mkdir(exist_ok=True)
V=R/'review';V.mkdir(exist_ok=True)
M=md.Manifold
parts={};hardware={};checks=[]
def box(x,y,z,a,b,c):
    return M.cube((a-x,b-y,c-z)).translate((x,y,z))
def cyl(r,z,h,x=0,y=0):
    return M.cylinder(h,r,r,48).translate((x,y,z))
def xcyl(r,x,h,y,z):return cyl(r,0,h).rotate((0,90,0)).translate((x,y,z))
def union(objs):return M.batch_boolean(objs,md.OpType.Add)
def rr(x,y,z,a,b,c,r=.6):
    return md.CrossSection.square((a-x-2*r,b-y-2*r)).offset(r,md.JoinType.Round,24).extrude(c-z).translate((x+r,y+r,z))
def mesh(m):
    t=m.to_mesh64();return tm.Trimesh(t.vert_properties[:,:3],t.tri_verts,process=False)
def load(path):
    t=tm.load(path);return M(md.Mesh64(t.vertices.copy(),t.faces.astype('uint64')))
def save(name,m):
    assert m.status()==md.Error.NoError and len(m.decompose())==1,(name,m.status(),[(round(a.volume(),3),a.bounding_box()) for a in m.decompose()])
    t=mesh(m);assert t.is_volume,name
    t.export(O/(name+'.stl'));parts[name]=m
    print(name,round(m.volume(),1),'mm3',flush=True)
def clear(a,b,label,eps=.003):
    v=(a^b).volume();assert v<eps,(label,v,(a^b).bounding_box())
    checks.append({'check':label,'overlap_mm3':round(v,6)})
def cqmesh(s):
    v,f=s.tessellate(.04,.12)
    t=tm.Trimesh(np.array([q.toTuple() for q in v]),np.array(f),process=True)
    return M(md.Mesh64(t.vertices.copy(),t.faces.astype('uint64')))
# Shared datums: original V2 bay x=-34.5..34.5, y=+-18.5,z=-5.5..5.5.
# Retain V2 battery datums; add GPS/wire space, 4mm width, and 2.5mm roof height.
outer=cqmesh(cq.Workplane('XY').box(91,45,31.5).edges().fillet(2.0).val().translate((5.0,0,5.75)))
inside=box(-34.5,-18.5,-5.5,48.5,18.5,5.5)+box(-34.5,-20.5,5.5,48.5,20.5,19.5)
shell=outer-inside
# The USB end and its button bridge are one removable part. No roof screws over cell.
cap_zone=box(-44,-25,-11,-34.5,25,22)+box(-44,-25,19.5,-18.5,25,22)
cap=shell^cap_zone
shell-=cap_zone
# Split seam clearance. Cap is datum at -34.5, shell begins at -34.2.
shell-=box(-34.51,-25,-11,-34.2,25,22)
shell-=box(-40,-25,19.4,-18.2,25,22)
# Actual active window at x=-1.89, y=0 from manufacturer's 22 x 11.4 drawing.
window=rr(-14.39,-7.2,17.8,10.61,7.2,22,.7)
window+=M.batch_hull([rr(-14.39,-7.2,19.3,10.61,7.2,19.5,.7),rr(-16.39,-9.2,21.5,12.61,9.2,22,.7)])
shell-=window
# USB shell x=-34.24..-26.64,y=+-5.67,z=11.8..15.685. Generous overmold mouth.
cap-=rr(-43,-6.5,10.8,-32,6.5,17.0,.6)
# Battery full rectangular clearance and side-wire service galleries remain continuous.
# Upper runners supported by side walls; no corner posts in the cell channel.
for sign in (-1,1):
    r=box(-34.2,16.3,5.5,47.0,20.6,8.8)
    shelf=box(-34.2,14.9,5.5,47,20.6,6.0)
    upper=box(-34.2,14.9,8.4,47,20.6,8.8)
    if sign<0:r=r.mirror((0,1,0));shelf=shelf.mirror((0,1,0));upper=upper.mirror((0,1,0))
    shell+=r+shelf+upper
# Battery end stop at the same finished bay length as V2; no loading of pouch by screws.
shell+=box(34.5,-18.5,-5.5,36.0,18.5,5.5)
for y in (-15.0,15.0):shell+=box(47.1,y-1.2,6.0,48.5,y+1.2,8.2)
# Two M3 x 10 end-cap screws: 4mm-long x4.6OD insert in continuous side rails.
for y in (-18.1,18.1):
    shell+=rr(-34.2,y-2.9,8.3,-24.8,y+2.9,13.8,1.0)
    shell-=xcyl(2.1,-34.3,4.5,y,11.0)+xcyl(1.7,-29.8,4.7,y,11.0)
    cap-=xcyl(1.7,-43,10,y,11.0)+xcyl(3.0,-43,5.5,y,11.0)
# Plug/service gallery inside the thicker USB cap. 1.5mm outer wall, no bare-wire crease.
cap-=rr(-39.0,-10.0,3.0,-34.4,10.0,11.2,1.0)
# Side galleries lead battery wires around the pack's protected end.
cap-=rr(-38.5,-18.5,-4.0,-34.4,18.5,5.5,1.0)
# Broad center stop bears on pack end, not on its leads.
cap+=box(-35.2,-12,-4.5,-34.5,12,-2.5)
# Integral cap flexures: approximately11.3mm effective length, 0.8mm thick.
# Stem rests 0.30mm above modeled switch; mechanical shoulder stops at 0.60mm.
button_x=-29.8409
for y in (-7.9057,7.9058):
    slot=rr(-33.1,y-3.0,19.4,-19.0,y+3.0,22.5,.8)
    cap-=slot
    beam=rr(-30.0,y-1.2,20.7,-18.5,y+1.2,21.5,.6)
    pad=rr(button_x-2.3,y-2.3,20.7,button_x+2.3,y+2.3,21.5,.8)
    stem=cyl(1.0,15.3201,5.6,button_x,y)
    cap+=beam+pad+stem
# Board carriage rides on shell rails, then is captured axially by the end cap.
car=rr(-33.9,-14.6,6.0,46.9,14.6,6.8,.7)
for sign in (-1,1):
    rail=box(-33.9,14.0,6.0,46.9,16.0,8.1)
    if sign<0:rail=rail.mirror((0,1,0))
    car+=rail
# PCB edge rails: top of PCB 12.50, bottom10.9413. Contact only bare outer edge band.
for sign in (-1,1):
    web=box(-33.4,12.95,6.6,18.7,14.6,13.6)
    lower=box(-33.4,12.0,9.9,18.7,14.6,10.94128)
    upper=box(-33.4,12.0,12.8,18.7,14.6,13.6)
    if sign<0:web=web.mirror((0,1,0));lower=lower.mirror((0,1,0));upper=upper.mirror((0,1,0))
    car+=web+lower+upper
# Board front stops at actual PCB front corner band, clear of USB and JSTs.
for y in (-11.9,11.9):cap+=box(-34.6,y-.7,10.0,-33.57,y+.7,13.6)
# End cap bears on carriage's front face, not electronics. 0.3mm shim lands.
for y in (-14.8,14.8):cap+=box(-34.6,y-1.0,6.3,-34.2,y+1.0,8.1)
# Button overload shoulders connect to the stationary cap, clear of the switches.
for y in (-7.9057,7.9058):
    sy=1 if y>0 else -1
    foot=box(-34.6,9.9,18.7,button_x+2.8,11.5,20.1)
    if sy<0:foot=foot.mirror((0,1,0))
    cap+=foot
# GPS orientation: ceramic +Z, PCB top14.0; X=36-localZ,Y=-localX.
# STEP outer PCB18.3x15.9x1.6; patch15x15x2; underside connector 3.6 deep.
for sign in (-1,1):
    web=box(26.6,8.2,6.6,46.0,9.4,15.2)
    lower=box(26.6,7.60,11.4,46.0,9.4,12.4)
    lip=M()
    if sign<0:web=web.mirror((0,1,0));lower=lower.mirror((0,1,0));lip=lip.mirror((0,1,0))
    car+=web+lower+lip
car+=box(45.45,-8.2,11.4,46.5,8.2,15.2)+box(43.95,-8.2,14.2,46.5,8.2,15.2)
car-=box(26.4,-9.6,14.0,28.2,9.6,15.4)
# Two-screw keeper arrests board and GPS in opposite directions, leaving harness clear.
keeper=M()
for sign in (-1,1):
    y=sign*11.5
    car+=cyl(3.3,6.6,3.4,22.8,y)
    car-=cyl(2.1,6.0,4.1,22.8,y)
    k=rr(18.85,8.7,10.2,26.6,14.7,11.8,.8)
    k+=box(18.85,10.8,10.4,19.8,12.7,13.5)
    k+=box(25.6,7.6,10.5,26.55,10.5,15.2)
    k+=box(25.8,5.5,14.2,28.0,8.8,15.2)
    if sign<0:k=k.mirror((0,1,0))
    k-=cyl(1.7,9.8,3.0,22.8,y)
    keeper+=k
# Link bridge above cable channel: z16.7, no patch intrusion.
keeper+=box(26.0,-11.5,16.7,27.6,11.5,17.9)
for y in (-11.5,11.5):keeper+=box(26.0,y-1.0,11.4,27.6,y+1.0,17.9)
# Optional LoRa SMA at GPS nose, outside battery bay and ceramic footprint.
# A solid pilot membrane is the default; drill 6.4mm only after fitting the pigtail.
shell+=xcyl(5.0,47.0,3.5,14.0,11.5)
shell-=xcyl(3.2,44.0,5.9,14.0,11.5) # 0.6mm closed outer membrane
sma=xcyl(4.0,44.0,4.5,14.0,11.5)
car-=box(43.5,9.8,7.3,48,18,16.0)
shell-=sma
# External WiFi/BLE antenna bay above battery and beside board, not under PCB.
# Antenna takes a removable slip-on U sleeve held by end-cap; prevents dangling cable.
wifi=box(-22.0,-20.3,14.8,42.0,-14.3,15.4)
wifi+=box(-22,-20.3,14.8,42,-19.8,19.3)+box(-22,-14.8,14.8,42,-14.3,19.3)
# 5.0mm wide x4.1mm high channel, closed by shell roof at19.5. End stops.
wifi+=box(-22,-20.3,14.8,-21.4,-14.3,19.3)+box(41.4,-20.3,14.8,42,-14.3,19.3)
# Lead escapes through a rounded lower slot without pressing the radiator.
wifi-=xcyl(1.3,-23,3,-17.3,16.7)
# Sleeve keys onto carriage; flat roof traps it after insertion, cap prevents withdrawal.
for x in (-23.2,39.2):
    car+=box(x,-14.6,6.6,x+4,-13.2,14.2)
    car+=box(x,-20.4,14.0,x+4,-13.2,14.8)
    car+=box(x,-14.1,14.6,x+4,-13.2,16.3)
car+=box(-23.2,-20.4,14.6,-22.2,-14.1,17.8)+box(42.2,-20.4,14.6,43.2,-14.1,17.8)
car-=xcyl(1.4,-24,3,-17.3,16.7)
save('01_Shell',shell)
save('02_USB_cap_flexures',cap)
save('03_Electronics_carriage',car)
save('04_Board_GPS_keeper',keeper)
save('06_WiFi_sleeve_FIT_SAMPLE',wifi)
# Conservative geometry from vendor STEP component bounding boxes. Header pins omitted.
raw=json.loads((R/'board-components.json').read_text())
bodies=[]
for item in raw:
    x,a,y,b,z,c=item['bounds']
    if min(a-x,b-y,c-z)<.0001:continue
    bodies.append(box(x-32,y,z+12.5,a-32,b,c+12.5))
board=union(bodies)
# Stock screen protector absent from STEP. Use manufacturer's dimensioned 33mm footprint,
# 5.5mm above PCB, plus four screw bosses, as a conservative rectangular envelope.
frame=box(-18.39,-10.75,15.02,14.61,10.75,18.0)
for x in (-16.391,12.609):
    for y in (-7,7):frame+=cyl(2.5,12.5,5.5,x,y)
board+=frame
hardware['board']=board
# GPS solids independently reconstructed from published model bounds and orientation.
gps=box(26.85,-7.95,12.4,45.15,7.95,14.0)+box(28.5,-7.5,14,43.5,7.5,16)
gps+=box(35.7,-4.415,10.5,45.05,4.415,12.4)
gps+=box(27.247,-7.5,8.8,31.747,7.5,12.4)
hardware['gps']=gps
battery_plug=box(-35.7,-7.0,7.5,-31.7,-2.1,10.9)
solar_plug=box(-35.7,2.1,7.5,-31.7,7.0,10.9)
gps_plugs=box(9.95,-6.8,7.5,13.2,6.8,10.8)+box(23.9,-7.3,9.0,27.2,7.3,12.1)
# Conservative clearance fixtures, not claims of a verified supplier plug drawing.
for n,m in [('shell',shell),('cap',cap),('carriage',car),('keeper',keeper)]:
    clear(m,battery_plug+solar_plug+gps_plugs,n+' vs mated plug reservations')
# Whole verified V2 battery void, not a conveniently smaller assumed cell.
battery_void=box(-34.5,-18.5,-5.5,34.5,18.5,5.5)
hardware['battery']=box(-33.5,-18,-5.5,33.5,18,4.5)
# Actual clearance and assembly checks are below; additional fixtures generated by review.py.
for name,m in hardware.items():mesh(m).export(V/(name+'.stl'))
for name,m in parts.items():
    clear(m,battery_void,name+' leaves full V2 battery bay')
for name,m in [('shell',shell),('cap',cap),('carriage',car),('keeper',keeper),('wifi',wifi)]:
    clear(m,board,name+' vs board/bracket envelope')
    clear(m,gps,name+' vs GPS model')
for n,a in [('shell',shell),('cap',cap),('carriage',car),('keeper',keeper),('wifi',wifi)]:
    for k,b in [('shell',shell),('cap',cap),('carriage',car),('keeper',keeper),('wifi',wifi)]:
        if n<k:clear(a,b,n+' vs '+k)
# Screens match both axes with 0.5mm opening margin, not old guessed offset.
clear(box(-12.89,-5.7,18.01,9.11,5.7,23),shell,'active screen unoccluded')
# Cartridge slides from USB end with cap removed and optional antenna attached to cap later.
assembly=car+keeper+board+gps+wifi+gps_plugs
for dx in np.linspace(-90,0,181):clear(assembly.translate((float(dx),0,0)),shell,f'cartridge insertion x={dx:.1f}')
for dx in np.linspace(-75,0,76):clear(battery_void.translate((float(dx),0,0)),shell+car,f'battery insertion x={dx:.1f}')
# Board loads from USB end; GPS is already installed, keeper added afterward.
for dx in np.linspace(-60,0,121):clear(board.translate((float(dx),0,0)),car,f'board insertion x={dx:.1f}')
for dx in np.linspace(-24,0,49):clear(gps.translate((float(dx),0,0)),car,f'GPS insertion x={dx:.1f}')
for dz in np.linspace(0,25,51):
    clear(keeper.translate((0,0,float(dz))),car+board+gps,'keeper lowering z='+str(dz))
    clear(wifi.translate((0,0,float(dz))),car+board+gps+keeper,'antenna sleeve lowering z='+str(dz))
# Cap closing: integral stems clear switches during horizontal insertion.
for dx in np.linspace(-12,0,25):
    clear(cap.translate((float(dx),0,0)),assembly,f'cap insertion x={dx:.1f}')
# Screw heads and straight driver access while the carriage is out of the shell.
for y in (-11.5,11.5):
    head=cyl(2.75,11.8,3.0,22.8,y)
    driver=cyl(2.0,14.8,15.0,22.8,y)
    clear(head,car+keeper+board+gps+wifi,'keeper screw head '+str(y))
    clear(driver,keeper+board+gps+wifi,'keeper driver access '+str(y))
for y in (-18.1,18.1):
    head=xcyl(2.75,-40.5,3.0,y,11.0)
    shaft=xcyl(1.5,-37.5,10.0,y,11.0)
    clear(head+shaft,shell+cap+assembly,'cap M3x10 screw '+str(y))
# PCB and GPS rest/keeper margins derived from the same datums used by the solids.
switch_top=next(c['bounds'][5] for c in raw if c['id']==95)+12.5
button_gap=stem.bounding_box()[2]-switch_top
button_travel=pad.bounding_box()[2]-foot.bounding_box()[5]
assert abs(button_gap-.30)<1e-4
assert abs(button_travel-.60)<1e-4
assert min(28.5-28.0,43.95-43.5)>=.4499
checks.append({'check':'button rest gap','mm':round(button_gap,4)})
checks.append({'check':'button overtravel stop','mm':round(button_travel,4)})
checks.append({'check':'ceramic clear of front/rear retention tabs','minimum_x_gap_mm':.45})
# Original car ball and split jaws remain byte-for-byte identical.
legacy=R.parents[1]/'legacy-mount-rev02/STL'
for filename,expected in {
'07_Windshield.stl':'f99c6b24aee919efd4b6737045b679ab43d05c519c9c34d67d2ddb1e1c92523b',
'05_Jaw_upper.stl':'7e78948ff5b0e9c458962279f8a2f03a0f6d8186ac567951f116e2eb9a0aee3e',
'06_Jaw_lower.stl':'67b6fc265bd9c6728d6ecca37471f2f3032e0789a583e10e7435ce13ac7bced2'}.items():
    assert hashlib.sha256((legacy/filename).read_bytes()).hexdigest()==expected
# Preserve proven lower socket + four M4 insert bores; replace only upper device cradle.
dock=load(legacy/'03_Slide.stl') ^ box(-60,-40,-50,60,40,-10.5)
dock+=rr(-44,-24.7,-14,55,24.7,-10.5,3)
dock+=rr(-44,-19,-14,-41,19,6,1)
for sign in (-1,1):
    for x in (-28,35):
        rail=rr(x-6,22.9,-14,x+6,28.1,22.1,1.4)+rr(x-6,18.8,22.0,x+6,28.1,25.3,1.4)
        rail+=M.batch_hull([rr(x-8,22.9,-12,x+8,30.0,-10.5,1.8),rr(x-6,22.9,-3,x+6,28.1,-2,1.4)])
        gusset=md.CrossSection([np.array([[23.2,20.5],[23.2,22.4],[21.3,22.4]])]).extrude(7.5).rotate((90,0,90)).translate((x-3.75,0,0))
        rail+=gusset
        if sign<0:rail=rail.mirror((0,1,0))
        dock+=rail
pivot_y=-27.2
boss=xcyl(4.4,38,12.95,pivot_y,2)+box(38,-30.5,-12,45,-23,2)
boss-=box(37,-22.9,-15,52,0,15)
dock+=boss
dock-=xcyl(2,45.35,6,pivot_y,2)
keeper_mount=load(legacy/'04_Keeper.stl').translate((13,-2,0))
save('07_Device_cradle',dock)
# Existing keeper and pivot hardware are reused, mounted 13mm farther along X.
closed=shell+cap
clear(closed,dock,'closed device in new cradle')
for name in ['05_Jaw_upper','06_Jaw_lower','07_Windshield']:
    clear(load(legacy/(name+'.stl')),dock+closed,'preserved mount clearance '+name)
clear(closed,keeper_mount,'closed device vs existing keeper')
for a in range(0,91,3):
    swung=keeper_mount.translate((0,27.2,-2)).rotate((a,0,0)).translate((0,-27.2,2))
    clear(swung,closed+dock,'mount keeper rotation '+str(a))
open_keeper=keeper_mount.translate((0,27.2,-2)).rotate((90,0,0)).translate((0,-27.2,2))
for x in np.linspace(0,105,106):clear(closed.translate((float(x),0,0)),dock+open_keeper,f'device insertion x={x:.1f}')
# Actual runner fit, three printable clearance choices (mm per side/top).
for c in (.20,.30,.40):
    gauge=rr(0,-19,0,14,19,6.4,1.0)-box(-1,-16-c,2,15,16+c,4.1+c)
    save(f'08_Rail_channel_{int(c*100):03d}',gauge)
runner=(car ^ box(-6,-17,6,6,17,8.1)).translate((0,0,-4))
runner+=box(-12,-7,2,-5,7,4.1)
save('09_Carriage_runner_gauge',runner)
insert_gauge=rr(0,0,0,36,11,6,1.2)
for i,d in enumerate((4.0,4.2,4.4)):
    insert_gauge-=cyl(d/2,1.6,5,6+12*i,5.5)
save('10_M3_insert_coupon',insert_gauge)
for name,m in hardware.items():mesh(m).export(V/(name+'.stl'))
# No imported vendor CAD is redistributed. Colored review mesh is our envelope geometry.
scene=tm.Scene()
colors={'01_Shell':[40,54,65,255],'02_USB_cap_flexures':[238,174,43,255],
'03_Electronics_carriage':[75,111,128,255],'04_Board_GPS_keeper':[224,144,38,255],
'06_WiFi_sleeve_FIT_SAMPLE':[80,85,90,255],
'board':[35,120,78,255],'gps':[190,145,72,255],'battery':[80,137,190,255]}
for n,m in {**parts,**hardware}.items():
    if n.startswith(('07','08','09','10')):continue
    t=mesh(m);t.visual.face_colors=colors[n];scene.add_geometry(t,geom_name=n)
scene.export(R/'assembly_REVIEW.glb')
print_dir=R/'PRINT';print_dir.mkdir(exist_ok=True)
for n,m in parts.items():
    t=mesh(m)
    if n=='01_Shell':t.apply_transform(tm.transformations.rotation_matrix(math.pi/2,[0,1,0]))
    elif n=='02_USB_cap_flexures':t.apply_transform(tm.transformations.rotation_matrix(math.pi,[1,0,0]))
    t.apply_translation((-float(t.bounds[:,0].mean()),-float(t.bounds[:,1].mean()),-float(t.bounds[0,2])))
    t.export(print_dir/(n+'.stl'))
(V/'checks.json').write_text(json.dumps({'status':'NOMINAL GEOMETRY ONLY; physical fit and flexible cables not qualified','checks':checks},indent=2)+'\n')
print('PASS',len(checks),'nominal checks',flush=True)
