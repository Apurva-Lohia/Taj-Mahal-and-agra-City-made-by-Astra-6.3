"""Mix all three scenes on one frame-indexed 48 kHz stereo timeline.

Run with numpy, scipy and ffmpeg. All results remain inside garden.
The field recordings are described in ../Credits.txt.
"""
import os
import subprocess
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d

os.chdir(Path(__file__).resolve().parent)
river=Path('../../yamuna/soundlab')
gateway=Path('../../gateway/soundlab')
dest=Path('..')
rate=48000
frame=rate//24
start_gate=359*frame
start_garden=598*frame
end=886*frame
assert end==1772000
rng=np.random.default_rng(1653)
def decode(p):
    b=subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-ac','2',
                               '-ar','48000','-f','f32le','-'])
    return np.frombuffer(b,dtype='<f4').reshape(-1,2)
def band(x,lo,hi,n=2):
    return signal.sosfilt(signal.butter(n,[lo,hi],fs=rate,output='sos',btype='bandpass'),x,axis=0)
def rms(x):return np.sqrt(np.mean(x*x))
def db(x):return 20*np.log10(np.maximum(x,1.e-12))
def gain(x,level):return x*(10**(level/20)/(rms(x)+1.e-10))
def ease(x,a,b):return .5-.5*np.cos(np.pi*np.clip((x-a)/(b-a),0,1))
def pulse(x,a,b):return np.exp(-((x-a)/b)**2)
def pan(x,p):
    if x.ndim==1:x=x[:,None]
    if np.isscalar(p): return x*np.sqrt([1-p,1+p])
    return x*np.sqrt(np.column_stack((1-p,1+p)))
def cut(track,start,dur,speed=1.):
    i=round(start*rate)
    j=i+round(rate*dur*speed)
    assert i>=0 and j<=len(track), (start,dur,speed,len(track)/rate)
    x=track[i:j].astype(np.float64)
    if speed!=1.:x=signal.resample_poly(x,1000,round(speed*1000),axis=0)
    return x[:round(dur*rate)]
def lay(track,sound,offset):
    k=round(offset*rate)
    if k<0:sound=sound[-k:];k=0
    track[k:k+len(sound)]+=sound[:len(track)-k]
def ir(rt,delay,taps):
    u=np.arange(round(rt*rate))/rate
    h=rng.normal(size=(len(u),2))*ease(u,delay,delay+.016)[:,None]
    low=band(h,125,1880)*np.exp(-6.91*u/rt)[:,None]
    high=band(h,1880,4500)*np.exp(-10.*u/rt)[:,None]
    h=low+high*.6
    h/=np.linalg.norm(h,axis=0)
    for delay,alpha in taps:
        for c in range(2):
            j=round(rate*(delay+rng.uniform(-.0012,.0012)))
            h[j,c]+=alpha*rng.uniform(.8,1.2)
    return h
def reflect(x,h):
    if x.ndim==2:x=x.mean(axis=1)
    return signal.fftconvolve(x[:,None],h,axes=0)[:len(x)]
def soften(x,threshold,look=400):
    peak=maximum_filter1d(np.max(np.abs(x),axis=1),size=look*3+1)
    ratios=np.minimum(1.,10**(threshold/20)/(peak+1.e-8))
    return x*uniform_filter1d(ratios,size=look+1)[:,None]

room=ir(1.34,.037,[(.024,.27),(.031,.24),(.046,.20),(.067,.18),(.083,.14)])
arch=ir(.89,.026,[(.020,.23),(.033,.18),(.049,.15),(.056,.14)])
air=ir(.49,.044,[(.057,.09),(.087,.04)])
birds=decode(river/'Audiobaaz911.mp3')

