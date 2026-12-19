"""Tracker V2 — mechanical revision 02. Run here with both original STLs.
Coordinates in mm: X from USB to lid, Y up on screen, Z out of display.
"""
from pathlib import Path
import numpy as np, trimesh as tm, manifold3d as md
from shapely import Point, Polygon, box, affinity, unary_union
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
M=md.Manifold
root=Path(__file__).resolve().parent
out=root.parent/'STL'
out.mkdir(exist_ok=True)
def tri(m):
    a=m.to_mesh64()
    return tm.Trimesh(a.vert_properties[:,:3],a.tri_verts,process=False)
def raw(path):
    t=tm.load(path)
    assert t.is_volume
    return M(md.Mesh64(t.vertices.copy(),t.faces.copy().astype('uint64')))
def original(n):
    return raw(root/('tracker_v2_'+n+'.stl')).rotate([0,0,-90]).translate([-34.5,0,0])
def cube(x,y,z,a,b,c):
    return M.cube((a-x,b-y,c-z)).translate([x,y,z])
def cyl(r,z,h,x=0,y=0,n=80):
    return M.cylinder(h,r,r,n).translate([x,y,z])
def rr(w,h,r):
    return box(-w/2+r,-h/2+r,w/2-r,h/2-r).buffer(r,quad_segs=14)
def shift(p,x,y):return affinity.translate(p,x,y)
def disk(r):return Point(0,0).buffer(r,quad_segs=40)
def text(s,w,h,x,y):
    font=FontProperties(fname=str(root/'BarlowCondensed_700Bold.ttf'))
    g=Polygon()
    for loop in TextPath((0,0),s,size=30,prop=font).to_polygons():
        g=g.symmetric_difference(Polygon(loop).buffer(0))
    a,b,c,d=g.bounds
    return shift(affinity.scale(shift(g,-(a+c)/2,-(b+d)/2),w/(c-a),h/(d-b),origin=(0,0)),x,y).simplify(.014)
def solid(p,z,h):
    if p.geom_type=='Polygon':
        p=__import__("shapely").orient_polygons(p)
        return md.CrossSection([np.asarray(x.coords[:-1]) for x in (p.exterior,*p.interiors)]).extrude(h).translate((0,0,z))
    return union([solid(i,z,h) for i in p.geoms if i.area>1e-6])
def union(objs):return M.batch_boolean(objs,md.OpType.Add)
def save(name,m):
    assert m.status()==md.Error.NoError and m.volume()>0,name
    t=tri(m)
    t.export(out/(name+'.stl'))
    r=tm.load(out/(name+'.stl'))
    print(name,round(m.volume()/1000,2),'cc',r.is_volume,len(r.split(only_watertight=False)))
    assert r.is_volume, name
def trefoil(r):
    blades=[]
    for a in (30,150,270):
        u=np.deg2rad(np.linspace(a-30,a+30,45))
        blades.append(Polygon([(r*f*np.cos(t),r*f*np.sin(t)) for f,U in [(1,u),(.30,u[::-1])] for t in U]))
    return unary_union(blades+[disk(r*.2)])
def stripes(x,y):
    return unary_union([shift(Polygon([(-1.5,-2.5),(.4,-2.5),(2,2.5),(.1,2.5)]),x+i*3.15,y) for i in (-1,0,1)])
case,lid=original('case'),original('lid')
# Restore the planar back. The four old magnet recesses stop at Z -6.85.
stock=case
case=(case+cube(-28.4,-17,-10,29.35,17,-6.55)).simplify(.000001)
added=(case-stock).decompose()
assert len(added)==4 and all(abs(a.bounding_box()[5]+6.85)<.001 for a in added)
assert (stock-case).volume()<1e-6
print('Four recesses filled, added mm3',round(case.volume()-stock.volume(),2))
# Flush 0.8 mm graphics, with no protrusion beyond the proven dimensions.
badge=(disk(9.55)-trefoil(8.05)).union(disk(10.9)-disk(10.25))
for sign in [-1,1]:
    badge=badge.union(shift(rr(3.3,1,0.45),sign*14,0))
