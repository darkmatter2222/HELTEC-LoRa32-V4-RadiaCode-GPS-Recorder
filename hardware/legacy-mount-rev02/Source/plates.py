from pathlib import Path
import zipfile, numpy as np,trimesh as tm
import xml.etree.ElementTree as ET
root=Path(__file__).resolve().parent.parent
(root/'Print').mkdir(exist_ok=True)
def file(name,items,assembled=False):
    # Core 3MF materials and shared-coordinate components. No slicer-specific firmware profiles.
    ns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
    model=ET.Element('model',{'unit':'millimeter','xmlns':ns,'xml:lang':'en-US'})
    ET.SubElement(model,'metadata',name='Title').text=name
    res=ET.SubElement(model,'resources')
    b=ET.SubElement(res,'basematerials',id='1')
    for n,c in [('Carbon black','#202429'),('Signal yellow','#FFCE00')]:
        ET.SubElement(b,'base',name=n,displaycolor=c)
    ids=iter(range(2,500))
    build=ET.SubElement(model,'build')
    meshes=[]
    for num,axis,angle,x,y in items:
        group=[]
        for path in sorted((root/'STL').glob(num+'*.stl')):
            obj=tm.load(path)
            obj.apply_transform(tm.transformations.rotation_matrix(np.radians(angle),np.eye(3)[axis]))
            group.append((path.stem,obj))
        assert group
        if not assembled:
            lo,hi=tm.util.concatenate([o for _,o in group]).bounds
            for _,g in group:g.apply_translation([x-(lo[0]+hi[0])/2,y-(lo[1]+hi[1])/2,-lo[2]])
        members=[]
        for n,m in group:
            i=str(next(ids));members.append(i)
            color='1' if 'Yellow' in n or 'Keeper' in n else '0'
            obj=ET.SubElement(res,'object',id=i,name=n,type='model',pid='1',pindex=color)
            shape=ET.SubElement(obj,'mesh')
            vertices=ET.SubElement(shape,'vertices')
            for v in m.vertices:
                ET.SubElement(vertices,'vertex',dict(zip('xyz',['%.9f'%q for q in v])))
            faces=ET.SubElement(shape,'triangles')
            for f in m.faces:ET.SubElement(faces,'triangle',v1=str(f[0]),v2=str(f[1]),v3=str(f[2]))
            meshes.append(m)
        if len(members)>1:
            i=str(next(ids));obj=ET.SubElement(res,'object',id=i,name=group[0][0].split('_Black')[0],type='model')
            comps=ET.SubElement(obj,'components')
            for j in members:ET.SubElement(comps,'component',objectid=j)
        ET.SubElement(build,'item',objectid=i)
    dst=(root if assembled else root/'Print')/(name+'.3mf')
    with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model',ET.tostring(model,encoding='utf-8',xml_declaration=True))
    sc=tm.load_scene(dst)
    assert np.allclose(sc.bounds,tm.util.concatenate(meshes).bounds,atol=.0001)
    assert len(sc.geometry)==len(meshes)
    assert all(m.is_volume for m in sc.geometry.values())
    print(name,len(sc.geometry),sc.extents.round(2))
file('00_Fit_samples',[('08',1,-90,45,55),('09',0,0,93,55)])
file('01_Pocket_case',[('01',1,-90,40,55),('02',1,-90,90,55)])
file('02_Cradle',[('03',0,0,60,50),('04',1,-90,126,40)])
file('03_Split_clamp',[('05',0,0,40,35),('06',0,0,40,65)])
file('04_Ball_and_pad',[('07',0,-50,65,70)])
file('Assembly_reference_only',[(f'{i:02}',0,0,0,0) for i in range(1,8)],True)
