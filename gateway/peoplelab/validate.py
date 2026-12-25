import bpy
import sys
from mathutils import Vector
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from people import build_people
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;c=build_people()
print('mesh vertices',sum(len(o.data.vertices) for o in c.objects if o.type=='MESH'))
print('mesh triangles',sum(len(o.data.loop_triangles) for o in c.objects if o.type=='MESH'))
for ident,period,phase in [('01',34,.33),('02',31,.12)]:
    feet=[o for o in c.objects if o.name.startswith(ident) and 'jutti' in o.name]
    fabric=next(o for o in c.objects if o.name.startswith(ident) and 'pleated' in o.name)
    worstslide=0
    worsttime=0
    lift=0
    points={}
    for f in range(1,241):
        s.frame_set(f)
        for j,k in enumerate(feet):
            pos=((f-1)/period+phase+(.5 if j==0 else 0))%1
            actual=Vector(k.matrix_world@Vector((0,0,-.078)))
            if .14<pos<.437 and j in points:
                worstslide=max(worstslide,(points[j]-actual).length)
                lift=max(lift,abs(actual.z-.15))
            points[j]=actual
        wanted=((f-1)/period+phase)%1
        actual=(fabric.data.shape_keys.eval_time-20)/160
        worsttime=max(worsttime,abs((wanted-actual+.5)%1-.5))
    print(ident,'max midstance translation mm',worstslide*1000,'z error mm',lift*1000,'cloth phase error',worsttime)