lidart=solid(badge,-.8,1.1).rotate((90,0,90)).translate((37.5,0,4.5))
# Long sides and rear
art=[]
for sign in [-1,1]:
    face=unary_union([text('RADIATION TRACKER',45,5.8,0,.25),stripes(-28.8,.25),stripes(27.3,.25),
        box(-22.45,-5.15,22.45,-4.55),box(-22.45,5.05,22.45,5.65)])
    art.append(solid(face,-.8,1.05).rotate((-sign*90,0,0)).translate((-1,sign*20.5,4.5)))
back=unary_union([text('HELTEC',30,5,0,11),text('WIRELESS TRACKER',42,3.7,0,5.45),
    text('DARKMATTER 2222',40,3.7,0,-4.05),text('V2   /   REV 02',21,2.8,0,-10.65),box(-21,.55,21,1.3)])
art.append(solid(back,-.8,1.05).rotate((180,0,0)).translate((0,0,-10)))
# Face marker on the solid USB bridge, away from the thin roof.
for sign in (-1,1):
    art.append(solid(shift(rr(12,1.15,.5),-18,sign*15.4),18.2,1.2))
for n,body,tool in [('01_Shell',case,union(art)),('02_Lid',lid,lidart)]:
    base=body-tool
    fill=body^tool
    assert abs(base.volume()+fill.volume()-body.volume())<1e-4
    assert len(base.decompose())==1
    save(n+'_Black',base)
    save(n+'_Yellow',fill)
# Cradle: slide from right. Rail tips land only over the case bezel.
base=solid(shift(rr(79.4,54,6),-1.1,0),-15.6,5)
stop=solid(shift(rr(3.95,38,1.8),-39.825,0),-14,6+14)
rails=[]
for sign in (-1,1):
    for a,b in [(-34,-22),(22,34)]:
        x=(a+b)/2
        # Round the outside of each upright and widen the foot. Keep the
        # flat interior datum at 20.90. Lip has a 2 mm plan radius.
        core=solid(shift(rr(12,5.2,1.8),x,23.5),-14,33.85)
        foot=M.batch_hull([solid(shift(rr(16,6.1,2.3),x,23.95),-12,1.5),
                           solid(shift(rr(12,5.2,1.8),x,23.5),-3,1)])
        lip=solid(shift(rr(12,10.75,2.25),x,20.725),19.45,4.15)
        # Reinforce the lip with a diagonal internal
        # gusset outside the swept case bounds and against its chamfer.
        profile=Polygon([(21.2,16.25),(21.2,19.85),(17.6,19.85)])
        fillet=solid(profile,x-3.75,7.5).rotate((90,0,90))
        rail=union([core,foot,lip,fillet])
        if sign==-1:rail=rail.mirror((0,1,0))
        rails.append(rail)
# Solid hinge boss on right lower rail. M3 heat-set insert opens toward +X.
def xcyl(r,x,h,y,z):
    return cyl(r,0,h).rotate((0,90,0)).translate((x,y,z))
# Keep enough material around the insert outside the case envelope
pivot=(-25.2,2)
boss=xcyl(4.4,25,12.95,*pivot)+cube(25,-28.5,-12,32,-21,2)
boss=boss-cube(24,-20.9,-15,39,0,15)
block=solid(rr(54,34,6),-29.6,15)
ball=M.sphere(12.5,112).translate((0,0,-30))
socket=M.sphere(12.65,112).translate((0,0,-30))
dock=union([base,stop,boss,block]+rails)-socket-xcyl(2,32.35,6,*pivot)
# Tether eye below the socket, through-bore along the slide direction.
lug=xcyl(5,-4,8,-18.6,-20)+cube(-4,-23,-20,4,-14,-13)
dock=(dock+lug)-xcyl(2.1,-5,10,-18.6,-20)
cap=solid(rr(54,34,6),-38,7.6)-socket-cyl(10.55,-39,10)
import os
PILOT=float(os.getenv("PILOT","5.5"))  # Tune to measured insert and coupon result.
assert PILOT in (5.3,5.5,5.7)
bolts=[(x,y) for x in (-20.5,20.5) for y in (-9.5,9.5)]
for x,y in bolts:
    # Rear-facing blind heat-set socket, 7 mm pilot then clearance to 10.5 mm.
    dock=dock-cyl(PILOT/2,-30,7.4,x,y)-cyl(2.35,-23,3.9,x,y)
    dock=dock-M.cylinder(.55,3.1,PILOT/2,80).translate((x,y,-29.61))
    cap=cap-cyl(2.25,-39,10,x,y)
