    # Fine joints in the arch lining. Polygon edges stay slightly recessed.
    frame()
    for y,dy,m,offset in [(.067,.034,pearl,.018),(.116,.014,ink,.017),(.237,.024,iv,.015),(.285,.013,pearl,.014),(.397,.036,red,.02),
                          (1.231,.049,red,.019),(1.249,.022,rose,.02),(2.202,.029,iv,.017),(2.284,.011,ink,.016),(2.311,.032,pearl,.017)]:
        e=bevel_path(q,-offset)
        strip(e,e,y+dy,y,m,True)
    # Flush diamond fillets repeated in the flat of the arch, slim enough to function as inlay.
    def lining(t,v,thickness=.018):
        i=min(len(q)-2,int(t));u=t-i
        a,b=q[i],q[i+1]
        dx,dz=b[0]-a[0],b[1]-a[1]
        length=hypot(dx,dz)
        return (a[0]+u*dx+thickness*dz/length,v,a[1]+u*dz-thickness*dx/length)
    for i in range(52):
        j=2*i
        for u in [0,2]:
            d=.062*u/2
            vs=[lining(j+.17+d,.183),lining(j+1,.131+d*.37),lining(j+1.83-d,.183),lining(j+1,.239-d*.37)]
            g.mesh(vs,[(0,1,2,3)],pearl if not u else S[0])
    for i in range(13):
        t=4+8*i
        for y in [.816,1.761]:
            ring=[];inner=[]
            for j in range(17):
                a=j*pi/8;r=.203 if j%2==0 else .133
                ring.append(lining(t+r*10.81*cos(a),y+r*sin(a),.025))
                inner.append(lining(t+r*8.68*cos(a),y+r*.807*sin(a),.025))
            g.mesh(ring+inner,[(j,j+1,j+18,j+17) for j in range(16)],ochre)
            center=[lining(t+.728*cos(j*pi/8),y+.066*sin(j*pi/8),.0245) for j in range(16)]
            g.mesh(center,[tuple(range(16))],rose)
    finish('06   |   Stone joints • inlaid bands beneath the arch')
