"""Sampled surface interference check. Requires python-fcl, VTK and NumPy."""
from pathlib import Path
from collections import Counter
import json,math,itertools
import numpy as np
import fcl
from motion import leg_pose,length
from viewer import matrix
ROOT=Path(__file__).resolve().parent
def intended(a,b):
    for h,link in [(a,b),(b,a)]:
        if h['group']=='Hardware' and h.get('station')==link.get('station') and h.get('mirror')==link.get('mirror'):
            touching={'A':{'L1','AK'},'B':{'L1','L3'},'C':{'L2','L3'},'D':{'L2','L4','DK'}}
            if link.get('link',link['mesh']) in touching[h['mesh'][-1]]:return True
        if h['name'].startswith('TT_shaft_') and link['name'].startswith('TT_case_reference') and h['side']==link['side']:
            return True
    return False
def run():
    items=json.loads((ROOT/'assembly.json').read_text());archive=np.load(ROOT/'assembly.npz')
    data={};objects=[];bounds=[]
    for item in items:
        k=item['mesh']
        if k not in data:
            v=archive[k+'_v'].astype('f8');f=archive[k+'_f'].astype('i4')
            b=fcl.BVHModel();b.beginModel(len(v),len(f));b.addSubModel(v,f);b.endModel()
            lo=v.min(0);hi=v.max(0);data[k]=b,(lo+hi)/2,(hi-lo)/2
        b,c,r=data[k];objects.append(fcl.CollisionObject(b));bounds.append([c,r])
    bounds=np.asarray(bounds)
    pairs=[]
    for i,a in enumerate(items):
        for j in range(i):
            b=items[j]
            if intended(a,b):continue
            if not any('station' in it or it.get('ratio') for it in (a,b)):continue
            if 'station' not in a and 'station' not in b and a['side']==b['side'] and (a.get('ratio',0),a.get('pivot_z',0))==(b.get('ratio',0),b.get('pivot_z',0)):continue
            pairs.append((i,j))
    ij=np.array(pairs)
    collisions=Counter();first={};count=0;top=-1e6;maxres=0
    request=fcl.CollisionRequest(num_max_contacts=1)
    for deg in range(0,360,2):
        ang={-1:math.radians(deg),1:math.radians(107-deg)}
        ms=np.array([matrix(it,ang) for it in items]);r=ms[:,:3,:3];v=ms[:,:3,3]
        centers=np.einsum('nij,nj->ni',r,bounds[:,0])+v
        radii=np.einsum('nij,nj->ni',np.abs(r),bounds[:,1])
        lo=centers-radii;hi=centers+radii
        valid=((lo[ij[:,0]]<hi[ij[:,1]]-1e-6)&(lo[ij[:,1]]<hi[ij[:,0]]-1e-6)).all(1)
        for obj,rot,pos in zip(objects,r,v):
            obj.setTransform(fcl.Transform(np.ascontiguousarray(rot),np.ascontiguousarray(pos)))
        for i,j in ij[valid]:
            count+=1
            if fcl.collide(objects[i],objects[j],request,fcl.CollisionResult()):
                k=items[i]['name']+' <> '+items[j]['name'];collisions[k]+=1;first.setdefault(k,deg)
    for step in range(1440):
        p=leg_pose(math.radians(step/4),1)
        top=max(top,*[v[1] for v in p.values()])
        for a,b,target in [('A','K',50),('D','K',61.9)]+[(a,b,length(a,b)) for a,b in ('OA','OB','AB','BC','CD','OD','CF','DF')]:
            maxres=max(maxres,abs(np.linalg.norm(p[a]-p[b])-target))
    result={'linkage_sample_degrees':0.25,'max_link_length_error_mm':maxres,'highest_joint_z_mm':top,
            'collision_sample_degrees':2,'narrow_phase_pairs_tested':count,
            'surface_contact_pairs':dict(collisions),'first_contact_phase_deg':first}
    (ROOT/'validation.json').write_text(json.dumps(result,indent=2))
    print('Pairs tested',count,'Contact pairs',len(collisions),flush=True)
    print(collisions.most_common(30),flush=True)
    if collisions or maxres > 1e-6:
        raise ValueError('Motion check failed. See validation.json')
if __name__=='__main__':
    run()
