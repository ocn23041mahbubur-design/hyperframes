"""Synthesised score + sound effects + placed narration -> mix.wav.  usage: mix.py narration.wav out.wav"""
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR=48000; D=60; n=SR*D; rng=np.random.default_rng(4); T=np.arange(n)/SR
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def env(pts): return np.interp(T,*zip(*pts))
def add(buf,x,t,g=1.,pan=0.):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    m=min(len(x),n-i)
    if m>0: buf[0,i:i+m]+=x[:m]*g*np.sqrt((1-pan)/2)*1.414; buf[1,i:i+m]+=x[:m]*g*np.sqrt((1+pan)/2)*1.414
Z=lambda:np.zeros((2,n))
# --- narration segments (source in, out, film time), from word timings
VO=[(0.10,7.65,1.0),(8.2,15.9,9.0),(16.34,26.05,17.3),(26.36,34.66,27.6),(34.71,42.58,36.4),(42.63,50.03,44.6),(50.15,55.33,52.5)]
sr,v=wavfile.read(sys.argv[1]); v=v.astype(float)/32768; assert sr==SR; vo=Z()
for a,b,t in VO:
    x=v[int(a*SR):int(b*SR)].copy(); f=int(.02*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); add(vo,x,t)
Sa=146.83; semi=lambda k:Sa*2**(k/12)
# --- tanpura
dr=Z()
def pluck(f,d=5.,b=.5):
    t=np.arange(int(d*SR))/SR; x=sum(np.sin(2*np.pi*f*h*t+rng.uniform(0,6))*(h**-.75)*np.exp(-t*(.5+.17*h))*(1+.6*np.sin(2*np.pi*(.5+.13*h)*t)) for h in range(1,18)); return x*np.minimum(1,t/.012)*b
t=0.; seq=[7-12,0,0,-12]; k=0
while t<58: add(dr,pluck(semi(seq[k%4])),t,.05,(-.4,.3,.4,0)[k%4]); t+=.82; k+=1
dr*=env([(0,0),(1.5,1),(16.5,1),(17.5,.12),(26.5,.12),(28,1),(57,1),(60,0)])
# --- pad
pad=Z()
def chord(notes,t,d,g):
    tt=np.arange(int((d+2)*SR))/SR; e=np.minimum(1,tt/1.6)*np.minimum(1,np.maximum(0,(d+2-tt)/2))
    for i,k in enumerate(notes):
        for det,p in ((-.6,-.6),(.5,.6)):
            f=semi(k)*(1+det*.002); x=sum(np.sin(2*np.pi*f*h*tt+rng.uniform(0,6))/h**1.6 for h in range(1,8)); add(pad,x*e,t,g/len(notes),p)
for no,t,d,g in (([-12,0,7,12],0,8.7,.1),([-12,0,4,7],8.5,4.3,.11),([-7,0,5,9],12.7,4.3,.11),([-12,-9,-5,-11],17,10,.13),([-12,0,4,7],27.5,4.4,.12),([-5,2,7,11],31.8,4.4,.12),([-7,0,5,9],36.1,4.1,.13),([-12,4,7,12],40.2,4.2,.13),([-3,0,4,9],44.4,3.9,.13),([-7,0,5,9],48.2,4.,.14),([-5,2,7,14],52.1,2.6,.15),([-12,0,4,7,12],54.6,4,.17)): chord(no,t,d,g)
# --- bansuri: list of (time, semitone, dur)
fl=Z()
def flute(ph,g=.12):
    t0=ph[0][0]; end=ph[-1][0]+ph[-1][2]; m=int((end-t0+.5)*SR); tt=np.arange(m)/SR+t0
    ts=[];ks=[]
    for a,k,d in ph: ts+=[a+.09,a+d-.02]; ks+=[k,k]
    f=np.interp(tt,ts,ks); e=np.zeros(m)
    for a,k,d in ph: e=np.maximum(e,np.clip((tt-a)/.12,0,1)*np.clip((a+d+.12-tt)/.2,0,1)*(.75+.25*np.sin(np.pi*np.clip((tt-a)/d,0,1))))
    vib=.22*np.sin(2*np.pi*5.1*tt)*np.clip((tt-t0)*.8,0,1); hz=semi(12)*2**((f+vib)/12); p=2*np.pi*np.cumsum(hz)/SR
    x=np.sin(p)+.32*np.sin(2*p)+.14*np.sin(3*p)+.04*np.sin(4*p); nz=bp(rng.standard_normal(m),1500,5200)*.16
    add(fl,(x+nz)*e,t0,g,.18)
