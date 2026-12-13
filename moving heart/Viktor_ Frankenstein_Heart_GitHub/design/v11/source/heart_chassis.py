"""Central TT drive, stacked electronics and twelve-leg chassis. All dimensions in mm."""
from anatomy import bone_web, rib_deck, tendon_rail
import math
from build123d import Solid, Plane, Axis
import numpy as np
from geometry import box, tube, vertical, ring, prism, handed, circle_profile, capsule
from motion import STATIONS, THROW, PITCH

# Measurements of the actual bearing, read from the three caliper photos.
BORE, OD, WIDTH = 7.1, 21.9, 6.9
SEAT, JOURNAL = 22.12, 6.96
MOTOR_X = 23.0
SHAFT_D, FLATS = 5.4, 3.6
SOCKET_ALLOWANCE = .22
WALLS = [(66,72)] + [(69+i*PITCH-2.8,69+i*PITCH+2.8) for i in (1,2)] + [(71+3*PITCH-4.5,71+3*PITCH+4.5)]
ROD_Y = (-38,38)
shapes = {}
items = []

def add(name, solid, group, side=0, rate=0):
    if len(solid.solids()) != 1 or not solid.is_valid:
        raise ValueError(f'{name} must be a single valid solid')
    shapes[name] = solid
    items.append(dict(name=name,mesh=name,group=group,side=side,ratio=rate))
    return solid

def along_y(x,y0,y1,z,r):
    return Solid.make_cylinder(r,y1-y0,Plane(origin=(x,y0,z),x_dir=(1,0,0),z_dir=(0,1,0)))

def double_d(a,b,diameter,flats):
    return tube(a,b,0,0,diameter/2).intersect(box(a-1,b+1,-10,10,-flats/2,flats/2)).solids()[0]
def socket(a,b,allowance):
    return double_d(a,b,SHAFT_D+allowance,FLATS+allowance)

def hex_key(a,b,r):
    # The shortened corner indexes the crank phase during assembly.
    return prism(a,b,circle_profile(r,n=6)).cut(box(a-1,b+1,.81*r,r+1,-r-1,r+1))

def drive(side,pin):
    def part(name,solid,group,rate=0):
        return add(f'{name}_{side}',handed(solid,side),group,side,rate)
    # Replaceable female TT adapter. Its opposite end accepts a hex on the crank.
    coupler=tube(34.7,59,0,0,7.0).cut(socket(34,43,SOCKET_ALLOWANCE),hex_key(44.3,60,4.52))
    part('double_D_coupling',coupler,'Cranks',1)
    stations=sorted((abs(x),deg) for x,deg in STATIONS if x*side>0)
    for index,(station,deg) in enumerate(stations):
        t=math.radians(deg)
        y,z=THROW*math.cos(t),THROW*math.sin(t)
        a,b=station-8.97,station+8.97
        if index==0:
            pieces=[hex_key(44.65,59.2,4.33),tube(59.1,65.65,0,0,6.5),
                    tube(65.64,72.35,0,0,4.9),tube(72.34,a+.02,0,0,6.5)]
        else:
            lo,hi=WALLS[index]
            pieces=[tube(lo-.40,hi+.35,0,0,6),tube(hi+.34,a+.02,0,0,6.5)]
        if index<len(stations)-1:
            lo,hi=WALLS[index+1]
            pieces.extend([tube(b-.02,lo-.65,0,0,6.5),hex_key(lo-.66,hi+1.05,4.32)])
        else:
            lo,hi=WALLS[-1]
            pieces.extend([tube(b-.02,lo+.6,0,0,5.2),tube(lo+.59,lo+7.85,0,0,JOURNAL/2)])
        for start,end in [(a,station-6.87),(station+6.87,b)]:
            cheek=prism(start,end,capsule((0,0),(y,z),5.5))
            window=capsule((y*.39,z*.39),(y*.61,z*.61),1.55)
            pieces.append(cheek.cut(prism(start-1,end+1,window)))
        pieces.extend([tube(station-6.89,station-6.78,y,z,4.85),
                       tube(station+6.78,station+6.89,y,z,4.85),tube(station-2.15,station+2.15,y,z,4.85),
                       prism(station-6.79,station+6.79,[(y+u,z+v) for u,v in pin])])
        crank=pieces[0].fuse(*pieces[1:])
        if index:
            lo,hi=WALLS[index]
            crank=crank.cut(hex_key(lo-2,hi+1.4,4.54))
        part(f'offset_crank_{index+1}',crank,'Cranks',1)
    part('inboard_PLA_bush',ring(66,72,0,0,7.0,5.08).cut(vertical(69,0,-8,-5.8,1.65)),'Bushes')
    for index,(lo,hi) in enumerate(WALLS[1:-1],1):
        bush=ring(lo,hi,0,0,8,6.2).cut(vertical((lo+hi)/2,0,-9,-6.8,1.65))
        part(f'intermediate_PLA_bush_{index}',bush,'Bushes')
    lo,hi=WALLS[-1]
    part('outer_ball_bearing',ring(lo+.8,lo+.8+WIDTH,0,0,OD/2,BORE/2),'Bearing')
    ret=ring(hi,hi+2.4,0,0,16,9).fuse(ring(lo+7.95,hi+.05,0,0,10.85,9))
    for y in (-13.2,13.2):ret=ret.cut(tube(hi-2,hi+4,y,0,1.68))
    # Scallop the exposed flange between the screw pads, like a vertebral rim.
    angles=(43,72,103,133,225,254,283,316) if side<0 else (48,81,117,145,219,248,278,307)
    for index,deg in enumerate(angles):
        t=math.radians(deg)
        ret=ret.cut(tube(hi-.05,hi+2.7,18.5*math.cos(t),18.5*math.sin(t),3.9+.25*(index%3)))
    part('bearing_keeper',ret,'Frame')

