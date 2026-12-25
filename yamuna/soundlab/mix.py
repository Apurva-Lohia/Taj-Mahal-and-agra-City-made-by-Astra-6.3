"""Ten seconds on the Yamuna. Rebuild alongside the source MP3s with Python, numpy, scipy, FFmpeg."""
import os, subprocess
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter
from analyze import decode, rate, db

os.chdir(Path(__file__).resolve().parent)
rng=np.random.default_rng(1653)
N=10*rate
time=np.arange(N)/rate
mix=np.zeros((N,2))
out=Path('..')/'Yamuna.wav'

def lin(db):
    return 10**(db/20)
def rms(x):
    return np.sqrt(np.mean(x*x))
def gain(x,target):
    return x*(lin(target)/(rms(x)+1e-9))
def band(x,lo,hi,n=2):
    return signal.sosfilt(signal.butter(n,[lo,hi],fs=rate,btype='bandpass',output='sos'),x,axis=0)
def cut(src,at,seconds=10,speed=1.):
    samples=int(round(seconds*rate))
    start=int(round(rate*at))
    sound=src[start:start+round(samples*speed)]
    if speed!=1.:
        sound=signal.resample_poly(sound,1000,round(1000*speed),axis=0)
    return sound[:samples].astype(np.float64)
def air(x,tail=.65,wet=.12):
    # Sparse diffuse return from the far, uneven stone wall.
    irt=np.arange(int(tail*rate))/rate
    ir=np.exp(-6*irt/tail)*np.clip((irt-.025)*30,0,1)
    for ch in (0,1):
        irc=band(rng.normal(size=irt.shape)*ir,120,4000)
        y=signal.fftconvolve(x[:,ch],irc)[:len(x)]
        x[:,ch]+=y*wet*rms(x[:,ch])/max(rms(y),1e-9)
    return x
def put(snd,t,pan,level,fade=.03):
    pos=int(round(t*rate))
    x=gain(snd,level)
    if x.ndim==1:x=x[:,None]
    x=x*np.sqrt([1-pan,1+pan])
    n=int(fade*rate)
    env=np.sin(np.linspace(0,np.pi/2,n))**2
    x[:n]*=env[:,None]
    x[-n:]*=env[::-1,None]
    if pos<0: x=x[-pos:];pos=0
    mix[pos:pos+len(x)]+=x[:N-pos]

# Low diffuse breeze and pressure of passing air, with subtle, independent gusts.
mid=band(rng.normal(size=N),72,347)
w=band(rng.normal(size=(N,2)),89,603)
gusts=.88+.45*np.exp(-((time-2.7)/1.25)**2)+.23*np.exp(-((time-8.3)/1.6)**2)
mix+=gain((mid[:,None]+w*.62)*gusts[:,None],-33.8)

# The camera is near the surface. The second, softer layer adds body between ripples.
water=decode('TRP.mp3')
close=band(cut(water,12.04,speed=.87),162,5880,3)
close=close*.68+close.mean(axis=1,keepdims=True)*.32
far=band(cut(water,31.76,speed=.76),134,1400,3)
wash=band(cut(decode('Alex.mp3'),16.0,speed=.975),120,4850)
mix+=gain(close,-36.5)+gain(far[:,::-1],-40.5)+gain(wash,-33.7)

# Indian flock on the farther bank. Thin out the shrillest, nearest voices.
flock=band(cut(decode('Audiobaaz911.mp3'),28.1),800,3380,3)
flock=air(flock,1.05,.37)
flock*=np.c_[1-.28*time/10,.74+.27*time/10]
flock*= (.53 + .65*np.exp(-((time-2.05)/1.4)**2) + .59*np.exp(-((time-7.2)/1.3)**2))[:,None]
mix+=gain(flock,-38.4)

# Two soft crow calls taken from the recording of a river in Kerala.
# Free the calls from the hiss of fast water, unlike the slower-moving Yamuna.
crow=cut(decode('seventhsamurai.mp3'),48.72,4.5)[:,0]
f,t,s=signal.stft(crow,fs=rate,nperseg=1536,noverlap=1344)
power=np.abs(s)**2
noise=np.mean(power[:,t<1.3],axis=1,keepdims=True)
mask=gaussian_filter(power/(noise+1e-11),(.8,1.3))
gainmask=np.clip((mask-1.48)/7,0,1)**1.5
_,crow=signal.istft(s*gaussian_filter(gainmask,(1,2)),fs=rate,nperseg=1536,noverlap=1344)
crow=band(crow,525,3800)
crow=air(np.c_[crow,crow],1.46,.39)
put(crow,2.0,.28,-42.5,.33)

# Oar contact on frames 9 / 81 / 153 / 225. Release 29 frames later.
# The recorder's channels have mismatched phase. Keep the clearer left channel,
# then re-spatialize to the passing boat, including propagation time through air.
boat=decode('Fenodyrie.mp3')[:,0]
for i,(strike,span,spd,dbs,distance,pan) in enumerate([
    (.54,2.05,.894,-37.5,94,.24),
    (3.36,2.19,.902,-36,76,.115),
    (16.78,2.02,.926,-34.8,59,-.115),
    (26.49,1.67,.963,-34.25,45,-.37)]):
    t=(8+72*i)/24+distance/343
    stroke=band(cut(boat,strike-.13,span,spd),115,4350,2)
    stroke=stroke/(rms(stroke)+1e-8)
    stroke=np.tanh(stroke/5)*5
    stroke=air(np.c_[stroke,stroke],.45,.125)
    put(stroke,t-.13/spd,pan,dbs,.095)

# Taper the cue, then target a quiet documentary ambience without clipping.
fade=np.sin(np.pi*.5*np.clip(np.minimum(time/.43,(10-time)/.65),0,1))**2
mix*=fade[:,None]
mix=gain(mix,-26.5)
# Leave several dB of headroom after AAC encoding. Reduce only the handful of
# narrow pressure peaks from the closest ripples, using a linked stereo envelope.
from scipy.ndimage import maximum_filter1d, uniform_filter1d
envelope=maximum_filter1d(np.max(np.abs(mix),axis=1),size=1230)
limiter=np.minimum(1,lin(-4.6)/(envelope+1e-7))
mix*=uniform_filter1d(limiter,size=480)[:,None]
wavfile.write(out,rate,np.round(mix*32767).astype('<i2'))
print('RMS',db(rms(mix)),'L/R corr',np.corrcoef(mix.T)[0,1], 'peak',db(abs(mix).max()))
print('per second level',np.round(db(np.std(mix.reshape(10,-1,2),axis=1)),1))
assert wavfile.read(out)[1].shape==(480000,2)
probe=subprocess.run(['ffmpeg','-hide_banner','-i',str(out),'-af','ebur128=peak=true','-f','null','-'],stderr=subprocess.PIPE)
print(probe.stderr.decode(errors='ignore').split('Summary:')[-1])
