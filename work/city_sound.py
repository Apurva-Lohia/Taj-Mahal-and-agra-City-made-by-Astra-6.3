from pathlib import Path
import numpy as np
import scipy.signal as dsp
from scipy.io import wavfile
work=Path(__file__).parent
rate=24000
duration=92
n=rate*duration
rng=np.random.default_rng(1643)
time=np.arange(n)/rate
track=np.zeros((n,2))
def tone(t,w,p,vol):
    i=int(t*rate)
    j=min(i+len(w),n)
    if j<=i:return
    track[i:j]+=w[:j-i,None]*np.array([np.sqrt(1-p),np.sqrt(1+p)])*vol
def noise(n,low,high):
    a=dsp.sosfilt(dsp.butter(2,[low,high],fs=rate,btype='bandpass',output='sos'),rng.standard_normal(n))
    return a/(a.std()+1e-9)
def section(a,b):
    return np.minimum(1,np.maximum(0,np.minimum(time-a,b-time)*1.55))
for c in range(2):
    track[:,c]+=.0078*noise(n,115,490)*(1+.19*np.sin(time*1.5))
    track[:,c]+=.014*noise(n,164,1100)*section(35.98,57.5)
    track[:,c]+=.016*noise(n,480,3400)*section(66,77)
    track[:,c]+=.0123*noise(n,144,875)*section(54,92)*(1+.23*np.sin(time*1.7))
for i in range(92):
    t=.16+i*.593
    if 22<t<27.45 or 33<t<36:continue
    u=np.arange(rate//4)/rate
    foot=noise(len(u),126,675)*np.exp(-28*u)*np.minimum(82*u,1)
    tone(t,foot,(-1)**i*.28,.114)
    if t<36:
        for k in range(24):
            delay=rng.uniform(.048,1.32)
            tone(t+delay,foot,rng.uniform(-.85,.85),.038*np.exp(-2.9*delay))
for i in range(58):
    start=rng.uniform(36.3,54.5)
    u=np.arange(int(rate*rng.uniform(.12,.89)))/rate
    hz=rng.uniform(111,244)
    base=2*np.pi*hz*(u+.0027*np.sin(18*u))
    f=sum(np.sin(k*base)/k for k in range(1,7))
    tone(start,f*np.sin(np.pi*u/u[-1])**2,rng.uniform(-.9,.9),.011)
for i in range(24):
    u=np.arange(int(.61*rate))/rate
    hz=rng.uniform(480,1500)
    ring=sum(np.sin(2*np.pi*hz*k*u)/k for k in [1,1.456,2.344,3.104])
    tone(rng.uniform(36.2,48.5),ring*np.exp(-9.8*u),rng.uniform(-.98,.98),.039)
for i in range(38):
    u=np.arange(int(.41*rate))/rate
    wave=noise(len(u),120,1860)*np.sin(np.pi*u/u[-1])**2
    tone(rng.uniform(66,76),wave,rng.uniform(-1,1),.044)
track*=np.clip(np.minimum(time,duration-time)*2,0,1)[:,None]
track*=.72/np.max(np.abs(track))
wavfile.write(work/'Agra ambience.wav',rate,np.asarray(track*32767,dtype=np.int16))
