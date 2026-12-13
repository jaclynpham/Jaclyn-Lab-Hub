"""Organic openings used in the cast-bone frame and the tendinous upper rails."""
from build123d import Edge, Wire, Face, Solid


def extrusion(curves, origin, u, v, depth):
    """Extrude a closed path of cubic Beziers in a chosen local plane."""
    def point(p):
        return tuple(o + p[0]*a + p[1]*b for o,a,b in zip(origin,u,v))
    outline = Wire([Edge.make_bezier(*(point(p) for p in curve)) for curve in curves])
    return Solid.extrude(Face(outline), depth)


def web_ligaments(station, side, lobe):
    # The flattened closed ribbons run all the way into the rim of the opening.
    # Station-dependent tilt gives the four ribs a progression along the wing.
    rise = 0.8 * station
    if side < 0:
        return [[[(10,8),(17,10),(21,17+rise),(29,30+rise)],
                 [(29,30+rise),(30,33+rise),(32,31+rise),(31,28+rise)],
                 [(31,28+rise),(24,15),(22,11),(13,6)],
                 [(13,6),(11,5),(9,6),(10,8)]]]
    main = [[(12,6),(21,10),(25,17+rise),(27,33)],
            [(27,33),(28,36),(30,35),(30,31)],
            [(30,31),(27,15),(24,10),(15,5)],
            [(15,5),(13,4),(11,5),(12,6)]]
    branch = [[(24,14),(22,19),(18,22+rise),(14,24+rise)],
              [(14,24+rise),(12,27+rise),(15,28+rise),(17,26+rise)],
              [(17,26+rise),(21,23),(24,21),(26,19)],
              [(26,19),(27,16),(26,14),(24,14)]]
    # Alternate the graft between the front and back lobe down the right wing.
    graft_lobe = 1 if station % 2 else -1
    return [main, branch] if lobe == graft_lobe else [main]

def bone_web(plate, a, b, station, side):
    def cut(curves, sign=1):
        return extrusion(curves,(a-1,0,0),(0,sign,0),(0,0,1),(b-a+2,0,0))
    # Saddle between two flared rail attachment heads.
    saddle = [[(-18,57),(-16,44),(-11,24),(0,24)],
              [(0,24),(11,24),(16,44),(18,57)],
              [(18,57),(9,60),(-9,60),(-18,57)]]
    plate = plate.cut(cut(saddle))
    for sign in (-1,1):
        # Broad marrow opening curves around the bearing and climbs the fork.
        z = 33 + station*.8
        marrow = [[(8,13),(8,17),(13,22),(16,29)],
                  [(16,29),(19,37),(25,z+8),(28,z)],
                  [(28,z),(34,17),(35,7),(30,6)],
                  [(30,6),(24,5),(8,9),(8,13)]]
        # Scoop the outer edge into a waist between the rod socket and rail.
        waist = [[(43,1),(38,4),(33,30),(30,44)],
                 [(30,44),(29,48),(30,52),(32,55)],
                 [(32,55),(56,56),(58,2),(43,1)]]
        # Recess the lower edge between the bearing and rod boss. An arched
        # ligament and a separate teardrop opening run between the two bosses.
        arch = [[(8,-16),(12,-15),(17,-9.3),(22,-9.3)],
                [(22,-9.3),(28,-9.3),(30,-14),(33,-16)],
                [(33,-16),(29,-23),(14,-23),(8,-16)]]
        pore = [[(14,-2),(15,1),(23,4),(29,3)],
                [(29,3),(34,2),(31,-1),(28,-2)],
                [(28,-2),(21,-5),(14,-5),(14,-2)]]
        window = cut(marrow,sign)
        for ribbon in web_ligaments(station,side,sign):
            window = window.cut(cut(ribbon,sign))
        plate = plate.cut(window,cut(waist,sign),cut(arch,sign),cut(pore,sign))
        # Recess parallel flutes into the outward face like tendons drawing
        # up into the head. Keep the rail screws, rod seats and journal clear.
        for n in range(2 + int((station+sign*side)%3==0)):
            start=3.4+n*2.6
            end=16.7+n*2.9+0.35*station
            top=41.0+2.0*n-0.7*station
            channel=[[(start,12),(start+2,17),(end-3,25),(end,top)],
                     [(end,top),(end+.5,top+3.0),(end+1.8,top+2),(end+1.7,top)],
                     [(end+1.7,top),(end-.1,26),(start+6,15),(start+.9,11.5)],
                     [(start+.9,11.5),(start,10.8),(start-.5,11.2),(start,12)]]
            depth=.9+.2*((station+n)%3)
            plate=plate.cut(extrusion(channel,(b-depth,0,0),(0,sign,0),(0,0,1),(depth+.5,0,0)))
    return plate


def leaf(x, y, length, half_width, bow, z, height, direction=1):
    # The two sides turn through rounded ends; the central arc bends like a rib.
    l, w = length, half_width
    curves=[[(0,0),(0,w*.7),(.40*l,bow+w),(l*.88,bow*.45+w*.65)],
            [(l*.88,bow*.45+w*.65),(l*1.02,bow*.3+w*.5),(l,bow*.2-w*.55),(l*.91,bow*.22-w*.72)],
            [(l*.91,bow*.22-w*.72),(l*.56,bow-w),(0,-w),(0,0)]]
    return extrusion(curves,(x,y,z),(direction,0,0),(0,1,0),(0,0,height))


def rib_deck(solid, starts, base, step, count, z, height, length, width, bow):
    cutters=[leaf(x,base+i*step,length,width,bow,z,height,sign)
             for x,sign in starts for i in range(count)]
    return solid.cut(*cutters)


def tendon_rail(rail, y, stations, side):
    cuts=[]
    for index,(lo,hi) in enumerate(zip(stations,stations[1:])):
        x0,x1=lo+6.2,hi-6.2
        d=x1-x0
        for sign in (-1,1):
            # A smooth shallow scallop narrows the shaft and leaves full lap ends.
            curves=[[(0,6),(d*.12,6),(d*.22,3.55),(d*.55,3.55)],
                    [(d*.55,3.55),(d*.8,3.55),(d*.90,6),(d,6)],
                    [(d,6),(d*.80,9),(d*.20,9),(0,6)]]
            cuts.append(extrusion(curves,(x0,y,48),(1,0,0),(0,sign,0),(0,0,15)))
        # Dip the rail crown between screws, leaving full-height lap joints.
        crown=[[(0,62),(d*.17,62),(d*.18,59.0),(d*.48,58.8)],
               [(d*.48,58.8),(d*.74,58.5),(d*.88,61.5),(d,62)],
               [(d,62),(d*.75,65),(d*.25,65),(0,62)]]
        cuts.append(extrusion(crown,(x0,y-7,0),(1,0,0),(0,0,1),(0,14,0)))
        bias=(index-1)*.55 + (.26 if y>0 else -.26)
        if side < 0:
            cuts.append(leaf(x0+2+index*.65,y,d-5-index*.65,1.15+.12*index,.7+bias,53,10))
        else:
            # Two staggered foramina leave a solid bridge like a suture.
            cuts.append(leaf(x0+2,y-.45,d*(.40+.04*index),1.25,1.0+bias,53,10))
            cuts.append(leaf(x1-2,y+.45,d*(.40-.03*index),1.30,-1.15+bias,53,10,-1))
    return rail.cut(*cuts)
