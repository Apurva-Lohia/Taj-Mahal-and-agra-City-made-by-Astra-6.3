"""Agra 1653. The return to daylight, Taj Ganj, then the whole city.

Run with Python 3, NumPy, SciPy and FFmpeg. All sample positions below are
in seconds relative to the beginning of this 20 s shot sequence, except
for the in-points into our source recordings. No rendering or GPU needed.
"""
from pathlib import Path
import os
import subprocess as sp
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np
from scipy.io import wavfile
from scipy import signal
from scipy.ndimage import maximum_filter1d,uniform_filter1d
os.chdir(Path(__file__).resolve().parent)
P=Path('..')
chamber=Path('../../chamber/soundlab')
garden=Path('../../garden/soundlab')
river=Path('../../yamuna/soundlab')
gate=Path('../../gateway/soundlab')
R=48000
N=20*R
pad=3*R//2
L=pad+N
T=(np.arange(L)-pad)/R
t=T[:,None]
rng=np.random.default_rng(165311)
def rms(x):return np.sqrt(np.mean(x*x))
def db(x):return 20*np.log10(np.maximum(1.e-10,x))
def level(x,d):return x*(10**(d/20)/(rms(x)+1.e-12))
def smooth(x,a,b):return .5-.5*np.cos(np.pi*np.clip((x-a)/(b-a),0,1))
def bell(x,c,w):return np.exp(-((x-c)/w)**2)
def pan(x,p):
    if x.ndim==1:x=x[:,None]
    if np.isscalar(p):return x*np.sqrt([1-p,1+p])
    return x*np.sqrt(np.column_stack([1-p,1+p]))
def band(x,lo,hi,n=2):
    return signal.sosfilt(signal.butter(n,[lo,hi],fs=R,btype='bandpass',output='sos'),x,axis=0)
def get(path,at=0,dur=24):
    audio=sp.check_output(['ffmpeg','-v','error','-threads','1','-ss',str(at),'-t',str(dur),
        '-i',str(path),'-ac','2','-ar',str(R),'-f','f32le','-'])
    return np.frombuffer(audio,dtype='<f4').reshape(-1,2)
def cut(x,at,dur,speed=1.,mono=True):
    x=x[round(at*R):round((at+dur*speed)*R)]
    if mono:x=x.mean(axis=1)
    if speed!=1:x=signal.resample_poly(x,1000,round(speed*1000),axis=0)
    return x[:round(dur*R)]
def edge(x,start,end):
    u=np.arange(len(x))/R
    if x.ndim==2:u=u[:,None]
    return x*(smooth(u,0,start)*(1-smooth(u,u[-1]-end,u[-1])))
def add(y,x,when):
    k=round(when*R)+pad
    if k<0:x=x[-k:];k=0
    y[k:k+len(x)]+=x[:L-k]
def blank():return np.zeros((L,2))
def diffuse(start,length,tails,taps=()):
    u=np.arange(round(R*length))[:,None]/R
    h=np.zeros((len(u),2))
    for lo,hi,rt,amp in tails:
        a=band(rng.normal(size=h.shape),lo,hi)*smooth(u,start,start+.026)*np.exp(-6.908*u/rt)
        h+=a*(amp/np.linalg.norm(a,axis=0))
    for i,dt in enumerate(taps):
        for c in range(2):h[round(R*(dt+rng.uniform(-.001,.001))),c]+=.46*.8**i
    return h
def send(x,h):
    return signal.fftconvolve(x.mean(axis=1)[:,None],h,axes=0)[:len(x)]
def section(x,a,b):
    return x[pad+round(R*a):pad+round(R*b)]
def gain(x,a,b,d):
    return x*(10**(d/20)/(rms(section(x,a,b))+1e-12))

# Receding reflections in the marble chamber. These decay constants and the
# low air / cotton / soft sole layers follow the preceding interior mix.
print('Chamber',flush=True)
arcade=diffuse(.014,1.86,[(151,1240,1.75,.93),(1330,4280,1.06,.61)],(.009,.014,.025,.031,.044))
vault=diffuse(.052,7.41,[(81,283,28,.14),(167,1212,10.58,.89),
                          (962,2790,8.32,.59),(2240,5550,4.4,.32)])
room=band(rng.normal(size=(L,2)),56,468)+band(rng.normal(size=(L,1)),76,219)*1.17
wind=band(rng.normal(size=(L,2)),90,456)+band(rng.normal(size=(L,1)),85,328)*1.12
air=band(rng.normal(size=(L,2)),333,1710)
outside=level(wind,-32.2)+level(air,-40.2)
open_air=smooth(t,1.15,3.28)
sound=(level(room,-38.2)+level(send(room,vault),-39.2)+level(band(wind,75,278),-40.7)
        +level(band(air,273,1180),-48.4))*(1-.94*open_air)
