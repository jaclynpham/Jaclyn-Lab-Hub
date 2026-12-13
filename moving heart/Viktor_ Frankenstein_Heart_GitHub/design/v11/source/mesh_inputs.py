"""Regenerate cached CAD and leg meshes. Requires build123d and NumPy."""
import json, math, struct
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from build123d import Vector
import geometry as body
from motion import PIVOTS, SOURCE

ROOT=Path(__file__).resolve().parent
REF=ROOT/'reference'

STATION_NAMES = ('Inner','Middle','Outer')

def divided_window(points, variant, foot):
    """Split the original open window with a curved acrylic ligament."""
    vertices = np.array(points)
    centered = vertices - vertices.mean(axis=0)
    axis = np.linalg.eigh(centered.T @ centered)[1][:,-1]
    if axis[1] < 0:
        axis = -axis
    across = np.array([-axis[1],axis[0]])
    along = centered @ axis
    handedness = -1 if foot else 1
    shift = (variant-1)*1.5
    def midline(t):
        return handedness*((4.5-variant)*np.sin(np.pi*(1.2*t+.18*variant))
                           +(t-.5)*(8+4*variant))+shift
    # Subtract the rib from the aperture as a planar CAD operation. Its two
    # ends extend beyond the rim so the remaining windows are closed.
    from build123d import Face, Wire
    def face(xys):
        return Face(Wire.make_polygon([(float(x),float(y),0) for x,y in xys],close=True))
    samples=np.linspace(-.25,1.25,91)
    long_coord=along.min()+samples*np.ptp(along)
    width=1.30+.40*np.cos(np.pi*samples)**2
    spine=vertices.mean(0)+long_coord[:,None]*axis+midline(samples)[:,None]*across
    ribbon=face(np.vstack([spine+width[:,None]*across,(spine-width[:,None]*across)[::-1]]))
    aperture=face(vertices)
    windows=aperture.cut(ribbon).faces()
    assert len(windows)==2 and sum(f.area for f in windows)>.57*aperture.area
    loops=[]
    for window in windows:
        adjacent={}
        for e in window.outer_wire().edges():
            p,q=[tuple(round(n,7) for n in tuple(v)[:2]) for v in e.vertices()]
            adjacent.setdefault(p,[]).append(q)
            adjacent.setdefault(q,[]).append(p)
        first=next(iter(adjacent))
        trace=[first]
        prev=None
        while True:
            options=adjacent[trace[-1]]
            assert len(options)==2
            nxt=options[1] if options[0]==prev else options[0]
            if nxt==first:break
            prev=trace[-1]
            trace.append(nxt)
        assert len(trace)==len(adjacent)
        loops.append(trace)
    return loops

def acrylic_patterns(variant):
    """Round joint bosses join a curved, flared shaft on the two narrow links."""
    parts=json.loads((REF/'acrylic_parts.json').read_text())
    for p in parts:
        for hole in p['holes']:
            if hole['joint']=='O':
                hole['r']=4.10
        if p['id'] in ('L1','L2'):
            p['loops']=[p['loops'][0],*divided_window(p['loops'][1],(0,1,.45)[variant],p['id']=='L2')]
            continue
        a,b=p['holes']
        start=np.array([a['cx'],a['cy']])
        end=np.array([b['cx'],b['cy']])
        delta=end-start
        tangent=delta/np.linalg.norm(delta)
        normal=np.array([-tangent[1],tangent[0]])
        r0,r1=a['r']+2.95,b['r']+4.4
        t=np.linspace(0,1,55)[:,None]
        # The tendon bows between the original pivots, tangent to the bosses
        # at both ends. The flared ligament is at least 4.0 mm wide.
        smooth=lambda u: 1-3*u*u+2*u*u*u
        half=2+(r0-2)*smooth(np.minimum(t/.32,1))+(r1-2)*smooth(np.minimum((1-t)/.32,1))
        # A shallow S curves into each flared head. Swell one side of the
        # shaft between the bosses like a tendon over a muscle belly.
        envelope=np.sin(np.pi*t)**2
        half+=0.55*envelope*(1+np.sin(2*np.pi*t))
        bend=(1 if p['id']=='L3' else -1)*envelope*(2.8+3.8*np.sin(2*np.pi*t))
        bend+=envelope*((variant-1)*2.1 + (1.2+.55*variant)*np.sin(3*np.pi*t+.9*variant))
        half+=.30*envelope*np.cos(2*np.pi*t+variant)
        # A shallow asymmetric belly swells along each bowed shaft, then
        # tapers smoothly into the original circular pivot bosses.
        belly = (.85+.18*variant)*envelope*np.sin(np.pi*(t+.12))**2
        half += belly
        center=start+t*delta+(bend+belly*.65)*normal
        angles=np.linspace(0,np.pi,41)[1:-1,None]
        far=end+r1*(np.cos(angles)*normal+np.sin(angles)*tangent)
        near=start-r0*(np.cos(angles)*normal+np.sin(angles)*tangent)
        loop=np.vstack([center+half*normal,far,(center-half*normal)[::-1],near])
        p['loops']=[loop.tolist()]
    return parts

