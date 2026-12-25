from pathlib import Path
import numpy as np,json
for p in sorted(Path(__file__).parent.glob('*.glb')):
 f=p.read_bytes()
 n=int.from_bytes(f[12:16],'little')
 g=json.loads(f[20:20+n])
 v=g['bufferViews'][0]
 xyz=np.frombuffer(f[28+n+v.get('byteOffset',0):],np.float32,g['accessors'][0]['count']*3).reshape(-1,3)
 print(p.name,xyz.min(0),xyz.max(0))
 for y in np.arange(.9,-1.,-.1):
    q=xyz[(xyz[:,1]<y+.05)&(xyz[:,1]>=y-.05)]
    if len(q):
       x,z=q[:,0],q[:,2]
       print('%5.2f  %+5.2f %+5.2f | %+5.2f %+5.2f | %+5.2f'%(y,x.min(),x.max(),z.min(),z.max(),x[z.argmax()]))