foot=get(chamber/'sturmankin.mp3',0,11)
cloth=get(chamber/'khenshom.mp3',0,12)
early=blank()
for i,(when,start,lev) in enumerate([(.69,2.9025,-44.2),(1.39,3.495,-43.5),
        (1.984,4.0375,-41.6),(2.601,4.6075,-42.1),(3.355,5.765,-44.6),(4.04,8.6,-45.5)]):
    v=rng.uniform(.927,1.034)
    x=band(cut(foot,start-.082*v,.426,v),153,1640)
    x=edge(np.tanh(x/(2.48*rms(x))),.055,.212)
    add(early,pan(level(x,lev),.07*(-1)**i),when-.082)
for when,start,dur,lev,p in [(.018,2.27,.92,-49.3,-.16),(1.694,.49,1.29,-50.2,.21),
                              (4.21,6.12,1.19,-47.3,.19)]:
    x=edge(band(cut(cloth,start,dur),255,3970),.107,.22)
    add(early,pan(level(x,lev),p),when)
tail=send(early*(1-smooth(t,1.62,2.89)),vault)
sound+=early+gain(tail,1.2,2.65,-40.5)*(1-smooth(t,2.35,4.15))
sound+=gain(send(early,arcade),1.22,2.96,-45.2)*(1-smooth(t,2.62,3.87))
del room,tail,vault,foot,early

# Let the garden come through the opening before the terrace cut. Keep a
# quieter common exterior air bed across the move into the market and sky.
print('Terrace',flush=True)
market=smooth(t,5.4,6.38)
sky=smooth(t,14.73,15.55)
gust=.14+.86*open_air-.58*market+.84*sky+.14*bell(t,3.3,.83)+.35*bell(t,16.65,1.102)
sound+=outside*gust
jet=band(get(gate/'luisabal.mp3',7,21.5),266,2070)
flock=band(get(river/'Audiobaaz911.mp3',12,21.5),758,3990,3)
wood=band(get(garden/'seventhsamurai.mp3',0,21.5),658,5060,3)
assert min(len(jet),len(flock),len(wood))==L
birds=blank()
for start,at,dur,lev,p in [(1.76,1.14,4.4,-36.5,-.34),(15.46,8.44,4.39,-37.6,.3)]:
    x=edge(cut(wood,at,dur),.28,.5)
    add(birds,pan(level(x,lev),p),start)
high=level(flock,-36.2)+level(jet,-34.6)+birds
sound+=high*(.035+.965*open_air)*(1-.92*market+.23*sky)
sound+=level(band(high,250,1600),-44.5)*(.44+.56*smooth(t,.2,1.52))*(1-open_air)
sound+=level(send(high,arcade),-43.3)*bell(t,2.48,.73)
leaves=get(garden/'AmberdeMeillon.mp3',.34,5.35)
add(sound,level(edge(band(leaves,144,3080),1.,1.24),-42.8),1.43)
add(sound,level(edge(band(leaves[::-1],114,2780),.98,1.31),-44.),14.79)
del high,wood,jet,flock,leaves

# Low, shifting market wash precedes the cut. Keep the distant high-angle
# voices distinct from nearby stalls. Use sections away from identifiable
# modern calls in this field recording.
print('Taj Ganj',flush=True)
street=diffuse(.018,1.31,[(162,1410,1.24,.89),(1240,3730,.86,.48)],
                (.011,.016,.023,.035,.052,.063))
voices=blank()
back=blank()
crowd=band(get('453005.mp3',1.92,16.6),125,4450,3)
crowd=level(crowd,-29.55)
add(voices,edge(crowd,.59,.47),3.55)
callers=band(get('453005.mp3',35.24,8.2),173,3070,3)
add(voices,pan(level(edge(callers,.72,.69),-33.45),.25),6.17)
add(back,pan(level(edge(crowd[:,::-1],.91,.65),-30.),-.11),4.7)
far=band(back,135,1380,3)+band(voices,172,1055,3)
far+=.25*send(far,street)
yaw=-.21*bell(T,8.96,1.26)+.28*bell(T,12.72,1.2)
sound+=pan(voices,-yaw)*(market*(1-sky))
sound+=gain(far,6.55,14.9,-32.4)*(.17*smooth(t,3.1,5.95)+.83*market-.25*sky-.41*smooth(t,15.03,19.96))
sound+=gain(send(voices,street),6.3,14.7,-39.6)*market*(1-.94*sky)
del crowd,back,voices,callers,far

# Unsteady wooden wheels trail the animal and its bells. Source delay varies
# with distance. A second, filtered wall return comes from the opposite side.
def pass_left(x,when,level_db,peak,distance,velocity,spread):
    u=np.arange(len(x))/R+when
    rel=(u-peak)*velocity
    r=np.hypot(distance,rel)
    dry=np.interp(u-r/343,u,x,left=0.,right=0.)
    p=-.13-spread*distance/r
    dry*=np.power(distance/r,.93)
    moving=pan(dry,p)
    moving*=10**(level_db/20)/rms(moving[np.abs(rel)<1.6])
    add(sound,moving,when)
    bounce=pan(band(moving.mean(axis=1),144,2640),.33)
    add(sound,.18*bounce,when+.024)
    add(sound,.055*bounce[:,::-1],when+.045)
