from pathlib import Path
import numpy as np
import subprocess
from scipy import signal

rate=48000
def decode(path):
    args=['ffmpeg','-v','error','-i',str(path),'-ac','2','-ar',str(rate),'-f','f32le','-']
    return np.frombuffer(subprocess.check_output(args),dtype='<f4').reshape(-1,2)
def db(x):return 20*np.log10(np.maximum(x,1.e-9))
def band(x,lo,hi,n=2):
    return signal.sosfilt(signal.butter(n,[lo,hi],fs=rate,output='sos',btype='bandpass'),x,axis=0)
if __name__=='__main__':
    for p in Path('.').glob('*.mp3'):
        if not p.stat().st_size:continue
        a=decode(p)
        print(p.name,round(len(a)/rate,3),round(db(a.std()),1),'dB RMS,',round(db(np.abs(a).max()),1),'peak')
        if p.stem not in ('ragamuffin','sgcardinal'):continue
        for low,high in [(90,760),(1500,6500)]:
            z=band(a.mean(axis=1),low,high)
            z=z[:len(z)//240*240].reshape(-1,240)
            rms=db(z.std(axis=1))
            locs=signal.find_peaks(rms,distance=60,prominence=9,height=np.percentile(rms,82))[0]
            print(low,high)
            print(' '.join('%0.3f/%d'%(x/200,rms[x]) for x in locs))