flute([(.3,7,.7),(1.,9,.4),(1.4,12,1.6),(3.1,10,.4),(3.5,9,.5),(4.,7,1.5),(5.7,5,.4),(6.1,4,.5),(6.6,2,.5),(7.1,0,1.3)])
flute([(8.9,4,.5),(9.4,5,.4),(9.8,7,1.5),(11.5,9,.4),(11.9,7,1.),(13.,5,.4),(13.4,4,.5),(13.9,2,.5),(14.4,4,1.8)],.1)
flute([(26.2,0,.8),(27.,4,.6),(27.6,7,1.8),(29.6,9,.5),(30.1,12,1.5),(31.8,10,.4),(32.2,9,.5),(32.7,7,.9),(33.8,5,.5),(34.3,4,1.5)])
flute([(36.2,7,.4),(36.6,9,.4),(37.,12,1.2),(38.4,14,.4),(38.8,12,1.),(40.,9,.4),(40.4,7,.8),(41.4,9,.4),(41.8,12,1.9)],.09)
flute([(44.6,16,1.),(45.7,14,.5),(46.2,12,1.2),(47.6,9,.5),(48.1,12,.6),(48.7,14,.5),(49.2,16,2.2)],.09)
flute([(52.,12,.5),(52.5,14,.4),(52.9,16,1.4),(54.5,14,.4),(54.9,12,.5),(55.4,9,.5),(55.9,7,1.),(57.1,9,.35),(57.45,12,2.1)],.12)
# --- drums
pc=Z()
def dhol(f=72,d=.5,g=1.): t=np.arange(int(d*SR))/SR; return g*(np.sin(2*np.pi*(f*t+f*.35*(1-np.exp(-t*28))/28*2))*np.exp(-t*8)+.25*lp(rng.standard_normal(len(t)),900)*np.exp(-t*50))
def tin(f=370,g=1.): t=np.arange(int(.22*SR))/SR; return g*(sum(np.sin(2*np.pi*f*r*t)*a for r,a in ((1,1),(1.98,.5),(3.01,.35)))*np.exp(-t*24)+.3*bp(rng.standard_normal(len(t)),1500,6000)*np.exp(-t*90))
bt=.4095
for i in range(int((57.2-31.9)/(bt/2))):
    t=31.9+i*bt/2; s=i%16; g=np.interp(t,[31.9,37,50,57],[.35,.7,.85,1])
    if s in (0,6,10): add(pc,dhol(68 if s else 60),t,.3*g)
    if s in (2,3,5,8,11,12,14,15): add(pc,tin(370 if s%3 else 294),t,.07*g*(1.4 if s in (8,2) else .8),.3)
for i,t in enumerate(np.concatenate([np.arange(17.2,22,.96),np.arange(22,26.4,.48)])): add(pc,dhol(44,1.1),t,.5+.02*i)
add(pc,dhol(38,2.),26.5,.8); add(pc,dhol(42,1.6),57.4,.6)
# --- ambience
fx=Z()
for c in (0,1):
    w=rng.standard_normal(n); lap=bp(w,250,1100)*(.5+.5*np.sin(2*np.pi*.31*T+c)*np.sin(2*np.pi*.17*T+2*c)); fx[c]+=lap*.05*env([(0,0),(1,1),(8.5,1),(16.5,.7),(17.5,0),(27.3,0),(28.5,.6),(44,.8),(45,0),(52,0),(53,1),(60,0)])
    st=env([(0,0),(15.8,0),(17.6,.9),(22,1.),(26.4,.9),(28.2,0),(60,0)]); g_=.55+.3*np.sin(2*np.pi*.23*T+c*.7)+.15*np.sin(2*np.pi*.61*T+c)
    ww=rng.standard_normal(n); fx[c]+=(bp(ww,160,620)*.36*g_+bp(ww,620,1250,3)*.16*g_**3+bp(rng.standard_normal(n),2200,9000)*.055+lp(rng.standard_normal(n),110)*.55*(.6+.4*np.sin(2*np.pi*.4*T+c)))*st
    fx[c]+=bp(rng.standard_normal(n),3800,4600,3)*.03*(.5+.5*np.sign(np.sin(2*np.pi*14*T)))*env([(0,0),(44.3,0),(45.5,1),(51.5,1),(52.5,.4),(58,.3),(60,0)])   # crickets
