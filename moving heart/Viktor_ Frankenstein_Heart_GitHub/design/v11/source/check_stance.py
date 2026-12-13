"""Static support estimate using twelve foot reference points and an assumed central load."""
import json, math
from scipy.spatial import ConvexHull, QhullError
from pathlib import Path
import numpy as np
from motion import STATIONS,leg_pose,LAYERS
ROOT=Path(__file__).resolve().parent

def feet(side,ang):
    pts=[]
    for x,deg in STATIONS:
        if x*side<0:continue
        for m in (-1,1):
            y,z=leg_pose(math.radians(ang+deg),m)['F']
            pts.append([x+m*(LAYERS['L2']+1.5),m*y,z])
    return pts

def run():
    # Expand the contact band until the horizontal projection of the load
    # lies inside the contact hull. Hull edges handle four symmetric toes.
    samples=range(0,360,5)
    left={d:feet(-1,d) for d in samples};right={d:feet(1,d) for d in samples}
    heights=[];park=None
    for a in samples:
        for b in samples:
            points=np.array(left[a]+right[b])
            ordered=points[np.argsort(points[:,2])]
            for k in range(3,len(ordered)+1):
                try:hull=ConvexHull(ordered[:k,:2])
                except QhullError:continue
                if max(hull.equations[:,-1]) < -0.001:break
            else:raise ValueError('No supporting polygon')
            band=float(ordered[k-1,2]-ordered[0,2])
            heights.append(band)
            if a==b==0:park=band
    result=dict(phase_step_deg=5,independent_pose_pairs=len(heights),center_of_mass_xy_assumed_mm=[0,0],
                parked_0_0_required_toe_band_mm=park,worst_required_toe_band_mm=max(heights),
                fraction_within_2mm=float(np.mean(np.array(heights)<=2)),feet='F pivot points; level frame; no contact dynamics')
    (ROOT/'stance_checks.json').write_text(json.dumps(result,indent=2))
    print(result)
if __name__=='__main__':run()
