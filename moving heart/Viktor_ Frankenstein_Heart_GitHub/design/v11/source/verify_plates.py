"""Independently read exported 3MF files with lib3mf and compare with CAD."""
import csv
from pathlib import Path
from itertools import combinations

import lib3mf
import numpy as np
from leg_parts import arm,mesh_volume

ROOT=Path(__file__).resolve().parents[1]


def verify():
    with (ROOT/'plate_manifest.csv').open() as f:
        manifest={r['part']:r for r in csv.DictReader(f)}
    wrapper=lib3mf.get_wrapper()
    checked=set()
    arms=set()
    samples=[]
    max_volume_error=0
    for path in sorted((ROOT/'plates').glob('*.3mf')):
        model=wrapper.CreateModel()
        reader=model.QueryReader('3mf')
        reader.ReadFromFile(str(path))
        assert reader.GetWarningCount()==0, path
        assert model.GetUnit()==lib3mf.ModelUnit.MilliMeter
        items=model.GetBuildItems()
        boxes=[]
        while items.MoveNext():
            item=items.GetCurrent()
            mesh=model.GetMeshObjectByID(item.GetObjectResourceID())
            name=mesh.GetName()
            assert mesh.IsManifoldAndOriented() and mesh.IsValid(), name
            transform=np.array(item.GetObjectTransform().Fields)
            v=np.array([p.Coordinates[:] for p in mesh.GetVertices()])@transform[:3]+transform[3]
            lo,hi=v.min(axis=0),v.max(axis=0)
            assert abs(lo[2])<.0001 and min(lo[:2])>=17 and max(hi[:2])<239 and hi[2]<256, name
            boxes.append((lo,hi))
            if path.name.startswith('00_'):
                samples.append(name)
                continue
            if path.name.startswith('09_'):
                role=name.split('_')[0]
                expected=mesh_volume(*arm(role))
                f=np.array([t.Indices[:] for t in mesh.GetTriangleIndices()])
                assert abs(mesh_volume(v,f)-expected)<.02 and name not in arms
                arms.add(name)
                continue
            assert name not in checked and manifest[name]['plate']==path.name, name
            checked.add(name)
            f=np.array([t.Indices[:] for t in mesh.GetTriangleIndices()])
            a,b,c=(v-v.mean(axis=0))[f].transpose(1,0,2)
            volume=np.einsum('ij,ij->i',a,np.cross(b,c)).sum()/6
            ref=float(manifest[name]['CAD_volume_mm3'])
            error=abs(volume-ref)/ref
            assert volume>0 and error<.01, (name,error)
            max_volume_error=max(max_volume_error,error)
        for (lo,hi),(lo2,hi2) in combinations(boxes,2):
            clear=max(*(lo2-hi)[:2],*(lo-hi2)[:2])
            assert clear >= (8.99 if path.name.startswith('00_') else 10.99), (path,clear)
    assert checked==set(manifest) and len(checked)==103
    assert arms=={f'{p}_{i}' for p in ('AK','DK') for i in range(1,7)}
    assert len(samples)==7
    print(f'Passed: {len(checked)} chassis solids, {len(arms)} arms per repeated plate, {len(samples)} coupons. Maximum chassis mesh/CAD volume difference {100*max_volume_error:.3f}%.')


if __name__=='__main__':
    verify()
