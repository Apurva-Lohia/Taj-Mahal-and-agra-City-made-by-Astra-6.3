"""The Great Gate of Agra, 1653 / angled early reflections and a receding stone vault.

Run with Python, scipy, numpy and ffmpeg. Input credits are in Credits.txt.
"""
import os, subprocess
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from tracks import rate, decode, db, band

os.chdir(Path(__file__).resolve().parent)
rng=np.random.default_rng(1632)
n=rate*10
t=np.arange(n)/rate
outpath=Path('../Gateway.wav')

def rms(x):return np.sqrt(np.mean(x*x))
def gain(x,level):return x*(10**(level/20)/(rms(x)+1.e-10))
def trans(x,a,b):
    return .5-.5*np.cos(np.pi*np.clip((x-a)/(b-a),0,1))
def cut(track,start,dur=10.,speed=1.):
    i=round(start*rate)
    j=i+round(rate*dur*speed)
    x=track[i:j].astype(np.float64)
    if speed!=1.:x=signal.resample_poly(x,1000,round(speed*1000),axis=0)
    return x[:round(dur*rate)]
def pan(x,p):
    if x.ndim==1:x=x[:,None]
    return x*np.sqrt([1-p,1+p])
def impulse(rt,pre,taps,bandwidth=5360):
    # Different arrivals from side recesses, vault and wall corners.
    tick=np.arange(int(rt*rate))/rate
    response=np.zeros((len(tick),2))
    for c in range(2):
        env=trans(tick,pre,pre+.016)
        h=rng.normal(size=len(tick))*env
        v=band(h,135,2300)*np.exp(-6.91*tick/rt)
        v+=band(h,2200,bandwidth)*np.exp(-9.7*tick/rt)*.7
        response[:,c]=v/np.linalg.norm(v)
        for delay,alpha in taps:
            z=round(rate*(delay+rng.uniform(-.0012,.0012)))
            response[z,c]+=alpha*rng.uniform(.8,1.2)
    return response
def reflect(x,ir):
    if x.ndim==2:x=x.mean(axis=1)
    return signal.fftconvolve(x[:,None],ir,axes=0)[:len(x)]
def set_limiter(x,limit=-4.0):
    peak=maximum_filter1d(np.max(np.abs(x),axis=1),size=1601)
    ratios=np.minimum(1.,10**(limit/20)/(peak+1.e-8))
    return x*uniform_filter1d(ratios,size=601)[:,None]

exit_gate=trans(t,6.65,8.8)
outdoors=exit_gate[:,None]
stone=impulse(1.37,.038,[(.024,.34),(.030,.32),(.046,.27),(.067,.22),(.083,.18),(.097,.17)])
arch=impulse(.88,.024,[(.020,.36),(.033,.22),(.049,.24),(.056,.15)])
garden=impulse(.49,.044,[(.057,.09),(.087,.04)],3800)

# Alternating shoe contacts half a pace left and right of the central axis.
leather=decode('ragamuffin.mp3').mean(axis=1)
shoe=decode('sgcardinal.mp3').mean(axis=1)
onsets=[1.565,2.150,3.31,5.095,4.5,5.70,.945,2.15,3.31,1.565,4.5,
        2.15,5.095,.945,5.7,3.31,2.15,1.565,4.5]
scuffs=[1.735,2.47,8.96,9.685,10.47,12.52,13.35,14.265,15.09,15.93,19.235,
        20.815,21.62,22.325,26.095,27.76,29.525,32.035,32.8]
feet=np.zeros((n,2))
for i,(heel,toe) in enumerate(zip(onsets,scuffs)):
    start=.18+i*.536
    coarse=round((start-.09)*rate)
    velocity=rng.uniform(.96,1.065)
    shoe_heel=cut(leather,heel-.09*velocity,.495,velocity)
    shoe_toe=cut(shoe,toe-rng.uniform(.097,.124)*velocity,.495,velocity)
    # A yielding sole softens both attacks, keeping a little of the toe scuff.
    shoe_heel=band(shoe_heel,107,1890)
    shoe_toe=band(shoe_toe,453,4070)
    texture=gain(shoe_heel,0)+gain(shoe_toe,rng.uniform(-9.6,-7.5))
    env=np.arange(len(texture))/rate
    texture=texture*trans(env,.0,.055)*(1-trans(env,.233,.486))
    texture=np.tanh(texture/2.95)*2.95
    level=-34.2+rng.uniform(-1.0,.85)+(-.4 if i%2 else .3)
    tiled=pan(gain(texture,level),(-1)**(i+1)*rng.uniform(.073,.132))
    feet[coarse:coarse+len(tiled)]+=tiled[:n-coarse]
