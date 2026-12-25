"""Agra 1653, the upper chamber. CPU mix at 48 kHz, no pitch loops or music.
All outputs are in chamber, leaving previous edits as they were."""
from pathlib import Path
import os
import subprocess
import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d,uniform_filter1d
os.chdir(Path(__file__).resolve().parent)
home=Path('..')
gate=Path('../../gateway/soundlab')
river=Path('../../yamuna/soundlab')
R=48000
N=15*R
pad=R
length=N+pad
T=(np.arange(length)-pad)/R
t=T[:,None]
rng=np.random.default_rng(165310)
def rms(x):return np.sqrt(np.mean(x*x))
def db(x):return 20*np.log10(np.maximum(1.e-10,x))
def level(x,d):return x*(10**(d/20)/(rms(x)+1.e-12))
def smooth(x,a,b):return .5-.5*np.cos(np.pi*np.clip((x-a)/(b-a),0,1))
def bell(x,c,w):return np.exp(-((x-c)/w)**2)
def pan(x,p):
    if x.ndim==1:x=x[:,None]
    if np.isscalar(p):return x*np.sqrt([1-p,1+p])
    return x*np.sqrt(np.column_stack([1-p,1+p]))
def band(y,lo,hi,n=2):
    return signal.sosfilt(signal.butter(n,[lo,hi],fs=R,btype='bandpass',output='sos'),y,axis=0)
def get(p):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),
                        '-ac','2','-ar','48000','-f','f32le','-']),dtype='<f4').reshape(-1,2)
def place(track,x,when):
    k=round(when*R)+pad
    if k<0:x=x[-k:];k=0
    track[k:k+len(x)]+=x[:length-k]
def mono(src,at,dur,speed=1.):
    k=round(at*R)
    x=src[k:k+round(dur*R*speed)].mean(axis=1)
    if speed!=1:x=signal.resample_poly(x,1000,round(speed*1000))
    return x[:round(dur*R)]
def send(x,h):
    if x.ndim==2:x=x.mean(axis=1)
    return signal.fftconvolve(x[:,None],h,axes=0)[:len(x)]

# Continuous air from the preceding edit. Continue its exact field recording
# offsets, filter states, and stereo noise sequence across the 20 second mark.
hz,prefix=wavfile.read('../../short/Agra.wav')
assert hz==R and prefix.shape==(20*R,2)
prev=np.random.default_rng(165309)
def extend_wind():
    x=prev.normal(size=(20*R,2))
    y=prev.normal(size=(20*R,1))
    z=prev.normal(size=(20*R,2))
    wind=band(np.r_[x,prev.normal(size=(16*R,2))],90,456)
    wind+=band(np.r_[y,prev.normal(size=(16*R,1))],85,328)*1.12
    fluff=band(np.r_[z,prev.normal(size=(16*R,2))],333,1710)
    def sync(w,d):
        return w[19*R:35*R]*(10**(d/20)/rms(w[:20*R]))
    birds=band(get(river/'Audiobaaz911.mp3')[round(32.64*R):],790,3460,3)
    jets=band(get(gate/'luisabal.mp3')[round(3.56*R):],282,1720,3)
    # Continue the last exterior birds only while outside. Keep a filtered trace beyond the door.
    birds=np.pad(birds,[(0,max(35*R-len(birds),0)),(0,0)])
    birds=sync(birds,-37.0)*.53
    return sync(wind,-34.8),sync(fluff,-43.5),sync(jets,-40.7)*.38,birds
wind,fluff,spray,birds=extend_wind()
wind*=.85+.12*bell(t,-1.87,.84)+.13*bell(t,1.84,.78)
outside=wind+fluff+spray+pan(birds,-.01-.17*smooth(T,.6,2.54))
slow=uniform_filter1d(np.mean(outside**2,axis=1),size=round(R*2.05))
outside*=10**(-29.42/20)/np.sqrt(slow[:,None]+1e-10)

