import bpy,sys
from pathlib import Path
s=bpy.context.scene
assert s.frame_end==886 and s.render.fps==24
a=s.sequence_editor.strips
assert next(q for q in a if q.type=='SOUND').sound.packed_file.size==7088044
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
print('Verified packed audio and textures',len(bpy.data.images),len(bpy.data.objects))
if 'edit' in sys.argv:
    shots=[q for q in a if q.type=='SCENE']
    assert [(q.frame_final_start,q.frame_final_end) for q in shots]==[(1,379),(379,887)]
    assert all(q.scene.camera for q in shots)
    for scene in [q.scene for q in shots]:
        print(scene.name,scene.frame_start,scene.frame_end,len(scene.objects))
        bpy.context.window.scene=scene
        sample=[]
        for i in [scene.frame_start,scene.frame_end]:
            scene.frame_set(i)
            bpy.context.view_layer.update()
            sample.append(scene.camera.location.copy())
            print('Camera',scene.camera.location[:])
        assert (sample[1]-sample[0]).length>14
else:
    m=next(q for q in a if q.type=='MOVIE')
    assert Path(bpy.path.abspath(m.filepath)).exists() and m.frame_final_duration==886
    assert bpy.context.workspace.name=='Watch film'
    for i in (1,120,360,378,379,599,756,824,886):
        s.frame_set(i)
        s.render.filepath=str(Path(__file__).parent/'tests'/('preview_%04d.png'%i))
        bpy.ops.render.render(write_still=True)
print('Verified final assembly')
