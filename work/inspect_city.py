import bpy,sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
s=bpy.context.scene
print('reopened',s.name,s.frame_current,s.camera.name,len(s.objects),s['Housing count'],len(s.timeline_markers))
print('workspaces',[(w.name,w.object_mode) for w in bpy.data.workspaces if w.name in ['Guided tour','Walk inside','Explore bazaar','Agra overview']])
print('sounds',[(t.frame_final_start,t.frame_final_end,t.sound.packed_file.size) for t in s.sequence_editor.strips])
assert len(s.timeline_markers)==9 and s.frame_end==2592
dg=bpy.context.evaluated_depsgraph_get()
def ray(a,b):
    v=Vector(b)-Vector(a)
    hit,point,n,i,obj,matrix=s.ray_cast(dg,Vector(a),v.normalized(),distance=v.length)
    return (obj.name,tuple(round(z,3) for z in point)) if hit else 'open'
for a,b in [((0,-34,9),(0,-2,9)),((-3.65,-24,8.8),(-3.65,-12,2.37)),((-3.65,-11.85,2.4),(-3.65,-4,2.38)),((0,-553,1.7),(0,-230,1.71)),((-5.19,-337,1.77),(-5.19,-223,1.77)),((0,-570,1.72),(0,-482,1.71))]:
    print('Line',a,b,ray(a,b),flush=True)
for x,y,z in [(0,-33,9),(0,-29.42,9),(0,-27,9),(0,-26.15,9),(0,-25.61,9),(0,-23,9),(0,-16,9),(0,-12,9),(0,-8,9),(0,-5,9),(0,-2,9),(-3.65,-23.75,8.6),(-3.65,-17,5.55),(-3.65,-9,2.45),(-3.65,-4.5,2.45)]:
    print('Floor',(x,y),ray((x,y,z),(x,y,-1)))
for f in [1,385,701,1010,1041,1249,1537,1729,1969,2209,2377,2592]:
    s.frame_set(f)
    print(f,s.camera.name,tuple(round(a,2) for a in s.camera.location))
