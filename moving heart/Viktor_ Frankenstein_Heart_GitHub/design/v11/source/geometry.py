"""Shared solid primitives in millimetres."""
import math
from build123d import Solid, Plane, Face, Wire
def box(x0,x1,y0,y1,z0,z1):
    return Solid.make_box(x1-x0,y1-y0,z1-z0, Plane(origin=(x0,y0,z0)))
def tube(x0,x1,y,z,r):
    return Solid.make_cylinder(r,x1-x0,Plane(origin=(x0,y,z),x_dir=(0,1,0),z_dir=(1,0,0)))
def vertical(x,y,z0,z1,r):
    return Solid.make_cylinder(r,z1-z0,Plane(origin=(x,y,z0)))
def ring(x0,x1,y,z,outer,inner):
    return tube(x0,x1,y,z,outer).cut(tube(x0-1,x1+1,y,z,inner))
def prism(x0,x1,outline,holes=()):
    def wire(ring):
        return Wire.make_polygon([(x0,y,z) for y,z in ring],close=True)
    face=Face(wire(outline),[wire(h) for h in holes])
    return Solid.extrude(face,(x1-x0,0,0))
def handed(shape,side):
    return shape if side==1 else shape.mirror(Plane.YZ)
def circle_profile(r,cy=0,cz=0,n=64):
    return [(cy+r*math.cos(t*2*math.pi/n),cz+r*math.sin(t*2*math.pi/n)) for t in range(n)]
def capsule(a,b,r):
    phi=math.atan2(b[1]-a[1],b[0]-a[0])
    return [(p[0]+r*math.cos(phi+s+i*math.pi/24),p[1]+r*math.sin(phi+s+i*math.pi/24))
            for p,s in [(b,-math.pi/2),(a,math.pi/2)] for i in range(25)]
