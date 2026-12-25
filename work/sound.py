from pathlib import Path
import numpy as np
import scipy.signal as dsp
from scipy.io import wavfile

rate=44100
duration=16
rng=np.random.default_rng(1653)
time=np.arange(rate*duration)/rate
track=np.zeros((len(time),2))

def noise(lo,hi):
    y=dsp.sosfilt(dsp.butter(3,[lo,hi],btype='bandpass',fs=rate,output='sos'),rng.standard_normal(len(time)))
    return y/y.std()

def place(start,wave,pan,vol):
    a=int(start*rate); b=min(len(time),a+len(wave))
    if a>=b:return
    track[a:b]+=wave[:b-a,None]*np.array([np.sqrt(1-pan),np.sqrt(1+pan)])*vol

# Air through the trees and different distances of splashing on the right.
for c in range(2):
    gust=.76+.22*np.sin(1.26*time+.2*c)+.15*np.cos(.71*time)+.07*np.sin(2.9*time)
    track[:,c]+=(noise(100,590)*.029+noise(1300,4600)*.013)*gust
    distance=.56+.4*np.cos(2*np.pi*(time-1.1)/6.85)
    track[:,c]+=(noise(530,2900)*.026+noise(3000,9250)*.016)*(.62+distance*.55)*(.83+.32*c)
for j in range(5200):
    t=rng.uniform(0,duration); f=rng.uniform(530,4400)
    u=np.arange(int(rate*rng.uniform(.009,.063)))/rate
    wave=np.sin(2*np.pi*f*(u+2.9*u**2))*np.exp(-113*u)*(1-np.exp(-1500*u))
    place(t,wave,rng.uniform(-.12,.95),rng.uniform(.004,.032))

# Small answering birds, varied pitch sweeps and quiet reflected calls.
for t0,pan,pitch in [(1.03,-.72,2450),(3.61,.51,1840),(6.67,-.6,2280),(8.24,.76,1660),(11.25,-.28,2840),(13.48,-.67,2010),(14.72,.38,1620)]:
    for j in range(int(rng.integers(2,6))):
        dur=rng.uniform(.086,.26)
        u=np.arange(int(rate*dur))/rate
        f=pitch*rng.uniform(.91,1.16)*(1+.17*np.sin(np.pi*u/dur*1.33)+.025*np.sin(91*u))
        a=np.cumsum(2*np.pi*f/rate)
        wave=(np.sin(a)+.16*np.sin(a*2.002))*np.sin(np.pi*u/dur)**1.8
        loud=rng.uniform(.023,.077)
        place(t0,wave,pan,loud)
        place(t0+.087,wave,-pan*.7,loud*.14)
        t0+=dur+rng.uniform(.045,.14)
for i in range(26):
    u=np.arange(int(rate*.24))/rate
    wave=(dsp.sosfilt(dsp.butter(2,390,fs=rate,output='sos'),rng.normal(size=len(u)))*1.3+.013*rng.normal(size=len(u)))*np.exp(-21*u)*np.minimum(1,95*u)
    place(.37+i*.605,wave,(-1)**i*.14,.51)
track*=np.clip(np.minimum(time,duration-time)*2.9,0,1)[:,None]
track=.81*track/np.max(abs(track))
wavfile.write(Path(__file__).with_name('Garden.wav'),rate,np.array(track*32767,dtype=np.int16))
