def ox():
    # A single draught bullock and a timber goods cart.
    hide=mat('Dun hide','aa8361',grain=28)
    pale=mat('Zebu forehead','cfb598',grain=85)
    nose=mat('Muzzle','442d27',.47)
    eye=mat('Eyes','190e08',.18)
    horn=mat('Ivory horn','ba9874',grain=98)
    root=bpy.data.objects.new('Cotton convoy',None);col.objects.link(root)
    def loft(data,m,n=24):
        rings([(cos(tau*i/n)*w,y,z-sin(tau*i/n)*r) for y,z,w,r in data for i in range(n)],n,m)
    loft([(-.94,1.04,.10,.15),(-.84,1.05,.23,.32),(-.63,1.09,.314,.416),(-.3,1.04,.348,.388),(.03,1.01,.37,.398),(.37,1.05,.344,.36),(.61,1.14,.33,.337),(.79,1.13,.293,.26),(.89,1.16,.12,.19)],hide)
    oval(0,-.554,1.413,.222,.236,.154,hide)
    loft([(-1.335,1.18,.137,.159),(-1.17,1.152,.182,.235),(-.96,1.087,.213,.276),(-.72,1.07,.283,.342)],hide)
    loft([(-1.234,.99,.028,.035),(-1.08,.877,.047,.134),(-.887,.75,.066,.152),(-.74,.705,.063,.132),(-.62,.709,.048,.02)],pale)
    tube((0,.777,1.315),(.147,.975,.85),.03,hide,9,.017)
    tube((.147,.975,.85),(.114,.965,.515),.017,hide,9,.013)
    oval(.114,.96,.474,.042,.038,.112,nose)
    done('Bullock • yoke and shoulders',root)
    loft([(-.471,-.245,.082,.069),(-.414,-.204,.112,.104),(-.307,-.11,.109,.147),(-.166,.01,.154,.184),(-.038,.068,.173,.184),(.014,.062,.111,.138)],pale)
    oval(0,-.451,-.229,.125,.078,.073,nose)
    oval(0,-.373,-.3,.104,.084,.039,hide)
    for s in [-1,1]:
        oval(.081*s,-.509,-.223,.031,.018,.019,eye)
        oval(.133*s,-.192,.038,.045,.044,.047,hide)
        oval(.161*s,-.21,.038,.022,.024,.023,eye)
        oval(.171*s,-.224,.044,.006,.005,.005,pale)
        tube((s*.102,-.037,.078),(s*.284,-.017,.04),.037,hide,12,.066)
        tube((s*.284,-.017,.04),(s*.389,-.055,-.017),.066,hide,12,.007)
        oval(s*.266,-.065,.029,.087,.022,.043,nose)
        last=(s*.117,-.073,.179)
        for i in range(1,8):
            u=i/7;p=(s*(.117+.157*sin(1.76*u)),.011*u-.073,.179+.222*u**1.45)
            tube(last,p,.048*(1-(i-1)/7),horn if i<5 else nose,12,.048*(1-u)+.002);last=p
        tube((s*.12,-.345,-.09),(s*.185,.026,.11),.011,linen[0])
        tube((s*.116,-.354,-.117),(s*.113,-.296,-.242),.013,linen[0])
    tube((-.121,-.364,-.092),(.121,-.364,-.092),.013,linen[0])
    head=done('Bullock • brow, horn and red bridle',root)
    head.location=(0,-1.178,1.205)
    for s in [-1,1]:
        for j in [0,1]:
            y=.591 if j else -.61
            # The knee and hoof are skinned between successive keyframes.
            x=s*.218
            oval(x,y,.971,.15,.196,.31,hide)
            done('Haunch',root)
            tube((0,0,0),(0,0,1),.132,hide,14,.061)
            upper=done('Upper leg',root)
            tube((0,0,0),(0,0,1),.061,pale,14,.046)
            lower=done('Hock',root)
            oval(0,0,0,.073,.078,.087,pale)
            knee=done('Knee',root)
            oval(0,-.014,.084,.061,.079,.075,pale)
            for f in [-1,1]:oval(f*.033,-.049,.042,.037,.084,.044,nose)
            hoof=done('Cloven hoof',root)
            for i in range(981,1206,2):
                u=((i-985)/32+.25*j+.5*(s>0))%1
                a=V((x,y,.98))
                dy=.96*(u-.267) if u<.534 else .256-.512*(1-cos((u-.534)*pi/.466))/2
                h=.13*sin(pi*(u-.534)/.466)**1.7 if u>.534 else 0
                e=V((x,y+dy,.114+h))
                k=(a+e)/2+V((0,(.114 if j else -.048)+h*.56,-.024))
                for ob,p,q in [(upper,a,k),(lower,k,e)]:
                    ob.location=p;ob.rotation_mode='QUATERNION';ob.rotation_quaternion=(q-p).to_track_quat('Z','Y');ob.scale.z=(q-p).length
                    for prop in ('location','rotation_quaternion','scale'):ob.keyframe_insert(data_path=prop,frame=i)
                for ob,p in [(hoof,e-V((0,0,.114))),(knee,k)]:
                    ob.location=p;ob.keyframe_insert(data_path='location',frame=i)
    tube((-.62,-.89,1.344),(.62,-.89,1.344),.047,wood)
    for s in [-1,1]:
        tube((.35*s,-.89,1.34),(.314*s,-.88,.862),.025,reed)
        tube((.526*s,-.89,1.35),(.538*s,2.47,.667),.041,wood)
        tube((.214*s,-1.146,.986),(0,-1.02,.726),.015,linen[0])
        for j in range(3):oval(s*(.175-.043*j),-1.13+.03*j,.94-.061*j,.029,.028,.03,brass)
        for j in range(4):box(s*.56,2.22,.81+.117*j,.046,2.12,.063,wood)
        for j in [1.23,2.19,3.23]:box(s*.56,j,.937,.057,.065,.579,edge)
    tube((-.83,2.32,.59),(.83,2.32,.59),.077,wood)
    for j in range(9):box(-.5+.125*j,2.22,.703,.12,2.134,.102,wood)
    for j in range(3):
        for s in [-1,1]:
            x=s*.267;y=1.55+j*.667
            oval(x,y,1.036,.285,.346,.339,cord)
            tube((x,y,1.31),(x+.05,y,1.459),.067,cord,9,.115)
            tube((x,y,1.36),(x+.01,y,1.391),.075,edge)
    done('Freight • tied sacks and cart',root,bev=.003)
    for s in [-1,1]:
        for j in range(36):
            a=j*tau/36;b=(j+1)*tau/36
            for d,m,t in [(.55,wood,.041),(.587,tin,.012)]:
                tube((0,d*cos(a),d*sin(a)),(0,d*cos(b),d*sin(b)),t,m)
            if j%3==0:tube((0,0,0),(0,.55*cos(a),.55*sin(a)),.022,reed,8,.019)
        tube((-.125,0,0),(.125,0,0),.101,edge)
        tube((-.139,0,0),(.139,0,0),.057,tin)
        wheel=done('Rolling cart wheel',root);wheel.location=(.701*s,2.32,.599)
        for i in range(981,1207,4):
            wheel.rotation_euler.x=.03*(i-985)/.599
            wheel.keyframe_insert(data_path='rotation_euler',frame=i)
    for i in range(981,1207,3):
        root.location=(-.83,5.36-.03*(i-985),0)
        root.keyframe_insert(data_path='location',frame=i)
        head.rotation_euler=(.054*sin(i*tau/16),0,.067*sin(i*tau/49))
        head.keyframe_insert(data_path='rotation_euler',frame=i)
