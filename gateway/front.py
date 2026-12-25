"""Garden-facing detail for the camera in the gate, after mausoleum.add_detail().
The original project's river-facing copy is unchanged. Twin plinth stairs are
partly covered, after E. Koch, The Complete Taj Mahal, figs. 210 and 215–216.
"""
import bpy,bmesh
from math import sin,cos,pi,tau
from mausoleum import Stonework,arch

def add_front():
    sc=bpy.context.scene
    c=bpy.data.collections.new('Garden approach   |   Takhtgah and south pishtaq')
    sc.collection.children.link(c)
    c['Scope']='Garden elevation. Two stair vaults, doors and ornament are interpreted, with geometric bands in place of writing.'
    g=Stonework(c)
    b,border,band,line,flower,done=g.box,g.border,g.band,g.line,g.flower,g.finish
    mats=bpy.data.materials
    ivory=mats['Makrana  |  warm white marble'];cream=mats['Carved marble highlights'];ash=mats['Marble  |  pale grey veining']
    shade=mats['Shadowed stone  |  soffits'];ink=mats['Inlay  |  black stone'];black=mats['Deep opening'];gold=mats['Gilt copper  |  finials']
    def first(prefix):return next(o for o in sc.objects if o.name.startswith(prefix))
    # Keep the existing marble shell, eliminating the exterior stair placeholders.
    def cut(o,core=False):
        bm=bmesh.new();bm.from_mesh(o.data)
        bm.verts.ensure_lookup_table()
        selected=set(bm.verts[:56]) if core else set()
        for v in bm.verts:
            x,y,z=v.co
            if (abs(x)<14.55 and y<-48.49) or (1.49<abs(x)<4.568 and y<-47.7999):selected.add(v)
        frontier=list(selected)
        while frontier:
            v=frontier.pop()
            for e in v.link_edges:
                u=e.other_vert(v)
                if u not in selected:
                    selected.add(u)
                    frontier.append(u)
        bmesh.ops.delete(bm,geom=list(selected),context='VERTS')
        bm.to_mesh(o.data);bm.free();o.data.update()
    cut(first('Takhtgah   |   trefoil'),True)
    cut(first('Takhtgah   |   coursed'))
    center=3.028;gap=2.26
    left=center-gap*.5;right=center+gap*.5
    y_start=-47.976;y_end=y_start+37*.314
    # Retain the platform's original skin and stepped edges outside the two cutouts.
    for d,z,h,mat in [(96.21,.1,.398,ash),(95.91,.49,.34,ivory),(95.64,.82,5.43,ivory),
                      (95.9,.825,.095,ash),(95.8,6.2,.172,ash),(96.22,6.37,.2,ivory),(96.37,6.57,.13,cream)]:
        for sign in [-1,1]:
            b(sign*(d*.5+right)/2,0,z,d*.5-right,d,h,mat)
        b(0,0,z,left*2,d,h,mat)
        for sign in [-1,1]:
            b(sign*center,(y_end+d*.5)*.5,z,gap,d*.5-y_end,h,mat)
            if z>=6.199:b(sign*center,(-43.103-d*.5)*.5,z,gap,d*.5-43.103,h,mat)
    for s in [-1,1]:
        x=center*s
        for j in range(37):
            y=y_start+(j+.5)*.314
            b(x,y,.1,gap,.314,(j+1)*6.6/37,ash if j<15 else ivory)
            b(x,y-.159,.073+(j+1)*6.6/37,gap,.045,.042,cream)
        # Through-arched tread head with a dark soffit and relief over each jamb.
        p=arch(x,.116,gap,5.448,trefoil=True)[1:-1]
        cap=[(u,6.203) for u,v in p]
        band(p,cap,-47.822,-47.822,ivory)
        band(cap,p,-43.101,-43.101,ash)
        band(p,p,-43.101,-47.822,shade,True)
        for a,t,ma in [(0,.141,shade),(.147,.088,cream),(.244,.037,ink)]:
            p=arch(x,.116,gap+2*a,5.448+a,trefoil=True)
            q=arch(x,.116,gap+2*(a+t),5.448+a+t,trefoil=True)
            band(p,q,-47.947,-47.947,ma)
        border(x,-47.938,.123,2.896,5.945,.071,shade,.067)
        for sign in [-1,1]:
            flower(x+1.02*sign,-47.95,5.571,.228,shade)
            flower(x+1.02*sign,-47.972,5.571,.134,cream)
            b(x+sign*(gap*.5+.111),-41.76,6.697,.219,10.906,.253,ash)
            b(x+sign*(gap*.5+.111),-41.76,6.946,.257,10.952,.063,cream)
    # Crisp shadow lines framing the blind plinth bays at extreme distance.
    for i in range(-14,15):
        if abs(i)==1:continue
        x=i*3.028
        p=arch(x,1.34,1.989,4.335,trefoil=True)
        q=arch(x,1.34,2.177,4.435,trefoil=True)
        band(p,q,-47.911,-47.911,shade)
        for k in [-1,1]:flower(x+k*.85,-47.906,5.216,.166,shade)
    for z,a,b_depth,w,ma in [(.432,.068,.16,96.26,shade),(6.291,.067,.222,96.243,shade),(6.566,.078,.172,96.371,cream)]:
        if z<1:
            for s in [-1,1]:b(s*(w*.5+right)/2,-48.136,z,w*.5-right,b_depth,a,ma)
            b(0,-48.136,z,left*2,b_depth,a,ma)
        else:b(0,-48.136,z,w,b_depth,a,ma)
    done('Takhtgah   |   vaulted steps from the garden')
    # The camera begins 330m away. Half-metre lintels and a real dark opening
    # keep the nested south jalis readable when the view slowly tightens.
    def screen(z,w,h,y,door=False):
        p=arch(0,z,w,h,24)
        q=arch(0,z,w+.335,h+.197,24)
        line(p[::-1],y,black)
        band(p,q,y-.033,y-.033,ash)
        band(q,arch(0,z,w+.641,h+.33,24),y-.041,y-.041,ink)
        band(arch(0,z,w+.657,h+.342,24),arch(0,z,w+.912,h+.486,24),y-.094,y-.094,cream)
        for i in range(-5,6):
            u=i*w/11
            H=h-.195-(abs(u)/(w*.5))**1.67*w*.54
            start=4.531 if door and abs(i)<=2 else 0
            b(u,y-.108,z+start,.073,.11,H-start,ash)
        for j in range(1,14):
            t=j*h/14
            W=w*(1-max(0,t/h-.552)*1.833)
            if door and t<4.53:
                for s in [-1,1]:b(s*(W/2+1.297)/2,y-.113,z+t,W/2-1.297,.115,.069,ash)
            else:b(0,y-.113,z+t,W,.113,.069,ash)
        if door:
            b(0,y-.209,z+4.38,w+.05,.13,.173,cream)
            for s in [-1,1]:
                b(1.336*s,y-.181,z,.151,.178,4.445,cream)
                b(1.181*s,y-.248,z,.124,.111,4.291,shade)
                for h in [.41,1.728,3.62]:b(1.148*s,y-.287,z+h,.143,.139,.135,gold)
            b(0,y-.239,z+4.261,2.533,.131,.105,gold)
            for i in range(-2,3):b(0,y-.448+i*.205,z+(i+2)*.067,3.187,.204,.074,ash)
    screen(7.31,5.277,8.88,-26.944,True)
    screen(18.883,4.865,6.229,-26.947)
    border(0,-27.114,7.42,8.237,11.013,.11,ink,.124)
    border(0,-27.12,7.395,7.768,10.88,.135,cream,.155)
    for s in [-1,1]:
        for z in [9.259,13.198,17.12]:
            flower(5.283*s,-27.118,z,.538,ink)
            flower(5.283*s,-27.132,z,.41,ivory)
        for u in [7.908,8.646]:b(u*s,-30.254,7.278,.13,.11,27.847,ink)
        b(8.311*s,-30.225,7.438,.346,.068,27.461,shade)
        for k in range(56):
            dx=8.318*s;z=7.76+k*.48
            flower(dx,-30.297,z,.221,ink)
            flower(dx,-30.303,z,.081,ivory)
    done('Pishtaq   |   pierced arch and the open central threshold')
    # Add a handful of distant visitors for scale when garden people are already built.
    proxies=[o for o in sc.objects if o.name.startswith('Along the walk') and o.type=='MESH']
    if proxies:
        for j,(x,y,a) in enumerate([(-6,-32.5,.571),(-5.113,-32.33,-1.011),(3.926,-35.55,1.03),(7.3,-38.2,.128),(-11.2,-45.6,1.77),(11.7,-43.38,-.761),(5.335,-43.88,-.82)]):
            obj=proxies[j%len(proxies)].copy();obj.parent=None;c.objects.link(obj)
            obj.name='Attendants in the distance   |   %02d'%(j+1)
            obj.location=x,y,6.71;obj.rotation_euler=(0,0,a);obj.scale=(1.,)*3
    return c
