from pathlib import Path
import sys, subprocess as sp, json, wave
import numpy as np,cv2
D=Path(__file__).resolve().parent
O=D.parent/'outputs'/'Inside Agra'
O.mkdir(exist_ok=True)
sys.path.insert(0,str(D.parent/'garden'))
from encode import finish,grade
old=O.parent/'Agra 1653'/'Agra 1653 - The Threshold.mp4'
clip=O/'04 - Inside the Taj Mahal.mp4'
movie=O/'Agra 1653 - Inside the Taj Mahal.mp4'
ff=['ffmpeg','-v','error','-y']
def run(*a):sp.run([*ff,*map(str,a)],check=True)
def probe(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
def path(i):return D/'frames'/f'film_{i:04d}.png'
for i in range(481,841):
    with path(i).open('rb') as f:
        f.seek(-8,2)
        assert f.read(4)==b'IEND',i
if 'verify' not in sys.argv:
    run('-framerate',24,'-start_number',481,'-i',D/'frames'/'film_%04d.png','-i',D/'Inside.wav','-filter_threads',4,'-vf',finish,'-c:v','libx264','-crf',12,'-preset','veryfast','-threads',6,'-g',24,'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',clip)
    print('Scene 4 encoded',flush=True)
    with (D/'cuts.txt').open('w',encoding='utf8') as f:
        for m in (old,clip):f.write("file '"+m.as_posix()+"'\n")
    run('-f','concat','-safe','0','-i',D/'cuts.txt','-i',D/'Full.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',movie)
    for i,t in [(636,'Octagon'),(710,'Sunburst'),(772,'Mumtaz'),(798,'Inlay'),(839,'Cenotaph')]:
        run('-i',path(i),'-vf',grade+',format=rgb24','-frames:v','1','-update','1',O/(t+'.png'))
cv2.setNumThreads(2)
for m,N in [(clip,360),(movie,840)]:
    v,a=probe(m)
    print(m,v['nb_frames'],v['duration'],v['r_frame_rate'],a['duration'],flush=True)
    assert int(v['nb_frames'])==N and v['r_frame_rate']=='24/1' and v['width']==1920 and v['height']==1080 and abs(float(a['duration'])-N/24)<.002
    audio=np.frombuffer(sp.check_output([*ff,'-i',str(m),'-map','0:a:0','-f','f32le','-']),np.float32)
    assert .01<np.max(abs(audio))<1 and a['channels']==2
cap=cv2.VideoCapture(str(movie))
diff=[];prev=None
for i in range(1,841):
    ok,f=cap.read()
    assert ok,i
    small=cv2.resize(f,(320,180),interpolation=cv2.INTER_AREA)
    assert small.std()>9,i
    if prev is not None:diff.append(cv2.absdiff(small,prev).mean())
    prev=small
print('Cuts',np.argsort(diff)[-12:]+2,'still frames',np.where(np.array(diff)<.01)[0]+2,'Seam',diff[479])
cap.release()
def hashes(p):
    return [i.split(',')[-1] for i in sp.check_output([*ff,'-i',str(p),'-map','0:v','-c:v','copy','-frames:v','480','-f','framemd5','-']).decode().splitlines() if not i.startswith('#')]
first,second=hashes(old),hashes(movie)
print('Compressed packet differences', [i+1 for i,(a,b) in enumerate(zip(first,second)) if a!=b])
def picture(p,n):
    return sp.check_output([*ff,'-threads','4','-i',str(p),'-map','0:v','-pix_fmt','yuv420p','-frames:v',str(n),'-f','hash','-hash','sha256','-'])
assert picture(old,480)==picture(movie,480)
print('Decoded picture for all original 480 frames verified')