# Separate physical paths for the doorway's early return, scattered marble
# reflections and a faint long low-frequency tail. The modelled tails are an
# artistic reading of the reported acoustics, not a measured impulse response.
def diffuse(start,duration,bands):
    u=np.arange(round(R*duration))[:,None]/R
    env=smooth(u,start,start+.032)
    h=np.zeros((len(u),2))
    for low,high,decay,amp in bands:
        z=band(rng.normal(size=h.shape),low,high)
        v=z*env*np.exp(-6.908*u/decay)
        h+=v*(amp/np.linalg.norm(v,axis=0))
    return h
threshold=diffuse(.023,1.91,[(132,1480,1.92,1.),(1430,3760,1.27,.61)])
passage=diffuse(.033,3.02,[(118,1290,3.02,1.),(1220,4420,2.37,.62)])
vault=diffuse(.052,12.62,[(81,283,28,.14),(167,1212,10.58,.89),(962,2790,8.32,.59),(2240,5550,4.4,.32)])
for h,delays in [(threshold,[.010,.018,.026,.031,.048]),(passage,[.012,.019,.028,.053,.062,.084])]:
    for k,secs in enumerate(delays):
        for c in range(2): h[round(R*(secs+rng.uniform(-.0018,.0018))),c]+=.46*.83**k

enter=smooth(t,2.58,5.74)
door=smooth(t,1.4,3.91)*(1-smooth(t,5.21,7.55))
hall=smooth(t,4.32,7.31)
near=smooth(t,10.42,13.55)
exterior=outside*(1-.993*enter)
# Air reaching the hall through perforated stone and through the entrance.
breath=band(wind,75,284)+band(fluff,278,1760)*.49
room=band(rng.normal(size=(length,2)),56,468)
room+=band(rng.normal(size=(length,1)),76,219)*1.17
through=band(outside,180,1640)+band(birds,1000,2340)*.31
inside=level(through,-43.3)*(1-.78*hall)+level(breath,-41.4)
inside+=level(room,-38.75)*(1-.22*near)
inside+=level(send(through,passage),-44.3)*(1-.77*hall)
inside+=level(send(room+through*2,vault),-41.2)*(.36+.64*hall)
inside+=level(send(band(birds,740,2030),vault),-51.6)*(.26+.74*hall)*(1-.5*near)

# Keep a little cloth movement around turns and steps. A full pause gives the
# door's last sounds time to bloom during the upward look into the high dome.
foot=get('sturmankin.mp3')
cotton=get('khenshom.mp3')
dry=np.zeros((length,2))
facing=np.zeros_like(dry)
cloth=np.zeros_like(dry)
events=[(1.25,1.175,-41.1),(1.91,2.3525,-39.7),(2.54,1.76,-40.2),
        (3.15,5.1775,-38.6),(3.80,5.765,-39.6),(4.44,8.6,-38.9),
        (5.132,9.1575,-39.6),(5.803,9.7025,-38.55),(6.59,10.7875,-42.6),
        (9.942,11.8875,-41.7),(10.68,12.46,-42.6),(11.446,12.995,-42.8),
        (12.246,15.1225,-44.7)]
for i,(when,at,dbs) in enumerate(events):
    v=rng.uniform(.922,1.052)
    step=mono(foot,at-.082*v,.424,v)
    x=band(step,153,1640,2)
    x=np.tanh(x/(2.48*rms(x)))
    u=np.arange(len(x))/R
    x*=smooth(u,0,.055)*(1-smooth(u,.188,.399))
    x=level(x,dbs-1.15-(2.26 if i in (3,11) else 0.))
    place(dry,pan(x,.067*(-1)**i),when-.082)
    if when<4.46:continue
    # First-order source images for the octagonal walls, then the reflected
    # floor-to-apex path. 58 ft across and 80 ft to the apex in the Blender set.
    radius=58*.3048/2
    height=80*.3048
    if when<10:
        source=np.array([-.24+.58*smooth(when,6.,10.),-8.83+3.85*np.clip((when-6)/4,0,1)])
    else:
        source=np.array([-.51+.73*(when-10)/3,-6.34+1.99*(when-10)/3])
    for k in range(8):
        if k==6:continue
        a=np.pi*k/4
        nx,ny=np.cos(a),np.sin(a)
        dist=radius-np.dot(source,[nx,ny])
        path=np.hypot(2*dist,1.62)
        delay=(path-1.62)/343
        weight=(.29 if k%2 else .137)*np.minimum(1,9/path)
        place(facing,pan(x*weight,.59*nx),when-.082+delay)
    echo=band(x,152,2640)
    for lag,amp,p in [(0,.243,0),(.0034,.18,.52),(.0063,.14,-.5)]:
        top=(2*height-2*1.62)/343
        place(facing,pan(echo*amp,p),when-.082+top+lag)
