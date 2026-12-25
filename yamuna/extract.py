import bpy
from pathlib import Path
src = bpy.context.scene
src.timeline_markers.clear()
src.sequence_editor_clear()
src.camera = None
src.world = None
for c in list(src.collection.children):
    print(c.name, len(c.objects),[o.name for o in list(c.objects)[:4]])
    if c.name[:2] not in ['01','02','03','04','05']:
        bpy.data.collections.remove(c)
for m in bpy.data.materials:
    if m.name.startswith(('Jama','Figures','Bark')):m.use_fake_user=True
bpy.data.orphans_purge(do_recursive=True)
for k in list(src.keys()): del src[k]
print('objects',len(src.objects))
print([o.name for o in src.objects][:50])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).parent/'stone.blend'),compress=True)