def frame_wall(index, side):
    a,b=WALLS[index]
    # Three lobes tie the two fixed pivot rods and the crank support into the overhead rails.
    outline=[(-45,-14),(45,-14),(45,0),(30,54),(-30,54),(-45,0)]
    plate=bone_web(prism(a,b,outline),a,b,index,side)
    for y in (-22,22):
        plate=plate.cut(vertical((a+b)/2,y,42,55,1.28))
    last=index==len(WALLS)-1
    for y in ROD_Y:
        if index==0:holes=[(68,b+1)]
        elif last:holes=[(a-1,a+5)]
        else:
            center=(a+b)/2
            holes=[(a-1,center-.7),(center+.7,b+1)]
        for lo,hi in holes:plate=plate.cut(tube(lo,hi,y,-7.8,4.12))
    if not last:
        if index:plate=plate.fuse(box(a,b,-4,4,-15,-13.8))
        plate=plate.cut(vertical((a+b)/2,0,-16,-6,1.28))
        plate=plate.cut(tube(a-1,b+1,0,0,8.08 if index else 7.08))
    else:
        plate=plate.cut(tube(a-1,b+1,0,0,9),tube(a+.8,b+1,0,0,SEAT/2))
        for y in (-13.2,13.2):plate=plate.cut(tube(a+1,b+1,y,0,1.28))
    return plate

def fixed_pivots(side):
    stations=sorted(abs(x) for x,deg in STATIONS if x*side>0)
    for idx,st in enumerate(stations):
        left,right=WALLS[idx],WALLS[idx+1]
        a=68.18 if idx==0 else sum(left)/2+.9
        b=right[0]+4.82 if idx==len(stations)-1 else sum(right)/2-.9
        wall0,wall1=left[1],right[0]
        for y in ROD_Y:
            # Choose positive local X for geometry, then reflect the whole side.
            m=(1 if y<0 else -1)*side
            bounds=sorted(st+m*d for d in (-4.65,1.65))
            low,high=bounds
            groove0=low-1.85
            rod=tube(a,b,y,-7.8,3.96).cut(ring(groove0-.10,low+.10,y,-7.8,4.1,3.50))
            # Two half-rings drop into a groove and are captured by a counterbored
            # sleeve. Neither half has to stretch over a larger PLA shaft.
            collar=ring(groove0,low,y,-7.8,5.05,3.56)
            upper=collar.intersect(box(groove0-1,low+1,y-7,y+7,-7.72,0)).solids()[0]
            lower=collar.intersect(box(groove0-1,low+1,y-7,y+7,-15,-7.88)).solids()[0]
            sleeve=ring(wall0+.12,groove0-.14,y,-7.8,5.6,4.08)
            sleeve=sleeve.fuse(ring(groove0-.17,low-.12,y,-7.8,6.25,5.17))
            tag=f'{side}_{idx}_{y}'
            for name,solid,group in [
                ('pivot_rod',rod,'Frame'),('collar_upper',upper,'Separators'),
                ('collar_lower',lower,'Separators'),('inner_sleeve',sleeve,'Separators'),
                ('outer_sleeve',ring(high,wall1-.12,y,-7.8,5.6,4.08),'Separators')]:
                add(name+'_'+tag,handed(solid,side),group)