def extended_river():
    # Work backward five seconds from the same recording offsets and sample rates.
    # The unfaded source is in the continuous, previously approved two-shot version.
    old_rate,old=wavfile.read(gateway/'FirstCrossingToGate.wav')
    assert old_rate==rate
    old=old.astype(float)/32767
    water=decode(river/'TRP.mp3')
    u=np.arange(7*rate)/rate
    ripples=band(cut(water,12.04-5*.87,7,.87),162,5880,3)
    ripples=.68*ripples+.32*ripples.mean(axis=1,keepdims=True)
    body=band(cut(water,31.76-5*.76,7,.76),134,1400,3)
    soft=band(cut(decode(river/'Alex.mp3'),16-5*.975,7,.975),120,4850)
    # The shorter opening wave wash is kept in proportion to a placid river.
    soft*= (1-.42*pulse(u,3.1,.65))[:,None]
    opening=gain(ripples,-31.2)+gain(body[:,::-1],-35.7)+gain(soft,-29.7)
    breeze=band(rng.normal(size=(len(u),2)),82,470)
    breeze+=band(rng.normal(size=(len(u),1)),80,350)
    opening+=gain(breeze,-32.8)
    flock=band(cut(birds,28.1-5,7),800,3380,3)
    flock=pan(flock+.25*reflect(flock,air),-.18)
    opening+=gain(flock,-35.8)
    boat=decode(river/'Fenodyrie.mp3')[:,0]
    for when,source,speed,distance,p in [(-2/3,16.78,.942,124,.40),(7/3,33.93,.944,109,.30)]:
        stroke=band(cut(boat,source-.13,1.96,speed),135,3050)
        z=np.arange(len(stroke))/rate
        stroke=np.tanh(stroke/(3.4*rms(stroke)))
        stroke*=ease(z,0,.085)*(1-ease(z,z[-1]-.185,z[-1]))
        lay(opening,pan(gain(stroke,-37.5),p),when+distance/343-.13/speed)
    opening=soften(gain(opening,-26.6),-6.4)
    opening*=ease(u,0,.49)[:,None]
    # Crossfade through live waves into the existing crossing after its old fade-in.
    y=np.zeros((start_gate+rate*2,2))
    y[:len(u)]=opening*(1-ease(u,5.47,5.89))[:,None]
    m=len(y)-5*rate
    y[5*rate:]+=old[:m]*ease(np.arange(m)/rate,.47,.89)[:,None]
    # Continue the actual field recordings beyond the old river cue. This removes
    # the firm footfalls embedded in the previous edit before introducing the new walk.
    v=np.arange(rate*2)/rate
    ripples=band(cut(water,12.04+10*.87,2,.87),162,5880,3)
    ripples=.68*ripples+.32*ripples.mean(axis=1,keepdims=True)
    body=band(cut(water,31.76+10*.76,2,.76),134,1400,3)
    soft=band(cut(decode(river/'Alex.mp3'),16+10*.975,2,.975),120,4850)
    tail=gain(ripples,-31.5)+gain(body[:,::-1],-35.8)+gain(soft,-31.5)
    tail+=gain(band(cut(birds,38.1,2),820,3290,3),-37.3)
    tail+=gain(breeze[:len(v)],-35.7)
    target=y[rate*15:]
    c=ease(v[:len(target)],.20,.412)[:,None]
    target[:]=target*(1-c)+tail[:len(target)]*c
    return y

