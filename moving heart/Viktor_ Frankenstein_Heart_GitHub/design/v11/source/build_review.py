"""Rebuild inspection CAD, mesh cache and trial-fit parts with build123d."""
import json, math
from pathlib import Path
import numpy as np
from build123d import export_stl
import heart_chassis as body
from mesh_inputs import REF, slice_pin, triangulate, acrylic, read_stl, acrylic_patterns, STATION_NAMES
from motion import PIVOTS, STATIONS
from geometry import tube, prism, box, circle_profile, ring
ROOT=Path(__file__).resolve().parent

def coupons():
    dst=ROOT/'fit_samples'
    dst.mkdir(exist_ok=True)
    # Export on a flat face Z=0. All dimensions in mm.
    def flat(s,name):
        from build123d import Axis
        s=s.rotate(Axis.Y,-90)
        s=s.translate((0,0,-s.bounding_box().min.Z))
        export_stl(s,str(dst/(name+'.stl')))
    for clearance in (.12,.22,.34):
        s=tube(0,8,0,0,6).cut(body.socket(-1,9,clearance))
        flat(s,f'TT_socket_plus_{clearance:.2f}mm')
    flat(ring(0,4,0,0,14,body.SEAT/2),'outer_bearing_seat')
    flat(tube(0,3,0,0,5).fuse(tube(2.9,10,0,0,body.JOURNAL/2)),'bearing_journal')

def build():
    body.design(slice_pin())
    print('Body solids',len(body.shapes),flush=True)
    archive={}
    def record(name,mesh):
        v,f=mesh
        archive[name+'_v']=v.astype('f4')
        archive[name+'_f']=f.astype('i4')
    for n,s in body.shapes.items():record(n,triangulate(s))
    for variant,tag in enumerate(STATION_NAMES):
        for p in acrylic_patterns(variant):record(p['id']+'_'+tag,acrylic(p))
    for p,n in [('AK','Upper_AK'),('DK','Lower_DK')]:
        from leg_parts import arm
        record(p,arm(p))
    # Combined hardware envelope. Smooth post fills the bearing. Thread detail
    # is suppressed. An axial allowance leaves the moving leaves free.
    for j,i,o,post_len,cap_r,socket_r in [
            ('A',-1.5,6.70,8,2.25,3),('B',-4.60,1.60,6,2.9,2.9),
            ('C',-4.60,1.60,6,2.9,2.9),('D',-6.70,1.60,8,2.25,3)]:
        s=tube(i-2,i,0,0,socket_r).fuse(tube(i,i+post_len,0,0,1.5),
            tube(i+post_len-.01,o+.01,0,0,1),tube(o,o+2,0,0,cap_r))
        v,f=triangulate(s)
        record('H'+j,(v[:,[1,2,0]],f))
    centers=sorted({abs(x) for x,_ in STATIONS})
    for x,phi in STATIONS:
        tag=STATION_NAMES[centers.index(abs(x))]
        for m in (-1,1):
            for k in [*PIVOTS,*('H'+j for j in 'ABCD')]:
                group='Hardware' if k.startswith('H') else 'Acrylic' if k.startswith('L') else 'Printed links'
                body.items.append(dict(name=f'{x}/{m}/{k}',mesh=k+'_'+tag if group=='Acrylic' else k,link=k,group=group,side=1 if x>0 else -1,station=x,mirror=m,phi=phi))
    np.savez_compressed(ROOT/'assembly.npz',**archive)
    (ROOT/'assembly.json').write_text(json.dumps(body.items,indent=2))
    coupons()

    # OCC volume intersections include containment. Check all static part pairs,
    # servo at center and gearmotor body/shafts at rest.
    from itertools import combinations
    from build123d import Vector
    bad=[]
    for (n,a),(k,b) in combinations(body.shapes.items(),2):
        aa=a.bounding_box();bb=b.bounding_box()
        if any(min(tuple(aa.max)[i],tuple(bb.max)[i])-max(tuple(aa.min)[i],tuple(bb.min)[i])<.001 for i in range(3)):continue
        shared=a.intersect(b)
        volume=sum(s.volume for s in shared.solids()) if shared else 0
        if volume>.005:bad.append([n,k,round(volume,4)])
    # Sweep the sensor AND the carrier through the opening about the horn pivot.
    from build123d import Axis
    yaw_axis=Axis((0,0,0),(0,0,1))
    yaw_conflicts=[]
    for deg in range(-35,36,5):
        for which in ['thermal_AMG8833_reference','thermal_servo_carrier']:
            part=body.shapes[which].rotate(yaw_axis,deg)
            for name in ('upper_servo_bridge','central_electronics_chassis','OLED_module_allowance','ESP32_board_53p6x22p6'):
                shared=part.intersect(body.shapes[name])
                volume=sum(v.volume for v in shared.solids()) if shared else 0
                if volume>.005:yaw_conflicts.append([deg,which,name,round(volume,4)])
    print('Camera pan overlaps',yaw_conflicts,flush=True)
    (ROOT/'static_checks.json').write_text(json.dumps(dict(valid_solids=len(body.shapes),static_overlap_mm3=bad,camera_yaw_range_deg=[-35,35],camera_yaw_sample_deg=5,camera_overlap_mm3=yaw_conflicts),indent=2))
    print('Static overlaps',bad,flush=True)
    if bad or yaw_conflicts:raise ValueError('Resolve the overlaps in static_checks.json')
if __name__=='__main__':build()
