from pathlib import Path
import wave,subprocess as sp,sys,json
import cv2,numpy as np
D=Path(__file__).resolve().parent
O=D.parent/'outputs'/'Agra 1653'
O.mkdir(exist_ok=True)
sys.path.insert(0,str(D.parent/'garden'))
from encode import finish,grade
def seq(folder,a,b):
    return [D/folder/f'film_{i:04d}.png' for i in range(a,b+1)]
frames=seq('river',180,299)+seq('gate',65,256)+seq('portal_frames',313,480)
assert len(frames)==480
clips={'River':('01 - The Yamuna',0,120),'Gate':('02 - The Great Gate',120,264),'Arch':('03 - The Marble Archway',264,480),'Film':('Agra 1653 - The Threshold',0,480)}
def export(k):
    title,a,b=clips[k]
    source=frames[a:b]
    with wave.open(str(D/'Agra.wav'),'rb') as f:
        assert f.getnchannels()==2 and f.getframerate()==48000 and f.getnframes()==960000
    for p in source:
        with p.open('rb') as file:
            file.seek(-8,2)
            assert file.read(4)==b'IEND',p
    temp=D/(k+'.mp4')
    cmd=['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','24','-vcodec','png','-i','pipe:0','-ss',str(a/24),'-t',str((b-a)/24),'-i',str(D/'Agra.wav'),'-filter_threads','4','-vf',finish,'-c:v','libx264','-crf','12','-preset','veryfast','-threads','6','-g','24','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title='+title,str(temp)]
    proc=sp.Popen(cmd,stdin=sp.PIPE)
    for p in source:proc.stdin.write(p.read_bytes())
    proc.stdin.close()
    assert proc.wait()==0
    v,s=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(temp)]))['streams']
    assert int(v['nb_frames'])==b-a and v['r_frame_rate']=='24/1'
    assert abs(float(s['duration'])-(b-a)/24)<.002 and s['channels']==2
    movie=O/(title+'.mp4')
    temp.replace(movie)
    print(movie,b-a,s['duration'],flush=True)
    if k=='Film':
        cap=cv2.VideoCapture(str(movie))
        prev=None
        changes=[]
        for idx in range(1,481):
            ok,f=cap.read()
            assert ok and f.shape==(1080,1920,3),idx
            g=cv2.resize(f,(320,180),interpolation=cv2.INTER_AREA)
            assert g.std()>8
            if prev is not None:changes.append(cv2.absdiff(prev,g).mean())
            prev=g
        cap.release()
        print('Largest cuts',np.argsort(changes)[-6:]+2,'lowest movement',min(changes))
        assert min(changes)>.01
        for i,name in [(64,'River'),(152,'Gate'),(371,'Terrace'),(445,'Inlay')]:
            sp.run(['ffmpeg','-v','error','-y','-i',str(frames[i-1]),'-vf',grade+',format=rgb24','-frames:v','1','-update','1',str(O/(name+'.png'))],check=True)
for k in sys.argv[1:]:export(k)