def thunder(d=3.6): t=np.arange(int(d*SR))/SR; x=rng.standard_normal(len(t)); return lp(x,150)*4*np.exp(-t*1.1)*(1+.7*np.sin(2*np.pi*2.7*t+1)*np.exp(-t))*np.minimum(1,t/.03)+bp(x,300,2600)*np.exp(-t*8)*.7
for t,g,p in ((19.0,.5,-.4),(22.7,.55,-.3),(25.75,.4,-.4)): add(fx,thunder(),t,g,p)
for i in range(46):   # birds
    t=rng.choice([rng.uniform(.5,16),rng.uniform(28,44)],p=[.55,.45]); f0=rng.uniform(2300,4200)
    for j in range(rng.integers(2,5)): tt=np.arange(int(.09*SR))/SR; add(fx,np.sin(2*np.pi*(f0*tt+rng.uniform(-6000,9000)*tt**2))*np.sin(np.pi*tt/.09)**2,t+j*.13,.011,rng.uniform(-.8,.8))
def horn(fs,d): t=np.arange(int(d*SR))/SR; e=np.minimum(1,t/.12)*np.minimum(1,(d-t)/.35); return lp(sum(np.tanh(1.6*np.sin(2*np.pi*f*t*(1-.02*np.exp(-t*9))+i)) for i,f in enumerate(fs)),1500)*e
add(fx,horn([196,247,294],1.5),36.0,.035,-.5); add(fx,horn([87,110,131],1.9),51.4,.075,-.35); add(fx,horn([87,110,131],2.),57.7,.05,-.3)
for i in range(3): tt=np.arange(int(2.2*SR))/SR; add(fx,sum(np.sin(2*np.pi*620*r*tt)*a*np.exp(-tt*q) for r,a,q in ((1,1,1.6),(2.0,.6,2.4),(2.76,.5,3.5),(5.4,.25,7))),44.3+i*.8-.0,.022,.3)
# --- room + mix
irn=int(2.6*SR); it=np.arange(irn)/SR
def rev(x,w): 
    o=x.copy()
    for c in (0,1): ir=lp(rng.standard_normal(irn),4200)*np.exp(-it*2.6); ir/=np.sqrt((ir**2).sum()); o[c]+=w*fftconvolve(x[c],ir)[:n]
    return o
mus=rev(dr,.35)+rev(pad,.4)+rev(fl,.6)+rev(pc,.22)
lev=lp(np.abs(vo).sum(0),4,1); lev=np.clip(lev/ (np.percentile(lev[lev>1e-4],60)),0,1); duck=1-.5*lev
vs=.115/np.sqrt((vo[:,np.abs(vo[0])>.01]**2).mean()); mixd=mus*duck*.5+rev(fx,.12)*(1-.42*lev)*.85+rev(vo*vs,.035)*1.15
mixd*=env([(0,0),(.25,1),(58.6,1),(60,0)]); r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
for a,b in ((0,8.7),(8.7,17),(17,27.3),(27.3,36),(36,44.4),(44.4,52),(52,60)):
    q=slice(int(a*SR),int(b*SR)); print(a,'vo %.1f mus %.1f fx %.1f'%(r(vo[:,q]*vs*1.15),r((mus*duck*.5)[:,q]),r((fx*(1-.42*lev)*.85)[:,q])))
mixd=np.tanh(mixd*1.3)/1.3; wavfile.write(sys.argv[2],SR,(np.clip(mixd.T/np.abs(mixd).max()*.9,-1,1)*32767).astype(np.int16))
