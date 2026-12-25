import bpy
s=bpy.context.scene
print('Window',bpy.context.window, bpy.context.workspace.name, 'Screen',bpy.context.screen.name)
for w in bpy.data.workspaces:
    print(w.name, [(a.type, a.width, a.height) for a in w.screens[0].areas])
print('Workspace', [p for p in dir(bpy.context.workspace) if 'scene' in p or 'pin' in p])
print('VSE', [p for p in dir(bpy.types.SpaceSequenceEditor.bl_rna.properties)][:3])
print('VSE props',bpy.types.SpaceSequenceEditor.bl_rna.properties.keys())
print('strips', s.sequence_editor.strips.new_movie.__doc__)
print('audio:',[(a.name,a.packed_file.size if a.packed_file else 0) for a in bpy.data.sounds])
print('Images:',[(a.name,a.packed_file.size if a.packed_file else 0) for a in bpy.data.images])
print('film',s.render.use_sequencer,s.render.fps,s.frame_end)
print('areas', [(a.type,a.ui_type) for a in bpy.context.screen.areas])
print('Scene collection',[c.name for c in s.collection.children])
