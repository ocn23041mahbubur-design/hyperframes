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
VO=[(0,7.45,1.0),(7.9,13.42,9.4),(13.62,21.7,16.5),(21.98,28.5,25.7),(28.76,32.45,33.0),(32.7,38.52,37.7),(38.7,43.85,44.7),(44.05,46.75,51.5),(46.93,48.8,55.2)]
sr,v=wavfile.read(sys.argv[1]); v=v.astype(float)/32768; assert sr==SR; vo=Z()
for a,b,t in VO:
    x=v[int(a*SR):int(b*SR)].copy(); f=int(.02*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); add(vo,x,t)
Sa=130.81; semi=lambda k:Sa*2**(k/12)
# --- tanpura
dr=Z()
def pluck(f,d=5.,b=.5):
    t=np.arange(int(d*SR))/SR; x=sum(np.sin(2*np.pi*f*h*t+rng.uniform(0,6))*(h**-.75)*np.exp(-t*(.5+.17*h))*(1+.6*np.sin(2*np.pi*(.5+.13*h)*t)) for h in range(1,18)); return x*np.minimum(1,t/.012)*b
t=0.; seq=[5-12,0,0,-12]; k=0
while t<58: add(dr,pluck(semi(seq[k%4])),t,.05,(-.4,.3,.4,0)[k%4]); t+=.82; k+=1
dr*=env([(0,0),(1.5,1),(15,1),(17,.75),(24.5,.7),(26,.35),(36,.5),(38,1),(44,.8),(46,.45),(51,.9),(57,1),(60,0)])
# --- pad
pad=Z()
def chord(notes,t,d,g):
    tt=np.arange(int((d+2)*SR))/SR; e=np.minimum(1,tt/1.6)*np.minimum(1,np.maximum(0,(d+2-tt)/2))
    for i,k in enumerate(notes):
        for det,p in ((-.6,-.6),(.5,.6)):
            f=semi(k)*(1+det*.002); x=sum(np.sin(2*np.pi*f*h*tt+rng.uniform(0,6))/h**1.6 for h in range(1,8)); add(pad,x*e,t,g/len(notes),p)
for no,t,d,g in (([-12,0,5,7],0,4.6,.1),([-12,0,5,9],4.5,4.6,.11),([-7,0,5,9],9,3.6,.12),([-5,2,7,11],12.5,3.6,.12),([-12,-9,0,3],16,4.8,.13),([-16,-9,-4,3],20.7,4.6,.13),([-12,-5,0,3],25.2,4.,.14),([-16,-4,0,3],29.1,3.8,.15),([-5,2,7,11],32.8,2.4,.15),([-12,0,4,7],35.1,2.5,.16),([-7,0,5,9],37.3,3.6,.12),([-12,0,4,7],40.8,3.6,.12),([-3,0,4,9],44.3,3.4,.12),([-7,0,5,9],47.6,3.4,.13),([-5,2,7,14],50.9,3.,.15),([-7,0,5,12],53.8,2.4,.16),([-12,0,4,7,12],56.1,3.2,.18)): chord(no,t,d,g)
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
flute([(.4,5,.6),(1.,7,.5),(1.5,9,1.5),(3.2,7,.4),(3.6,5,.4),(4.1,4,.5),(4.7,0,1.6),(6.5,2,.4),(6.9,4,.4),(7.3,5,1.4)])
flute([(9.,9,.5),(9.5,12,1.6),(11.3,14,.4),(11.7,12,.5),(12.3,9,1.2),(13.7,7,.4),(14.1,5,1.5)],.1)
flute([(16.1,3,1.1),(17.3,2,.4),(17.7,0,1.8),(19.9,3,.5),(20.4,5,.4),(20.8,7,1.4),(22.4,8,.4),(22.8,7,.5),(23.4,3,1.4)],.11)
flute([(32.6,7,.5),(33.1,11,.5),(33.6,14,1.4),(35.1,16,1.8)],.11)
flute([(37.4,12,.4),(37.8,14,.4),(38.2,16,1.2),(39.6,14,.4),(40.,12,.5),(40.6,9,1.),(41.8,7,.4),(42.2,9,.4),(42.6,12,1.5)],.1)
flute([(51.,9,.5),(51.5,12,.5),(52.,14,1.3),(53.5,12,.4),(53.9,9,.5),(54.5,12,1.1),(55.8,14,.4),(56.2,16,2.4)],.12)
# --- drums
pc=Z()
def dhol(f=72,d=.5,g=1.): t=np.arange(int(d*SR))/SR; return g*(np.sin(2*np.pi*(f*t+f*.35*(1-np.exp(-t*28))/28*2))*np.exp(-t*8)+.25*lp(rng.standard_normal(len(t)),900)*np.exp(-t*50))
def tin(f=370,g=1.): t=np.arange(int(.22*SR))/SR; return g*(sum(np.sin(2*np.pi*f*r*t)*a for r,a in ((1,1),(1.98,.5),(3.01,.35)))*np.exp(-t*24)+.3*bp(rng.standard_normal(len(t)),1500,6000)*np.exp(-t*90))
bt=.42
def seg(t0,t1,g0,g1,big):
    for i in range(int((t1-t0)/(bt/2))):
        t=t0+i*bt/2; s=i%16; g=g0+(g1-g0)*i*bt/2/(t1-t0)
        if s in ((0,3,6,8,11,14) if big else (0,6,10)): add(pc,dhol(58 if s%8==0 else 72,.6),t,(.42 if big else .28)*g)
        if s in (2,4,5,7,10,12,13,15): add(pc,tin(370 if s%3 else 294),t,.07*g*(1.5 if s in (4,12) else .8),.3)
