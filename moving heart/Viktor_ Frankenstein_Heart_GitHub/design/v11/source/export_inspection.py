"""Write an unsliced, assembled 3MF and a separate PLA fit-sample plate."""
from pathlib import Path
import json
import xml.etree.ElementTree as E
from zipfile import ZipFile, ZIP_DEFLATED
import numpy as np
from viewer import matrix,part_color
from mesh_inputs import read_stl
ROOT=Path(__file__).resolve().parent
TYPES='<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'
RELS='<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="model" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'

def package(path,objects,placements,assembled):
    model=E.Element('model',unit='millimeter',attrib={'xml:lang':'en-US','xmlns':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'})
    E.SubElement(model,'metadata',name='Title').text=path.stem.replace('_',' ')
    resources=E.SubElement(model,'resources')
    colors=E.SubElement(resources,'basematerials',id='1')
    palette={}
    ids={}
    for idx,(name,(v,f,shade)) in enumerate(objects.items(),2):
        if shade not in palette:
            palette[shade]=len(palette)
            E.SubElement(colors,'base',name=f'Color {shade}',displaycolor='#'+shade+'FF')
        obj=E.SubElement(resources,'object',id=str(idx),type='model',name=name,pid='1',pindex=str(palette[shade]))
        ids[name]=str(idx)
        v,inv=np.unique(np.round(v.astype(float),5),axis=0,return_inverse=True)
        f=inv[f]
        keep=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])
        f=f[keep]
        mesh=E.SubElement(obj,'mesh')
        vertices=E.SubElement(mesh,'vertices')
        for x,y,z in v:E.SubElement(vertices,'vertex',x=f'{x:.5f}',y=f'{y:.5f}',z=f'{z:.5f}')
        triangles=E.SubElement(mesh,'triangles')
        for i,j,k in f:E.SubElement(triangles,'triangle',v1=str(i),v2=str(j),v3=str(k))
    build=E.SubElement(model,'build')
    if assembled:
        assembly_id=str(len(objects)+2)
        top=E.SubElement(resources,'object',id=assembly_id,type='model',name='Heart Spider | assembled inspection')
        target=E.SubElement(top,'components')
        lowest=min(float(np.min(objects[k][0]@m[2,:3]+m[2,3])) for k,m in placements)
        E.SubElement(build,'item',objectid=assembly_id,transform=f'1 0 0 0 1 0 0 0 1 0 0 {-lowest:.7f}')
    else:target=build
    for name,m in placements:
        E.SubElement(target,'component' if assembled else 'item',objectid=ids[name],
                     transform=' '.join(f'{n:.8g}' for n in m[:3,:4].T.ravel()))
    with ZipFile(path,'w',ZIP_DEFLATED,compresslevel=5) as z:
        z.writestr('[Content_Types].xml',TYPES);z.writestr('_rels/.rels',RELS)
        z.writestr('3D/3dmodel.model',E.tostring(model,encoding='utf-8',xml_declaration=True))

def run():
    cache=np.load(ROOT/'assembly.npz')
    objects={};placements=[]
    for it in json.loads((ROOT/'assembly.json').read_text()):
        k=it['mesh'];shade=part_color(it)
        objects[k]=(cache[k+'_v'],cache[k+'_f'],shade)
        placements.append((k,matrix(it,{-1:0,1:0})))
    package(ROOT/'Heart_Spider_v11_anatomical_assembly.3mf',objects,placements,True)
    objects={};placements=[];x=24.
    for p in sorted((ROOT/'fit_samples').glob('*.stl')):
        v,f=read_stl(p);objects[p.stem]=(v,f,'C56D59')
        mat=np.eye(4);mat[:3,3]=[x-v[:,0].min(),35-v[:,1].min(),-v[:,2].min()]
        x+=np.ptp(v[:,0])+9
        placements.append((p.stem,mat))
    package(ROOT/'fit_samples'/'PLA_fit_samples.3mf',objects,placements,False)
if __name__=='__main__':run()
