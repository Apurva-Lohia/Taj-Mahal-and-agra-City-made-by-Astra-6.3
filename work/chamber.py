lapis=mat('Inlay  |  lapis lazuli','204366',.27)
ochre=mat('Inlay  |  yellow jasper','c38438',.34)
malachite=mat('Inlay  |  dark malachite','195244',.31)
chalk=mat('Plaster  |  warm lime','e8d7b9',.67,noise=(2,.12,.08,.02))
floorstone=mat('Honed white marble','e8ddcc',.275,noise=(1.6,.095,.045,.005))
brass=mat('Pierced bronze','b38341',.33,.61)
amber=mat('Oil lamps  |  alabaster','ffcf73',.31)
bs=amber.node_tree.nodes.get('Principled BSDF')
bs.inputs['Emission Color'].default_value=(1,.49,.13,1)
bs.inputs['Emission Strength'].default_value=5
glow=mat('Daylight beyond the galleries','fff0d6')
bs=glow.node_tree.nodes.get('Principled BSDF')
bs.inputs['Emission Color'].default_value=(1,.84,.62,1)
bs.inputs['Emission Strength'].default_value=2.2

# Preserve the decorated elevations while opening the previously solid building core.
section('01 ')
core=first('Chamfered octagon')
bm=bmesh.new();bm.from_mesh(core.data)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=list(bm.verts[:16]),context='VERTS')
bm.to_mesh(core.data);bm.free()
core.modifiers.clear()
def open_niche(x,y,z,w,h,W,H,depth,m,trim,inner,steps=18):
    rectangle_arch(x,y,z,w,h,W,H,depth,m,m,steps)
    archband(x,y-.024,z,w,h,min(.18,w*.036),trim,steps)
    archband(x,y-.026,z,w*1.065,h+w*.034,w*.013,trim,steps)
    if w<10:box(x,y+depth+.08,z,w,.16,H,inner)
    else:rectangle_arch(x,y+depth,z,5.46 if w>13.7 else 10.7,9.08 if w>13.7 else 17.44,w+.02,H,.28,inner)

remove(first('Pishtaq  |  south'))
src=source[source.index('start()\nB=Z+.51'):source.index('for j,label in enumerate')]
src=src.replace('niche(','open_niche(').replace('archface(0,4.13,B+.05,5.43,9.04,dark)','')
src=src[:src.index('for k in range(-4,5):')]+src[src.index('for k in range(3):\n    for s in [-1,1]:'):]
custom('Open southern pishtaq',src)
section('05 ')
remove(first('Great gate  |'))
src=source[source.index('start()\nbox(0,0,.04,45'):source.index("group('06   |")]
src=src.replace('niche(','open_niche(').replace('archface(0,4.03,1.27,10.69,17.44,dark)','')
custom('Gate passage',src)
start()
frame(0,-355)
for side in [-1,1]:
    box(6.97*side,0,1.22,3.31,17.96,18.4,red)
    for k in [-1,0,1]:
        box(5.34*side,k*5.98,1.22,.39,.65,13.3,rose)
    for k in range(8):
        box(0,side*(13.71+k*.38),.015,12,.39,1.2-k*.15,clay)
box(0,0,18.82,18,18,1.32,clay)
for y in [-7.5,0,7.5]:
    rectangle_arch(0,y,1.22,9.91,15.72,10.66,18,.45,clay)
    archband(0,y-.02,1.22,9.91,15.72,.18,cream)
finish('Open passage  |  forecourt to garden')

section('02 ')
remove(first('Chabutra  |'))
src=source[source.index('start()\nbox(0,0,.02,96.4'):source.index("finish('Chabutra  |")]
src=src[:src.index('    for s in (-1,1):\n        for i in range(16):')]
src=src.replace('box(0,0,.63,95.5,95.5,5.63,iv)','''for sign in [-1,1]:
    box(sign*28.375,0,.63,38.75,95.5,5.63,iv)
    box(0,sign*37.875,.63,18,19.75,5.63,iv)''')