cart=band(cut(get('437078.mp3',3.48,9.3),0,9.15,.961),85,2810)
cart=edge(cart,.74,1.54)
# Camera covers 10 m in 215 frames. The yoke starts 4.3 m ahead and the
# axle 7.68 m ahead. Cart speed is 0.03 m per frame towards the listener.
relative_speed=24*(.03+10/215)
pass_left(cart,5.54,-30.8,6+7.68/relative_speed,1.23,relative_speed,.55)
bells=band(cut(get('851620.mp3',2.6,7.22),0,8.6,.671),335,6410)
bells=edge(np.tanh(bells/(5.1*rms(bells))),.41,1.67)
pass_left(bells,5.52,-40.3,6+4.3/relative_speed,1.05,relative_speed,.49)
del cart,bells

# Foreground trade. Measured left-side metal strikes, garment movement,
# then the baked bread and the crackle of an oven to the right.
trades=blank()
metal=get('182821.mp3',0,9)
for i,(when,at,v,lev,p) in enumerate([(7.41,.05,.858,-45.8,-.26),(8.14,1.565,.836,-43.2,-.34),
              (9.54,3.01,.862,-42.2,-.54),(10.16,4.47,.833,-41.7,-.56),
              (10.93,5.925,.841,-43.5,-.6),(12.58,7.475,.844,-47.9,-.47)]):
    x=band(cut(metal,at-.031,.76,v),280,5970)
    x=edge(np.tanh(x/(4.9*rms(x))),.021,.31)
    add(trades,pan(level(x,lev),p),when-.031/v)
for when,at,dur,v,lev,p in [(6.16,.51,1.45,.86,-42.7,.37),(7.56,4.05,.855,.93,-43.4,.14),
              (9.44,2.18,1.57,.81,-40.8,-.28),(10.79,6.23,1.27,.87,-40.1,-.56),
              (12.12,1.84,1.37,.92,-43.1,.27),(13.78,4.13,1.32,.84,-41.,.48)]:
    x=edge(band(cut(cloth,at,dur,v),190,4890),.135,.216)
    add(trades,pan(level(x,lev),p),when)
fire=band(get('707262.mp3',2.96,6.74),132,5660)
add(trades,pan(level(edge(fire,2.16,.69),-38.7),.53),8.39)
dough=band(cut(get('612769.mp3',24.97,5.25),0.,5.31,.934),128,3870)
add(trades,pan(level(edge(np.tanh(dough/(5.5*rms(dough))),1.25,.34),-39.4),.48),8.98)
sound+=(trades+.18*send(trades,street))*(1-sky)
del metal,fire,dough,trades,street
sound+=birds*sky*.89
sound*=1-smooth(t,18.95,20.)
peak=maximum_filter1d(np.max(np.abs(sound),axis=1),size=1801)
sound*=uniform_filter1d(np.minimum(1.,10**(-5.8/20)/(peak+1.e-9)),size=601)[:,None]

# Undo only the previous standalone fade, then use an equal-power dissolve
# in the chamber ambience. The 35-second original is never modified.
hz,prefix=wavfile.read(chamber.parent/'Full.wav')
assert hz==R and prefix.shape==(35*R,2) and prefix.dtype==np.int16
fader=1-smooth(t[:pad],-1.17,0)
original=prefix[-pad:].astype(float)/32767./np.maximum(fader,.09)
a=smooth(t[:pad],-.86,-.34)*np.pi/2
print('Chamber RMS dBFS in / out',db(rms(original[:R])),db(rms(sound[:R])))
sound[:pad]=original*np.cos(a)+sound[:pad]*np.sin(a)
def pcm(x):
    assert np.max(np.abs(x))<.97
    return np.rint(x*32767).astype('<i2')
full=np.vstack([prefix[:-pad],pcm(sound)])
stand=pcm(sound[pad:]*smooth(t[pad:],0,.218))
assert np.array_equal(full[:round(33.83*R)],prefix[:round(33.83*R)])
assert np.array_equal(full[-19*R:],stand[-19*R:])
for name,samples,sec in [('City',stand,20),('Full',full,55)]:
    path=P/(name+'.wav')
    wavfile.write(path,R,samples)
    hz,a=wavfile.read(path)
    assert hz==48000 and a.shape==(R*sec,2) and a.dtype==np.int16 and np.array_equal(a,samples)
    assert not a[0].any() and not a[-1].any()
    print(name,'frames / channels',a.shape)
    print('dBFS by second',np.round(db(np.std(a.reshape(sec,-1)/32767,axis=1)),1))
    print('stereo correlation',np.corrcoef(a.T)[0,1])
    measured=sp.run(['ffmpeg','-v','info','-i',str(path),'-af','ebur128=peak=true','-f','null','-'],
        stderr=sp.PIPE,check=True)
    print(' '.join(measured.stderr.decode(errors='ignore').split('Summary:')[-1].split()).split('[out')[0])
