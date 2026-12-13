"""Rebuild v11 chassis STEP, print plates and their component manifest."""
import csv
import math
from pathlib import Path
from collections import defaultdict

import numpy as np
from build123d import Compound, export_step, import_step
from scipy.spatial.transform import Rotation

import heart_chassis as chassis
from mesh_inputs import slice_pin, triangulate
from motion import STATIONS
from three_mf import package

ROOT = Path(__file__).resolve().parents[1]
PRINT_GROUPS = {'Frame', 'Tray', 'Separators', 'Cranks', 'Bushes'}
GROUP_ORDER = ['center_chassis', 'motor_and_sensor_mounts',
               'left_frame', 'right_frame', 'left_drive', 'right_drive',
               'left_spacers', 'right_spacers']
# 11 mm between object bounding boxes, in a centered 216 mm square.
GAP, SPAN = 11., 216.


def wing(name):
    return -1 if '-1' in name.split('_') else 1


def job(name):
    if name == 'central_electronics_chassis':
        return GROUP_ORDER[0]
    if name.startswith(('motor_', 'upper_servo', 'thermal_')):
        return GROUP_ORDER[1]
    side = 'left' if wing(name) == -1 else 'right'
    if name.startswith(('web_', 'wing_rail')):
        return side + '_frame'
    if name.startswith(('offset_crank', 'double_D', 'pivot_rod')):
        return side + '_drive'
    return side + '_spacers'


def orient(name, vertices):
    side = wing(name)
    axis, degrees = 'x', 0
    if name.startswith('wing_rail'):
        axis, degrees = 'x', 90
    elif name.startswith('web_'):
        axis, degrees = 'y', -90 * side
    elif name.startswith(('bearing_keeper', 'inner_sleeve')):
        # Flange / enlarged lip on bed, respectively.
        axis, degrees = 'y', 90 * side
    elif name.startswith(('outer_sleeve', 'collar_', 'inboard_', 'intermediate_', 'double_D')):
        axis, degrees = 'y', -90 * side
    elif name.startswith('offset_crank'):
        index = int(name.split('_')[2]) - 1
        phase = sorted((abs(x), t) for x, t in STATIONS if x*side > 0)[index][1]
        axis, degrees = 'x', -phase
    v = Rotation.from_euler(axis, degrees, degrees=True).apply(vertices)
    return v - v.min(axis=0)


def pack(parts):
    """Shelf layout with optional in-plane quarter-turn and multiple sheets."""
    plates = []
    order = sorted(parts, key=lambda p: max(parts[p][0].max(axis=0)[:2]), reverse=True)
    for name in order:
        v, faces = parts[name]
        w, h = v.max(axis=0)[:2]
        if max(w, h) > SPAN:
            raise ValueError(f'{name} exceeds build area')
        placed = False
        for plate in plates + [None]:
            if plate is None:
                plate = {'rows': [], 'meshes': {}}
                plates.append(plate)
            rows = plate['rows']
            new_y = rows[-1][1] + rows[-1][2] + GAP if rows else 0
            options = []
            for i, (start_x, start_y, row_h) in enumerate(rows + [(0, new_y, 0)]):
                for turn, dx, dy in ((False,w,h), (True,h,w)):
                    if start_x + dx > SPAN or start_y + dy > SPAN:
                        continue
                    if i < len(rows) and dy > row_h + 1e-7:
                        continue
                    score = (i == len(rows), (dy if i == len(rows) else row_h-dy), dx)
                    options.append((score, i, turn, dx, dy, start_x, start_y))
            if not options:
                continue
            _, idx, turn, dx, dy, x, y = min(options)
            if idx == len(rows):
                rows.append([0, y, dy])
            rows[idx][0] = x + dx + GAP
            out = v.copy()
            if turn:
                out[:,0], out[:,1] = h-v[:,1], v[:,0]
            out += [x,y,0]
            plate['meshes'][name] = (out,faces)
            placed = True
            break
        if not placed:
            raise ValueError(f'Unable to place {name}')
    for plate in plates:
        meshes = plate['meshes']
        hi = np.max([v.max(axis=0) for v,_ in meshes.values()],axis=0)
        shift = [(256-hi[0])/2, (256-hi[1])/2, 0]
        yield {n:(v+shift,f,'8797A3') for n,(v,f) in meshes.items()}


def main():
    chassis.design(slice_pin())
    parts = {i['name']:chassis.shapes[i['name']] for i in chassis.items if i['group'] in PRINT_GROUPS}
    groups = defaultdict(dict)
    for name, part in parts.items():
        part.label = name
        vertices, faces = triangulate(part)
        groups[job(name)][name] = orient(name,vertices), faces
    cad = ROOT/'CAD'
    plates = ROOT/'plates'
    cad.mkdir(exist_ok=True)
    plates.mkdir(exist_ok=True)
    step = cad/'Heart_Spider_v11_chassis.step'
    export_step(Compound(label='Heart Spider v11 printable chassis', children=list(parts.values())),step)
    # The editable center body is included in the assembled STEP.
    imported = import_step(step)
    assert set(s.label for s in imported.children) == set(parts)
    assert len(imported.solids()) == len(parts)
    # Integrate trimmed curved surfaces at the same precision on both sides.
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    def precise_volume(shape):
        props = GProp_GProps()
        BRepGProp.VolumeProperties_s(shape.wrapped,props,1e-8)
        return props.Mass()
    volumes = {n:precise_volume(p) for n,p in parts.items()}
    for child in imported.children:
        after = precise_volume(child)
        assert child.is_valid and math.isclose(volumes[child.label],after,rel_tol=1e-5,abs_tol=.001), (child.label,volumes[child.label],after)
    records=[]
    number=1
    for group in GROUP_ORDER:
        layouts = list(pack(groups[group]))
        for idx,objects in enumerate(layouts,1):
            suffix = f'_{idx}' if len(layouts)>1 else ''
            filename = f'{number:02}_{group}{suffix}.3mf'
            package(plates/filename, objects, [(n,np.eye(4)) for n in objects], False)
            print(filename,len(objects),flush=True)
            for n,(v,_,_) in objects.items():
                bounds = list(v.min(axis=0))+list(v.max(axis=0))
                records.append([filename,n,*[round(float(k),3) for k in bounds],round(volumes[n],5)])
            number+=1
    with (ROOT/'plate_manifest.csv').open('w',newline='',encoding='utf-8') as out:
        writer=csv.writer(out)
        writer.writerow(['plate','part','min_x','min_y','min_z','max_x','max_y','max_z','CAD_volume_mm3'])
        writer.writerows(records)


if __name__ == '__main__':
    main()
