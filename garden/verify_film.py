import cv2, numpy as np, subprocess as sp, json
from encode import films,O,D
import sys
cv2.setNumThreads(2)
for key in sys.argv[1:]:
    name,frames=films[key]
    movie=O/(name+'.mp4')
    v,a=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(movie)]))['streams']
    assert v['r_frame_rate']=='24/1' and int(v['nb_frames'])==len(frames)
    assert int(a['channels'])==2 and int(a['sample_rate'])==48000
    data=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(movie),'-map','0:a:0','-f','f32le','-']),np.float32)
    assert np.max(abs(data))<1 and np.mean(data**2)>.00002
    assert abs(len(data)/2-len(frames)*2000)<1025
    c=cv2.VideoCapture(str(movie));last=None;motion=[];contrast=[];watch=[]
    for i in range(1,len(frames)+1):
        ok,p=c.read();assert ok,i
        if key=='Trilogy' and i in (1,120,360,378,379,599,756,824,886):
            ref=cv2.imread(str(D/'tests'/('preview_%04d.png'%i)))
            assert ref.shape==p.shape
            watch.append(cv2.absdiff(p,ref).mean())
        small=cv2.resize(cv2.cvtColor(p,cv2.COLOR_BGR2GRAY),(480,270),interpolation=cv2.INTER_AREA)
        contrast.append(small.std())
        if last is not None:motion.append(cv2.absdiff(small,last).mean())
        last=small
    c.release()
    print(key,'frames',len(frames),'duration',a['duration'],'peak dB',round(20*np.log10(np.max(abs(data))),2),'minimum contrast',round(min(contrast),2),'movement min/max',round(min(motion),3),round(max(motion),3),'largest change at',2+np.argmax(motion))
    if key in ('River','Trilogy'):print('River extension to original',np.round(motion[116:123],3))
    if watch:print('Screening vs movie',np.round(watch,2),'garden transition',np.round(motion[595:602],2));assert max(watch)<6
    assert min(contrast)>18 and min(motion)>.01
    assert np.argmax(motion)+2=={'Trilogy':379,'Gate':20}.get(key,np.argmax(motion)+2)
