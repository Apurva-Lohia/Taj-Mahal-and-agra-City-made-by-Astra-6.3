    # Indirect daylight boards from the open east and west galleries.
    from mathutils import Vector
    for s,power,color in [(1,97,(1,.81,.634)),(-1,66,(.59,.775,1.))]:
        data=bpy.data.lights.new('Reflected sunlight • east' if s==1 else 'Open sky • west','AREA')
        data.energy=power;data.color=color;data.shape='RECTANGLE'
        data.size=4.82;data.size_y=3.96
        target=Vector((-s*1.898,-345.278,3.476))
        lamp=bpy.data.objects.new(data.name,data);c.objects.link(lamp)
        lamp.location=(s*6.955,-350.907,5.473)
        lamp.rotation_euler=(target-lamp.location).to_track_quat('-Z','Y').to_euler()
