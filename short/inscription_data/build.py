"""Rebuild the native stone inlays using Python 3.11, Shapely 2.1, fontTools and uharfbuzz."""
from pathlib import Path
from functools import lru_cache
import sys,json
import numpy as np
import shapely as s
from shapely.affinity import translate
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D/'lib'))
import uharfbuzz as hb
tt=TTFont(D/'AmiriQuran.ttf')
font=hb.Font(hb.Face((D/'AmiriQuran.ttf').read_bytes()))
gs=tt.getGlyphSet()

class Pen(BasePen):
    def _moveTo(self,p):
        self.row=[p]
    def _lineTo(self,p):
        self.row.append(p)
    def _qCurveToOne(self,b,c):
        a=self.row[-1]
        for i in range(1,8):
            t=i/7
            self.row.append(tuple((1-t)**2*a[j]+2*(1-t)*t*b[j]+t*t*c[j] for j in (0,1)))
    def _closePath(self):
        if len(self.row)>2:
            self.shape=self.shape.symmetric_difference(s.Polygon(self.row).buffer(0))

@lru_cache(None)
def outline(idx):
    pen=Pen(gs)
    pen.shape=s.Polygon()
    gs[tt.getGlyphName(idx)].draw(pen)
    return pen.shape

def weight(glyphs):
    # Strengthen each connected stroke by no more than 1.35% em on each
    # side. Preserve at least 56% of every existing inter-stroke gap.
    parts=s.get_parts(s.union_all(glyphs))
    tree=s.STRtree(parts)
    result=[]
    for i,p in enumerate(parts):
        d=13.5
        for j in tree.query(p,predicate='dwithin',distance=62):
            if i!=j: d=min(d,.22*p.distance(parts[j]))
        if p.area<10000: d=min(d,8)
        while d>.5:
            q=p.buffer(d,quad_segs=3,join_style='mitre',mitre_limit=1.1)
            if q.geom_type=='Polygon' and len(q.interiors)==len(p.interiors) and all(
                s.Polygon(r).area>=.52*s.Polygon(t).area for r,t in zip(q.interiors,p.interiors)):
                break
            d*=.7
        else:
            q=p
        result.append(q)
    final=s.MultiPolygon(result)
    assert final.is_valid
    print('coverage multiplier',final.area/s.area(parts).sum())
    return final

def triangulate(shape):
    verts={}
    faces=[]
    tris=s.get_coordinates(s.constrained_delaunay_triangles(shape)).reshape((-1,4,2))[:,:3]
    for tri in tris:
        faces.append([verts.setdefault(p,len(verts)) for p in map(tuple,tri)])
    v,f=np.asarray(list(verts)),np.asarray(faces)
    ab,ac=tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]
    rev=ab[:,0]*ac[:,1]<ab[:,1]*ac[:,0]
    f[rev]=f[rev,::-1]
    return v,f

def mesh(text):
    buf=hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font,buf)
    shapes=[]
    x=0
    for g,p in zip(buf.glyph_infos,buf.glyph_positions):
        assert g.codepoint,ascii(text[g.cluster])
        shape=outline(g.codepoint)
        if not shape.is_empty:
            shapes.append(translate(shape,x+p.x_offset,p.y_offset))
        x+=p.x_advance
    v,f=triangulate(weight(shapes))
    print(len(v),np.ptp(v,axis=0))
    return ((v-v.min(0))/np.ptp(v,axis=0)).astype('f'),f.astype('i')

def bands(ch,n,second):
    vs=[v['text_uthmani'].strip() for v in json.loads((D/f'{ch}.json').read_text('utf8'))['verses'][:n]]
    basmala='بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ'
    a,b=vs[8].split(),vs[second-1].split()
    i,j=(2 if ch==81 else len(a)//2),len(b)//2
    panels=[' '.join([basmala]+vs[:8]+a[:i]),' '.join(a[i:]+vs[9:second-1]+b[:j]),' '.join(b[j:]+vs[second:])]
    assert ' '.join(' '.join(panels).split())==' '.join(' '.join([basmala]+vs).split())
    return panels

data={}
for i,t in enumerate(bands(36,21,14)+bands(81,29,20)):
    data[f'v{i}'],data[f'f{i}']=mesh(t)
np.savez_compressed(D/'stone.npz',**data)
