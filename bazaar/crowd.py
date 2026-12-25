"""Taj Ganj in the 1650s. Standalone cast and clothing rig.
Local +Y is forward. One world unit is one metre.
See portraits/CREDITS.md for historical basis and modern portrait sources.
"""
from pathlib import Path
import bpy
import random
from math import sin, cos, sqrt, pi, tau, exp, radians
from mathutils import Vector as V, Euler, Quaternion


def add_crowd():
    scene=bpy.context.scene
    coll=bpy.data.collections.new('Taj Ganj   /   The shopkeepers and the visitors')
    scene.collection.children.link(coll)
    portraits={}
    # Mesh-only, embedded-texture GLBs. Instance identical head meshes.
    current=bpy.context.view_layer.objects.active
    selected=tuple(bpy.context.selected_objects)
    for j in range(1,6):
        path=Path(__file__).resolve().parent/'portraits'/f'm{j}.glb'
        before=set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(path),import_pack_images=True)
        objects=set(bpy.data.objects)-before
        portrait=next(o for o in objects if o.type=='MESH')
        mesh=portraits[j]=portrait.data
        mesh.name='Taj Ganj | portrait '+str(j)
        for mat in mesh.materials:
            mat.name=mesh.name
            nt=mat.node_tree
            shader=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
            for name in ['Roughness','Metallic']:
                for link in list(shader.inputs[name].links):nt.links.remove(link)
            shader.inputs['Metallic'].default_value=0
            shader.inputs['Roughness'].default_value=.61
            shader.inputs['Subsurface Weight'].default_value=.055
            shader.inputs['Subsurface Scale'].default_value=.007
            if j in (2,3,4):
                # Keep hands and portraits in the same range of skin values.
                c=shader.inputs['Base Color']
                raw=c.links[0].from_socket
                m=nt.nodes.new('ShaderNodeMixRGB')
                m.blend_type='MULTIPLY'
                m.inputs[0].default_value=.69
                m.inputs[2].default_value=(.69,.525,.43,1)
                nt.links.new(raw,m.inputs[1])
                nt.links.new(m.outputs[0],c)
        for o in objects:bpy.data.objects.remove(o,do_unlink=True)
    for obj in selected:obj.select_set(True)
    bpy.context.view_layer.objects.active=current
    mats=[]
    def dye(name,hexcol,rough=.74,fabric=False):
        color=tuple(((int(hexcol[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])+(1,)
        mat=bpy.data.materials.new('Taj Ganj   /   '+name)
        mat.use_nodes=True;mat.diffuse_color=color
        tr=mat.node_tree
        bs=next(n for n in tr.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value=color
        bs.inputs['Roughness'].default_value=rough
        if fabric:
            bs.inputs['Sheen Weight'].default_value=.13
            bs.inputs['Sheen Roughness'].default_value=.774
            bs.inputs['Sheen Tint'].default_value=color
            coord=tr.nodes.new('ShaderNodeTexCoord');coord.location=(-768,312)
            tex=tr.nodes.new('ShaderNodeTexNoise');tex.location=(-531,312)
            tex.inputs['Scale'].default_value=31
            tex.inputs['Detail'].default_value=3
            ramp=tr.nodes.new('ShaderNodeValToRGB');ramp.location=(-292,355)
            for e,p,v in zip(ramp.color_ramp.elements,[.28,.72],[.84,1.073]):
                e.position=p;e.color=(*[v*c for c in color[:3]],1)
            tr.links.new(coord.outputs['Object'],tex.inputs['Vector'])
            tr.links.new(tex.outputs[0],ramp.inputs[0])
            tr.links.new(ramp.outputs[0],bs.inputs['Base Color'])
        mats.append(mat)
        return len(mats)-1
    skin=dye('Dawn · warm umber','8f5036',.57)
    skin2=dye('Dawn · toasted walnut','a36442',.57)
    face=dye('Dusky vermilion','603522')
    beard=dye('Black tea','261e1a')
    silver=dye('Grey moustache','817665')
    sole=dye('Oiled hide','452415',.52)
    shoe=dye('Embroidered leather','864328',.61)
    trim=dye('Gold couched thread','e0ae58',.4)
    ivory,linen,red,rust,saffron,teal,slate,indigo,soil,moss,plum,sage,rose=[
        dye(n,h,.78,True) for n,h in [
        ('Fine muslin','ece2c8'),('Handspun cotton','c9b28c'),
        ('Madder lake','9a3227'),('Silk · red ochre','a64a28'),
        ('Marigold','db9139'),('Malachite','33625b'),
        ('Faded indigo','47586c'),('Indigo ground','25364b'),
        ('Jute','886347'),('Olive','756c40'),
        ('Plum','692e3a'),('Sage','82917d'),('Hibiscus','ae6361')]]
    cane=dye('Cane','9e7042')
    reed=dye('Reed','bf9053')
    clay=dye('Earthenware','9c5738')
    leaf=dye('Cut stems','435530')
    wet=dye('Glazed water jar','426b69',.27)
    def empty(name,parent=None):
        ob=bpy.data.objects.new(name,None)
        coll.objects.link(ob)
        ob.empty_display_size=.087
        ob.parent=parent
        return ob
    def frame(o,path,v,f):
        setattr(o,path,v)
        o.keyframe_insert(data_path=path,frame=f)
    def pose(bar,a,b,f,length):
        u=b-a
        rot=V((0,0,1)).rotation_difference(u.normalized())
        if bar.rotation_mode!='QUATERNION':bar.rotation_mode='QUATERNION'
        if bar.rotation_quaternion.dot(rot)<0:rot.negate()
        frame(bar,'location',a,f)
        frame(bar,'rotation_quaternion',rot,f)
        bar.scale.z=u.length/length
        bar.keyframe_insert('scale',index=2,frame=f)
    def joint(a,b,pole,upper,lower):
        u=b-a
        l=max(.0001,u.length)
        d=u/l
        along=(upper*upper-lower*lower+l*l)/(2*l)
        side=(pole-d*pole.dot(d)).normalized()
        return a+d*along+side*sqrt(max(.000056,upper*upper-along*along))
    vs=[];fs=[];mi=[];smooth=[]
    def add(f,m,s=True):
        fs.append(f);mi.append(m);smooth.append(s)
    def band(rows,col,cap=True,rev=False):
        n=len(rows[0]);start=len(vs)
        for j,row in enumerate(rows):
            vs.extend(row)
            if not j:continue
            a=start+(j-1)*n
            c=col[j-1] if not isinstance(col,int) else col
            for i in range(n):
                k=(i+1)%n
                face=(a+i,a+k,a+k+n,a+i+n)
                add(face[::-1] if rev else face,c)
        if cap:
            c=col[0] if not isinstance(col,int) else col
            add(tuple(range(start+n-1,start-1,-1)),c,False)
            last=start+n*(len(rows)-1)
            add(tuple(range(last,last+n)),c if isinstance(col,int) else col[-1],False)
    def oval(p,r,m,euler=(0,0,0),n=12,lat=7):
        M=Euler(euler).to_matrix()
        band([[V(p)+M@V((r[0]*cos(a)*cos(t),r[1]*cos(a)*sin(t),r[2]*sin(a))) for t in [tau*i/n for i in range(n)]] for a in [-pi/2+.004+j*(pi-.008)/lat for j in range(lat+1)]],m,False)
    def rope(points,r,m,n=7):
        points=list(map(V,points))
        rows=[];b=None
        for j,p in enumerate(points):
            d=(points[min(j+1,len(points)-1)]-points[max(j-1,0)]).normalized()
            if b is None:b=d.orthogonal().normalized()
            u=d.cross(b).normalized()
            b=u.cross(d).normalized()
            R=r[j] if isinstance(r,(tuple,list)) else r
            rows.append([p+b*(R*cos(tau*i/n))+u*(R*sin(tau*i/n)) for i in range(n)])
        band(rows,m)
    def winding(p,r,h,m,tilt=0,depth=0,n=19):
        rope([(p[0]+r[0]*cos(t),p[1]+r[1]*sin(t),p[2]+tilt*cos(t)+depth*sin(t)) for t in [tau*i/n for i in range(n+1)]],h,m,6)
    def stack(profile,col,n=15,flute=0):
        rows=[]
        for row in profile:
            z,rx,ry,xx,yy=(*row,0,0)[:5]
            ring=[]
            for i in range(n):
                a=tau*i/n
                w=flute*(.57*sin(a*7-4*z)+.41*sin(a*11+5*z))
                ring.append((xx+(rx+w)*cos(a),yy+(ry+w)*sin(a),z+.45*w))
            rows.append(ring)
        band(rows,col)
    def commit(name,parent=None):
        md=bpy.data.meshes.new(name)
        md.from_pydata(vs,[],fs)
        palette=sorted(set(mi))
        for idx in palette:md.materials.append(mats[idx])
        ix={m:i for i,m in enumerate(palette)}
        md.polygons.foreach_set('material_index',[ix[m] for m in mi])
        md.polygons.foreach_set('use_smooth',smooth)
        md.update()
        ob=bpy.data.objects.new(name,md)
        coll.objects.link(ob)
        ob.parent=parent
        vs.clear();fs.clear();mi.clear();smooth.clear()
        return ob
    def mix(a,b,q):return a+(b-a)*q
    def easy(t):
        t=max(0,min(1,t))
        return t*t*(3-2*t)
    blush=dye('Sunlit cheek','ac6844',.57)
    eyelid=dye('Eyelid','8f5037',.57)
    iris=dye('Iris','211a16',.44)
    sclera=dye('Sclera','baa183',.47)
    faded=dye('Faded madder','84442c',.78,True)
    cotton=dye('Cotton selvedge','d4bf96',.81,True)
    linen2=dye('Oat cotton','a59372',.82,True)
    brass=dye('Burnished brass','bb8944',.38)
    mats[brass].node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.78
    def fibre(m,scale,amount,depth):
        tr=mats[m].node_tree
        bs=next(n for n in tr.nodes if n.type=='BSDF_PRINCIPLED')
        tex=tr.nodes.new('ShaderNodeTexNoise');tex.location=(-609,-209)
        tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=4.
        coord=tr.nodes.new('ShaderNodeTexCoord');coord.location=(-837,-223)
        bump=tr.nodes.new('ShaderNodeBump');bump.location=(-252,-206)
        bump.inputs['Distance'].default_value=depth
        bump.inputs['Strength'].default_value=amount
        tr.links.new(coord.outputs['Object'],tex.inputs[0])
        tr.links.new(tex.outputs[0],bump.inputs['Height'])
        tr.links.new(bump.outputs[0],bs.inputs['Normal'])
    for m in (skin,skin2):
        fibre(m,335,.13,.00037)
        bs=mats[m].node_tree.nodes.get('Principled BSDF')
        bs.inputs['Subsurface Weight'].default_value=.08
        bs.inputs['Subsurface Scale'].default_value=.006
    for m in (cotton,linen,ivory,teal,rose,saffron,indigo,rust,plum):fibre(m,143,.19,.0011)
    def stripgrid(rr,m):
        k=len(rr[0]);n=len(vs)
        for j,row in enumerate(rr):
            vs.extend(row)
            if not j:continue
            for i in range(k-1):
                a=n+(j-1)*k+i
                add((a,a+1,a+1+k,a+k),m(i,j) if callable(m) else m)
    def picking_hand(s,palm,base):
        # Local +Z points towards the fingertips. The thumb opposes the index.
        stack([(-.018,.025,.02),(.016,.032,.02),(.041,.043,.019),
               (.061,.044,.018),(.082,.038,.014)],palm,18,.001)
        for i in range(4):
            x=(i-1.5)*.019*s
            reach=(.127,.132,.12,.109)[i]
            rope([(x,0,.061),(x,.004,.09),(x*.88,.018,reach-.006),
                  (x*.71,.032,reach)],(.011,.0105,.009,.007),palm,9)
            oval((x*.71,.032,reach),(.007,.007,.007),palm,n=8,lat=4)
            oval((x*.77,.022,reach+.001),(.005,.007,.0025),cotton,n=7,lat=4)
        rope([(-s*.027,.008,.027),(-s*.052,.02,.051),(-s*.052,.034,.081),
              (-s*.028,.04,.111)],(.017,.014,.012,.009),palm,10)
        return commit('Finger joints and fingertips',base)
    def visitor(label,x,y,yaw,size,dress,shift=0,period=32,stride=1.13,mode='walk',near=False,manner=0):
        walking=mode=='walk'
        seller=mode in ('vendor','measure','draper')
        woman=manner==5
        jama,pagri,patka,legging,edging=dress
        tone=skin if manner in (1,2,4) else skin2
        base=empty(label)
        zbase=.008 if seller else -.004
        base.location=(x,y,zbase)
        base.rotation_euler.z=yaw
        base.scale=(size,)*3
        n=44 if near else 20
        l=21 if near else 11
        # Fitted torso and biased wrap. Cloth has slight gathering above the sash.
        stack([(-.052,.153,.122),(.038,.166,.128),(.095,.15,.115),
            (.17,.137,.108),(.208,.152,.125),(.232,.157,.125),
            (.26,.152,.117),(.359,.176,.121,0,.005),(.43,.184,.132,0,.007),
            (.48,.198,.112),(.522,.183,.086),(.557,.105,.071),(.56,.067,.065)],
            jama,n,.009 if near else .003)
        stack([(.488,.069,.071),(.552,.065,.06,0,.004),(.647,.058,.053,0,.025)],tone,l)
        stack([(.093,.154,.121),(.108,.157,.122),(.149,.146,.116),(.175,.151,.118),(.185,.152,.118)],patka,n,.003)
        if near:
            for k in range(5):
                winding((0,0,.103+.018*k),(.148-.002*k,.117-.001*k),.013,patka if k!=3 else edging,.019*sin(k),-.011)
            winding((0,0,.174),(.149,.115),.004,trim,.016,-.006)
            winding((0,0,.534),(.098,.078),.009,edging,0,-.022)
            rope([(-.05,.057,.545),(-.025,.108,.491),(.058,.126,.416),(.114,.086,.336),(.152,.039,.262),(.147,.022,.185)],.007,edging,7)
            # Trim at shoulder panel seams, visible from rear view.
            for side in [-1,1]:
                rope([(side*.071,-.056,.546),(side*.116,-.07,.508),(side*.166,-.061,.479),(side*.179,-.051,.423)],.004,edging,5)
        oval((-.126,.075,.139),(.058,.043,.045),patka,(0,-.16,.38),l,6)

        # Tucked collar around the base of the neck. A second edge on the
        # shoulder cloth follows the torso on the turn towards the customer.
        for j in range(4):
            winding((0,0,.531+j*.009),(.096-j*.004,.087-j*.003),
                    .012,edging if j==1 else patka,.01*sin(j),-.009,n=n)
        if near and not woman:
            rr=[]
            for j in range(30):
                t=j/29
                rr.append([(-.135+.011*k+.145*t+.009*sin(6*t+k*.83),
                            .055+.083*easy(t/.22)+.007*sin(1.47*k+.72*t)+.008*sin(3*t),
                            .534-.366*t+.011*cos(k*.30+2*t)) for k in range(10)])
            stripgrid(rr,lambda i,j:edging if i in [0,8] or j in [23,26] else patka)
        body=commit(label+'  •  wrapped jama',base)
        head=empty(label+'  •  gaze',body)
        head.location=(0,.012,.562)
        faceob=bpy.data.objects.new(label+'  •  portrait',portraits[manner])
        coll.objects.link(faceob)
        faceob.parent=head
        faceob.location=(0,.002,.083 if woman else .106)
        faceob.rotation_euler.z=pi
        proportion=[0,.157,.16,.152,.147,.181][manner]
        faceob.scale=(proportion*(.96+shift*.1),proportion,proportion)
        if woman:
            # Continuous odhni from crown to hip. Double selvedge follows the
            # free edge, with a shallow ripple towards the hem.
            rows=[]
            for r,ry,y0,z,gap in [(.005,.005,0,.283,-.16),(.048,.053,0,.28,-.15),
                    (.084,.082,.002,.256,-.28),(.096,.114,.005,.212,-.14),
                    (.104,.126,0,.154,.38),(.121,.141,0,.075,.71),
                    (.142,.151,0,.017,.84),(.201,.157,0,-.064,1.00),
                    (.221,.182,0,-.127,1.18),(.211,.212,0,-.261,1.34),
                    (.206,.224,0,-.415,1.24),(.206,.229,0,-.592,1.37),
                    (.217,.261,0,-.72,1.47),(.231,.273,0,-.753,1.49)]:
                row=[]
                for k in range(51):
                    t=pi/2+gap+(tau-2*gap)*k/50
                    q=.0055*cos(t*12-z*5)+.003*cos(t*17+z*6)
                    row.append(((r+q)*cos(t),y0+(ry+q)*sin(t),z+q))
                rows.append(row)
            stripgrid(rows,lambda i,j:trim if i in (0,2,47,49) or j in (12,13) else pagri)
            veil=commit(label+'  •  embroidered odhni',head)
            for s in (-1,1):
                oval((s*.071,.009,.059),(.008,.008,.013),brass)
                oval((s*.071,.009,.044),(.006,.006,.009),trim)
            commit(label+'  •  drop earrings',head)
        else:
            # Individually wound folds with a bias crossing at the forehead.
            factor=.88+shift*.17
            oval((0,-.008,.208),(.115*factor,.129*factor,.076),pagri,(.01,.05,0),n,10)
            for j in range(10 if near else 6):
                f=j if near else j*1.72
                th=(.023 if j<3 else -.027)*(.96-.038*f)
                winding((-.001*f,-.005,.169+.012*f),
                    ((.102-.00044*f*f)*factor,(.117-.00050*f*f)*factor),
                    .016 if near else .019,edging if j in (2,6) and manner in (2,4) else pagri,
                    th,.014*sin(f*.73),n=37 if near else 18)
                if near and j in (1,3,7):
                    winding((-.001*f,-.005,.174+.012*f),
                        ((.102-.00044*f*f)*factor+.015,(.117-.00050*f*f)*factor+.015),
                        .0015,trim if j==1 else edging,th,.014*sin(f*.73),n=41)
            oval((.045,-.119,.164),(.057,.043,.042),pagri,(.15,.32,.22),n=14)
            rr=[]
            for j in range(16):
                t=j/15
                rr.append([(.044-.049*t+.012*(k-4),-.149+.052*t+.009*cos(1.62*k+3*t),
                        .175-.189*t+.011*sin(k*.44+t)) for k in range(9)])
            stripgrid(rr,lambda i,j:edging if j in [13,15] or i in (0,7) else pagri)
            commit(label+'  •  wrapped pagri',head)
        limbs={}
        for s in (-1,1):
            # Legs have a gathered pajama over the ankle, tapered knee and low slippers.
            stack([(-.014,.048,.049),(.091,.054,.051),(.24,.061,.057),(.395,.059,.062),(.442,.056,.054)],legging,l,.003)
            thigh=commit(label+'  •  thigh',base)
            stack([(-.032,.05,.061),(.01,.064,.064),(.12,.064,.061),(.265,.043,.048),
                (.302,.039,.037),(.32,.046,.041),(.333,.036,.036),(.354,.042,.038),(.384,.034,.035),
                (.398,.042,.041),(.412,.031,.031),(.449,.03,.027)],legging,l,.004)
            if near:
                for j in range(6):
                    winding((0,0,.296+.019*j),(.043-.001*j,.043-.001*j),.006,
                            legging,.006*cos(2*j),.009*sin(1.4*j),n=19)
            calf=commit(label+'  •  churidar',base)
            stack([(-.078,.044,.132,0,.07),(-.064,.049,.135,0,.073),(-.027,.047,.121,0,.055),
                (-.007,.042,.064,0,-.005),(.025,.036,.046,0,-.013)], [sole,shoe,shoe,tone],l)
            if near:
                rope([(0,.131,-.046),(0,.176,-.047),(0,.21,-.046),(0,.228,-.023)],[.03,.029,.016,.005],shoe,9)
                winding((0,.003,-.011),(.045,.068),.004,trim,0,-.009,n=14)
            foot=commit(label+'  •  jutti',base)
            oval((0,0,.003),(.071,.079,.075),jama,n=l)
            stack([(-.005,.068,.073),(.071,.077,.082),(.163,.071,.066),(.216,.06,.063),(.252,.068,.063),(.296,.049,.05),(.323,.052,.051)],jama,l,.004)
            if near:
                for j in range(7):
                    winding((0,0,.184+.012*j),(.068-.001*j,.067-.001*j),.007,
                            jama,.013*cos(.8*j),.016*sin(.7*j),n=22)
                for j in range(4):
                    winding((0,0,.27+.008*j),(.059-.001*j,.061-.001*j),.009,
                            cotton if j==0 else jama,.008*cos(j),.014*sin(j*.24),n=22)
            arm=commit(label+'  •  sleeve',base)
            stack([(-.027,.049,.050),(.017,.057,.059),(.088,.054,.056),(.145,.045,.047),
                (.18,.042,.044),(.196,.046,.048),(.223,.039,.039),(.244,.041,.04),(.25,.032,.034),(.293,.029,.028)],
                [jama]*7+[edging,tone],l,.003)
            fore=commit(label+'  •  cuff',base)
            hand=picking_hand(s,tone,base)
            limbs[s]=(thigh,calf,foot,arm,fore,hand)
        def gait(ph,s):
            p=(ph+(0 if s==1 else .5))%1
            if not walking:
                return V((s*.118,.088*s,.078)),0
            # A world-space point of the sole remains stationary through stance.
            # First rotate down from the heel. Rise from the toe on push-off.
            u=(p-.6)/.40
            travel=stride*(.30-p+easy(u))
            pitch=radians(13)*(1-easy(p/.093)+easy((u-.72)/.28))
            pitch-=radians(35)*easy((p-.465)/.155)*(1-easy((u-.138)/.59))
            axis=V((0,-.058 if pitch>=0 else .192,-.078))
            pivot=axis-Euler((pitch,0,0)).to_matrix()@axis
            dz=.081*sin(pi*max(0,u))**2
            return pivot+V((s*(.090+.017*sin(pi*max(0,u))),travel,.078+dz)),pitch
        def pelvis(ph):
            if not walking:return V((.016,0,.871))
            return V((.029*cos(tau*(ph-.245)),0,.868-.019*cos(2*tau*(ph-.064))))
        def bones(ph,s):
            pos=pelvis(ph)
            spin=.047*cos(tau*ph) if walking else 0
            hip=pos+V((s*.089,s*spin*.14,0))
            ankle,pitch=gait(ph,s)
            knee=joint(hip,ankle,V((s*.10,1,.02)),.442,.425)
            return hip,knee,ankle,pitch
        # One continuous rippling garment from the sash to just below the knee.
        # Advance the weighted hem behind the leg swing. Calculate each pleat
        # from the local bent thigh/shin envelope so knees remain underneath.
        rows=13 if near else 7
        width=54 if near else 21
        hem=.128 if woman else (.45 if seller else .28+.108*shift)
        def drapery(ph):
            hip=pelvis(ph)
            out=[]
            legs={s:bones(ph-.023,s) for s in (-1,1)}
            for j in range(rows+1):
                u=j/rows
                z=mix(hip.z+.111,hem,u)
                centers=[]
                for s in (-1,1):
                    a,b,c,_=legs[s]
                    if z<b.z:a,b=b,c
                    v=max(0,min(1,(a.z-z)/max(.02,a.z-b.z)))
                    centers.append(a.lerp(b,v))
                row=[]
                for i in range(width):
                    theta=tau*i/width
                    c=cos(theta);q=sin(theta)
                    pulse=sin(tau*(ph-.136)-3*theta)*u**2
                    pleat=((.013*sin(theta*14+u*.58+pulse*.45)+.006*sin(theta*22-u*1.36)+.005*cos(theta*9+u*1.62))*(.495+.79*u)) if near else .009*sin(theta*9)
                    # Left-right interpolation avoids intersecting the knees when they cross.
                    blend=.5+.5*max(-1,min(1,1.52*c))
                    target=centers[0].lerp(centers[1],blend)
                    envelope=easy(u/.32)*.91
                    x=hip.x+(.143+(.191 if woman else .117)*(1-(1-u)**1.57)+pleat)*c
                    x+=u*.36*(target.x-hip.x-.085*c)+.019*u*pulse
                    y=(.106+(.19 if woman else .11)*(1-(1-u)**2)+pleat)*q+target.y*envelope
                    y-=.029*u*u
                    tail=max(0,-q)**4
                    y-=tail*u*u*(.036+.018*sin(tau*ph+theta))
                    zz=z+u*u*(.012*sin(theta*5+ph*tau)+.012*cos(3*theta+.32)+.015*pulse)+.003*pleat
                    row.append((x,y,zz))
                out.append(row)
            return out
        cycles=16 if near else 10
        # Absolute shape keys interpolate the sampled gait with a smooth seam.
        def keyed_cloth(ob,getcoords):
            ob.shape_key_add(name='Neutral folds')
            sk=ob.data.shape_keys
            sk.use_relative=False
            for i in range(-1,cycles+2):
                key=ob.shape_key_add(name='Drape %02d'%i,from_mix=False)
                key.interpolation='KEY_CATMULL_ROM'
                xyz=[c for p in getcoords(i/cycles) for c in p]
                key.data.foreach_set('co',xyz)
            # A cyclic linear time track prevents reversing through a full
            # garment cycle during sub-frame motion-blur samples at the seam.
            for u in [0.,1.]:
                sk.eval_time=20+10*cycles*u
                sk.keyframe_insert('eval_time',frame=985+period*(u-shift))
            for layer in sk.animation_data.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            for point in fc.keyframe_points:point.interpolation='LINEAR'
                            fc.modifiers.new('CYCLES')
        def skirt_coords(p):
            rings=drapery(p)
            return [v for r in rings for v in r]+[v for r in trim_rows(rings) for v in r]
        def trim_rows(r):
            if not near:return []
            out=[]
            for d in (.074,.173,.247,.305):
                out.append([(v[0]*1.004,v[1]*1.008,v[2]*(1-d)+w[2]*d) for v,w in zip(r[-1],r[-2])])
            # Above is not sufficient at oblique folds. Bias outward slightly.
            return [[(x*(1-d)+x2*1.013*d,y*(1-d)+y2*1.013*d,z) for (x,y,z),(x2,y2,z2) in zip(row,r[-2])] for row,d in zip(out,(.074,.173,.247,.305))]
        rings=drapery(shift)
        band(rings,legging if woman else jama,False,True)
        if near:band(trim_rows(rings),[edging,trim,edging],False)
        skirt=commit(label+'  •  pleated hem',base)
        if walking:keyed_cloth(skirt,skirt_coords)
        if near and not woman:
            def scarf_rows(ph):
                rows=[]
                center=pelvis(ph)
                for j in range(23):
                    t=j/22
                    z=center.z+.154-.437*t
                    sway=.023*sin(tau*(ph-.33*t))+.018*sin(2*tau*ph-2.4*t)
                    x=center.x-.13-.137*t**.66-.019*t*t
                    y=.088-.142*t-.116*t*t+sway*t
                    rows.append([(x-.014*cos(k*pi/4)-.023*sin(t*pi)+.009*sin(8*t+ph*tau),y+(.016*k-.04)*cos(t*.87),z+.004*sin(k*2+t)) for k in range(6)])
                return rows
            def cloth_strip(rr,material):
                k=len(rr[0]);n=len(vs)
                for j,row in enumerate(rr):
                    vs.extend(row)
                    if not j:continue
                    for i in range(k-1):
                        a=n+(j-1)*k+i
                        add((a,a+1,a+1+k,a+k),material(i,j))
            cloth_strip(scarf_rows(shift),lambda i,j:trim if j in [19,21] or i in [0,4] else patka)
            sash=commit(label+'  •  flying patka',base)
            keyed_cloth(sash,lambda phase:[v for row in scarf_rows(phase) for v in row])
            def shawl_rows(ph):
                p=pelvis(ph)
                raw=[]
                side=1 if manner==1 else -1
                for j in range(25):
                    t=j/24
                    wave=sin(tau*ph+2*t)
                    wind=sin(tau*ph-5*t+.4)
                    x=side*(.12-.107*t+.044*sin(4*t)+.016*wind*t*t)
                    y=-.05-.132*easy(4*t)-.126*t**3+.032*t*t*wave
                    z=.524-(.745 if manner==1 else .609)*t
                    rr=[]
                    for k in range(10):
                        u=k/9
                        droop=.018*sin(4*u+2*t)+.018*sin(tau*ph+u)*t**2
                        rr.append((x+(.147+.067*t)*(u-.5),y+.011*sin(5*pi*u+2*t),z+droop))
                    raw.append(rr)
                return raw
            cloth_strip(shawl_rows(shift),lambda i,j:edging if j in [21,23] or i in [0,8] else (patka if manner==1 else ivory))
            shawl=commit(label+'  •  light cotton shawl',body)
            keyed_cloth(shawl,lambda phase:[v for row in shawl_rows(phase) for v in row])
        def pulse(t,on,off,rise=.89,fall=.74):
            return easy((t-on)/rise)*(1-easy((t-off)/fall))
        def display(t):
            lift=pulse(t,.6,4.35,1.61,1.34)
            return (V((0,.405+.064*lift,1.289+.129*lift+.008*sin(t*3))),
                    .19+.045*lift,.034*sin(2*t+.3))
        if mode=='draper':
            def sample(t):
                p,r,yaw2=display(t)
                rr=[]
                for j in range(41):
                    u=j/40
                    row=[]
                    for i in range(61):
                        k=i/30-1
                        droop=.032*(1-k*k)
                        wav=.004*cos(k*19+u*.78)+.013*sin(k*11+u*1.42+.2*sin(t))+.008*sin(k*27+u*1.07)
                        row.append((k*(r+.008+.016*u)+.009*u*sin(4*t-5*u),
                                    p.y+.099+.021*sin(pi*min(1,u*12))+.044*u+wav+.008*sin(u*5+t*4)*u,
                                    p.z+.038-.209*u-droop+yaw2*k+.007*sin(k*21)*u))
                    rr.append(row)
                return rr
            def print_design(i,j):
                if i in (1,2,57,58) or j in (34,36,39):return trim
                if i in (0,4,55,59) or j in (33,35,37,38,40):return red
                u=i%8-4;v=j%10-5
                if abs(u)+abs(v)==2:return cotton
                if abs(u)+abs(v)<2:return rust
                return indigo
            stripgrid(sample(0),print_design)
            swatch=commit('Strip of printed cotton  •  selvedge and small rosettes',base)
            swatch.shape_key_add(name='Rest')
            sk=swatch.data.shape_keys
            sk.use_relative=False
            for f in range(978,1208,6):
                key=swatch.shape_key_add(name='Hand loom %04d'%f,from_mix=False)
                key.interpolation='KEY_CATMULL_ROM'
                key.data.foreach_set('co',[v for row in sample((f-985)/24) for p in row for v in p])
                sk.eval_time=key.frame
                sk.keyframe_insert('eval_time',frame=f)
        if mode=='measure':
            stack([(z,r,r) for z,r in [(0,.038),(.008,.046),(.019,.049),(.027,.067),
                (.051,.078),(.079,.082),(.086,.086),(.091,.085),(.089,.079),(.079,.078),(.065,.071)]],brass,48)
            for z,r in [(.013,.049),(.058,.081),(.064,.082),(.084,.087)]:
                winding((0,0,z),(r,r),.0018,brass,n=53)
            stack([(.071,.077,.077),(.088,.063,.063),(.106,.034,.034),(.117,.008,.009)],saffron,42,.003)
            bowl=commit('A small brass measure of turmeric',limbs[1][5])
            # +Y of the hand faces up when the fingers present the measure.
            bowl.location=(0,.036,.079)
            bowl.rotation_euler=(-pi/2,0,0)
        if mode=='bag':
            stack([(-.232,.077,.12),(-.219,.087,.149),(-.186,.098,.178),(-.133,.091,.162),
                   (-.079,.072,.138),(-.043,.052,.102),(-.012,.035,.039)],moss,31,.009)
            for j in range(4):winding((0,0,-.022+j*.005),(.039,.046),.004,reed,n=22)
            rope([(-.024,0,-.024),(-.037,-.023,.053),(-.012,.005,.068),(.027,.032,.061),
                   (.034,0,-.024)],.007,reed)
            bag=commit('A parcel in a tied cloth',base)
        # Gestures run independently of the legs. IK maintains elbow bend
        # and the reach of the palm without scaling either forearm laterally.
        for f in range(981,1207,2 if near or walking else 5):
            t=(f-985)/24
            ph=(shift+(f-985)/period)%1
            phase=tau*shift
            w=phase+t
            breath=sin(1.85*t+phase)
            speak=pulse(t,.61+shift,3.14+shift)+pulse(t,5.27+shift,7.42+shift)
            show=pulse(t,4.35,7.88,1.85,.86)
            step=cos(tau*ph)
            pos=pelvis(ph)
            if walking:
                lean=-.072+.011*sin(2*tau*ph)
                turn=.104*step
                roll=.022*sin(tau*ph)
                view=.167*sin(1.2*w)+.25*speak
                downward=-.049+.016*sin(2*tau*ph)
            else:
                forward=.16 if seller else .099
                lean=-forward-.04*speak+.027*breath
                turn=.115*sin(1.12*w)
                roll=.035*cos(w)
                view=.22*sin(1.2*w)+.1*sin(2.07*w)
                downward=-.29+.23*speak+.049*sin(3.16*w)
                if mode=='measure':
                    lean=-.137-.072*show+.019*breath
                    turn=.13-.197*show+.053*cos(t*2.75)
                    view=.129-.452*show+.077*sin(t*2.3)
                    downward=-.405+.301*show+.066*sin(t*4.5)
                if mode=='draper':
                    raise_eyes=pulse(t,1.26,3.91)
                    view=.305*raise_eyes-.106+.081*sin(2*w)
                    downward=-.288+.247*raise_eyes+.054*cos(t*4.1)
                if woman:view*=.42
            R=Euler((lean,roll,turn))
            frame(body,'location',pos,f)
            frame(body,'rotation_euler',R,f)
            frame(body,'scale',(1+.002*breath,1+.013*breath,1+.004*breath),f)
            nod=.04*sin(5.11*t+phase)*speak
            frame(head,'rotation_euler',(downward-.72*lean+nod,-.60*roll,view-.58*turn),f)
            for s in (-1,1):
                thigh,calf,foot,arm,fore,hand=limbs[s]
                hip,knee,ankle,pitch=bones(ph,s)
                if walking or f==981:
                    pose(thigh,hip,knee,f,.442)
                    pose(calf,knee,ankle,f,.425)
                    frame(foot,'location',ankle,f)
                    frame(foot,'rotation_euler',(pitch,0,-.057*s),f)
                a=pos+R.to_matrix()@V((s*.176,.001,.466))
                handrot=None
                if walking:
                    wrist=a+V((s*.089,.069-.196*s*step,-.549+.038*abs(step)))
                elif mode=='draper':
                    p,r,dy=display(t)
                    wrist=p+V((s*r,0,s*dy))
                    handrot=Euler((pi/2+.082,.067*s,pi+.052*s))
                elif mode=='measure' and s==1:
                    wrist=V((.127+.085*show+.027*sin(1.92*t),.337+.214*show,
                              1.229+.092*show+.018*breath))
                    handrot=Euler((pi/2+.026*breath,.044*sin(2.1*t),pi+.122*show))
                elif seller:
                    wrist=V((s*(.163+.039*sin(1.73*w)),.275+.059*sin(1.2*w),
                             (1.212+.121*speak+.038*sin(2.49*w)) / size))
                    handrot=Euler((-1.67-.14*sin(w),s*.115,.22*s+.12*sin(3*w)))
                elif mode=='bag' and s==1:
                    wrist=V((.284,.093+.022*sin(w),.846+.014*breath))
                elif s==(1 if manner%2==1 else -1):
                    wrist=V((s*(.168+.072*sin(w*1.3)),.257+.146*speak,1.08+.139*speak+.027*breath))
                    handrot=Euler((pi/2+.17*breath,.057*s,pi+.28*s))
                else:
                    wrist=V((s*.289,.078+.031*sin(w),.838+.021*breath))
                delta=wrist-a
                if delta.length>.586:wrist=a+delta.normalized()*.586
                elbow=joint(a,wrist,V((s*.47,-.64,-1)),.307,.286)
                pose(arm,a,elbow,f,.307)
                pose(fore,elbow,wrist,f,.286)
                if handrot is None:
                    handrot=Euler((-pi+.137+.41*(wrist.y-a.y),.073*s,s*1.33))
                frame(hand,'location',wrist,f)
                frame(hand,'rotation_euler',handrot,f)
                if mode=='bag' and s==1:
                    frame(bag,'location',wrist+V((.014,.004,-.146)),f)
                    frame(bag,'rotation_euler',(.063*sin(w*2),.043*sin(w*3),-.081),f)
        if walking:
            for f in [977,1209]:
                d=(f-985)/period*stride*size
                frame(base,'location',(x-sin(yaw)*d,y+cos(yaw)*d,zbase),f)
            for layer in base.animation_data.action.layers:
                for st in layer.strips:
                    for bag in st.channelbags:
                        for fc in bag.fcurves:
                            for pt in fc.keyframe_points:pt.interpolation='LINEAR'
        return base

    # The merchant's foreground hand carries the item being shown. Customers
    # stand a little farther up the street, keeping the counter legible.
    visitor('01 • Measuring turmeric',3.87,10,pi/2+.21,1.004,
        (cotton,rust,teal,slate,saffron),.54,119,mode='measure',near=True,manner=1)
    visitor('02 • Printed muslin',-3.87,10,-pi/2-.117,.975,
        (teal,cotton,faded,linen,saffron),.27,108,mode='draper',near=True,manner=3)
    visitor('03 • Asking the price',2.176,10.88,-pi/2-.423,.932,
        (moss,red,teal,plum,saffron),.73,117,mode='shopper',near=True,manner=5)
    visitor('04 • Choosing cloth',-2.158,10.74,pi/2+.378,.973,
        (linen2,indigo,sage,cotton,rust),.131,136,mode='bag',near=True,manner=4)
    visitor('05 • A linen parcel',-2.12,5.95,pi/2+.37,.946,
        (rust,linen,indigo,ivory,cotton),.35,132,mode='bag',near=True,manner=2)
    visitor('06 • Browsing',2.16,4.65,-pi/2+.17,.956,
        (slate,saffron,linen,ivory,cotton),.36,161,mode='shopper',near=True,manner=3)
    palette=[(slate,ivory,rust,cotton,linen),(moss,saffron,linen,ivory,red),
        (indigo,linen,sage,linen,rose),(linen,teal,faded,ivory,indigo),
        (ivory,plum,soil,sage,cotton),(soil,linen,red,sage,linen),
        (rust,linen,slate,ivory,rose),(sage,linen,rust,indigo,cotton),
        (plum,cotton,slate,linen2,sage),(ivory,linen2,soil,sage,saffron)]
    rng=random.Random(15621)
    for s in [-1,1]:
        for y in (0,5,15,20,25,30,35,40):
            if (s,y) in [(1,20),(-1,35)]:continue
            visitor(f'Bay {y} • merchant {s:+d}',s*3.87,y+s*.166,s*(pi/2+.089),
                rng.uniform(.948,1.038),rng.choice(palette),rng.random(),rng.randrange(103,175),
                mode='vendor',near=0<y<=15,manner=rng.randint(1,4))
    for i,(x,y,kind) in enumerate([
            (-2.14,14.2,1),(-2.18,15.91,3),(2.155,15.58,4),
            (2.166,16.35,1),(-2.125,20.95,5),(2.15,25.94,3),(-2.21,24.64,2),
            (-2.113,29.62,1),(2.16,31.15,5),(2.16,34.38,2),(-2.1,38.82,4),
            (-2.14,39.87,3),(2.12,40.93,5)]):
        dress=(plum,rose,linen,rust,cotton) if kind==5 else rng.choice(palette)
        visitor(f'Customer • {i+1}',x,y,-pi/2*(1 if x>0 else -1)+rng.uniform(-.49,.49),
                rng.uniform(.907,.954) if kind==5 else rng.uniform(.948,1.034),
                dress,rng.random(),rng.randrange(114,171),mode='shopper',near=y<16,manner=kind)
    for i,(x,y,facing,speed,kind) in enumerate([
            (1.55,13.37,0,1.14,2),(-1.56,16.85,0,.98,1),
            (1.55,18.04,0,.995,4),(-1.56,22.12,0,1.06,3),
            (1.55,36.26,pi,1.115,2),(-1.56,40.16,pi,1.08,1),
            (1.55,42.77,pi,1.08,1),(-1.56,43.7,pi,.95,3)]):
        visitor(f'On the road • {i+1}',x,y,facing,rng.uniform(.937,1.025),
                rng.choice(palette),rng.random(),rng.randint(31,36),speed,'walk',y<19,kind)
    return coll
