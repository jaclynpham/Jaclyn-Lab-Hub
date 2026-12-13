"""Walking linkage in the YZ plane. Dimensions in mm, angles in radians."""
import math
import numpy as np

SOURCE = {k: np.array(v) for k,v in {
    'O':(-6.37262,20.28867),'A':(-15.31655,60.30138),'B':(-45.91783,13.64051),
    'C':(-25.71943,-20.18808),'D':(10.63219,-15.14202),'F':(24.95744,-62.001)
}.items()}
# Pitch is measured between corresponding fixed O pivots along each wing.
PITCH = 25.0
FIRST = 69 + PITCH / 2
STATIONS = [(side*(FIRST+i*PITCH), phase)
            for side, phases in [(-1,(45,-75,-195)), (1,(135,255,375))]
            for i, phase in enumerate(phases)]
THROW = 15
O = np.array([-38., -7.8])
def length(a,b):
    return np.linalg.norm(SOURCE[a]-SOURCE[b])

def intersection(p,r,q,s,branch):
    delta=q-p
    d=np.linalg.norm(delta)
    along=(r*r-s*s+d*d)/(2*d)
    height2=r*r-along*along
    if height2 < 0:
        raise ValueError('Unreachable linkage position')
    return p+(along*delta+branch*math.sqrt(height2)*np.array([-delta[1],delta[0]]))/d

def rot(angle):
    c,s=math.cos(angle),math.sin(angle)
    return np.array([[c,-s],[s,c]])

def angle(v):
    return math.atan2(v[1],v[0])

def leg_pose(t, mirror):
    K=THROW*np.array([mirror*math.cos(t),math.sin(t)])
    A=intersection(O,length('O','A'),K,50,1)
    B=intersection(O,length('O','B'),A,length('A','B'),1)
    D=intersection(O,length('O','D'),K,61.9,-1)
    C=intersection(B,length('B','C'),D,length('C','D'),-1)
    foot=D+rot(angle(C-D)-angle(SOURCE['C']-SOURCE['D']))@(SOURCE['F']-SOURCE['D'])
    return dict(O=O,K=K,A=A,B=B,C=C,D=D,F=foot)

# Local mesh axes are original drawing X, drawing Y-up, part thickness.
# Transform both K clips to share the same world pin center.
PIVOTS={'L1':('O','A'),'L2':('C','D'),'L3':('B','C'),'L4':('O','D'),'AK':('A','K'),'DK':('D','K')}
LAYERS={'L1':-1.45,'L2':-1.45,'L3':-4.55,'L4':-4.55,'AK':2.30,'DK':-6.65}
def link_matrix(part, station, mirror, t):
    p=leg_pose(t,mirror)
    a,b=PIVOTS[part]
    phi=angle(p[b]-p[a])
    if part.startswith('L'):
        phi-=angle(SOURCE[b]-SOURCE[a])
    # mirror=1 uses the negative-y fixed rod. Its link stack extends +X.
    c,s=math.cos(phi),math.sin(phi)
    return np.array([[0,0,mirror,station+mirror*LAYERS[part]],
                     [mirror*c,-mirror*s,0,mirror*p[a][0]],
                     [s,c,0,p[a][1]],[0,0,0,1.]])

def shaft_matrix(t,z=0):
    out=np.eye(4)
    out[1:3,1:3]=rot(t)
    out[1:3,3]=np.array([0,z])-rot(t)@np.array([0,z])
    return out