for when,start,dur,lev,p in [(.53,.66,1.15,-46.0,-.24),(2.76,4.16,.84,-48.1,.33),
        (4.38,2.27,.79,-46.6,-.31),(6.34,6.23,.91,-46.1,.27),
        (9.423,1.89,1.17,-46.9,-.21),(12.46,4.11,1.13,-47.7,.18)]:
    x=band(mono(cotton,start,dur),285,3940)
    u=np.arange(len(x))/R
    x*=smooth(u,0,.18)*(1-smooth(u,u[-1]-.25,u[-1]))
    place(cloth,pan(level(x,lev-4.77-(2.34 if when>9 else 0)),p),when)
direct=dry+cloth
first=send(direct,threshold)
second=send(direct,passage)
late=send((dry+.68*cloth+facing)*(.13+.87*smooth(t,3.30,5.44)),vault)
sound=exterior+enter*inside+direct
sound+=level(first,-48.8)*(1-hall)+level(second,-46.2)*door
sound+=hall*facing+level(late,-39.94)*(.045+.955*smooth(t,3.30,6.18))
sound+=level(send(outside,passage),-46.3)*door
sound+=level(send(band(spray+birds,454,2180),vault),-53.6)*hall*(1-.48*near)
# The room deepens gradually after the exterior. Preserve the small natural
# dynamic range of passing steps and the pauses around the memorial.
sound*=1+.51*smooth(t,.68,5.85)-.29*smooth(t,12.12,14.)
sound*=1-smooth(t,13.83,15.)

# Continue the source field sounds across the previous standalone fade,
# leaving the original short exactly as released. Both deliverables begin
# and end at zero. Only the standalone interior needs an opening fade.
tail=prefix[-pad:].astype(float)/32767.
fader=1-smooth(t[:pad],-.85,0)
corrected=tail/np.maximum(fader,.10)
overlap=slice(int(R*.08),int(R*.42))
print('Source continuation correlation',np.corrcoef(corrected[overlap].ravel(),sound[overlap].ravel())[0,1])
blend=smooth(t[:pad],-.67,-.35)
sound[:pad]=corrected*(1-blend)+sound[:pad]*blend
peak=maximum_filter1d(np.max(np.abs(sound),axis=1),size=1801)
sound*=uniform_filter1d(np.minimum(1.,10**(-6/20)/(peak+1.e-9)),size=601)[:,None]
def pcm(x):
    assert np.max(np.abs(x))<.97
    return np.rint(x*32767).astype('<i2')
full=np.vstack([prefix[:-R],pcm(sound)])
stand=pcm(sound[pad:]*smooth(t[pad:],0,.238))
assert np.array_equal(full[:round(19.15*R)],prefix[:round(19.15*R)])
assert np.array_equal(full[-14*R:],stand[-14*R:])
for name,samples,sec in [('Inside',stand,15),('Full',full,35)]:
    p=home/(name+'.wav')
    wavfile.write(p,R,samples)
    hz,a=wavfile.read(p)
    assert hz==48000 and a.shape==(R*sec,2) and a.dtype==np.int16 and np.array_equal(a,samples)
    assert not a[0].any() and not a[-1].any()
    print(name,'frames / channels',a.shape)
    print('dBFS by second',np.round(db(np.std(a.reshape(sec,-1)/32767,axis=1)),1))
    print('stereo correlation',np.corrcoef(a.T)[0,1])
    measured=subprocess.run(['ffmpeg','-v','info','-i',str(p),'-af','ebur128=peak=true','-f','null','-'],
                       stderr=subprocess.PIPE,check=True)
    print(' '.join(measured.stderr.decode(errors='ignore').split('Summary:')[-1].split()).split('[out')[0])
