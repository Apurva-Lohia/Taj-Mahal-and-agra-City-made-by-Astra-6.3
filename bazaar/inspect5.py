import bpy
from mathutils import Vector
s=bpy.context.scene
print('MODEL',s.name,len(s.objects),s.render.engine)
for c in s.collection.children:
    print(c.name,len(c.all_objects),end=' / ')
print()
for o in s.objects:
    if any(n in o.name for n in ['Chabutra','Cart  |','Garden gate','Darwaza','Lotus tank','Plinth']) or o.type=='LIGHT':
        print(o.name,tuple(round(x,2) for x in o.location),tuple(round(x,2) for x in o.dimensions),tuple(round(x,2) for x in (o.matrix_world @ Vector(o.bound_box[0]))))
