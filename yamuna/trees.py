group('10   |   The orchard beyond the marble')
random.seed(76)
def leafmat(col):
    m=mat('Foliage   /   '+col,col,.65)
    g=Graph(m.node_tree);bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Specular IOR Level'].default_value=.22
    lt=g.N('BsdfTranslucent',srgb(col))
    g.wire(g.N('MixShader',.26,bs.outputs[0],lt),m.node_tree.nodes.get('Material Output').inputs[0])
    g.tidy()
    return m
leafm=[leafmat(c) for c in ['24392a','425237','61613a','606a32','7c783b','304829','48572b']]
def fruit_tree(k):
    start()
    rr=R(2.8,4.03)
    trunk=Vector((R(-.4,.4),R(-.3,.3),R(2,3)))
    twig((0,0,-.4),trunk,.36,wood)
    for j in range(12):
        a=j*2.399
        d=rr*sqrt((j+.35)/12)
        elbow=trunk+Vector((d*.42*cos(a),d*.42*sin(a),R(1.03,2.42)))
        tip=elbow+Vector((d*.64*cos(a),d*.64*sin(a),R(1.31,2.72)*sqrt(1-.071*j)))
        twig(trunk,elbow,.17,wood);twig(elbow,tip,.107,wood)
        for h in range(8):
            b=2.39*h+a;d1=R(.57,1.72)
            p=tip+Vector((d1*cos(b),d1*sin(b),R(.32,2.18)))
            twig(tip,p,.058,wood)
            clr=choice(leafm[:5]) if k%2==0 else choice(leafm[2:])
            for t0 in range(4):
                c=t0*2.40+b
                q=p+Vector((.66*cos(c),.66*sin(c),R(.02,.91)))
                twig(p,q,.026,wood)
                spray(*q,.53,.41,clr,41)
                spray(*q,.64,.54,choice(leafm),17)
    return finish('Mango & tamarind   /   '+str(k))
trees=[fruit_tree(i) for i in range(4)]
def place_tree(x,y,s):
    copy(choice(trees),x,y,-.4,R(0,tau),(s,s,s*R(.87,1.27)))
for sign in (-1,1):
    for j in range(17):
        place_tree(sign*R(49,98),R(-87,-62),R(.91,1.79))
    for j in range(31):
        place_tree(sign*R(29,182),R(-188,-99),R(1.16,2.38))
    for j in range(13):
        place_tree(sign*R(158,187),R(-86,42),R(1.2,1.86))
    for j in range(9):
        place_tree(sign*R(129,140),R(-66,-37),R(1.21,1.62))
    for j in range(7):
        place_tree(sign*R(65,91),R(-62,-46),R(.63,1.41))
    for xx,yy,sz in [(75,-106,2.65),(118,-169,2.94),(136,-167,2.37),(51,-141,2.32)]:
        place_tree(sign*(xx+R(-15,15)),yy,R(.8,1.09)*sz)
for o in trees:remove(o)