src=src.replace('box(0,0,6.26,96,96,.29,ash)','').replace('box(0,0,6.55,96.14,96.14,.15,cream)','')
custom('Hollow plinth',src)
frame()
for z,h,m in [(6.26,.29,ash),(6.55,.15,cream)]:
    for x,y,w,d in [(-26.54,0,42.98,96.14),(22.91,0,50.32,96.14),(-3.65,18.13,2.83,59.88),(-3.65,-36.25,2.83,23.64)]:
        box(x,y,z,w,d,h,m)
for j in range(4):
    a=j*pi/2
    frame(47.76*sin(a),-47.76*cos(a),a)
    for sign in [-1,1]:
        for i in range(37):
            box(sign*(1.56+i*.319),-1.73,.09,.32,3.63,(i+1)*.1785,iv)
            box(sign*(1.56+i*.319),-3.57,.09,.32,.16,(i+1)*.1785+.43,ash)
        box(sign*13.33,-1.68,.08,2.18,3.72,6.615,iv)
finish('Chabutra  |  twin flights of marble steps')

# Replace the solid floor skin above the stair to the lower tomb chamber.
bm=bmesh.new();bm.from_mesh(core.data)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<8],context='VERTS')
bm.to_mesh(core.data);bm.free()
world_group('14   |   South vestibule and descending stair')
for x,y,w,d in [(-15.55,0,21,30.9),(11.875,0,28.25,52),(-3.65,7.12,2.81,37.84),(-3.65,-25.28,2.81,1.65),(-10.25,-20.81,10.4,10.73),(-10.25,20.81,10.4,10.73)]:
    box(x,y,6.7,w,d,.615,iv)
for j in range(4):
    a=j*pi/2
    frame(0,0,a)
    box(0,-27.26,6.7,33.7,2.95,.61,iv)
    for k in range(4):
        box(0,-28.89-k*.35,6.7,13.7,.37,.61-k*.151,iv)
    frame(22.62*sin(a)+22.62*cos(a),22.62*sin(a)-22.62*cos(a),a+pi/4)
    box(0,1.32,6.7,16.92,3.14,.62,iv)
frame()
for x,y in [(11.4,20.32),(-11.4,20.32),(11.4,-20.32),(-11.4,-20.32)]:
    box(x,y,6.7,8.36,10.99,.62,iv)
box(0,-19.99,7.315,4.49,12.37,.025,floorstone)
for i in range(37):
    box(-3.65,-24.34+i*.338,.66,2.79,.345,6.49-i*.175,iv)
for side in [-1,1]:
    box(-3.65+side*1.34,-18.12,.63,.16,12.63,6.66,ash)
    for i in range(20):
        u=-24.16+i*.62
        cyl(-3.65+side*1.28,u,7.31,.048,.74,brass,10)
    box(-3.65+side*1.28,-18.15,8.045,.084,12.51,.073,brass)
box(-3.65,-11.68,.69,2.85,2.5,.16,iv)
box(-3.65,-10,.64,3.34,5,.19,iv)
box(-3.65,-8.61,3.91,2.84,6.42,2.34,iv)
for x in [-5.06,-2.25]:box(x,-9.02,.63,.18,6.42,4.11,iv)
for sign in [-1,1]:
    box(5.67*sign,-19.95,7.31,.47,12.25,12.55,iv)
    box(sign*4.06,-25.71,7.31,2.67,.36,10.32,ash)
    box(sign*2.84,-24.62,7.32,.22,2.41,5.12,wood)
    for i in range(4):
        box(sign*2.702,-24.61,7.62+i*1.16,.044,2.33,.076,brass)
    for j in [-23.25,-19.77,-16.34]:
        cyl(5.33*sign,j,7.33,.175,8.19,ash,12)
        cyl(5.33*sign,j,7.32,.255,.34,iv,12)
    for p in range(2):
        box(1.88*sign,-19.78,7.344+p*.001,.054 if p else .113,12.16,.005,cream if p else ink)