seg(37.3,44.1,.5,.7,False); seg(50.9,57.3,.8,1.1,False)
for i,t in enumerate(np.arange(25.3,28.2,.84)): add(pc,dhol(42,1.3),t,.6)
seg(28.4,36.6,.7,1.1,True); add(pc,dhol(38,2.2),36.95,.9); add(pc,dhol(38,2.),25.2,.8); add(pc,dhol(42,1.6),57.4,.6)
# sewing machines: short motor bursts locked to the beat grid
def sew(d,r,f0): t=np.arange(int(d*SR))/SR; e=np.minimum(1,t/.05)*np.minimum(1,(d-t)/.08); k=(t*r)%1; return e*(bp(rng.standard_normal(len(t)),1400,5200)*np.exp(-k*9)*.8+.25*np.tanh(2*np.sin(2*np.pi*f0*t*(1+.04*np.minimum(1,t/.2)))))
SW=Z()
for k in range(30): add(SW,sew(rng.uniform(.5,1.5),rng.uniform(17,25),rng.uniform(110,170)),44.2+bt*int(rng.integers(0,14)),rng.uniform(.012,.035),rng.uniform(-.9,.9))
for i in range(int(6.6/bt)): add(pc,dhol(60,.35),44.3+i*bt,.26); add(pc,tin(520),44.3+i*bt+bt/2,.05,.3)
SW*=env([(0,0),(44,0),(44.6,1),(50.4,1),(51.2,0),(60,0)])
# --- ambience
fx=Z()
fx+=SW
for c in (0,1):
    w=rng.standard_normal(n); fx[c]+=bp(w,300,1600)*.022*(.6+.4*np.sin(2*np.pi*.19*T+c))*env([(0,0),(1,1),(8.6,1),(9.6,.5),(15.5,.5),(16.5,.7),(24.8,.6),(25.6,.9),(36.8,.8),(38,1.2),(43.8,1.),(44.6,0),(60,0)])   # leaves, field wind
    fx[c]+=bp(rng.standard_normal(n),3800,4600,3)*.03*(.5+.5*np.sign(np.sin(2*np.pi*14*T)))*env([(0,0),(15.6,0),(16.6,1),(24.6,1),(25.6,0),(60,0)])   # crickets
    ck=(rng.random(n)<9/SR)*rng.uniform(.2,1,n); fx[c]+=(bp(fftconvolve(ck,np.exp(-np.arange(900)/110.)*rng.standard_normal(900))[:n],700,7000)*.16+lp(rng.standard_normal(n),260)*.05)*env([(0,0),(15.8,0),(17,1),(24.6,1),(25.5,0),(60,0)])   # fire
    fx[c]+=(lp(rng.standard_normal(n),420)*.14+bp(rng.standard_normal(n),500,1500)*.018)*(.7+.3*np.sin(2*np.pi*.27*T+2*c))*env([(0,0),(50.4,0),(51.6,1),(58,.8),(60,0)])   # traffic
for i in range(46):   # birds
    t=rng.choice([rng.uniform(.5,15),rng.uniform(37.5,43.5)],p=[.7,.3]); f0=rng.uniform(2300,4200)
    for j in range(rng.integers(2,5)): tt=np.arange(int(.09*SR))/SR; add(fx,np.sin(2*np.pi*(f0*tt+rng.uniform(-6000,9000)*tt**2))*np.sin(np.pi*tt/.09)**2,t+j*.13,.011,rng.uniform(-.8,.8))
def horn(fs,d): t=np.arange(int(d*SR))/SR; e=np.minimum(1,t/.12)*np.minimum(1,(d-t)/.35); return lp(sum(np.tanh(1.6*np.sin(2*np.pi*f*t*(1-.02*np.exp(-t*9))+i)) for i,f in enumerate(fs)),1500)*e
for t,f,p in ((51.9,[392,494],-.6),(53.2,[330,415],.5),(54.75,[440,554],.2),(56.4,[370,466],-.4)): add(fx,horn(f,.38),t,.013,p)
# --- room + mix
irn=int(2.6*SR); it=np.arange(irn)/SR
def rev(x,w): 
    o=x.copy()
    for c in (0,1): ir=lp(rng.standard_normal(irn),4200)*np.exp(-it*2.6); ir/=np.sqrt((ir**2).sum()); o[c]+=w*fftconvolve(x[c],ir)[:n]
    return o
fx*=2.6
mus=rev(dr,.35)+rev(pad,.4)+rev(fl,.6)+rev(pc,.22)
lev=lp(np.abs(vo).sum(0),4,1); lev=np.clip(lev/ (np.percentile(lev[lev>1e-4],60)),0,1); duck=1-.5*lev
vs=.115/np.sqrt((vo[:,np.abs(vo[0])>.01]**2).mean()); mixd=mus*duck*.5+rev(fx,.12)*(1-.42*lev)*.85+rev(vo*vs,.035)*1.15
mixd*=env([(0,0),(.25,1),(58.6,1),(60,0)]); r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
for a,b in ((0,9),(9,16),(16,25.2),(25.2,37.3),(37.3,44.3),(44.3,50.9),(50.9,60)):
    q=slice(int(a*SR),int(b*SR)); print(a,'vo %.1f mus %.1f fx %.1f'%(r(vo[:,q]*vs*1.15),r((mus*duck*.5)[:,q]),r((fx*(1-.42*lev)*.85)[:,q])))
mixd=np.tanh(mixd*1.3)/1.3; wavfile.write(sys.argv[2],SR,(np.clip(mixd.T/np.abs(mixd).max()*.9,-1,1)*32767).astype(np.int16))
