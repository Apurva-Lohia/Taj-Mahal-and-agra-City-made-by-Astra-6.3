"""Prepare carvings and inscription stone with system Python & Shapely >=2.1.
Location of passages after M. D. Calabria, The Language of the Taj Mahal,
chapter 13, pp. 179–181. Uthmani text via api.quran.com/api/v4/quran/verses/uthmani.
"""
from pathlib import Path
import numpy as np
from math import *
here=Path(__file__).resolve().parent
src=here.parents[1]/'short'/'inscription_data'/'build.py'
context={'__file__':str(src)}
exec(src.read_text(encoding='utf8').split('data={}')[0],context)
mesh,triangulate,s,json=[context[x] for x in ('mesh','triangulate','s','json')]
def Q(ch,i):
    return json.loads((here/f'{ch}.json').read_text('utf8'))['verses'][i-1]['text_uthmani'].strip()
def cut(t,n):
    w=t.split()
    return ' '.join(w[:n]),' '.join(w[n:])
east,south1=cut(' '.join(Q(83,i) for i in range(22,29)),-4)
south2,west1=cut(Q(41,30),6)
west2,north=cut(' '.join(Q(2,286).split()[34:]),-2)
data={}
for i,t in enumerate([east,south1,south2,west1,west2,north,Q(59,22),Q(41,30),Q(40,7),Q(40,8)]):
    data[f'v{i}'], data[f'f{i}']=mesh(t)
np.savez_compressed(here/'verses.npz',**data)

def panel(crest=False):
    parts=[]
    def vine(ps,r):
        parts.append(s.LineString(ps).buffer(r,quad_segs=4))
    def leaf(x,y,a,length,width):
        pts=[]
        c,d=cos(a),sin(a)
        for j in range(30):
            t=tau*j/30
            u=(1-cos(t))*.5
            v=.5*width*sin(t)*(.25+1.23*u)
            pts.append((x+c*length*u-d*v,y+d*length*u+c*v))
        parts.append(s.Polygon(pts))
    def tulip(x,y,a,L):
        for j in range(-2,3):
            leaf(x,y,a+j*.465,L*(1-.12*abs(j)),.236*L)
    h=1.56
    if not crest:
        box=s.box(-.327,0,.327,h)
        parts.append(box.difference(box.buffer(-.012)))
        vine([(0,0),(0,h)],.009)
        for j in range(6):
            y=j*.26
            for side in [-1,1]:
                S=side
                vine([(S*.16*(1-cos(t)), y+.13*(1+sin(t))) for t in np.linspace(-pi*.5,pi*1.5,64)],.009)
                # Closed curling shoots from the central tendril
                for k in [-1,1]:
                    pts=[]
                    for t in np.linspace(0,1,46):
                        a=(1-t*1.22)*pi
                        r=.116*(1-.77*t)
                        pts.append((S*(.16+r*cos(a)), y+.13+k*(.046+r*.68*sin(a))))
                    pts[0]=(.016*S,y+.13+k*.055)
                    vine(pts,.0083)
                    tulip(*pts[-1],pi*.5*k,.043)
                    leaf(S*.018,y+.13+k*.049,k*.10 if S>0 else pi-k*.10,.066,.019)
                    leaf(S*.294,y+.13+k*.067,pi+k*.57 if S>0 else -k*.57,.061,.026)
                # Floral crossings and upright spurs
                tulip(S*.317,y+.13,pi if S>0 else 0,.079)
                tulip(S*.002,y+.13,0 if S>0 else pi,.057)
                for k in [-1,1]:
                    x=S*(.16+k*.156)
                    angle=pi if S*k>0 else 0
                    if j==0: tulip(x,y+.001,angle,.073)
                    tulip(x,y+.26,angle,.073)
        shape=s.union_all(parts).intersection(box)
    else:
        for side in (-1,1):
            pts=[]
            for t in np.linspace(0,1,45):
                a=pi-t*2.47*pi
                r=.067*(1-.81*t)
                pts.append((side*(.067+r*cos(a)),.069+r*sin(a)))
            vine(pts,.0095)
            leaf(*pts[-1],pi/2,.031,.027)
            leaf(0,.133,.66 if side>0 else pi-.66,.067,.022)
            leaf(side*.116,.0,pi*.5,.097,.034)
        vine([(0,0),(0,.182)],.012)
        tulip(0,.159,pi/2,.058)
        shape=s.union_all(parts)
    shape=shape.buffer(.0019,quad_segs=3).buffer(-.0019,quad_segs=3).simplify(.00032)
    if shape.geom_type!='Polygon':
        shape=max(shape.geoms,key=lambda p:p.area)
    if not crest:
        shape=s.Polygon(shape.exterior,[r for r in shape.interiors if s.Polygon(r).area>.0001])
    print('CARVE',len(shape.interiors),shape.bounds,shape.area)
    shape=s.orient_polygons(shape)
    v,f=triangulate(shape)
    ix={tuple(pt):i for i,pt in enumerate(v)}
    e=[(ix[a],ix[b]) for ring in [shape.exterior,*shape.interiors] for a,b in zip(ring.coords,ring.coords[1:])]
    return v,f,np.array(e)
v,f,e=panel()
a,b,c=panel(True)
np.savez_compressed(here/'pierced.npz',v=v,f=f,e=e,a=a,b=b,c=c)