for y in [-25.25,-21.86,-18.42,-15.01]:
    rectangle_arch(0,y,12.47,10.48,6.88,10.99,8,.31,iv)
    archband(0,y-.023,12.47,10.48,6.88,.088,ink)
box(0,-19.99,19.46,11.6,12.1,1.25,iv)
for i in range(9):
    for k in range(-1,2):
        tile_star(k*1.17,-24.9+i*1.27,7.346,.38,ink)
        tile_star(k*1.17,-24.9+i*1.27,7.347,.323,iv)
finish('South vestibule  |  open doors, vaulted arch and stair')

def petal_2d(x,y,z,a,r,w,m):
    panel([(x+cos(a)*u*r-sin(a)*v*w,z+sin(a)*u*r+cos(a)*v*w) for u,v in [(0,0),(.32,-.77),(.63,-1),(.89,-.63),(1,0),(.87,.71),(.58,1),(.28,.76)]],y,m)

def blossom(x,y,z,r,m):
    for j in range(7):petal_2d(x,y,z,TAU*j/7,r,r*.25,m)
    rosette(x,y-.002,z,r*.38,ochre,ink)

def bouquet(x,y,z,s):
    vase=[(-.096,0),(-.074,.035),(-.148,.116),(-.13,.176),(-.05,.212),(-.074,.247),(.074,.247),(.05,.212),(.13,.176),(.148,.116),(.074,.035),(.096,0)]
    panel([(x+a*s,z+b*s) for a,b in vase][::-1],y,lapis)
    for k in [-1,0,1]:
        points=[(x+s*k*(.105*t+.172*t*t),z+(.234+(.69-abs(k)*.22)*t)*s) for t in [j/12 for j in range(13)]]
        ribbon(points,.013*s,malachite,y-.004)
        for j in [3,6,9]:
            u,v=points[j]
            for sign in [-1,1]:petal_2d(u,y-.006,v,pi/2+.86*sign,.123*s,.027*s,malachite)
        blossom(*[points[-1][0],y-.008,points[-1][1]],.102*s,petal if not k else ochre)
    rosette(x,y-.006,z+.132*s,.061*s,iv,petal)

def window_grid(x,y,z,w,h,m,count=9):
    p=curve(x,z,w,h,32)
    archface(x,y+.12,z,w,h,glow)
    spacing=w/count
    for j in range(count):
        u=x-w/2+(j+.5)*spacing
        top=min(b for a,b in p[1:-1] if abs(a-u)<spacing*.63)
        for k in range(int((top-z)/spacing)):
            v=z+(k+.5)*spacing
            for turn in [0,pi/4]:
                q=[(u+spacing*.41*cos(turn+pi*l/2),v+spacing*.41*sin(turn+pi*l/2)) for l in range(5)]
                ribbon(q,spacing*.075,m,y-.01)
        box(u+spacing*.5,y,z,.031,.054,top-z,m)
    archband(x,y-.03,z,w,h,.17,iv)

world_group('15   |   Hasht bihisht  •  octagonal hall')
A=8.83
W=2*A*tan(pi/8)
prism([(A/cos(pi/8)*cos(pi/8+j*pi/4),A/cos(pi/8)*sin(pi/8+j*pi/4)) for j in range(8)],floor-.022,.022,floorstone)
for j in range(-9,10):
    for k in range(-9,10):
        x=j*.93;y=k*.93
        if abs(x)+abs(y)>11.73:continue
        tile_star(x,y,floor+.003,.406,ink)
        tile_star(x,y,floor+.004,.337,iv)
        pavement(x,y,floor+.005,.079,ink,8,pi/8)
        if abs(x+.465)+abs(y+.465)<11.88:
            tile_star(x+.465,y+.465,floor+.002,.186,ink)
for j in range(8):
    a=pi*j/4
    frame(-A*sin(a),A*cos(a),a)
    for r in [.28,.36,.94,1.015]:
        box(0,-r,floor+.006,W-.82*r,.036,.005,ink)
    for k in range(-5,6):
        x=k*.561
        pavement(x,-.64,floor+.008,.256,ink,8,pi/8)
        pavement(x,-.64,floor+.009,.202,cream,8,pi/8)
        tile_star(x,-.64,floor+.012,.158,jade)
    box(0,2.61,7.293,W,5.23,.046,iv)
