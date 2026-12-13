"""Interactive Python/VTK assembly viewer. Uses the prebuilt mesh cache."""
import argparse,json,math,time
from pathlib import Path
import numpy as np
from vtkmodules.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonMath import vtkMatrix4x4
from vtkmodules.vtkCommonDataModel import vtkCellArray,vtkPolyData
import vtkmodules.vtkRenderingOpenGL2, vtkmodules.vtkInteractionStyle, vtkmodules.vtkRenderingFreeType
from vtkmodules.vtkRenderingCore import (vtkActor,vtkPolyDataMapper,vtkRenderer,vtkRenderWindow,
    vtkRenderWindowInteractor,vtkTextActor,vtkWindowToImageFilter)
from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkInteractionStyle import vtkInteractorStyleTrackballCamera
from assembly_pose import matrix

ROOT=Path(__file__).resolve().parent
COLORS={'Frame':'CCB79A','Tray':'C19C85','Electronics':'398774','Bearing':'B3C1CC',
    'Bushes':'DFBC75','Cranks':'9E474B','Gears':'EAAF5D','Motors':'EDBC4C',
    'Separators':'91AAAD','Acrylic':'702741','Printed links':'963C43','Hardware':'525E68','Shell':'C64C64'}
def part_color(item):
    if item['group']=='Acrylic':
        # Display finishes distinguish the three sets in the assembled model.
        tag=item['mesh'].split('_')[-1]
        return {'Inner':'986C65','Middle':'8A5B57','Outer':'795351'}[tag]
    finishes = {'bearing_keeper':'8E7567','wing_rail':'9F7669','pivot_rod':'8E8881','battery':'AF8763',
                'OLED':'34363B','driver':'50766B'}
    for prefix, shade in finishes.items():
        if item['name'].startswith(prefix):
            return shade
    return COLORS[item['group']]

def color(h):
    return [int(h[i:i+2],16)/255 for i in (0,2,4)]
def poly(vertices,faces):
    points=vtkPoints(); points.SetData(numpy_to_vtk(np.ascontiguousarray(vertices),deep=True))
    cells=vtkCellArray()
    cells.SetData(numpy_to_vtkIdTypeArray(np.arange(0,3*len(faces)+1,3,dtype='int64'),deep=1),
                  numpy_to_vtkIdTypeArray(np.ascontiguousarray(faces,dtype='int64').ravel(),deep=1))
    mesh=vtkPolyData();mesh.SetPoints(points);mesh.SetPolys(cells)
    return mesh
def vtkmat(a):
    m=vtkMatrix4x4();m.DeepCopy(a.ravel().tolist());return m
