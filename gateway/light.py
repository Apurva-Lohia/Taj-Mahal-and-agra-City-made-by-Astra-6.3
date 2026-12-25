class Graph:
    def __init__(self,tree):
        self.tree=tree
        self.stack={}
    def make(self,kind,x=0,y=0,**props):
        n=self.tree.nodes.new('ShaderNode'+kind);n.location=x,y
        for k,v in props.items():setattr(n,k,v)
        return n
    def wire(self,v,k):
        if isinstance(v,bpy.types.NodeSocket): self.tree.links.new(v,k)
        elif v is not None: k.default_value=v
    def N(self,kind,*ins,out=0,**props):
        n=self.make(kind,**props)
        for v,k in zip(ins,n.inputs):self.wire(v,k)
        return n.outputs[out]
    def M(self,op,*inputs):return self.N('Math',*inputs,operation=op)
    def V(self,op,*inputs):return self.N('VectorMath',*inputs,operation=op)
    def mix(self,a,b,t,mode='MIX'):return self.N('MixRGB',t,a,b,blend_type=mode)
    def ramp(self,f,stops):
        n=self.make('ValToRGB');self.wire(f,n.inputs[0])
        for i,(x,c) in enumerate(stops):
            e=n.color_ramp.elements[i] if i<=1 else n.color_ramp.elements.new(x)
            e.position=x;e.color=(*c,1) if len(c)<4 else c
        return n.outputs[0]
    def span(self,v,low,hi,start=0,end=1):
        return self.N('MapRange',v,low,hi,start,end)
    def noise(self,p,s,d=3,rough=.59,w=None):
        n=self.make('TexNoise',noise_dimensions='3D' if w is None else '4D')
        for k,v in {'Vector':p,'Scale':s,'Detail':d,'Roughness':rough,'W':w}.items():
            if v is not None:self.wire(v,n.inputs[k])
        return n.outputs[0]
    def tidy(self):
        roots=[n for n in self.tree.nodes if n.type.startswith('OUTPUT')]
        cols={}
        def step(n,d):
            if cols.get(n,-1)>=d:return
            cols[n]=d
            for ip in n.inputs:
                for l in ip.links:step(l.from_node,d+1)
        for n in roots:step(n,0)
        heights={}
        for n,d in cols.items():
            n.location=(480-d*247,heights.get(d,100))
            heights[d]=n.location[1]-(560 if n.type in ['BSDF_PRINCIPLED','TEX_NOISE','TEX_COORD','MAPPING'] else 325)
def sky():
    world=scene.world;world.use_nodes=True
    tr=world.node_tree;g=Graph(tr)
    back=tr.nodes.get('Background')
    coord=g.N('TexCoord',out='Generated')
    rot=g.make('Mapping');g.wire(coord,rot.inputs[0])
    rot.inputs[2].default_value[2]=radians(202)
    rot.inputs[3].default_value[0]=-1
    rot.inputs[3].default_value[2]=1.39
    env=g.make('TexEnvironment')
    env.image=bpy.data.images.load(str(root/'yamuna'/'assets'/'citrus8.hdr'))
    g.wire(rot.outputs[0],env.inputs[0])
    z=g.N('SeparateXYZ',coord,out=2)
    x=g.N('SeparateXYZ',coord,out=0)
    temp=g.ramp(z,[(0,(1.27,.79,.48)),(.105,(1.04,.833,.71)),(.34,(.36,.62,1.09)),(.7,(.43,.65,1.03))])
    haze=g.span(x,-.63,.11,0,1)
    temp=g.mix(temp,(1.75,.98,.56,1),g.M('MULTIPLY',g.span(z,0,.28,.82,0),haze))
    clouds=g.V('MULTIPLY',g.N('Gamma',env.outputs[0],1.55),temp)
    g.wire(clouds,back.inputs[0])
    vis=g.N('LightPath',out='Is Diffuse Ray')
    g.wire(g.span(vis,0,1,.686,.525),back.inputs[1])
    g.tidy()
    ld=bpy.data.lights.new('Raking sunlight • 22°','SUN')
    ld.energy=8.46;ld.angle=radians(.79);ld.color=(1,.648,.347)
    sun=bpy.data.objects.new('The east bank • winter morning',ld);coll.objects.link(sun)
    sun.location=(270,-69,112)
    sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
