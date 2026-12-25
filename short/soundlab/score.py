"""Twenty-second dawn sequence. Work only from the previous scene tracks and source recordings."""
from pathlib import Path
import os, subprocess
import numpy as np
from scipy import signal
from scipy.ndimage import uniform_filter1d, maximum_filter1d
from scipy.io import wavfile

os.chdir(Path(__file__).resolve().parent)
gate=Path('../../gateway/soundlab')
river=Path('../../yamuna/soundlab')
garden=Path('../../garden/soundlab')
dest=Path('..')
R=48000
N=20*R
F=R//24
rng=np.random.default_rng(165309)
T=np.arange(N)/R
t=T[:,None]
def rms(x):return np.sqrt(np.mean(x*x))
def level(x,v):return x*10**(v/20)/(rms(x)+1e-10)
def ease(x,a,b):return .5-.5*np.cos(np.pi*np.clip((x-a)/(b-a),0,1))
def bell(x,c,w):return np.exp(-((x-c)/w)**2)
def take(path,offset=0,sec=20,rate=1.):
    y=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),
                        '-ac','2','-ar','48000','-f','f32le','-']),dtype='<f4').reshape(-1,2)
    i=round(offset*R)
    y=y[i:i+round(sec*rate*R)].astype(float)
    if rate!=1:y=signal.resample_poly(y,1000,round(rate*1000),axis=0)
    return y[:int(sec*R)]
def band(x,lo,hi,n=2):
    return signal.sosfilt(signal.butter(n,[lo,hi],fs=R,output='sos',btype='bandpass'),x,axis=0)
def pan(x,p):
    if x.ndim==1:x=x[:,None]
    if np.isscalar(p):return x*np.sqrt([1-p,1+p])
    return x*np.sqrt(np.column_stack([1-p,1+p]))
def place(mix,x,sec):
    i=round(sec*R)
    if i<0:x=x[-i:];i=0
    mix[i:i+len(x)]+=x[:N-i]
def reverb(x,rt,delay,taps):
    # Early reflections arrive at different times from the left and right of the terrace.
    u=np.arange(round(rt*R))[:,None]/R
    h=rng.normal(size=(len(u),2))*ease(u,delay,delay+.014)
    h=band(h,107,1840)*np.exp(-6.91*u/rt)+band(h,1850,4190)*np.exp(-9.8*u/rt)*.6
    h/=np.linalg.norm(h,axis=0)
    for dt,alpha in taps:
        for c in range(2):
            h[round(R*(dt+rng.uniform(-.0011,.0011))),c]+=alpha*rng.uniform(.80,1.2)
    if x.ndim==2:x=x.mean(axis=1)
    return signal.fftconvolve(x[:,None],h,axes=0)[:len(x)]

# Frame references are one-based, and the river has a 120-frame prelude.
hz,raw=wavfile.read(garden.parent/'Trilogy.wav')
assert hz==R and raw.shape==(1772000,2)
raw=raw.astype(float)/32767
original_river=(120+60-1)*F
original_gate=(359+65-1)*F
river_stem=np.zeros((N,2))
river_stem[:6*R]=raw[original_river:original_river+6*R]
garden_stem=np.zeros((N,2))
lead=round(.65*R)
place(garden_stem,raw[original_gate-lead:original_gate+9*R],5-lead/R)

# Transition one transfers the watery birdsong into a gentle reflection from the gate.
alpha=ease(t,4.55,5.33)*np.pi/2
mix=river_stem*np.cos(alpha)*.96+garden_stem*np.sin(alpha)
mix*=1-.13*bell(t,9.56,.68)

# The distant catchment of the fountain recedes quickly at the terrace cut.
carry=band(garden_stem,170,1380,3)
mix=mix*(1-ease(t,12.82,13.19))+carry*.23*ease(t,12.83,13.06)*(1-ease(t,13.08,13.52))

