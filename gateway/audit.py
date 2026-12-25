"""Continuity, frame dimensions, color and motion checks on the actual decoded film."""
from pathlib import Path
import sys
import cv2
import numpy as np
import subprocess
import json
D=Path(__file__).resolve().parent
cv2.setNumThreads(2)
video=D.parent/'outputs'/'Agra 02 - Through the Great Gate.mp4'
combined='both' in sys.argv
if combined:video=D.parent/'outputs'/'Agra - From the Yamuna to the Great Gate.mp4'
if 'test' in sys.argv:
    video=D/'tests'/'grade.mp4'
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(video)]))
pic=next(n for n in info['streams'] if n['codec_type']=='video')
snd=next(n for n in info['streams'] if n['codec_type']=='audio')
assert pic['width']==1920 and pic['height']==1080 and pic['r_frame_rate']=='24/1'
assert int(snd['sample_rate'])==48000 and snd['channels']==2
assert abs(float(snd['duration'])-float(pic['duration']))<.025
if 'test' not in sys.argv:
    count=479 if combined else 240
    assert abs(float(pic['duration'])-count/24)<.001 and int(pic['nb_frames'])==count
cam=cv2.VideoCapture(str(video))
signals=[];motion=[];pairs=[];last=None
n=0
while 1:
    ok,pix=cam.read()
    if not ok:break
    n+=1
    if n==(240 if combined else 1):
        first=cv2.VideoCapture(str(D.parent/'outputs'/'Yamuna - First Crossing.mp4'))
        first.set(cv2.CAP_PROP_POS_FRAMES,239)
        ok,prev=first.read()
        assert ok
        first.release()
        diff=cv2.absdiff(prev,pix)
        print('Original Scene 1 last frame vs shared frame, decoded mean error',diff.mean(), 'of 255')
        assert diff.mean()<3
    if 'test' not in sys.argv and not combined and n in [1,19,20,61,146,240]:
        view=cv2.imread(str(D/'tests'/('watch_%04d.png'%n)))
        if view is not None and (D/'tests'/('watch_%04d.png'%n)).stat().st_mtime>=video.stat().st_mtime:
            agreement=cv2.absdiff(pix,view).mean()
            print('Blender vs MP4, mean error',n,agreement)
            assert agreement<6
    gray=cv2.cvtColor(pix,cv2.COLOR_BGR2GRAY)
    small=cv2.resize(gray,(480,270),interpolation=cv2.INTER_AREA)
    mean,stdev=cv2.meanStdDev(small)
    signals.append([mean.item(),stdev.item(),np.mean(small[:40]),np.mean(small[-40:])])
    if last is not None:
        err=cv2.absdiff(last,small)
        motion.append([err.mean(),err[:160].mean(),err[-54:].mean()])
        kp=cv2.goodFeaturesToTrack(last[:159],160,.027,9)
        kp2,st,err=cv2.calcOpticalFlowPyrLK(last[:159],small[:159],kp,None)
        pts=kp2[st.ravel()==1]-kp[st.ravel()==1]
        pairs.append(np.percentile(np.linalg.norm(pts,axis=2),[25,50,75,97]))
    last=small
cam.release()
assert n==int(pic['nb_frames'])
sig=np.array(signals)
mo=np.asarray(motion)
flow=np.asarray(pairs)
print('Actual decoded frames',n)
print('Brightness, contrast, sky, water ranges',sig.min(0).round(3),sig.max(0).round(3))
print('Interframe MAD • whole shot, architecture, river',np.percentile(mo,[0,50,100],axis=0).round(3))
print('Feature shift Q25–Q97, quarter res',np.percentile(flow,[0,50,100],axis=0).round(3))
print('Review largest interframe movement at',np.argsort(mo[:,0])[-5:]+2)
assert sig[:,1].min()>19 and sig[:,0].min()>28,'black frame or exposure anomaly'
offset=239 if combined else 0
frames=np.arange(2,n+1)
rising=(frames>offset+20)&(frames<offset+65)
quiet=(frames!=offset+20)&~rising
assert mo[:,0].min()>.055,'duplicate'
assert mo[quiet,0].max()<22 and flow[quiet,1].max()<5,'discontinuity in camera motion'
assert np.abs(np.diff(sig[:,0]))[frames!=offset+20].max()<9,'abrupt exposure change'
if np.any(rising):
    print('Max median zoom vector per frame at quarter res',flow[rising,1].max())
    assert flow[rising,1].max()<12 and mo[rising,0].max()<34,'jump during the lens change'
raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(video),'-map','0:a:0','-f','f32le','-'])
audio=np.frombuffer(raw,np.float32).reshape(-1,2)
print('Audio duration',snd['duration'],'decoded samples',len(audio),'peak dBFS',20*np.log10(abs(audio).max()))
print('RMS',np.sqrt((audio**2).mean(axis=0)))
assert np.max(np.abs(audio))<1 and np.sqrt((audio**2).mean())>.009
print('Decoded picture and sound passed checks.')