finish('Black marble stars and cartouches  |  inlaid pavement')

for j in range(8):
    start()
    a=j*pi/4
    frame(-A*sin(a),A*cos(a),a)
    for tier in [0,1]:
        z=floor+tier*10.22
        H=10.22 if not tier else 8.89
        w=5.17 if not tier else 5.26
        h=8.58 if not tier else 7.48
        rectangle_arch(0,0,z,w,h,W+.024,H,1.12,iv,ash)
        border(0,-.037,z+.12,W-.22,H-.24,.052,ink,.026)
        border(0,-.049,z+.24,W-.46,H-.48,.032,jade,.026)
        for t,m in [(0,shadow),(.135,ink),(.227,ochre),(.296,ink)]:
            archband(0,-.067-t*.063,z,w+2*t,h+t,.052,m,22)
        for side in [-1,1]:
            vine(side*2.04,-.103,z+h-.16,.75)
            for k in range(10):
                rosette(side*3.107,-.096,z+1.81+k*.48,.133,malachite,petal)
            for k in [-1,0,1]:
                bouquet(side*3.11+k*.25,-.115,z+.38,.376 if k else .63)
            box(side*2.72,2.57,z,.285,3.12,H,ash)
            for p in [1.37,2.02,2.67,3.32]:
                box(side*2.503,p,z,.123,.15,5.18,cream)
        box(0,2.44,z+H-.33,5.25,4.94,.32,ash)
        if tier:box(0,2.44,z,5.54,5.12,.12,iv)
        if j==4 and tier==0:
            rectangle_arch(0,3.88,z,4.66,8.02,5.62,H,1.14,iv,iv)
            archband(0,3.83,z,4.66,8.02,.12,ink)
        else:
            box(0,4.27,z,5.63,.3,H,iv)
            if j%2==0 or tier:
                window_grid(0,3.89,z+.8,3.64,h-1.96,ash,10)
                archband(0,3.82,z+.8,3.95,h-1.78,.067,ink)
            else:
                for dx in [-1.48,0,1.48]:
                    archband(dx,4.062,z+.69,1.23,4.31,.061,shadow)
                    bouquet(dx,4.029,z+1.03,1.37)
                vine(0,4,z+5.83,1.13)
        if tier:
            box(0,-.17,z,5.42,.29,.145,iv)
            for k in range(-10,11):
                x=.244*k
                lathe(x,-.17,z,[(.088,.12),(.072,.23),(.038,.34),(.073,.62),(.043,.81),(.085,.9)],iv,8)
            box(0,-.17,z+.87,5.42,.28,.122,cream)
    for z,t,m in [(17.22,.065,ink),(17.37,.145,cream),(17.53,.094,ash),(26.04,.054,ink),(26.2,.207,cream)]:
        box(0,-.11,z,W,.37,t,m)
    for k in range(19):
        blossom((k-9)*.364,-.14,16.857,.128,petal if k%2 else lapis)
    cyl(-W/2+.042,-.026,floor,.207,18.97,cream,12)
    for z in [floor+.02,floor+.31,16.91,17.53,25.62,25.96]:cyl(-W/2+.042,-.026,z,.286,.157,ash,12)
    finish('Nashiman  |  '+['River','Northwest','West','Southwest','Entrance','Southeast','East','Northeast'][j])

start()
for z,r,h,m in [(26.37,9.72,.251,iv),(26.626,9.25,.244,ash),(26.88,9.09,.138,cream)]:
    # annular moulding, leaving the full span beneath the cupola open
    for j in range(8):
        a=j*pi/4
        frame(-8.66*sin(a),8.66*cos(a),a)
        box(0,0,z,7.42,.61,h,m)