# A breeze runs through the edit. Faint leaves and a far flock trace the forecourt;
# low air and a few diffuse footfalls outlast the spray.
wind=band(rng.normal(size=(N,2)),90,456)
wind+=band(rng.normal(size=(N,1)),85,328)*1.12
air=level(wind,-34.8)*(.85+.23*bell(t,14.7,1.07)+.12*bell(t,18.13,.84))
air+=level(band(rng.normal(size=(N,2)),333,1710),-43.5)
birds=band(take(river/'Audiobaaz911.mp3',32.64),790,3460,3)
air+=pan(level(birds,-37.0),-.30+.29*ease(T,14.12,17.06))*(1-.47*ease(t,16.4,17.41))
spray=band(take(gate/'luisabal.mp3',3.56),282,1720,3)
air+=level(spray,-40.7)*(1-.62*ease(t,15.53,17.53))
trees=band(take(garden/'AmberdeMeillon.mp3',.19,5.07),490,3810)
leaves=np.zeros_like(air)
place(leaves,pan(level(trees,-48),-.42),12.29)
air+=leaves*ease(t,12.33,12.93)*(1-ease(t,16.31,17.28))
talk=band(take(gate/'craigsmith.mp3',.84,5.15),175,717,3)
v=np.zeros_like(mix)
place(v,pan(level(talk,-42.7),.27),12.6)
v+=reverb(v,.84,.036,[(.025,.33),(.051,.31),(.068,.21)])
air+=v*ease(t,12.61,13.24)*(1-ease(t,15.51,17.57))

# A single far bird in the marble recess. The dry sound falls away at the inscription.
call=band(take(garden/'seventhsamurai.mp3',1.57,3.14),620,3250,3)
u=np.arange(len(call))[:,None]/R
call*=ease(u,.02,.66)*(1-ease(u,2.02,3.09))
c=np.zeros_like(mix)
place(c,pan(level(call,-42.5),-.39),16.35)
air+=c*.73+reverb(c,1.36,.032,[(.055,.25),(.077,.23),(.095,.16)])*.37

# The same soft soles settle onto a much larger stone platform. A last cloth
# movement and quiet air take over when the camera settles on the inlay.
feet=np.zeros_like(air)
soles=take(gate/'sgcardinal.mp3',sec=38.0).mean(axis=1)
heels=take(gate/'ragamuffin.mp3',sec=7.3).mean(axis=1)
for k,(when,h,s) in enumerate(zip([13.27,13.838,14.414,15.005,15.621,16.266,16.96],
                      [1.565,2.15,3.31,4.5,5.095,3.31,2.15],
                      [1.735,2.47,8.96,9.685,10.47,12.52,13.35])):
    def frag(a,b):
        i=round((b-.094)*R)
        return a[i:i+round(R*.435)]
    body=level(band(frag(heels,h),127,1250),0)
    grain=level(band(frag(soles,s+.025),360,3120),-10.4)
    u=np.arange(len(body))/R
    x=np.tanh((body+grain)/2.0)*ease(u,0,.057)*(1-ease(u,.212,.423))
    foot=level(x,-40.8+rng.uniform(-1.1,.94)-max(k-4,0)*2.1)
    place(feet,pan(foot,.08*(-1)**k),when-.094)
early=reverb(feet,.67,.040,[(.031,.42),(.049,.35),(.097,.24)])
late=reverb(feet,1.64,.075,[(.075,.27),(.092,.14),(.137,.2)])
air+=feet+early*.33+late*(.24+.52*ease(t,14.7,17.4))

# A faint high-frequency rustle near the end, heard from the right side.
swish=band(rng.normal(size=(N,2)),910,4030)*bell(t,17.142,.098)
air+=pan(swish,.32)*.008
slow=uniform_filter1d(np.mean(air**2,axis=1),size=round(R*2.05))
target=-28.0-1.42*ease(T,16.68,18.2)
air*= (10**(target/20)/np.sqrt(slow+1e-12))[:,None]
mix+=air*(.085+.915*ease(t,12.715,13.12))
mix*=ease(t,0,.239)*(1-ease(t,19.15,20))
peak=maximum_filter1d(np.max(np.abs(mix),axis=1),size=1801)
mix*=uniform_filter1d(np.minimum(1.,10**(-5.4/20)/(peak+1.e-9)),size=601)[:,None]
out=dest/'Agra.wav'
pcm=np.rint(mix*32767).astype('<i2')
wavfile.write(out,R,pcm)
hz,a=wavfile.read(out)
assert hz==48000 and a.shape==(960000,2) and a.dtype==np.int16 and np.array_equal(a,pcm)
assert not a[0].any() and not a[-1].any()
print('Stereo 48 kHz PCM16',a.shape)
print('RMS per second',np.round(20*np.log10(np.std(mix.reshape(20,-1),axis=1)),1))
print('Stereo channels correlation',np.corrcoef(mix.T)[0,1])
job=subprocess.run(['ffmpeg','-v','info','-i',str(out),'-af','ebur128=peak=true','-f','null','-'],
                       stderr=subprocess.PIPE,check=True)
print(job.stderr.decode(errors='replace').split('Summary:')[-1])