def footsteps(t,g):
    leather=decode(gateway/'ragamuffin.mp3').mean(axis=1)
    sole=decode(gateway/'sgcardinal.mp3').mean(axis=1)
    heels=[1.565,2.15,3.31,5.095,4.5,5.70,.945]
    toes=[1.735,2.47,8.96,9.685,10.47,12.52,13.35,14.265,15.09,15.93,19.235,
          20.815,21.62,22.325,26.095,27.76,29.525,32.035,32.8]
    # The first audible step anticipates the gate cut. The final gate step eases
    # into the landing at the shared frame, then seven tighter contacts descend.
    gate_times=[.18+.536*i for i in range(1,19)]
    path=[.32,.86,1.40,1.94,2.37,2.78,3.19,3.60,4.01,4.42,4.83]
    path+=[5.36+k*.53 for k in range(13)]
    assert np.isclose(path[-1],11.72)
    all_steps=gate_times+[(start_garden-start_gate)/rate+d for d in path]
    steps=np.zeros((len(t),2))
    for i,strike in enumerate(all_steps):
        speed=rng.uniform(.919,1.023)
        x=cut(leather,heels[(i*3+i//7)%7]-.09*speed,.448,speed)
        y=cut(sole,toes[(i*7+1)%19]-rng.uniform(.1,.128)*speed,.448,speed)
        x=band(x,130,1310)
        y=band(y,350,3080)
        u=np.arange(len(x))/rate
        texture=gain(x,0)+gain(y,rng.uniform(-9.,-7.8))
        # Softer shoe contacts and a trace of fabric at each step.
        env=ease(u,0,.044)*(1-ease(u,.237,.439))
        texture=np.tanh(texture/1.92)*env
        texture+=gain(band(rng.normal(size=len(u)),740,2180),-34)*pulse(u,.2,.073)
        v=-44.9 if i<len(gate_times) else -39.9
        if i in range(22,29):v+=1.45
        if i==len(gate_times)-1:v-=2.65
        if i==len(all_steps)-1:v-=1.1
        foot=gain(texture,v+rng.uniform(-.86,.72))
        lay(steps,pan(foot,(-1)**i*rng.uniform(.063,.106)),strike-.09)
    wet=reflect(steps,room)
    near=reflect(steps,arch)
    drift=ease(t,2.6,7.7)[:,None]
    exit=ease(t,6.65,8.8)[:,None]
    wall=(1-drift)*gain(wet,-48.7)+drift*gain(near,-50.1)
    steps+=wall*(1-.96*exit)+exit*gain(reflect(steps,air),-58)
    return steps

def visitors(t,g):
    sound=decode(gateway/'craigsmith.mp3').mean(axis=1)
    voice=band(cut(sound,.86,4.54),174,793)
    voice=np.tanh(voice/(2.7*rms(voice)))
    h=np.zeros((len(t),2))
    for i,offset in enumerate([-.65,1.62,3.4,5.4,7.33,9.48,11.14,13.12,15.4,17.28,19.3]):
        layer=signal.resample_poly(voice,100,rng.integers(90,110))
        u=np.arange(len(layer))/rate
        layer*=ease(u,0,.45)*(1-ease(u,u[-1]-.73,u[-1]))
        lay(h,pan(layer,.41*(-1)**i),offset)
    h=band(h,170,800)
    diffuse=(1-ease(t,4,9))[:,None]*gain(reflect(h,room),db(rms(h))+.35)
    h+=diffuse+gain(reflect(h,air),db(rms(h))-7.2)
    h=pan(h,-.19*ease(g,.74,3.8))
    return gain(h,-37.3)*(.83-.56*ease(t,1.8,7.7)+.44*pulse(g,6.25,2.8))[:,None]

def morning(t,g):
    dur=len(t)/rate
    exit=ease(t,6.65,8.8)
    drift=ease(t,2.6,7.7)
    breeze=band(rng.normal(size=(len(t),2)),74,507)
    breeze+=band(rng.normal(size=(len(t),1)),84,321)*1.32
    flow=.87+.16*ease(t,4.6,9.6)+.10*np.sin(t*1.56)+.12*pulse(g,4.96,1.8)
    bed=gain(breeze,-34.9)*flow[:,None]
    dawn=band(cut(birds,2.35,dur),840,4010,3)
    dawn=pan(dawn,-.21+.12*ease(g,7,10))
    dawn+=gain(reflect(dawn,air),db(rms(dawn))-8.)
    chorus=.115+.18*drift+.62*exit-.24*ease(g,1.8,6.3)+.05*pulse(g,10,1.7)
    bed+=gain(dawn,-36.1)*chorus[:,None]
    # Isolate the thin insect bed of the Indian woodland recording. Reduce loud
    # isolated bird whistles using per-frequency power over neighboring frames.
    leaves=decode('AmberdeMeillon.mp3')
    forest=decode('seventhsamurai.mp3')
    f,u,x=signal.stft(cut(forest,1,dur).mean(axis=1),fs=rate,nperseg=1536,noverlap=1152)
    mag=np.abs(x)
    baseline=np.percentile(mag,48,axis=1,keepdims=True)
    x*=np.minimum(1.,baseline*2.25/(mag+1e-9))
    _,insects=signal.istft(x,fs=rate,nperseg=1536,noverlap=1152)
    insects=band(insects[:len(t)],3900,8620,3)
    insects=pan(insects,-.39+.11*np.sin(t*.88))
    insects+=gain(reflect(insects,air),db(rms(insects))-8.5)
    bed+=gain(insects,-45.3)*(.04+exit*.46+ease(g,1.,4.)*.54)[:,None]
    for start,p,vel,v in [(6.0,.35,.92,-50.5),(10.98,-.52,.865,-49.4),(16.,-.46,1.021,-47.4)]:
        swish=band(cut(leaves,.22,5.,vel),535,7610)
        arg=np.arange(len(swish))/rate
        swish*=(ease(arg,0,.35)*(1-ease(arg,4.12,5)))[:,None]
        lay(bed,pan(gain(swish,v),p),start)
    return bed

def waterworks(t,g):
    dur=len(t)/rate
    basin=decode(gateway/'bassimat.mp3')
    jets=decode(gateway/'luisabal.mp3')
    exit=ease(t,6.65,8.8)[:,None]
    # The camera moves toward the left bank of the channel, drawing the nearer
    # jets to the right of the listener. A little spray remains in the distance.
    splash=band(cut(jets,12.2,dur),260,7330)
    j1=pan(band(cut(jets,1.1,dur,.943),210,4550),.56)
    j2=pan(band(cut(jets,33.7,dur,1.04),267,4500),-.56)
    shallow=band(cut(basin,17,dur),480,3530)
    distant=gain(splash,-33.9)+gain(j1,-39.3)+gain(j2,-39.3)
    low=band(distant,175,2010)
    distant=(.52+.48*exit)*low+(.27+.73*exit)*(distant-low)
    distant=pan(distant,.14*ease(g,1.65,7.2))
    approach=.19+.18*ease(t,1.,7.8)+.17*exit[:,0]+.065*ease(g,1.,4.85)
    water=distant*approach[:,None]+(1-exit)*gain(reflect(distant,room),-45.5)
    right=.48*ease(g,4.85,7.55)-.21*ease(g,8.57,9.56)+.16*ease(g,10.,11.83)
    jet=band(cut(jets,24.91,dur,.918),360,8830)
    close=gain(jet,-33.45)+gain(shallow,-41.75)
    swells=.19*ease(g,.06,4.)+.69*ease(g,4.9,7.4)+.2*pulse(g,9.44,1.23)
    water+=pan(close,right)*swells[:,None]
    return water

def pigeons(track,g):
    wing=decode('Kinoton.mp3').mean(axis=1)
    for delay,velocity,v,p in [(0.,.95,-36.6,-.69),(.131,1.07,-38.3,-.59)]:
        # Start the transient at the launch. The two directions diverge slightly.
        cut_in=.765
        flap=band(cut(wing,cut_in,2.58,velocity),205,6900)
        a=np.arange(len(flap))/rate
        flap=np.tanh(flap/(rms(flap)*4.0))
        flap*=ease(a,0,.048)*(1-ease(a,1.87,2.53))
        flight=pan(gain(flap,v),p+(.37+delay)*ease(a,.31,1.71))
        flight+=gain(reflect(flight,air),v-9)
        when=(start_garden-start_gate)/rate+6.4+delay-(.853-cut_in)/velocity
        lay(track,flight,when)

def gate_and_garden():
    t=np.arange(end-start_gate)/rate
    g=t-(start_garden-start_gate)/rate
    ambience=morning(t,g)+visitors(t,g)+waterworks(t,g)
    steps=footsteps(t,g)
    pigeons(ambience,g)
    # Smooth changes in background loudness without suppressing individual transients.
    whole=ambience+steps
    smoothed=uniform_filter1d(np.mean(whole*whole,axis=1),size=rate*2)
    target=-27.9+.82*ease(t,6.6,9.6)+.35*ease(g,6.2,10.6)
    smooth_gain=10**(target/20)/(np.sqrt(smoothed)+1e-8)
    whole*=smooth_gain[:,None]
    whole*= (1-ease(g,11.39,12.))[:,None]
    print('Gate step-only RMS',db(rms((steps*smooth_gain[:,None])[rate:rate*9])))
    print('Garden step-only RMS',db(rms((steps*smooth_gain[:,None])[rate*10:])))
    return whole

y=extended_river()
z=gate_and_garden()
timeline=np.zeros((end,2))
timeline[:len(y)]=y
# A pre-lap into the stone acoustics lets one gentle step anticipate the cut.
blend=ease(np.arange(len(z))/rate,.475,1.04)*np.pi/2
timeline[start_gate:]=timeline[start_gate:]*np.cos(blend)[:,None]+z*np.sin(blend)[:,None]
timeline=soften(timeline,-5.5)
pcm=np.rint(timeline*32767).astype('<i2')
parts={'River':pcm[:360*frame], 'Gate':pcm[start_gate:start_gate+240*frame],
       'Garden':pcm[start_garden:], 'Trilogy':pcm}
assert np.array_equal(parts['River'][-frame:],parts['Gate'][:frame])
assert np.array_equal(parts['Gate'][-frame:],parts['Garden'][:frame])
assert np.array_equal(np.vstack([parts['River'][:-frame],parts['Gate'][:-frame],parts['Garden']]),pcm)
for name,x in parts.items():
    out=dest/(name+'.wav')
    wavfile.write(out,rate,x)
    hz,a=wavfile.read(out)
    assert hz==48000 and a.dtype==np.int16 and np.array_equal(a,x)
    measured=subprocess.run(['ffmpeg','-v','info','-i',str(out),'-af','ebur128=peak=true','-f','null','-'],
                            stderr=subprocess.PIPE,check=True)
    logs=measured.stderr.decode(errors='ignore').split('Summary:')[-1]
    print(name,x.shape,(' '.join(logs.split())).split('[out')[0])
