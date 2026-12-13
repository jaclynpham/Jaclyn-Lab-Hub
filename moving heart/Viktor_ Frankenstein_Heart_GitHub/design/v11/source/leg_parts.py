"""Printed drive eyes, 1:1 laser pattern, and Chicago pivot fit samples."""
import csv
import json
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
from functools import lru_cache
from build123d import Face, Plane, Shell, Solid, Wire
from geometry import ring
from mesh_inputs import REF, read_stl, triangulate, acrylic_patterns, STATION_NAMES
from three_mf import package

ROOT = Path(__file__).resolve().parents[1]
BORE = 3.2
ACRYLIC_PIVOT_BORE = 3.4

def original_clip(name, cut):
    """Retain the reference snap seat past a transverse cut through the shank."""
    v,f = read_stl(REF/(name+'_Original_Offset_M3.stl'))
    faces, rim = [], []
    for triangle in v[f].astype(float):
        pts = []
        for a,b in zip(np.roll(triangle,1,axis=0),triangle):
            if (a[0]>=cut)!=(b[0]>=cut):
                hit=a+(cut-a[0])/(b[0]-a[0])*(b-a)
                pts.append(hit)
                rim.append(hit)
            if b[0]>=cut:
                pts.append(b)
        if len(pts)>=3:
            faces.append(Face(Wire.make_polygon(pts,close=True)))
    rim=np.unique(np.round(rim,8),axis=0)
    centered=rim-rim.mean(axis=0)
    order=np.argsort(np.arctan2(centered[:,2],centered[:,1]))[::-1]
    faces.append(Face(Wire.make_polygon(rim[order],close=True)))
    clip=Solid(Shell(faces)).clean()
    assert clip.is_valid and clip.volume>0
    return clip, rim[:,1].min(),rim[:,1].max()

@lru_cache(maxsize=4)
def arm(part, *, flat_eye=False, bore=BORE):
    """Nest the two rod eyes against opposite faces of the acrylic assembly."""
    upper=part=='AK'
    length=50.0 if upper else 61.9
    cut=length-11.1
    clip,left,right=original_clip('Upper_AK' if upper else 'Lower_DK',cut)
    eye_lo,thick=(-.65,5.) if upper and not flat_eye else (0.,2.)
    eye=Solid.make_cylinder(5.4,thick,Plane(origin=(0,0,eye_lo)))
    sections=[]
    for x in np.linspace(2.8,cut+.65,20):
        t=(x-2.8)/(cut+.65-2.8)
        belly=np.sin(np.pi*t)**2
        cy=(left+right)*.5*t-(1.4 if upper else 2.0)*belly
        half=(1-t)*2.05+t*(right-left)*.5+.75*belly
        sections.append(Wire.make_polygon([(x,cy-half,0),(x,cy+half,0),
                         (x,cy+half,2),(x,cy-half,2)],close=True))
    shank=Solid.make_loft(sections,ruled=True)
    solid=eye.fuse(shank,clip).cut(Solid.make_cylinder(bore/2,thick+2,
                                  Plane(origin=(0,0,eye_lo-1))))
    assert len(solid.solids())==1 and solid.is_valid
    return triangulate(solid)

def laser(variant):
    """One set per leg. Preserve O rod bearings and trace the four original outlines."""
    parts = acrylic_patterns(variant)
    def drawing(width,height):
        return ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=f'{width}mm',
            height=f'{height}mm',viewBox=f'0 0 {width} {height}',fill='none',stroke='red',
            attrib={'stroke-width':'0.05'})
    root = drawing(205,70)
    x = 3
    for part in parts:
        coords=np.concatenate(part['loops'])
        dx,dy = np.array([x,3])-coords.min(0)
        group=ET.SubElement(root,'g',id=part['id'],transform=f'translate({dx:.5f} {dy:.5f})')
        for loop in part['loops']:
            ET.SubElement(group,'polygon',points=' '.join(f'{a:g},{b:g}' for a,b in loop))
        for h in part['holes']:
            radius=h['r'] if h['joint']=='O' else ACRYLIC_PIVOT_BORE/2
            ET.SubElement(group,'circle',cx=str(h['cx']),cy=str(h['cy']),r=str(radius))
        x += np.ptp(coords[:,0])+4
        assert np.ptp(coords[:,1])+6<=70
    assert x<=205
    ET.ElementTree(root).write(ROOT/'laser'/f'{STATION_NAMES[variant]}_leg_cut_4_sets.svg',encoding='utf-8')
    coupon=drawing(58,20)
    for x in (2,30):
        ET.SubElement(coupon,'rect',x=str(x),y='2',width='25',height='16',rx='4')
        ET.SubElement(coupon,'circle',cx=str(x+6),cy='9',r=str(ACRYLIC_PIVOT_BORE/2))
        ET.SubElement(coupon,'circle',cx=str(x+17),cy='10',r='4.1')
    ET.ElementTree(coupon).write(ROOT/'laser'/'Two_acrylic_fit_tabs.svg',encoding='utf-8')
    strip=drawing(52,18)
    ET.SubElement(strip,'title').text='Pivot test holes, left to right: 3.30, 3.40, 3.50 mm'
    # A clipped corner identifies the small-hole end if the strip gets flipped.
    ET.SubElement(strip,'polygon',points='2,6 6,2 50,2 50,16 2,16')
    for x,radius in [(10,'1.65'),(26,'1.70'),(42,'1.75')]:
        ET.SubElement(strip,'circle',cx=str(x),cy='9',r=radius)
    ET.ElementTree(strip).write(ROOT/'laser'/'Acrylic_Pivot_Clearance_Test.svg',encoding='utf-8')

def mesh_volume(v,f):
    p,q,r=(v-v.mean(0))[f].transpose(1,0,2)
    return np.einsum('ij,ij->i',p,np.cross(q,r)).sum()/6

def export():
    for variant in range(3):
        laser(variant)
    # One plate carries six pairs. Two identical jobs supply all twelve legs.
    objects={}
    for i in range(6):
        for j,part in enumerate(('AK','DK')):
            v,f=arm(part)
            v=v-v.min(0)+[34+82*j,30+31*i,0]
            objects[f'{part}_{i+1}']=(v,f,'9E474B')
    dest=ROOT/'plates'/'09_leg_arms_print_twice.3mf'
    package(dest,objects,[(k,np.eye(4)) for k in objects],False)
    samples={}
    for offset,thick in enumerate((2,5)):
        solid=ring(0,thick,0,0,6.2,BORE/2)
        v,f=triangulate(solid)
        samples[f'eye_{thick}mm']=(v[:,[1,2,0]]+[95+32*offset,120,0],f,'9E474B')
    package(ROOT/'plates'/'00_chicago_fit.3mf',samples,[(k,np.eye(4)) for k in samples],False)
    print('One set of 24 printed arms in cm3:',sum(mesh_volume(*arm(p)) for p in ('AK','DK'))*12/1000)

if __name__=='__main__':
    export()