frame()
def shell_ring(z,r,d,m):
    vs=[]
    for i in range(128):
        a=TAU*i/128
        for u,v in [(r,-d),(r+d,0),(r,d),(r-d,0)]:
            vs.append((u*cos(a),u*sin(a),z+v))
    add(vs,[(i*4+j,i*4+(j+1)%4,((i+1)%128)*4+(j+1)%4,((i+1)%128)*4+j) for i in range(128) for j in range(4)],m,True)
def vault(t):
    return 8.93*cos(t*pi/2),26.88+3.867*sin(t*pi/2)
for k in range(64):
    vs=[]
    for j in range(25):
        r,z=vault(j/24)
        for a in [TAU*k/64,TAU*(k+.5)/64,TAU*(k+1)/64]:
            vs.append((r*cos(a),r*sin(a),z))
    add(vs,[(i,i+3,i+4,i+1) for i in range(72) if i%3!=2],cream if k%2 else iv,True)
    for j in range(23):
        v=[]
        for l in [j,j+1]:
            r,z=vault(l/24)
            for a in [TAU*(k-.044)/64,TAU*(k+.044)/64]:
                v.append((r*cos(a),r*sin(a),z-.037))
        add(v,[(0,2,3,1)],ochre if k%4==0 else shadow,True)
for t in [.04,.09,.26,.28,.64,.68,.84]:
    r,z=vault(t);shell_ring(z-.065,r,.054,brass if t>.6 else ochre)
shell_ring(26.91,8.49,.215,iv)
for i in range(8):
    a=i*pi/4
    frame(-8.58*sin(a),8.58*cos(a),a)
    box(0,0,26.39,7.48,.64,.6,iv)
    for j in range(-5,6):rosette(.619*j,-.331,26.644,.214,lapis,ochre)
frame()
cyl(0,0,30.42,1.177,.245,brass,64)
finish('Inner dome  |  radial ribs and gilded medallion')

def screen_scroll(x,z,scale):
    for branch in range(6):
        for side in (-1,1):
            pts=[]
            for i in range(25):
                t=i/24
                u=.18*(1-cos(1.67*pi*t))*(1-.34*t)
                v=branch*.275+.285*t-.068*sin(2*pi*t)
                pts.append((x+side*u*scale,z+v*scale))
            ribbon(pts,.034*scale,iv,0)
            end=pts[-1]
            rosette(end[0],-.004,end[1],.065*scale,cream,iv)
            for i in [6,11,17]:
                u,v=pts[i]
                petal_2d(u,-.009,v,pi/2+side*(.86 if i!=11 else -.68),.129*scale,.039*scale,iv)
    box(x,0,z,.041,.047,1.72*scale,iv)

