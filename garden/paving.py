group('06    /    Flagstones • geometric marble borders & channels')
random.seed(443)
def sandstone():
    m=mat('Sikri  |  quarried flags • 4K','a46751')
    g=Graph(m.node_tree)
    bs=m.node_tree.nodes.get('Principled BSDF')
    uv=g.V('MULTIPLY',g.N('NewGeometry',out='Position'),(.298,.298,.298))
    def tx(k):
        e=g.make('TexImage')
        e.image=bpy.data.images.load(str(D/'assets'/('red_'+k+'.jpg')),check_existing=True)
        if k!='Diffuse':e.image.colorspace_settings.name='Non-Color'
        g.wire(uv,e.inputs[0])
        return e.outputs[0]
    grain=tx('Diffuse')
    tint=g.V('MULTIPLY',grain,(5.71,3.07,2.64))
    iron=g.mix(tint,(.285,.094,.059,1),.37)
    p=g.N('NewGeometry',out='Position')
    streaks=g.noise(g.V('MULTIPLY',p,(1.06,.76,1.0)),.68,6,.72)
    variation=g.span(streaks,.31,.665,.61,1.115)
    shade=variation
    xy=g.V('MULTIPLY',p,(1.035,1.216,0))
    a,b=[g.N('SeparateXYZ',xy,out=k) for k in [0,1]]
    def seam(q):
        return g.span(g.M('ABSOLUTE',g.M('SUBTRACT',g.M('FRACT',q),.5)),.488,.5,0,1)
    joint=g.M('MAXIMUM',seam(a),seam(g.M('ADD',b,g.M('MULTIPLY',g.M('FLOOR',g.M('ADD',a,.5)),.5))))
    joint=g.M('MULTIPLY',joint,g.span(g.N('SeparateXYZ',p,out=1),-335,-332,0,1))
    shade=g.M('MULTIPLY',shade,g.span(joint,0,1,1,.36))
    g.wire(g.V('MULTIPLY',iron,shade),bs.inputs[0])
    rough=tx('Rough')
    g.wire(g.span(rough,.24,.91,.211,.643),bs.inputs['Roughness'])
    normal=g.make('NormalMap');normal.space='WORLD';normal.inputs['Strength'].default_value=.24
    g.wire(tx('nor_gl'),normal.inputs['Color'])
    b=g.make('Bump');b.inputs['Strength'].default_value=.64;b.inputs['Distance'].default_value=.041
    g.wire(normal.outputs[0],b.inputs['Normal']);g.wire(tx('Displacement'),b.inputs['Height'])
    edge=g.make('Bump');edge.invert=True;edge.inputs['Distance'].default_value=.007
    g.wire(joint,edge.inputs['Height']);g.wire(b.outputs[0],edge.inputs['Normal'])
    g.wire(edge.outputs[0],bs.inputs['Normal']);g.tidy()
    return m
flag=sandstone()
basalt=mat('Inlaid black schist','312d2b',.32,noise=(2.1,.24,.15,.006))
bone=mat('Carved pale border stone','e7d4b9',.38,noise=(1.85,.26,.18,.008))
flint=mat('Brick floor • deep inner joints','573124',.82)
turq=mat('Sandstone canal bed • patinated lime','378788',.49,noise=(1.9,.47,.17,.05))
soil=mat('Garden loam','623829',.94,noise=(4.5,.44,.37,.105))
mulch=mat('Sunken grass','50622d',.9,noise=(1.9,.61,.48,.046))
start()
# Offset flagged courses lead up to the stone terrace.
box(0,-206,-2,300,304,1.37,soil)
box(0,-355.29,-.73,58,35.32,1.975,flint)
for j in range(29):
    y=-366+j*1.002
    for i in range(-9,10):
        x=i*1.187+(.5935 if j%2 else 0)
        box(x,y,1.225,1.184,.999,.034+R(0,.0015),flag)
for s in [-1,1]:
    box(s*18,-352,-.62,15,28,1.879,flag)
finish('The gateway floor   •   riven red sandstone',.0032)
def faceplate(x,y,z,w,d,m):
    add([pos(x+a*.5*w,y+b*.5*d,z) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,1,2,3)],m)
def star(x,y,z,u,v,m):
    pts=[pos(x+cos(t*pi/8)*u*(.554 if t%2 else 1),y+sin(t*pi/8)*v*(.554 if t%2 else 1),z) for t in range(16)]
    add(pts+[pos(x,y,z)],[(i,(i+1)%16,16) for i in range(16)],m)
def banding(x,y0,n,pitch,width,z,inv=False):
    for off,ww,m in [(0,width+.09,basalt),(0,width+.052,bone),(0,width,red if not inv else bone)]:
        faceplate(x,y0+pitch*(n-1)*.5,z,ww,n*pitch,m)
        z+=.0011
    for j in range(n):
        y=y0+pitch*j
        star(x,y,z,width*.474,pitch*.48,basalt)
        star(x,y,z+.001,width*.397,pitch*.434,bone if not inv else clay)
        star(x,y,z+.002,width*.221,pitch*.241,ink if not inv else bone)