def rails():
    for side in (-1,1):
        for i,(a,b) in enumerate(WALLS):
            add(f'web_{side}_{i}',handed(frame_wall(i,side),side),'Frame')
        for y in (-22,22):
            # Central bridge and outer rails butt at x=94. Bolt the bridge to an
            # underside lap in the inboard web's rail extension.
            rail=box(66,WALLS[-1][1],y-5,y+5,54,61).fuse(box(52,66.05,y-5,y+5,49,54))
            rail=rail.fuse(box(64,71,y-5,y+5,51,55)).cut(box(66,72,y-6,y+6,48,54))
            centers=[(lo+hi)/2 for lo,hi in WALLS]
            rail=tendon_rail(rail,y,centers,side)
            for x in centers:
                rail=rail.cut(vertical(x,y,53,62,1.67),vertical(x,y,57.6,62,3.15))
            rail=rail.cut(vertical(57.5,y,48,55,1.28))
            # Three short rail pieces overlap above the supporting webs.
            # Each common M3 screw passes through the overlap into the web.
            cuts=[52,*centers[1:-1],WALLS[-1][1]]
            for index,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
                start=lo if index==0 else lo-5
                end=hi if index==len(cuts)-2 else hi+5
                piece=rail.intersect(box(start,end,y-6,y+6,48,62)).solids()[0]
                if index:
                    piece=piece.cut(box(lo-6,lo+5,y-6,y+6,48,57.55))
                if index<len(cuts)-2:
                    piece=piece.cut(box(hi-5,hi+6,y-6,y+6,57.35,62))
                add(f'wing_rail_{side}_{y}_{index}',handed(piece,side),'Frame')

def motors():
    for side in (-1,1):
        def put(n,s,g):add(f'{n}_{side}',handed(s,side),g,side)
        x=MOTOR_X
        cassette=box(x-21,x+21,-13,56,-15,-11.25)
        cassette=rib_deck(cassette,[(x-14,1)],-1,11,4,-16,6,28,3.4,3.0)
        strap=box(x-19,x+19,17,25,11.25,14.75)
        for dx in (-16.2,16.2):
            post=box(x+dx-3.5,x+dx+3.5,16,26,-12,11.05)
            cassette=cassette.fuse(post).cut(vertical(x+dx,21,3.5,12,1.28))
            strap=strap.cut(vertical(x+dx,21,10,16,1.66))
            for y in (-8.8,46):
                boss=vertical(x+dx,y,-12,-6,3.6)
                cassette=cassette.fuse(boss).cut(vertical(x+dx,y,-16,-7,1.26))
        for offset in (-12.6,12.6):
            cassette=cassette.fuse(box(x+offset-1.1,x+offset+1.1,29,42,-11.6,-6))
        for y0,y1 in [(-13,-11.45),(53.35,55.5)]:
            cassette=cassette.fuse(box(x-9,x+9,y0,y1,-12,-6.0))
        put('motor_cradle',cassette,'Frame')
        put('motor_clamp',strap,'Frame')
        put('TT_case_reference',box(x-11.25,x+11.25,-11.2,53,-11.25,11.25),'Motors')
        # Both projecting stubs are included for the two-ended motor variant.
        for a,b,tag in [(x+11.25,x+18.8,'out'),(x-18.8,x-11.25,'in')]:
            add(f'TT_shaft_{tag}_{side}',handed(double_d(a,b,SHAFT_D,FLATS),side),'Motors',side,1)

