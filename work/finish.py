import bpy,math,random
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent.parent
s=bpy.context.scene
random.seed(1648)
def getcam(idx):
    return next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(idx))

def setcam(idx,eye,target,lens):
    o=getcam(idx)
    o.location=eye
    o.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    o.data.lens=lens
    return o

setcam('04',(43,-541,417),(0,-185,4),30.4)
setcam('02',(69,-310,141),(0,-45,8),33)
setcam('03',(73,-125,21),(0,0,32),36)
for m in bpy.data.materials:
    if not m.node_tree:continue
    for node in m.node_tree.nodes:
        if node.type=='MAP_RANGE':
            if node.inputs['To Max'].default_value>.6:
                node.inputs['To Max'].default_value=.315
            else:node.inputs['To Max'].default_value=.155

def make_collection(n):
    c=bpy.data.collections.new(n)
    s.collection.children.link(c)
    return c

grove=make_collection('13   |   Outer groves and forecourt')
far=[o for o in s.objects if o.name.startswith('Far bank')][:3]
def tree(x,y,sz):
    n=random.choice(far).copy()
    n.location=(x,y,-1.41)
    n.scale=(sz,sz,sz*random.uniform(.9,1.28))
    n.rotation_euler.z=random.uniform(0,math.tau)
    grove.objects.link(n)
for sign in [-1,1]:
    for i in range(670):
        x=sign*random.uniform(160,439); y=random.uniform(-487,41)
        if abs(x)<184 and -354<y<-305:continue
        tree(x,y,random.uniform(.85,2.13))
    for i in range(140):
        tree(sign*random.uniform(92,171),random.uniform(-490,-358),random.uniform(.78,1.78))

def cuboid(name,loc,dims,mat):
    mesh=bpy.data.meshes.new(name)
    x,y,z=(v/2 for v in dims)
    mesh.from_pydata([(a,b,c) for c in [-z,z] for a,b in [(-x,-y),(x,-y),(x,y),(-x,y)]],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    mesh.materials.append(bpy.data.materials[mat])
    item=bpy.data.objects.new(name,mesh);grove.objects.link(item)
    item.location=loc
    return item
red='Fatehpur Sikri  |  red sandstone'
warm='Walkways  |  riven sandstone'
light='Makrana  |  warm white marble'
ivory='Carved marble highlights'
ground='Orchard floor  |  mixed herbs'
cuboid('Jilaukhana  |  court paving',(0,-412,-.79),(187,115,1.53),warm)
cuboid('Entrance  |  axial walk',(0,-412,.027),(13.6,114,.09),red)
cuboid('Entrance  |  cross walk',(0,-411,.033),(186,12,.092),red)
for sign in [-1,1]:
    for t in [-1,1]:
        y=-411+t*27.1
        cuboid('Forecourt  |  sunken bed',(sign*44.6,y,.019),(61,33,.084),ground)
        for j in range(7):
            for k in [-1,1]:
                o=random.choice(far).copy()
                o.location=(sign*(20.1+j*8.15),y+k*10.2,.12)
                o.scale=(.86,.86,.88);grove.objects.link(o)
    cuboid('Forecourt  |  boundary',(sign*93,-413,2.21),(2.3,113,6.4),red)
    cuboid('Forecourt  |  cap',(sign*93,-413,5.48),(2.56,113,.21),light)
    cuboid('Gate  |  southern wall',(sign*51,-468,2.21),(85,2.3,6.4),red)
    cuboid('Gate  |  southern coping',(sign*51,-468,5.48),(85,2.58,.21),light)
    cuboid('Yamuna  |  bank lip',(sign*860,51,-6.02),(1418,9.6,9.13),'Alluvial bank')
    cuboid('Terrace  |  parapet',(sign*94,54.74,.63),(108,.54,1.15),red)
    cuboid('Terrace  |  coping',(sign*94,54.74,1.23),(108,.68,.12),ivory)
    cuboid('Walk  |  edge',(sign*7.15,-417,.027),(.27,98,.13),light)
for t in (-1,1):
    for j in range(7):
        cuboid('Pool  |  steps',(0,-205+t*(16.13+j*.265),.09-j*.025),(11.6,.27,.78-j*.05),light)

for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        v=area.spaces.active
        v.shading.type='SOLID'
        v.shading.color_type='MATERIAL'
        v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
        v.shading.show_shadows=True
        v.shading.show_specular_highlight=True
        v.shading.background_type='VIEWPORT'
        v.shading.background_color=(.36,.54,.74)
        v.overlay.show_overlays=False
        v.region_3d.view_camera_zoom=8
        v.region_3d.view_perspective='CAMERA'
        v.region_3d.view_distance=118
        v.region_3d.view_location=(0,-84,16)
        v.clip_end=3600
        v.clip_start=.08
s.camera=getcam('06')
s.frame_set(1)
s.render.resolution_x=1920
s.render.resolution_y=1080
s.render.filepath='//Frames/Agra_'
s.render.use_persistent_data=True
s.render.use_sequencer=True
s.cycles.samples=42
s.cycles.preview_samples=12
s.cycles.use_preview_denoising=True
s.cycles.use_denoising=True
s.cycles.device='GPU'
s.render.fps=24
s['Views']='Camera 06 follows the west walk. 01 Reflecting pool, 02 River terrace, 03 Marble details, 04 Entire garden, 05 Water-level reflection. Select a camera and use Ctrl + Numpad 0.'
for label,f in [('Beside the channel',1),('Look up to the finial',98),('The flock passes',185),('Approach the terrace',322)]:
    s.timeline_markers.new(label,frame=f)
assert bpy.data.sounds[0].packed_file
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'outputs'/'Agra - Taj Mahal 1653.blend'),compress=True)
