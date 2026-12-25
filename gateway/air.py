group('14    /    Pollen in the vault • grass paths')
random.seed(2675)
def dustmat(n,col,strength):
    m=mat('Dawn motes   /   '+n,col)
    n=m.node_tree.nodes['Principled BSDF']
    n.inputs['Emission Color'].default_value=srgb(col)
    n.inputs['Emission Strength'].default_value=strength
    return m
bright=dustmat('Gold','ffdd99',4.37)
faint=dustmat('Pale','ffe6c8',1.36)
for k in range(13):
    start()
    for j in range(24):
        x=choice([-1,1])*R(1.35,4.83)
        y=R(-349.1,-341.9)
        z=R(1.53,6.22)
        r0=R(.00073,.00262)
        add([(x+r0,y,z),(x-r0,y,z-r0*.4),(x,y,z+r0)],[(0,1,2)],choice([bright,faint,faint]))
    pollen=finish('Drift   /   dust in side light')
    pollen.visible_shadow=False
    phase=R(0,tau)
    for f in range(-4,252,7):
        t=f/24
        anim(pollen,'location',(-t*.105+.11*sin(1.7*t+phase),.14*cos(t+phase),.13*sin(1.6*t+phase)-.03*t),f)
# Sunken parterres with green understory and flowering shrubs behind the cypresses.
start()
for k in range(52):
    x=R(-2.25,2.25);y=R(-2.15,2.15)
    h=R(.28,1.22)
    for j in range(3):
        xx=x+R(-.28,.28);yy=y+R(-.28,.28)
        twig((x,y,-.02),(xx,yy,h*.72),.036,wood)
        spray(xx,yy,h*.71,.356,h*.42,choice(herb),116)
        if k%3:
            spray(xx,yy,h*.89,.34,h*.34,choice(herb[2:]),27)
        else:
            spray(xx,yy,h*.92,.32,h*.31,choice(colours[3]),4)
shrub=finish('Jasmine   /   undergrowth')
for side in (-1,1):
    for j in range(84):
        y=R(-328,-80)
        if abs(y+205)<15: continue
        x=choice([R(17.46,28.4),R(32,37),R(48,65)])
        sz=R(.68,1.56)
        copy(shrub,x*side,y,-.25,R(0,tau),(sz,sz,sz*R(.73,1.42)))
remove(shrub)
