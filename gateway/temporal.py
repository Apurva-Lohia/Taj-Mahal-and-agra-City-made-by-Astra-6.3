"""Check localized temporal outliers in the garden. Review flagged images alongside the movie."""
import cv2, numpy as np
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
clip=D.parent/'outputs'/'Agra 02 - Through the Great Gate.mp4'
cam=cv2.VideoCapture(str(clip))
cam.set(cv2.CAP_PROP_POS_FRAMES,118)
cv2.setNumThreads(4)
Y,X=np.mgrid[:540,:960].astype('f')
uv=np.stack((X,Y),axis=2)
def fetch():
    ok,frame=cam.read()
    assert ok
    return cv2.resize(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY),(960,540),interpolation=cv2.INTER_AREA)
def align(src,other):
    vec=cv2.calcOpticalFlowFarneback(src,other,None,.5,3,13,2,5,1.15,0)
    return cv2.remap(other,vec+uv,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
a=fetch();b=fetch()
vals=[]
for i in range(120,240):
    c=fetch()
    diff=np.abs(b.astype('f')-.5*(align(b,a).astype('f')+align(b,c).astype('f')))
    foliage=np.hstack([diff[245:333,133:299],diff[245:333,667:827]])
    water=diff[378:464,442:519]
    dome=diff[174:253,443:518]
    vals.append([np.mean(q) for q in [foliage,water,dome,diff[3:-3,13:-13]]])
    a,b=b,c
cam.release()
vals=np.asarray(vals)
for v,name in zip(vals.T,['Cypress & orchard','Water','Marble and sky','Whole frame']):
    scale=np.percentile(v,[10,50,90,100])
    print(name,'motion-compensated errors, 8 bit',scale.round(2),'highest at',120+np.argmax(v))
    spikes=np.where(v[1:-1]>np.maximum(2,1.75*np.maximum(v[2:],v[:-2])))[0]+121
    print('Localized frame changes to review',spikes.tolist())