start()
for s in [-1,1]:
    banding(s*1.83,-357.6,33,.607,.312,1.261)
    for x in [1.55,2.103]:
        faceplate(s*x,-347.73,1.263,.039,20.11,bone)
for y in [-344.82,-342.48,-341.33,-338.78]:
    for off,m,w in [(.0,basalt,.19),(.002,bone,.148),(.003,red,.048)]:faceplate(0,y,1.268+off,3.245,w,m)
for y in [-353.09,-349.554,-346.261,-340.09]:
    for a,m,h in [(1.18,bone,0),(1.11,ink,.001),(1.067,clay,.002),(.726,bone,.003),(.672,red,.004),(.395,iv,.005),(.184,basalt,.006)]:
        star(0,y,1.262+h,a,a,m)
    for j in range(8):
        a=j*pi*.25+pi/8
        star(.93*sin(a),y+.93*cos(a),1.262,.117,.117,bone)
finish('Ribbons of eight-pointed stars   /   gate')
start()
# A broad raised threshold at the garden entrance falls to water level in seven steps.
for j in range(7):
    z=1.26-j*.15845
    y=-337.44+j*.376
    box(0,y,-.73,46,.39,z+.73,flag)
    box(0,y+.15,z-.068,45.98,.1,.065,rose)
    box(0,y+.115,z,46,.043,.003,bone)
box(0,-332.65,-.73,60,4.9,.88,flag)
box(0,-330.24,-.65,7.32,.38,.893,bone)
for s in [-1,1]:
    box(21*s,-347,-.83,8.2,22,2.09,flag)
    for k in range(3):box(3.33*s,-333.13+1.25*k,.151,.055,1.25,.008,bone)
    box(s*29,-333.47,-.65,57,6.68,.78,flag)
finish('Garden front   /   terrace and steps',.012)
start()
for side in [-1,1]:
    # offset orchards; stepped, intersecting walks
    box(side*79.8,-197,-.67,140,270,.42,mulch)
    for xx in [12.5,42,76,112,146]:
        box(xx*side,-196,-.5,3.96,271,.595,flag)
        for dx in [-2,2]:box((xx+dx)*side,-196,-.5,.165,271,.65,rose)
    for yy in [-72,-209,-271,-329,-138]:
        box(80*side,yy,-.42,139,3.7,.526,flag)
for ya,yb in [(-330,-220),(-190,-59.12)]:
    cy=(ya+yb)/2; span=yb-ya
    box(0,cy,-.83,7.35,span,.619,turq)
    for s in [-1,1]:
        box(s*3.26,cy,-.54,.49,span,.671,red)
        box(s*5.35,cy,-.61,3.35,span,.76,flag)
        box(s*7.1,cy,-.56,.18,span,.81,rose)
        box(s*8.75,cy,-.6,3.14,span,.542,soil)
        box(s*10.34,cy,-.55,.32,span,.81,clay)
        box(s*3.44,cy,-.16,.49,span,.35,ash)
        n=round(span/1.376)
        for j in range(n):
            y=ya+span*(j+.5)/n
            box(3.45*s,y,.19,.53,span/n-.006,.074,choice([iv,iv,bone]))
            box(3.45*s,y,.264,.454,span/n-.006,.034,bone)
            box(7.09*s,y,.206,.28,span/n-.006,.066,clay)
        for xx in [3.781,6.875]:faceplate(s*xx,cy,.157,.042,span,bone)
        banding(4.11*s,ya+.379,int(span/.753),.753,.339,.154,True)
        banding(6.56*s,ya+.379,int(span/.753),.753,.339,.154,True)
    for yy in [ya,yb]:box(0,yy,-.48,7.32,.17,.69,ash)
for side in [-1,1]:
    box(80*side,-205,-.58,133,25,.735,flag)
    box(80*side,-205,.15,133,6,.012,turq)
box(0,-205,-.5,30,30,.81,iv)
box(0,-205,.31,28.8,28.8,.22,cream)
box(0,-205,.53,26,26,.17,ash)
box(0,-205,.7,24.8,24.8,.13,turq)
for i in range(4):
    frame(0,-205,i*pi/2)
    box(0,12.35,.71,24.93,.45,.24,iv)
    box(0,12.35,.95,24.98,.52,.08,cream)
    for s in [-1,1]:
        for k in range(14):
            a=k*pi/13
            cyl(s*(11.43+.89*sin(a)),11.29+.92*cos(a),.765,.22,.22,cream,14)
frame()
box(0,-59,-.36,94,4,.455,flag)
finish('Four gardens   /   the central hauz and axial canals')
# Break up the sky inside the mausoleum entrance.
start()
box(0,-21,7.28,8,1,15,ink)
finish('South door   /   deep shadow')
