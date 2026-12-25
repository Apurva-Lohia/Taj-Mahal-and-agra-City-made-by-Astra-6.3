import bpy, math, sys, ctypes, time, random
from pathlib import Path
from mathutils import Vector
from math import radians,sin,cos,atan2,pi,tau
H=Path(__file__).resolve().parent
root=H.parent
sys.path[:0]=[str(H),str(root/'short')]
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
coll=scene.collection
scene.name='04b  |  In the octagon'
scene.world=bpy.data.worlds.new('Morning beyond the jalis')
exec((root/'gateway'/'light.py').read_text(encoding='utf-8').split('def stonework')[0])
exec((H/'take.py').read_text())
r.resolution_x=1920
r.resolution_y=1080
r.resolution_percentage=100
r.fps=24
r.engine='CYCLES'
r.use_motion_blur=True
r.motion_blur_shutter=.35
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.compression=12
sc.frame_start=517
sc.frame_end=840
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sun=next(o for o in scene.objects if o.type=='LIGHT')
sun.data.energy=10.25
sun.data.angle=radians(.62)
sun.data.color=(1,.747,.506)
sun.location=(270,-104,112)
sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
# Reopen the short blind passage in the old exterior model and join it to the new vestibule.
source=(root/'short'/'portal.py').read_text(encoding='utf-8')
source=source[:source.index('        box(s*5.66,6.03')]+"""    box(0,6.1,0,7,.61,.185,S)
    for s in (-1,1):box(s*2.61,5.7,0,1.03,1.06,8,M)
    box(0,6.1,5.75,6,.65,6,F)
"""+source[source.index("    done('05   |"):]
source=source[:source.index('    # Brighter glimpse through')]+source[source.index("    done('15   |"):]
exec(compile(source,'entrance','exec'))
porch=add_portal()
import inscription
for collection in (porch,inscription.add_inscription()):
    for obj in collection.objects:
        obj.location.y-=20
        obj.location.z-=.185
import hall,jewel
hall.add_hall()
jewel.add_jewel()
# Soft sources stand outside the pierced screens. The sun also traverses the mesh.
def panel(name,pos,aim,w,h,power,rgb):
    lamp=bpy.data.lights.new(name,'AREA')
    lamp.shape='RECTANGLE'
    lamp.size=w
    lamp.size_y=h
    lamp.energy=power
    lamp.color=rgb
    ob=bpy.data.objects.new(name,lamp)
    coll.objects.link(ob)
    ob.location=pos
    ob.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    return ob
for x,y in [(1,0),(0,1),(-1,0),(0,-1)]:
    strength=.74 if x==1 else (.11 if x==-1 else .22)
    rgb=(1,.78,.53) if x==1 else (.72,.84,1.0)
    if y!=-1:panel('Garden reflected through lower screen',(x*11.78,y*11.78,3.1),(0,0,1),3.8,5.6,1320*strength,rgb)
    panel('Sky through upper gallery',(x*11.78,y*11.78,11.8),(0,0,6),3.6,4.25,1560*strength,rgb)
# Diffuse return from the sunlit terrace into the doorway.
panel('Terrace daylight',(-1.3,-10.82,3.95),(0,-2.9,1.18),2.65,3.5,165,(1,.88,.76))
# Airborne particles are tiny real triangles, visible in the eastern light.
rand=random.Random(918)
motemat=bpy.data.materials.new('Lit dust')
motemat.use_nodes=True
bs=motemat.node_tree.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value=(.85,.76,.63,1)
bs.inputs['Emission Color'].default_value=(1,.85,.58,1)
bs.inputs['Emission Strength'].default_value=.33
for j in range(8):
    pts=[]
    for k in range(34):
        x=rand.uniform(-3.6,5.1)
        y=rand.uniform(-1.2,1.2)-x*.31
        z=rand.uniform(.8,2.24)+x*.41
        t=rand.uniform(.00042,.0021)
        pts.extend([(x-t,y,z-t),(x+t,y,z),(x,y,z+t)])
    m=bpy.data.meshes.new('Aerial motes')
    m.from_pydata(pts,[],[(i,i+1,i+2) for i in range(0,len(pts),3)])
    m.materials.append(motemat)
    o=bpy.data.objects.new('Slow drift',m)
    coll.objects.link(o)
    o.visible_shadow=False
    for i in range(510,855,12):
        u=(i-517)/24
        o.location=(-u*.036+.044*sin(u+j),.025*cos(u+j),.042*sin(u*.92+j)-.008*u)
        o.keyframe_insert(data_path='location',frame=i)
def camera(name,start):
    data=bpy.data.cameras.new(name)
    data.clip_start=.015
    data.clip_end=1200
    data.dof.use_dof=True
    data.dof.aperture_fstop=8.5
    data.dof.aperture_blades=9
    obj=bpy.data.objects.new(name,data)
    coll.objects.link(obj)
    sc.timeline_markers.new(name,frame=start).camera=obj
    return obj
walk=camera('01   |   Beyond the doors',517)
reveal=camera('02   |   The sun within the dome',625)
approach=camera('03   |   A single cenotaph',721)
macro=camera('04   |   Hardstone and light',793)
def pose(cam,i,pos,aim,lens,focus=None):
    dx,dy,dz=Vector(aim)-Vector(pos)
    key(cam,i,pos,atan2(dx,dy),atan2(dz,math.hypot(dx,dy)),lens,focus if focus else (Vector(aim)-Vector(pos)).length)
for i in range(514,628):
    u=(i-517)/107
    y=-18.45+9.62*u
    x=.63*(1-ease(u/.59))-.24*ease((u-.6)/.49)
    z=1.465+.185*ease((u-.29)/.18)
    pose(walk,i,(x,y,z),(0,-5,3.27-.96*ease(u)),24-3.9*ease(u),5+2.8*ease(u))
for i in range(622,724):
    u=(i-625)/95
    key(reveal,i,(-.24+.58*u,-8.83+3.85*u,1.65),.025-.075*u,radians(5+67*ease(u)),19.8-4.7*ease(u),8+13*ease(u))
for i in range(718,796):
    u=(i-721)/71
    pose(approach,i,(-.42+.55*u,-7.35+2.96*u,1.66-.35*ease(u)),(0,-1.5,2.88-1.79*ease(u)),23+9*ease(u),4.55-2.28*u)
for i in range(790,844):
    u=(i-793)/47
    t=1-(1-min(1,u/.935))**1.55
    pose(macro,i,(.96*(1-t),-3.96+.17*t,1.36-.12*t),(.414*(1-t),-2.99,1.22-.117*t),55,1.015-.24*t+2.60*ease((u-.38)/.48))
macro.data.dof.aperture_fstop=4
for i in range(514,844):
    sc.view_settings.exposure=-.68+1.14*ease((i-541)/87)+.26*ease((i-720)/80)
    sc.view_settings.keyframe_insert(data_path='exposure',frame=i)
sc.camera=walk
c.samples=48
c.use_adaptive_sampling=True
c.adaptive_min_samples=5
c.adaptive_threshold=.027
c.max_bounces=7
c.diffuse_bounces=4
c.glossy_bounces=3
c.use_denoising=True
c.denoiser='OPENIMAGEDENOISE'
c.denoising_use_gpu=True
c.sample_clamp_indirect=6
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        v=a.spaces.active
        v.overlay.show_overlays=False
        v.region_3d.view_perspective='CAMERA'
        v.camera=walk
        v.shading.color_type='MATERIAL'
shoot()
