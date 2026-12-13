"""Check moving acrylic and post heads near webs, rails and rotating crank sections."""
from pathlib import Path
import json
import math
import fcl
import numpy as np
from assembly_pose import matrix

root = Path(__file__).resolve().parent
items = json.loads((root/'assembly.json').read_text())
cache = np.load(root/'assembly.npz')
moving = [i for i in items if i['group'] in ('Acrylic','Hardware')]
fixed = [i for i in items if i['name'].startswith(('web_','wing_rail_','offset_crank_'))]
models = {}
def prepare(item):
    key=item['mesh']
    if key not in models:
        v=cache[key+'_v'].astype(float)
        f=cache[key+'_f']
        model=fcl.BVHModel()
        model.beginModel(len(v),len(f))
        model.addSubModel(v,f)
        model.endModel()
        models[key]=(model,(v.min(0)+v.max(0))/2,(v.max(0)-v.min(0))/2)
    model,center,radius=models[key]
    return fcl.CollisionObject(model),center,radius

def run():
    scene=moving+fixed
    prepared=[prepare(it) for it in scene]
    pairs=np.array([(a,b) for a in range(len(moving)) for b in range(len(moving),len(scene))])
    best={k:float('inf') for k in ('web','wing','offset')}
    closest={}
    req=fcl.DistanceRequest()
    for deg in range(0,360,2):
        angles={-1:math.radians(deg),1:math.radians(107-deg)}
        lows=[];highs=[]
        for item,(obj,c,r) in zip(scene,prepared):
            mat=matrix(item,angles)
            rot=mat[:3,:3];pos=mat[:3,3]
            obj.setTransform(fcl.Transform(rot.copy(),pos.copy()))
            mid=rot@c+pos
            extent=np.abs(rot)@r
            lows.append(mid-extent);highs.append(mid+extent)
        lo,hi=np.asarray(lows),np.asarray(highs)
        a,b=pairs.T
        gap=np.maximum(0,np.maximum(lo[a]-hi[b],lo[b]-hi[a]))
        lb=np.linalg.norm(gap,axis=1)
        for index in np.flatnonzero(lb<9):
            i,j=pairs[index]
            group=scene[j]['name'].split('_')[0]
            if lb[index]>=best[group]:continue
            d=fcl.distance(prepared[i][0],prepared[j][0],req,fcl.DistanceResult())
            if d<best[group]:
                best[group]=d
                closest[group]=[scene[i]['name'],scene[j]['name'],deg]
    for k in best:
        if best[k]>=9:
            best[k]=9.0  # Pairs beyond the broad-phase threshold were not evaluated.
            closest.pop(k,None)
    result=dict(sample_deg=2,minimum_or_lower_bound_mm=best,closest_sample=closest,
                scope='Acrylic and assembled Chicago-post envelopes versus webs, overhead rails and offset cranks. Nominal rigid geometry.')
    (root/'clearance_checks.json').write_text(json.dumps(result,indent=2))
    print(result)
    assert min(best.values())>0.30
if __name__=='__main__':run()