world_group('16   |   Mahjar  •  the 1643 pierced screen')
D=4.27
panel_width=D*2*tan(pi/8)/3
for j in range(8):
    a=j*pi/4
    frame(D*sin(a),-D*cos(a),a)
    for i in [-1,0,1]:
        x=panel_width*i
        if j==0 and i==0:continue
        box(x,0,floor,panel_width,.18,.27,iv)
        box(x,0,floor+2.01,panel_width,.17,.211,iv)
        border(x,0,floor+.198,panel_width,1.896,.118,cream,.155)
        for s in [-1,1]:
            border(x,s*.091,floor+.257,panel_width-.116,1.791,.016,jade,.011)
            for k in range(5):
                blossom(x+(k-2)*.219,s*.119,floor+2.136,.057,petal)
                rosette(x+(k-2)*.219,s*.119,floor+.126,.061,lapis,ochre)
        screen_scroll(x,floor+.288,1.001)
        for s in [-1,1]:
            for k in range(6):
                u=x+.433*s;v=floor+.436+k*.278
                for sign in [-1,1]:
                    petal_2d(u,0,v,pi/2*sign+s*.48,.189,.043,iv)
                petal_2d(u,-.002,v,pi/2+1.24*s,.173,.041,cream)
        for k in range(6):
            u=x+(k-2.5)*panel_width/6
            lathe(u,0,floor+2.218,[(.062,0),(.044,.047),(.071,.115),(.038,.162),(.006,.224)],iv,10)
    for k in range(-1,3):
        x=panel_width*(k-.5)
        r=.148 if k==-1 or k==2 else .08
        box(x,0,floor,1.69*r,1.69*r,2.258,cream)
        for q in [-1,1]:
            for i in range(13):
                v=floor+.129+i*.161
                rosette(x,q*(r+.012),v,.054,petal if i%2 else malachite,ochre)
        lathe(x,0,floor+2.238,[(r*1.16,0),(r*1.22,.074),(r*.63,.126),(r,.206),(r*.72,.287),(r*.17,.362),(0,.47)],cream,20)
    if j in (0,4):
        for sign in [-1,1]:
            box(sign*.675,.0,floor,.181,.32,2.58,cream)
            for k in range(12):
                blossom(sign*.675,-.173,floor+.158+.187*k,.068,petal if k%2 else lapis)
        pp=[(.598*cos(i*pi/48),floor+2.292+.598*sin(i*pi/48)) for i in range(49)]
        qq=[(.802*cos(i*pi/48),floor+2.292+.802*sin(i*pi/48)) for i in range(49)]
        strip(pp,qq,-.154,-.154,cream);strip(qq,pp,.154,.154,iv)
        strip(pp,pp,-.154,.154,ash);strip(qq,qq,.154,-.154,iv)
        for i in range(13):
            a=(i+.5)*pi/13
            blossom(.706*cos(a),-.167,floor+2.292+.706*sin(a),.064,petal)
finish('Pierced marble  |  scrolling foliage and carved kalashas')

def cenotaph(z,lower=False):
    start()
    for w,d,t,h,m in [(2.08,3.38,0,.088,ash),(1.97,3.27,.088,.125,iv),(1.807,3.09,.213,.122,cream),(1.66,2.95,.335,.1,iv),(.978,2.21,.435,.123,ash),(.878,2.099,.558,.367,iv),(.98,2.22,.925,.089,cream),(.894,2.13,1.014,.058,iv),(.795,2.014,1.072,.054,cream)]:
        box(0,0,z+t,w,d,h,m)
    for j in range(4):
        frame(0,0,j*pi/2)
        w=.861 if not j%2 else 2.082
        d=1.053 if not j%2 else .443
        border(0,-d-.005,z+.575,w-.035,.331,.012,ink,.007)
        for k in range(4 if not j%2 else 10):
            u=-w/2+(k+.5)*w/(4 if not j%2 else 10)
            bouquet(u,-d-.011,z+.606,.234)
    frame()
    for s in (-1,1):
        for i in range(-8,9):
            tile_star(.354*s,i*.115,z+1.128,.041,petal if i%2 else lapis)
        for i in range(-9,10):
            tile_star(s*.702,i*.146,z+.439,.063,malachite if i%2 else petal)
        for i in range(-4,5):tile_star(i*.15,s*1.334,z+.439,.061,malachite)
    box(0,0,z+1.128,.326,.476,.023,iv)
    tile_star(0,0,z+1.153,.128,lapis)
    pavement(0,0,z+1.155,.054,ochre)
    return finish('Mumtaz Mahal  |  '+('lower tomb' if lower else 'single upper cenotaph'),.007)

cenotaph(floor+.021)
start()
for i in range(32):
    a=TAU*i/32
    for z,r in [(floor+3.94,.53),(floor+4.32,.71)]:
        cyl(cos(a)*r,sin(a)*r,z,.018,.356,brass,8)
cyl(0,0,12.64,.023,17.865,brass,12)
lathe(0,0,floor+3.45,[(.019,0),(.079,.226),(.269,.345),(.434,.384),(.567,.513),(.486,.591)],brass,48)
lathe(0,0,floor+4.02,[(.501,0),(.662,.301),(.67,.58),(.448,.781)],amber,48)
for z,r in [(3.98,.542),(4.32,.734),(4.67,.757),(4.79,.581)]:cyl(0,0,floor+z,r,.065,brass,48)
for i in range(8):
    a=i*pi/4
    twig((.52*cos(a),.52*sin(a),floor+4.83),(0,0,floor+5.73),.023,brass)