def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--png',help='Render a single frame and exit')
    cli.add_argument('--view',type=int,choices=range(4),default=0,help='0 assembly, 1 open heart, 2 drive, 3 electronics')
    args=cli.parse_args()
    archive=np.load(ROOT/'assembly.npz')
    items=json.loads((ROOT/'assembly.json').read_text())
    renderer=vtkRenderer();renderer.SetBackground(*color('F1F3F2'))
    win=vtkRenderWindow();win.AddRenderer(renderer);win.SetSize(1260,820)
    win.SetWindowName('Heart Spider v11 | twelve legs')
    if args.png:win.SetOffScreenRendering(1)
    ir=vtkRenderWindowInteractor();ir.SetRenderWindow(win);ir.SetInteractorStyle(vtkInteractorStyleTrackballCamera())
    cache={};actors=[]
    for item in items:
        k=item['mesh']
        if k not in cache:
            mapper=vtkPolyDataMapper()
            mapper.SetInputData(poly(archive[k+'_v'],archive[k+'_f']));cache[k]=mapper
        actor=vtkActor();actor.SetMapper(cache[k])
        shade=part_color(item)
        actor.GetProperty().SetColor(*color(shade));actor.GetProperty().SetAmbient(.22)
        actor.GetProperty().SetDiffuse(.78);renderer.AddActor(actor);actors.append(actor)
    state={'running':False,'mode':0,'view':args.view,'angles':{-1:0.,1:0.},'time':time.monotonic()}
    modes=[('Straight',1,1),('Left turn',.32,1),('Right turn',1,.32),('Pivot',-1,1),('Left only',1,0),('Right only',0,1)]
    labels=['Assembly','Frame and pivot rods','Independent cranks','Electronics tray']
    info=vtkTextActor();info.SetDisplayPosition(22,18)
    info.GetTextProperty().SetFontSize(16);info.GetTextProperty().SetColor(*color('233849'))
    if not args.png:renderer.AddViewProp(info)
    def setcamera():
        cam=renderer.GetActiveCamera()
        if state['view']==3:
            cam.SetFocalPoint(0,10,40);cam.SetPosition(100,-240,157);scale=92
        else:
            cam.SetFocalPoint(0,0,0);cam.SetPosition(280,-780,305);scale=185
        cam.SetViewUp(0,0,1);cam.ParallelProjectionOn();cam.SetParallelScale(scale)
    def update():
        view=state['view']
        for it,actor in zip(items,actors):
            group=it['group']
            visible=(view==0 or (view==1 and group in ('Frame','Tray','Bushes','Bearing','Separators')) or
                     (view==2 and group in ('Cranks','Motors','Bearing','Bushes','Printed links')) or
                     (view==3 and (group in ('Tray','Motors','Electronics') or it['name'].startswith('motor_'))))
            actor.SetVisibility(visible)
            actor.GetProperty().SetOpacity(.23 if view==3 and it["name"]=="central_electronics_chassis" else 1)
            if visible:actor.SetUserMatrix(vtkmat(matrix(it,state['angles'])))
        d=modes[state['mode']]
        info.SetInput(f"{labels[view]}    |    {d[0]}    |    {'Playing' if state['running'] else 'Paused'}\n"
                      'Space  play/pause     M  drive mode     V  view     Arrows  step left/right     R  reset camera\n'
                      'Click  identify part     Drag  orbit     Wheel  zoom')
        renderer.ResetCameraClippingRange();win.Render()
    def key(obj,event):
        k=obj.GetKeySym().lower()
        if k=='space':state['running']=not state['running']
        elif k=='m':state['mode']=(state['mode']+1)%len(modes)
        elif k=='v':state['view']=(state['view']+1)%4;setcamera()
        elif k in ('left','right'):
            state['running']=False;state['angles'][-1 if k=='left' else 1]+=math.radians(10)
        elif k=='r':setcamera()
        else:return
        update()
    from vtkmodules.vtkRenderingCore import vtkCellPicker
    picker=vtkCellPicker()
    picker.SetTolerance(.001)
    part_label=vtkTextActor()
    part_label.SetDisplayPosition(22,82)
    part_label.GetTextProperty().SetFontSize(18)
    part_label.GetTextProperty().SetColor(*color('233849'))
    renderer.AddViewProp(part_label)
    def identify(obj,event):
        x,y=obj.GetEventPosition()
        picker.Pick(x,y,0,renderer)
        picked=picker.GetActor()
        if picked in actors:
            item=items[actors.index(picked)]
            part_label.SetInput(item['group']+'  |  '+item['name'])
        else:
            part_label.SetInput('')
        win.Render()
    ir.AddObserver('LeftButtonPressEvent',identify)
    def tick(*_):
        now=time.monotonic();delta=min(.12,now-state['time']);state['time']=now
        if state['running']:
            _,l,r=modes[state['mode']]
            state['angles'][-1]+=delta*l*1.5;state['angles'][1]+=delta*r*1.5
            update()
    setcamera();update()
    if args.png:
        f=vtkWindowToImageFilter();f.SetInput(win);f.Update()
        w=vtkPNGWriter();w.SetInputConnection(f.GetOutputPort());w.SetFileName(args.png);w.Write();return
    ir.AddObserver('KeyPressEvent',key);ir.AddObserver('TimerEvent',tick)
    ir.Initialize();ir.CreateRepeatingTimer(45);ir.Start()
if __name__=='__main__':
    main()
