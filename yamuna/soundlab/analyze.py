import subprocess, numpy as np
from scipy import signal as s
from pathlib import Path
from PIL import Image,ImageDraw
rate = 48000
def decode(file):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(file),'-f','f32le','-ar','48000','-ac','2','-']),dtype='<f4').reshape(-1,2)
def db(x):return 20*np.log10(x+1e-9)
if __name__=='__main__':
    for file in sorted(Path('.').glob('*.mp3')):
        a=decode(file)
        print(file.name,a.shape,'corr',np.corrcoef(a.T)[0,1])
        f,t,spec=s.stft(a.mean(axis=1),fs=rate,nperseg=2048,noverlap=1568)
        w=1650;h=312
        crop=np.geomspace(8000,55,h).astype(float)
        indices=np.searchsorted(f,crop)
        a1=np.abs(spec[indices])
        m=20*np.log10(1e-9+a1)
        hues=np.clip((m-m.max()+62)/62,0,1)
        col=np.stack([np.minimum(hues*2.,1),np.maximum(hues-.26,0)*1.35,.18+hues*.12],axis=-1)
        nseg=(int(len(a)/rate)+59)//60
        img=Image.new('RGB',(w,4*(h+21)*nseg))
        for i in range(4*nseg):
            x=Image.fromarray((col[:,i*1500:i*1500+1500,:]*255).astype('uint8'))
            v=(h+21)*i
            img.paste(x,(0,v))
            draw=ImageDraw.Draw(img)
            for j in range(15):
                draw.text((j*100,v+h+2),str(i*15+j))
            for k in (65,100,250,500,1000,2000,4000,7000):
                draw.text((1500,v+np.argmin(np.abs(crop-k))-7),str(k)+' Hz')
        img.save(file.stem+'.png')