wet=reflect(feet,stone)
near=reflect(feet,arch)
drift=trans(t,2.6,7.7)[:,None]
mix=feet.copy()
mix+=(1-outdoors*.91)*((1-drift)*gain(wet,-37.2)+drift*gain(near,-39.7))
mix+=outdoors*gain(reflect(feet,garden),-50)

# A small group is heard only as unvoiced, distant movement and a murmur.
room=decode('craigsmith.mp3').mean(axis=1)
room=band(cut(room,.86,4.54),163,810)
room=np.tanh(room/(2.8*rms(room)))
hum=np.zeros((n,2))
for i,offset in enumerate([-.39,1.44,3.62,6.28]):
    p=(-1)**i*.46
    x=signal.resample_poly(room,100,rng.integers(92,108))
    u=np.arange(len(x))/rate
    x*=trans(u,0,.39)*(1-trans(u,u[-1]-.63,u[-1]))
    x=pan(x,p)
    j=round(offset*rate)
    if j<0:x=x[-j:]; j=0
    hum[j:j+len(x)]+=x[:n-j]
hum=band(hum,180,850)+gain(reflect(hum,stone),db(rms(hum))+1.2)
mix+=gain(hum,-39.0)*(1-.65*drift)*(1-.66*outdoors)

# A low pressure bed inside opens into a light breeze and a distant garden flock.
wind=band(rng.normal(size=(n,2)),73,418)+band(rng.normal(size=(n,1)),84,297)*1.4
flow=(.84+.34*trans(t,4.8,9.7)+.14*np.sin(t*1.56))[:,None]
mix+=gain(wind,-38.4)*flow
birds=decode('../../yamuna/soundlab/Audiobaaz911.mp3')
dawn=band(cut(birds,2.35),840,4160,3)
dawn=pan(dawn,-.21)
dawn+=gain(reflect(dawn,garden),db(rms(dawn))-8.)
mix+=gain(dawn,-36.5)*(.09+.14*drift+.77*outdoors)

# A line of jets along the channel. Each layer uses a different section of real
# water. Airborne spray broadens in the stereo field at the end of the arch.
basin=decode('bassimat.mp3')
jets=decode('luisabal.mp3')
shallow=band(cut(basin,25.4),475,3620)
splash=band(cut(jets,12.2),250,7130)
j1=pan(band(cut(jets,1.1,10,.943),210,4600),.58)
j2=pan(band(cut(jets,33.7,10,1.04),267,4400),-.58)
water=gain(splash,-34.5)+gain(shallow,-46)+gain(j1,-40)+gain(j2,-40)
range_gain=11/(11+(10-t)*1.49)
low=band(water,185,2180)
filtered=(.59+.41*outdoors)*low+(.25+.75*outdoors)*(water-low)
mix+=filtered*range_gain[:,None]*(.63+.37*outdoors)
mix+=(1-outdoors)*gain(reflect(filtered,stone),-48)
fade=trans(t,0,.147)*(1-trans(t,9.54,10.))
mix*=fade[:,None]
mix=set_limiter(gain(mix,-25.9))
wavfile.write(outpath,rate,np.round(mix*32767).astype('<i2'))
assert wavfile.read(outpath)[1].shape==(480000,2)
print('dBFS',db(rms(mix)),'L/R correlation',np.corrcoef(mix.T)[0,1],'peak',db(abs(mix).max()))
print('One-second levels',np.round(db(np.std(mix.reshape(10,-1,2),axis=1)),1))
probe=subprocess.run(['ffmpeg','-hide_banner','-i',str(outpath),'-af','ebur128=peak=true','-f','null','-'],stderr=subprocess.PIPE)
print(probe.stderr.decode(errors='ignore').split('Summary:')[-1])
