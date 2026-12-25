import ast, bpy, math, random, os, sys, time, bmesh
from math import sin, cos, pi, sqrt, atan2, hypot, radians, tan
from mathutils import Vector
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parent.parent
work=root/'work'
out=root/'outputs'
random.seed(1653)
R=random.uniform
TAU=2*pi
scene=bpy.context.scene
scene.name='Akbarabad  |  Mughal Agra 1653'
source=(work/'taj.py').read_text(encoding='utf-8')
life=(work/'life.py').read_text(encoding='utf-8')
groups={c.name:c for c in scene.collection.children}
for script in (source,life):
    for item in ast.parse(script).body:
        if isinstance(item,ast.FunctionDef):
            exec(ast.get_source_segment(script,item))
        if isinstance(item,ast.Assign) and isinstance(item.value,ast.Call) and getattr(item.value.func,'id','')=='mat':
            globals()[item.targets[0].id]=bpy.data.materials[item.value.args[0].value]
green=[bpy.data.materials['Foliage  |  '+str(i)] for i in range(7)]
cloth=[bpy.data.materials['Jama  |  '+str(i)] for i in range(6)]
flower=[bpy.data.materials['Petals  |  '+str(i)] for i in range(6)]
Z=6.7
cube_faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
floor=7.34
random.seed(1653)
def first(prefix):
    return next(o for o in scene.objects if o.name.startswith(prefix))

def section(name):
    group(next(k for k in groups if k.startswith(name)))

def remove(o):
    bpy.data.objects.remove(o,do_unlink=True)

def custom(name,sourcecode):
    exec(compile(sourcecode,name,'exec'),globals())

def log(msg):
    print(msg, len(scene.objects),flush=True)

def light(name,xyz,watts,col,size=1,aim=None,kind='AREA'):
    ld=bpy.data.lights.new(name,kind)
    ld.energy=watts
    ld.color=col
    if kind=='AREA':
        ld.shape='DISK';ld.size=size
    if kind=='POINT':ld.shadow_soft_size=size
    o=bpy.data.objects.new(name,ld)
    coll.objects.link(o)
    o.location=xyz
    if aim:o.rotation_euler=(Vector(aim)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
    return o

def rectangle_arch(x,y,z,w,h,W,H,d,m,lining=None,n=24):
    p=curve(x,z,w,h,n)[1:-1]
    for s in [-1,1]:
        box(x+s*(W+w)/4,y+d/2,z,(W-w)/2,d,H,m)
    top=[(u,z+H) for u,v in p]
    strip(p,top,y,y,m)
    strip(top,p,y+d,y+d,m)
    strip(p,p,y+d,y,lining or m,True)
    box(x,y+d/2,z+H-.008,w,d,.008,m)

def ribbon(points,thickness,m,y):
    edges=[]
    for i,(x,z) in enumerate(points):
        a=points[max(i-1,0)]; b=points[min(i+1,len(points)-1)]
        dx=b[0]-a[0];dz=b[1]-a[1]
        length=max(hypot(dx,dz),.0001)
        ex=-dz*thickness/(2*length);ez=dx*thickness/(2*length)
        edges.extend([pos(x+ex,y,z+ez),pos(x-ex,y,z-ez)])
    add(edges,[(i,i+1,i+3,i+2) for i in range(0,len(edges)-2,2)],m)

def pavement(x,y,z,r,m,n=8,phase=0):
    add([pos(x+r*cos(TAU*j/n+phase),y+r*sin(TAU*j/n+phase),z) for j in range(n)],[tuple(range(n))],m)

def tile_star(x,y,z,r,m):
    add([pos(x+cos(j*pi/8)*r*(.54 if j%2 else 1),y+sin(j*pi/8)*r*(.54 if j%2 else 1),z) for j in range(16)],[tuple(range(16))],m)

def world_group(name):
    group(name)
    start()

def wall_across(p,q,z,w,h,m):
    x,y=p;u,v=q
    frame((x+u)/2,(y+v)/2,atan2(v-y,u-x))
    box(0,0,z,hypot(u-x,v-y),w,h,m)
    frame()

def finish_model(path):
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)

def run(script):
    custom(script,(work/script).read_text(encoding='utf-8'))

run('chamber.py')
log('Tomb and entrance')
if '--inside' not in sys.argv:
    run('agra.py')
    log('City')
run('routes.py')
log('Cameras')
finish_model(work/'expanded.blend')
