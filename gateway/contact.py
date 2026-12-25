# Soft penumbra where slippers interrupt the skylight, following the feet.
group('15    /    Contact under the slippers')
def ground():
    m=mat('Dawn motes  /  contact under the slippers','483629')
    g=Graph(m.node_tree)
    st=g.N('TexCoord',out='Object')
    dist=g.V('MULTIPLY',st,(4.601,3.56,0))
    falloff=g.span(g.N('VectorMath',dist,out=1,operation='LENGTH'),.02,1,.51,0)
    c=g.M('SUBTRACT',1,falloff)
    surf=g.N('BsdfTransparent',c)
    g.wire(surf,m.node_tree.nodes['Material Output'].inputs[0])
    g.tidy()
    start()
    faceplate(0,0,0,.47,.577,m)
    pad=finish('Soft contact')
    pad.visible_shadow=False
    pad.visible_glossy=False
    pad.visible_diffuse=False
    pads=[]
    for foot in list(scene.objects):
        if 'jutti' not in foot.name or not foot.parent:continue
        inst1=inst(pad)
        inst1.parent=foot.parent
        pads.append((foot,inst1))
    for fr in range(-3,246,3):
        scene.frame_set(fr)
        for foot,inst1 in pads:
            x,y,z=foot.location
            strength=max(.065,min(1,1-(z-.078)*5.09))
            anim(inst1,'location',(x,y+.054,.014),fr)
            anim(inst1,'scale',(strength,strength,1),fr)
    scene.frame_set(1)
    remove(pad)
ground()