# Keeper rotates about X on an M3 screw. 0.3 mm washer between moving parts.
gate=solid(shift(rr(16.5,8.4,4.1),-21.25,2),38.25,4).rotate((90,0,90))-xcyl(1.72,37,8,*pivot)
# Two separate clamp jaws permit assembly around a one-piece ball stud.
upper=cap^cube(-30,.35,-45,30,22,-28)
lower=upper.mirror((0,1,0))
# Glass face inclined 50 degrees from the screen. Flat adhesive land faces away.
def tilt(m):return m.rotate((50,0,0)).translate((0,14,-84))
pad=tilt(solid(rr(72,50,9),-5,5))
stem=union([cyl(6.6,-46,8),M.cylinder(10,9.4,6.6,100).translate((0,0,-55))])
bridge=M.batch_hull([cyl(9.4,-56,1.2),tilt(solid(rr(41,32,8),-1.2,2))])
mount=union([ball,stem,bridge,pad])
parts={'03_Slide':dock,'04_Keeper':gate,'05_Jaw_upper':upper,'06_Jaw_lower':lower,'07_Windshield':mount}
for n,m in parts.items():
    assert len(m.decompose())==1,n
    save(n,m)
def separation(a,b):assert (a^b).volume()<1e-5, (a^b).bounding_box()
closed=case+lid
for i,m in enumerate(parts.values()):
    separation(closed,m)
    for b in list(parts.values())[:i]:separation(m,b)
def swing(a):return gate.translate((0,25.2,-2)).rotate((a,0,0)).translate((0,-25.2,2))
for a in range(0,91,5):
    separation(swing(a),closed)
    separation(swing(a),dock)
# Full swept enclosure including its 3 mm front corner chamfers.
sweep=solid(Polygon([(-20.5,-10),(20.5,-10),(20.5,16),(17.5,19),(-17.5,19),(-20.5,16)]),-37.5,167.5).rotate((90,0,90))
assert (closed-sweep).volume()<.0001
for item in [dock,swing(90),upper,lower,mount]:separation(sweep,item)
assert (gate^closed.translate((3,0,0))).volume()>1
# USB plug envelope in front of the unaltered port
for m in parts.values():separation(m,cube(-95,-7.5,9.75,-37.5,7.5,18.25))
# Include a conservative fastener envelope and a flat glass plane.
hardware=union([cyl(4.6,-42.8,4.79,x,y) for x,y in bolts])
for x,y in bolts:
    # 3 mm hex key envelope and full first-insertion path of the screw.
    separation(mount,cyl(2.1,-59,16.2,x,y))
    separation(mount,cyl(3.6,-59,16.2,x,y))
    separation(dock,cyl(2.01,-38.8,16.81,x,y))
    separation(closed,cyl(2.01,-38.8,16.81,x,y))
glass=tilt(cube(-180,-180,-10,180,180,-5))
for axis in [0,1]:
    for deg in range(-20,21,2):
        rot=[0,0,0];rot[axis]=deg
        tilted=mount.translate((0,0,30)).rotate(rot).translate((0,0,-30))
        tglass=glass.translate((0,0,30)).rotate(rot).translate((0,0,-30))
        for piece in [upper,lower,dock,closed,hardware]:
            separation(tilted,piece)
            separation(tglass,piece)
# Nominal start and full closure limits. Worst-case screw reaches 7.6 mm.
for gap in (0,.8):
    reach=16-.8-7.6-gap
    assert 6 < reach < 10.5
    for x,y in bolts:
        separation(dock,cyl(2,-38-gap,16,x,y))
print('Checks passed')

# Six mm section of rail, without pivot, for a dry fit on the old body.
coupon=dock^cube(-32,-25,-15.6,-26,25,23)
save('08_Rail_test',coupon)
# One, two, three dots on the top face.
gauge=solid(rr(41,18,2),0,10)
for i,x in enumerate([-13,0,13]):
    r=[2.65,2.75,2.85][i]
    gauge=gauge-cyl(r,3,8,x,0)-M.cylinder(.55,r,3.1,80).translate((x,0,9.46))
    for j in range(i+1):gauge=gauge-cyl(.67,9.25,1,x+2.2*(j-i/2),6)
save('09_Insert_test',gauge)