sky()
def stonework(m,col,strength=.22,stone=True):
    m.diffuse_color=srgb(col)
    tree=m.node_tree
    g=Graph(tree)
    tree.nodes.clear()
    bs=g.make('BsdfPrincipled')
    p=g.N('NewGeometry',out='Position')
    q=g.V('MULTIPLY',p,(.92,.92,1.5) if stone else (.87,.87,.19))
    coarse=g.noise(q,.37 if stone else .77,5,.68)
    grain=g.noise(p,6.7,4,.72)
    f=g.M('ADD',g.M('MULTIPLY',coarse,.78),g.M('MULTIPLY',grain,.22))
    mult=g.span(f,.28,.7,1-strength,1+.27*strength)
    c=g.V('MULTIPLY',m.diffuse_color[:3],mult)
    g.wire(c,bs.inputs[0])
    g.wire(g.span(grain,.29,.73,.31 if stone else .52,.49 if stone else .8),bs.inputs['Roughness'])
    bump=g.make('Bump')
    bump.inputs['Strength'].default_value=.2 if stone else .34
    bump.inputs['Distance'].default_value=.012 if stone else .027
    g.wire(grain,bump.inputs['Height']);g.wire(bump.outputs[0],bs.inputs['Normal'])
    g.wire(bs.outputs[0],g.make('OutputMaterial').inputs[0]);g.tidy()
stonework(iv,'e1ddd1',.23);stonework(cream,'ede8d8',.19)
stonework(ash,'beb6a4',.25);stonework(shadow,'898077',.31)
stonework(clay,'9b5945',.56,False);stonework(rose,'bc8061',.48,False);stonework(red,'733f34',.59,False)
def mist():
    # Analytic aerial perspective, attenuated with height, including the reflection path.
    t=bpy.data.node_groups.new('The first light  /  Mist in the garden','ShaderNodeTree')
    for k,inout in [('Surface','INPUT'),('Air','OUTPUT')]:
        t.interface.new_socket(name=k,in_out=inout,socket_type='NodeSocketShader')
    gi=t.nodes.new('NodeGroupInput');go=t.nodes.new('NodeGroupOutput')
    g=Graph(t); p=g.N('NewGeometry',out='Position')
    height=g.N('SeparateXYZ',p,out=2)
    dist=g.N('CameraData',out='View Distance')
    base=g.span(dist,12,520,0,.143)
    lift=g.span(height,0,67,1,.26)
    amount=g.M('MULTIPLY',base,g.M('ADD',.22,lift))
    direct=g.M('MAXIMUM',g.N('LightPath',out='Is Camera Ray'),g.N('LightPath',out='Is Glossy Ray'))
    amount=g.M('MULTIPLY',amount,direct)
    warmth=g.span(g.N('SeparateXYZ',p,out=0),-114,154)
    suncol=g.mix((.46,.589,.78,1),(1.11,.765,.483,1),warmth)
    fog=g.N('Emission',suncol,.77)
    g.wire(g.N('MixShader',amount,gi.outputs[0],fog),go.inputs[0])
    go.location=(830,100)
    for n in t.nodes:
        if n!=go:n.location=(-235*(list(t.nodes).index(go)-list(t.nodes).index(n)+len(t.nodes)-1),250 if list(t.nodes).index(n)%2==0 else 0)
    return t
def fog_all():
    air=mist()
    for m in bpy.data.materials:
        if not m.node_tree or m.name.startswith(('Canal','Spindrift','Dawn motes')) or m.users==0:continue
        tree=m.node_tree
        out=next((n for n in tree.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not out or not out.inputs[0].links:continue
        link=tree.links.new
        orig=out.inputs[0].links[0].from_socket
        n=tree.nodes.new('ShaderNodeGroup');n.node_tree=air
        link(orig,n.inputs[0]);link(n.outputs[0],out.inputs[0])
        n.location=out.location;out.location.x+=265