finish('Suspended oil lamp  |  interpretive furnishing')
light('Amber lamp',(0,0,10.92),185,(1,.578,.32),.52,kind='POINT')
light('Light reflected from the drum',(0,0,22.9),1730,(1,.851,.688),7,(0,0,9))
light('Cupola bounce',(0,0,18.42),2160,(1,.813,.618),6,(0,0,31))
for j in range(8):
    a=j*pi/4
    r=11.5
    light('Daylight through the high screens',(-r*sin(a),r*cos(a),21.52),1530,(.823,.892,1),3.3,(0,0,11))
    if j%2==0 and j!=4:
        light('Filtered daylight',(-r*sin(a),r*cos(a),11.71),1020,(1,.864,.668),3.2,(0,0,8.7))
for y in [-15.55,-22.72]:
    light('Vestibule  |  warm bounce',(0,y,14.41),732,(1,.81,.61),4,(0,y,7.1))
for o in coll.objects:
    if o.type=='LIGHT' and ('Daylight' in o.name or 'Filtered' in o.name or 'drum' in o.name):
        o.data.energy*=.34 if o.location.x<1 else .92
start()
for sign in (-1,1):
    frame(5.41*sign,-19.84,-pi/2*sign)
    for k in range(-3,4):
        x=k*1.494
        border(x,-.036,7.45,1.42,1.78,.039,ink,.032)
        border(x,-.057,7.55,1.23,1.59,.028,ochre,.022)
        bouquet(x,-.089,7.69,1.186)
        archband(x,-.044,9.54,1.31,4.13,.052,ash)
        vine(x,-.075,12.1,.419)
    for z,m in [(7.427,ash),(9.33,cream),(9.45,ink)]:box(0,-.043,z,11.63,.127,.063,m)
    frame(2.691*sign,-24.68,-pi/2*sign)
    for p in range(4):
        border(0,-.038,7.69+1.155*p,2.045,.951,.038,brass,.029)
        for q in [-1,1]:
            rosette(q*.519,-.068,8.161+p*1.155,.242,brass,wood)
    orb(.706,-.117,8.54,.094,.091,brass,14)
finish('Inlaid vestibule  |  vase panels and bronze bosses')

world_group('17   |   Lower tomb  •  marble vault')
box(0,.5,.638,12.54,15.42,.205,floorstone)
for s in [-1,1]:
    box(6.2*s,.5,.64,.43,15.4,5.74,iv)
    box(5.964*s,.5,.84,.113,15.33,.368,ash)
    box(5.998*s,.5,4.64,.286,15.31,.147,cream)
box(0,7.83,.64,12.36,.4,5.67,iv)
box(-5.53,-6.99,.64,1.36,.32,5.67,iv)
box(1.93,-6.99,.64,8.74,.32,5.67,iv)
box(-3.65,-6.99,3.72,2.52,.32,2.5,ash)
for j in range(20):
    a=pi*j/20;b=pi*(j+1)/20
    strip([(6.06*cos(a),4.67+sin(a)*1.4),(6.06*cos(b),4.67+sin(b)*1.4)],[(6.06*cos(a),4.67+sin(a)*1.4),(6.06*cos(b),4.67+sin(b)*1.4)],-7.15,7.97,iv,True)
for s in [-1,1]:
    box(1.5*s,0,.845,.046,4.64,.009,ink)
    box(0,2.32*s,.845,3.04,.046,.009,ink)
finish('Lower chamber  |  coved ceiling and marble lining')
cenotaph(.859,True)
for x in [-3,3]:light('Tomb chamber  |  oil light',(x,.1,3.62),183,(1,.672,.391),.83,kind='POINT')
for y,z in [(-10,2.82),(-15,4.18),(-19,6.14)]:light('Stair lamps',(-3.64,y,z),47,(1,.63,.38),.277,kind='POINT')
