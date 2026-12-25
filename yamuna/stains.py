# Subtle splash banding and streaking of the sandstone below the open gallery.
for m in sandstones + damp + [silt,red,rose]:
    t=m.node_tree;g=Graph(t)
    bs=t.nodes.get('Principled BSDF')
    p=g.N('NewGeometry',out='Position')
    z=g.N('SeparateXYZ',p,out=2)
    scale=g.V('MULTIPLY',p,(1.4,1.2,.27))
    a=g.noise(scale,.926,4,.65)
    b=g.noise(p,3.63,4,.7)
    wash=g.M('ADD',z,g.M('ADD',g.M('MULTIPLY',a,1.86),g.M('MULTIPLY',b,.89)))
    wet=g.span(wash,-7.29,-5.9,1,0)
    streak=g.M('MULTIPLY',g.span(z,-7.13,-3.29,1,.0),g.span(a,.425,.63,.02,.56))
    oxides=g.ramp(a,[(0,(.56,.48,.33)),(.41,(.96,.85,.79)),(.56,(.33,.32,.28)),(.68,(.44,.31,.24)),(.85,(1.54,1.57,1.67))])
    old=bs.inputs[0].links[0].from_socket
    surf=g.mix(old,oxides,streak,'MULTIPLY')
    tint=g.ramp(b,[(.14,(.21,.16,.14)),(.52,(.44,.37,.35)),(.64,(.86,.73,.68)),(.74,(.58,.54,.41))])
    g.wire(g.mix(surf,tint,wet,'MULTIPLY'),bs.inputs[0])
    g.wire(g.M('SUBTRACT',.73,g.M('MULTIPLY',.46,wet)),bs.inputs['Roughness'])
    g.tidy()
for j,m in enumerate(recess):
    g=Graph(m.node_tree)
    bs=m.node_tree.nodes.get('Principled BSDF')
    p=g.N('NewGeometry',out='Position')
    z=g.N('SeparateXYZ',p,out=2)
    x=g.N('SeparateXYZ',p,out=0)
    bounce=g.M('MULTIPLY',g.span(z,-6.8,-2,1,0),g.M('MULTIPLY',g.span(g.noise(p,.63),.27,.64,.35,.96),g.span(g.M('SINE',g.M('MULTIPLY',x,tau/5.28)),-1,1,1,.21)))
    t=[.066,.18,.229,.047,.116][j]
    g.wire(g.V('MULTIPLY',(t,t*.52,t*.29),bounce),bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=.607
    g.tidy()
