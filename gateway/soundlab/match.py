"""Continue the crossing by nineteen frames and cut to the Great Gate.
Both original cues are read-only. Run from this directory with Python, numpy, scipy and ffmpeg.
"""
import os
import subprocess
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
from tracks import rate, decode, db, band

os.chdir(Path(__file__).resolve().parent)
river=Path('../../yamuna/soundlab')
S=rate*10
extra=rate*2
N=S+extra
cut_sample=rate*19//24
assert cut_sample==38000
time=np.arange(N)/rate
gate=wavfile.read('../Gateway.wav')[1]
first=wavfile.read(river.parent/'Yamuna.wav')[1]
assert gate.shape==first.shape==(S,2)

def rising(u,a,b):
    return .5-.5*np.cos(np.pi*np.clip((u-a)/(b-a),0,1))
def rms(x):
    return np.sqrt(np.mean(x*x))
def level(x,target):
    return x*(10**(target/20)/(rms(x[:S])+1.e-12))
def cut(src,at,speed=1.):
    start=round(at*rate)
    x=src[start:start+round(N*speed)]
    if speed!=1.:
        x=signal.resample_poly(x,1000,round(speed*1000),axis=0)
    return x[:N].astype(np.float64)

# Continue precisely through the positions in the field recordings where the first cue ends.
water=decode(river/'TRP.mp3')
close=band(cut(water,12.04,.87),162,5880,3)
close=.68*close+.32*close.mean(axis=1,keepdims=True)
far=band(cut(water,31.76,.76),134,1400,3)
wash=band(cut(decode(river/'Alex.mp3'),16.0,.975),120,4850)
x=level(close,-36.5)+level(far[:,::-1],-40.5)+level(wash,-33.7)
bird=band(cut(decode(river/'Audiobaaz911.mp3'),28.1),800,3380,3)
bird*=np.c_[1-.28*time/10,.74+.27*time/10]
bird*= (.53+.65*np.exp(-((time-2.05)/1.4)**2)+.59*np.exp(-((time-7.2)/1.3)**2))[:,None]
x+=level(bird,-38.4)

# Continue the breeze through the transition while preserving the previous random sequence.
rng=np.random.default_rng(1653)
a=rng.normal(size=S)
b=rng.normal(size=(S,2))
mid=band(np.r_[a,rng.normal(size=extra)],72,347)
w=band(np.vstack([b,rng.normal(size=(extra,2))]),89,603)
gusts=.88+.45*np.exp(-((time-2.7)/1.25)**2)+.23*np.exp(-((time-8.3)/1.6)**2)
x+=level((mid[:,None]+w*.62)*gusts[:,None],-33.8)

# The oar drops back into the water at frame 225. Let the water leave the
# blade as the shot opens, then gradually replace this layer with indoor footsteps.
boat=decode(river/'Fenodyrie.mp3')[:,0]
start=26.49-.13
k=round(start*rate)
stroke=signal.resample_poly(boat[k:k+round(rate*1.67*.963)],1000,963)[:round(rate*1.67)]
stroke=band(stroke.astype(np.float64),115,4350)
stroke=np.tanh(stroke/(5*rms(stroke)))*5
ot=np.arange(len(stroke))/rate
stroke=level(stroke,-34.25)*rising(ot,0,.095)*(1-rising(ot,ot[-1]-.095,ot[-1]))
k=round(((8+72*3)/24+45/343-.13/.963)*rate)
x[k:k+len(stroke)]+=stroke[:,None]*np.sqrt([1.37,.63])

# Calibrate to the existing WAV over an unfaded interval with the same sound.
ref=slice(round(8.04*rate),round(9.28*rate))
reference=first.astype(np.float64)
scale=(reference[ref]*x[ref]).sum()/(x[ref]**2).sum()
x*=scale
print('Overlap cosine',np.corrcoef(reference[ref].ravel(),x[ref].ravel())[0,1])

# The gate footfall at 716 ms anticipates the change of camera by 76 ms.
# Use a graduated equal-power intercut, returning to the exact gateway waveform at 1.08s.
theta=rising(time[:extra],.475,1.08)*np.pi/2
bridge=gate.astype(np.float64).copy()
bridge[:extra]=gate[:extra]*np.sin(theta)[:,None]+x[S:]*np.cos(theta)[:,None]

# For standalone playback and a direct cut onto the existing MP4 fade, ease in
# from zero. For the longer combined reel, carry the river through at full level.
def pcm(x):
    assert np.max(abs(x))<32765
    return np.rint(x).astype('<i2')
standalone=bridge.copy()
standalone[:extra]*=rising(time[:extra],0,.182)[:,None]
match=pcm(standalone)
assert np.array_equal(match[round(1.08*rate):],gate[round(1.08*rate):])
out=Path('../GatewayMatch.wav')
wavfile.write(out,rate,match)

# Repair the 650 ms standalone fade only on this independent combined audio.
taper=rising(time[:S],9.13,9.35)
combined=pcm(np.vstack([reference*(1-taper[:,None])+x[:S]*taper[:,None],bridge]))
assert np.array_equal(combined[:int(rate*9.13)],first[:int(rate*9.13)])
assert np.array_equal(combined[S+extra:],gate[extra:])
reel=Path('FirstCrossingToGate.wav')
wavfile.write(reel,rate,combined)

for path in [out,reel]:
    hz,a=wavfile.read(path)
    assert hz==48000 and a.dtype==np.int16 and a.shape==(S if path==out else 2*S,2)
    log=subprocess.run(['ffmpeg','-hide_banner','-i',str(path),'-af','ebur128=peak=true','-f','null','-'],stderr=subprocess.PIPE,check=True)
    print(path, a.shape,log.stderr.decode(errors='ignore').split('Summary:')[-1])
print('100ms levels across shared cut',np.round(db(np.std(combined[S-rate:S+2*rate].astype(float).reshape(30,-1)/32767,axis=1)),1))