def center_structure():
    main=box(-45,45,-20,62,-18.5,-15)
    for side in (-1,1):
        for x in (MOTOR_X-16.2,MOTOR_X+16.2):
            for y in (-8.8,46):main=main.cut(vertical(side*x,y,-20,-14,1.66))
    main=rib_deck(main, [(2,1),(-2,-1)],1,11,4,-20,6,38,3.6,4.4)
    tray=box(-45,45,-35,78,18,21)
    tray=rib_deck(tray, [(3,1),(-3,-1)],-26,12,9,17,5,33,2.7,3.8)
    for x in (-41.5,41.5):
        for y in (-17,59):
            main=main.fuse(box(x-2.3,x+2.3,y-2.3,y+2.3,-16,18.5))
        for y in (-22,22):
            tray=tray.fuse(box(x-2.5,x+2.5,y-3,y+3,20,54.2))
    for y in (-22,22):
        beam=box(-66,66,y-5,y+5,54,61)
        for sign in (-1,1):
            beam=beam.cut(handed(box(63.8,66.2,y-5.1,y+5.1,53.9,55.2),sign))
            beam=beam.cut(vertical(sign*57.5,y,53,62,1.7),vertical(sign*57.5,y,57.6,62,3.15))
            beam=beam.cut(vertical(sign*18,y,54.8,62,1.28))
        tray=tray.fuse(beam)
    for x in (-23,23):
        tray=tray.fuse(box(x-2,x+2,-35,-31.5,20.8,28),
                       box(x-2,x+2,-36.6,-31.5,25,28),
                       box(x-2,x+2,-32.25,-30.65,27,40))
    for y in (-4,40):
        tray=tray.fuse(box(-34,-11.4,y-2,y+2,20.9,23.5))
    for x0,x1,y in [(-37,-9,5),(-37,-9,35),(8.5,39,5),(8.5,39,17),(-30,30,58),(-30,30,68)]:
        for x in (x0,x1):tray=tray.cut(box(x-.85,x+.85,y-2,y+2,17,22))
    add('central_electronics_chassis',main.fuse(tray),'Tray')
    # Removable sensor bridge leaves both electronics boards accessible.
    bridge=box(-22,22,-26,26,61,65).cut(box(-12,12,-6.5,6.5,60,66))
    for x in (-14,14):bridge=bridge.cut(vertical(x,0,60,66,1.15))
    for x in (-18,18):
        for y in (-22,22):bridge=bridge.cut(vertical(x,y,60,66,1.68))
    add('upper_servo_bridge',bridge,'Tray')

def electronics():
    parts={
        'ESP32_board_53p6x22p6':box(-34,-11.4,-8,45.6,23.5,31.5),
        'driver_DRV8833_allowance':box(11,39,0,22,21,29),
        'battery_tape_allowance':box(-27.5,27.5,49,74,21,36),
        'microservo_reference':box(-43.5,-20.5,-25,-13,12,36).translate((32,19,44)),
        'thermal_AMG8833_reference':box(-44.8,-19.2,-36.5,-30.5,44,69.3).translate((32,19,44)),
        'OLED_module_allowance':box(-27,27,-35.45,-32.45,28,55),
    }
    for n,s in parts.items():add(n,s,'Electronics')
    # A small carrier bolts to the servo's own horn. Sensor is retained by tape
    # through slots to accommodate different PCB hole layouts.
    cradle=box(-47,-17,-30.45,-27.9,42,71)
    foot=box(-46,-18,-30.45,-12,40,43)
    cradle=cradle.fuse(foot)
    for x in (-40,-32,-24):cradle=cradle.cut(vertical(x,-19,39,44,1.12))
    for x in (-45.8,-18.2):cradle=cradle.cut(box(x-.6,x+.6,-32,-27,48,63))
    add('thermal_servo_carrier',cradle.translate((32,19,44)),'Tray')
    # Reference horn locates the camera carrier above the microservo body.
    add('servo_horn_reference',vertical(-32,-19,36,40,5).translate((32,19,44)),'Electronics')

def design(pin):
    shapes.clear();items.clear()
    rails();center_structure();motors();electronics()
    for s in (-1,1):drive(s,pin);fixed_pivots(s)