def slice_pin():
    """Trace the real crank pin cross-section from the source assembly mesh."""
    raw=np.load(REF/'original_3.npz')
    triangles=raw['vertices'][raw['faces']]
    graph={}
    for tri in triangles:
        pts=[]
        for a,b in zip(tri,np.roll(tri,1,axis=0)):
            if (a[0]<40)!=(b[0]<40):
                p=a+(b-a)*(40-a[0])/(b[0]-a[0])
                pts.append(tuple(p[1:].round(6)))
        if len(pts)==2 and pts[0]!=pts[1]:
            for p,q in (pts,pts[::-1]):
                graph.setdefault(p,set()).add(q)
    start=next(iter(graph));prev=None
    walk=[start]
    while True:
        options=graph[walk[-1]]-{prev}
        nxt=next(iter(options))
        if nxt==start: break
        prev=walk[-1]; walk.append(nxt)
    if len(walk)!=len(graph): raise ValueError('Crank section has multiple loops')
    v=np.array(walk)
    # The chord removes material below the axis. Recover the axis from the minimum
    # enclosing circle of the remaining round profile, including its faceted crown.
    fit=minimize(lambda c:np.linalg.norm(v-c,axis=1).max(),v.mean(0),
                 method='Nelder-Mead',options={'xatol':1e-10,'fatol':1e-10})
    profile=v-fit.x
    assert np.linalg.norm(profile,axis=1).max()<4.01
    return profile

def read_stl(path):
    data=path.read_bytes()
    if data.lstrip().startswith(b'solid'):
        points=[line.split()[1:4] for line in data.splitlines() if line.lstrip().startswith(b'vertex ')]
        v,idx=np.unique(np.asarray(points,dtype=np.float32),axis=0,return_inverse=True)
        return v,idx.reshape(-1,3)
    count=struct.unpack_from('<I',data,80)[0]
    dtype=np.dtype([('normal','<f4',3),('v','<f4',(3,3)),('attr','<u2')])
    tris=np.frombuffer(data,dtype,count,84)['v'].copy()
    vertices,indices=np.unique(tris.reshape(-1,3),axis=0,return_inverse=True)
    return vertices,indices.reshape(-1,3)
def triangulate(s):
    v,f=s.tessellate(.075,.14)
    return np.array([tuple(p) for p in v],dtype=np.float32),np.asarray(f,dtype=np.int32)

def acrylic(part):
    anchor=part['holes'][0]
    def xy(p):
        return (p[0]-anchor['cx'],anchor['cy']-p[1])
    loops=[[xy(p) for p in loop] for loop in part['loops']]
    holes=[body.circle_profile(h['r'],*xy((h['cx'],h['cy']))) for h in part['holes']]
    # Model initially extrudes along X. Convert that mesh to drawing X,Y and thickness.
    s=body.prism(0,3.0,loops[0],loops[1:]+holes)
    def area(loop):
        v=np.asarray(loop)
        return abs(np.sum(v[:,0]*np.roll(v[:,1],-1)-v[:,1]*np.roll(v[:,0],-1)))/2
    expected=3.0*(area(loops[0])-sum(area(loop) for loop in loops[1:]+holes))
    if not s.is_valid or abs(s.volume-expected)>.02:
        raise ValueError(f"Invalid acrylic solid {part['id']}: {s.volume} vs {expected}")
    v,f=triangulate(s)
    return v[:,[1,2,0]],f

