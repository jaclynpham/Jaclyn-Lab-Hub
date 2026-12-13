"""Embed the v11 meshes and linkage transformations in a self-contained WebGL viewer."""
import base64
import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import numpy as np
from scipy.spatial import ConvexHull
from assembly_pose import matrix
from viewer import part_color
from motion import LAYERS, O

ROOT = Path(__file__).resolve().parent

def print_plates(items):
    """Use the original build coordinates to link each plate part to the assembly."""
    plates=[]
    consumed=set()
    for path in sorted((ROOT.parent/'plates').glob('[0][1-9]_*.3mf')):
        with ZipFile(path) as archive:
            model=ET.fromstring(archive.read('3D/3dmodel.model'))
        objects={part.get('id'):part for part in model.findall('./{*}resources/{*}object')}
        parts=[]
        for build in model.findall('./{*}build/{*}item'):
            obj=objects[build.get('objectid')]
            name=obj.get('name')
            family=name.split('_')[0]
            match=[index for index,item in enumerate(items)
                   if (item.get('link')==family if path.name.startswith('09_') else item['name']==name)]
            assert len(match)==(12 if path.name.startswith('09_') else 1),(name,match)
            consumed.update(match)
            vertices=np.array([[float(v.get(axis)) for axis in 'xyz']
                               for v in obj.findall('.//{*}vertex')])
            transform=np.fromstring(build.get('transform','1 0 0 0 1 0 0 0 1 0 0 0'),sep=' ').reshape(4,3)
            xy=(vertices@transform[:3]+transform[3])[:,:2]
            assert np.min(xy)>=0 and np.max(xy)<=256
            outline=xy[ConvexHull(xy).vertices]
            parts.append(dict(name=name,items=match,outline=outline.round(2).tolist(),
                              center=((xy.min(0)+xy.max(0))/2).round(2).tolist()))
        plates.append(dict(file=path.name,parts=parts))
    assert [len(p['parts']) for p in plates]==[1,6,10,10,10,10,28,28,12]
    assert len(consumed)==127
    return plates

def encode(array, dtype):
    return base64.b64encode(np.asarray(array,dtype=dtype).tobytes()).decode('ascii')

def export():
    items=json.loads((ROOT/'assembly.json').read_text())
    cache=np.load(ROOT/'assembly.npz')
    meshes={}
    poses={}
    for it in items:
        key=it['mesh']
        if key not in meshes:
            v,f=cache[key+'_v'],cache[key+'_f']
            vertices,inv=np.unique(v,axis=0,return_inverse=True)
            assert len(vertices)<65536
            meshes[key]=[encode(vertices,'<f4'),encode(inv[f],'<u2'),part_color(it)]
        if 'station' in it:
            tag=f"{it['mirror']}/{key}"
            it['pose']=tag
            if tag not in poses:
                local=dict(it,station=0,phi=0,side=1)
                samples=[matrix(local,{1:math.radians(d)})[:3].ravel() for d in range(360)]
                poses[tag]=encode(samples,'<f4')
    front_roots=sorted([[it['station']+LAYERS['L1']+1.5,*O] for it in items
                        if it.get('link')=='L1' and it['side']==1 and it['mirror']==1])
    assert np.allclose(np.diff(np.array(front_roots)[:,0]),25.)
    data=json.dumps(dict(meshes=meshes,items=items,poses=poses,roots=front_roots,
                         plates=print_plates(items)),separators=(',',':'))
    html=(ROOT/'viewer_template.html').read_text(encoding='utf-8').replace('/*SCENE*/null',data)
    (ROOT.parent/'View_robot.html').write_text(html,encoding='utf-8')

if __name__=='__main__':
    export()
