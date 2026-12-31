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
VO=[(0,7.2,1.0),(7.84,12.35,9.7),(12.92,19.1,16.9),(19.48,27.1,26.1),(27.37,33.35,35.2),(33.65,39.15,42.7),(39.42,43.36,51.3)]
sr,v=wavfile.read(sys.argv[1]); v=v.astype(float)/32768; assert sr==SR; vo=Z()
for a,b,t in VO:
    x=v[int(a*SR):int(b*SR)].copy(); f=int(.02*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); add(vo,x,t)
Sa=138.59; semi=lambda k:Sa*2**(k/12)
# --- tanpura
dr=Z()
def pluck(f,d=5.,b=.5):
    t=np.arange(int(d*SR))/SR; x=sum(np.sin(2*np.pi*f*h*t+rng.uniform(0,6))*(h**-.75)*np.exp(-t*(.5+.17*h))*(1+.6*np.sin(2*np.pi*(.5+.13*h)*t)) for h in range(1,18)); return x*np.minimum(1,t/.012)*b
t=0.; seq=[7-12,0,0,-12]; k=0
while t<58: add(dr,pluck(semi(seq[k%4])),t,.05,(-.4,.3,.4,0)[k%4]); t+=.82; k+=1
dr*=env([(0,0),(1.5,1),(15.3,1),(16.6,.15),(25,.15),(26.5,.8),(34,1),(49,.85),(51,1),(57,1),(60,0)])
# --- pad
pad=Z()
def chord(notes,t,d,g):
    tt=np.arange(int((d+2)*SR))/SR; e=np.minimum(1,tt/1.6)*np.minimum(1,np.maximum(0,(d+2-tt)/2))
    for i,k in enumerate(notes):
        for det,p in ((-.6,-.6),(.5,.6)):
            f=semi(k)*(1+det*.002); x=sum(np.sin(2*np.pi*f*h*tt+rng.uniform(0,6))/h**1.6 for h in range(1,8)); add(pad,x*e,t,g/len(notes),p)
for no,t,d,g in (([-12,0,7,12],0,4.6,.1),([-12,0,4,7],4.5,4.6,.11),([-7,0,5,9],9,3.6,.11),([-5,2,7,11],12.5,3.4,.11),([-12,-9,-5,0],16,5,.13),([-16,-9,-4,0],20.8,4.6,.13),([-12,0,4,7],25.5,3.,.13),([-5,2,7,11],28.4,3.,.13),([-7,0,5,9],31.3,3.3,.14),([-12,0,4,7],34.5,3.8,.12),([-7,0,5,9],38.2,3.8,.12),([-3,0,4,9],42,3.8,.12),([-5,2,7,11],45.7,3.8,.12),([-3,0,4,9],49.4,2.6,.13),([-7,0,5,9],51.9,2.2,.14),([-5,2,7,14],54,2.2,.16),([-12,0,4,7,12],56.1,3.2,.18)): chord(no,t,d,g)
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
flute([(.3,7,.7),(1.,9,.4),(1.4,12,1.6),(3.1,14,.4),(3.5,12,.5),(4.,9,1.5),(5.7,7,.4),(6.1,9,.5),(6.6,7,.5),(7.1,4,1.5)])
flute([(9.,4,.5),(9.5,5,.4),(9.9,7,1.4),(11.5,9,.4),(11.9,12,1.1),(13.2,9,.4),(13.6,7,1.6)],.1)
flute([(17.4,3,1.2),(18.8,2,.5),(19.4,0,1.8),(21.7,3,.5),(22.3,2,.5),(22.9,0,1.9)],.085)
flute([(25.4,0,.6),(26.,4,.6),(26.6,7,1.6),(28.4,9,.5),(28.9,12,1.6),(30.7,14,.5),(31.2,12,.5),(31.7,9,.5),(32.2,7,1.8)],.11)
flute([(34.8,12,.4),(35.2,14,.4),(35.6,16,1.2),(37.,14,.4),(37.4,12,.5),(38.,9,1.),(39.2,7,.4),(39.6,9,.4),(40.,12,1.7)],.09)
flute([(42.4,9,.7),(43.2,12,1.5),(45.,11,.5),(45.5,9,.5),(46.,7,1.4),(47.6,4,.5),(48.1,7,1.2)],.09)
flute([(50.,9,.4),(50.4,12,.5),(51.,14,1.3),(52.5,12,.4),(52.9,9,.5),(53.5,12,1.),(54.7,14,.5),(55.3,16,.7),(56.1,19,.5),(56.6,16,2.)],.12)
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
seg(28.65,34.4,.4,.7,False); seg(34.5,42.,.7,.75,False); seg(49.6,56.8,.7,1.15,True)
for i,t in enumerate(np.arange(16.4,24.6,1.26)): add(pc,dhol(42,1.3),t,.5)
add(pc,dhol(38,2.2),16.05,.8); add(pc,dhol(40,1.8),25.5,.5); add(pc,dhol(38,2.),56.95,.8)
# --- ambience
fx=Z()
for c in (0,1):
    w=rng.standard_normal(n); lap=bp(w,250,1100)*(.5+.5*np.sin(2*np.pi*.31*T+c)*np.sin(2*np.pi*.17*T+2*c)); fx[c]+=lap*.04*env([(0,0),(1,1),(8.6,1),(9.6,.6),(15.4,.6),(16.4,0),(25,0),(26,1.1),(34,1.),(35,0),(41.8,0),(42.6,.45),(49,.4),(50,0),(60,0)])   # water
    st=env([(0,0),(15.4,0),(16.6,.8),(21,.9),(24.8,.85),(26.2,0),(60,0)]); g_=.55+.3*np.sin(2*np.pi*.23*T+c*.7)+.15*np.sin(2*np.pi*.61*T+c)
    ww=rng.standard_normal(n); fx[c]+=(bp(ww,160,620)*.15*g_+bp(ww,620,1250,3)*.07*g_**3+bp(rng.standard_normal(n),2200,9000)*.026+lp(rng.standard_normal(n),110)*.24*(.6+.4*np.sin(2*np.pi*.4*T+c)))*st   # storm
    fx[c]+=bp(w,300,1600)*.022*(.6+.4*np.sin(2*np.pi*.19*T+c))*env([(0,0),(34,0),(35,1.2),(41.6,1.1),(42.6,.8),(49,.7),(50,0),(60,0)])   # grass, leaves
    fx[c]+=bp(rng.standard_normal(n),3800,4600,3)*.02*(.5+.5*np.sign(np.sin(2*np.pi*14*T)))*env([(0,0),(41.8,0),(42.8,.8),(49,.8),(50,.4),(58,.3),(60,0)])   # crickets
    fx[c]+=(lp(rng.standard_normal(n),420)*.12+bp(rng.standard_normal(n),500,1500)*.016)*(.7+.3*np.sin(2*np.pi*.27*T+2*c))*env([(0,0),(49.3,0),(50.4,1),(58,.8),(60,0)])   # town
def thunder(d=3.6): t=np.arange(int(d*SR))/SR; x=rng.standard_normal(len(t)); return lp(x,150)*4*np.exp(-t*1.1)*(1+.7*np.sin(2*np.pi*2.7*t+1)*np.exp(-t))*np.minimum(1,t/.03)+bp(x,300,2600)*np.exp(-t*8)*.7
for t,g,p in ((18.2,.2,-.4),(21.5,.22,.3),(24.75,.2,-.2)): add(fx,thunder(),t,g,p)
def motor(d,f): t=np.arange(int(d*SR))/SR; k=(t*f)%1; return (lp(rng.standard_normal(len(t)),700)*np.exp(-k*7)*2+.5*np.sin(2*np.pi*f*2*t)*np.exp(-k*4))*np.minimum(1,t/.8)*np.minimum(1,(d-t)/.8)
add(fx,motor(8.5,7.3),.3,.02,.5); add(fx,motor(8.8,6.6),25.6,.03,.4)   # trawler engines
for i in range(9): t0=26.2+i*.9+rng.uniform(-.2,.2); q=np.arange(int(.35*SR))/SR; add(fx,bp(rng.standard_normal(len(q)),500,3800)*np.exp(-q*11)*np.minimum(1,q/.02),t0,.05,rng.uniform(-.6,.2))   # fish and net splashes
def low_(d,f): t=np.arange(int(d*SR))/SR; f_=f*(1+.18*np.sin(np.pi*np.clip(t/d,0,1))); p=2*np.pi*np.cumsum(f_)/SR; return lp(sum(np.sin(h*p)/h**.8 for h in range(1,9)),900)*np.sin(np.pi*t/d)**.7*(1+.2*np.sin(2*np.pi*23*t))
for t,f,p in ((34.75,118,-.4),(37.9,104,.5),(41.2,124,-.1)): add(fx,low_(1.1,f),t,.012,p)   # buffalo calls
for i in range(9): t=rng.choice([rng.uniform(.5,8),rng.uniform(26,33.5)]); q=np.arange(int(.28*SR))/SR; [add(fx,np.sin(2*np.pi*(1500*q-1100*q**2)+1.5*np.sin(2*np.pi*60*q))*np.sin(np.pi*q/.28),t+j*.33,.009,rng.uniform(-.8,.8)) for j in range(3)]   # gulls
for i in range(52):   # birds
    t=rng.choice([rng.uniform(9,15.5),rng.uniform(34.8,49)],p=[.4,.6]); f0=rng.uniform(2300,4200)
    for j in range(rng.integers(2,5)): tt=np.arange(int(.09*SR))/SR; add(fx,np.sin(2*np.pi*(f0*tt+rng.uniform(-6000,9000)*tt**2))*np.sin(np.pi*tt/.09)**2,t+j*.13,.011,rng.uniform(-.8,.8))
def horn(fs,d): t=np.arange(int(d*SR))/SR; e=np.minimum(1,t/.12)*np.minimum(1,(d-t)/.35); return lp(sum(np.tanh(1.6*np.sin(2*np.pi*f*t*(1-.02*np.exp(-t*9))+i)) for i,f in enumerate(fs)),1500)*e
for t,f,p in ((49.9,[392,494],-.6),(50.6,[330,415],.5),(55.9,[370,466],-.4)): add(fx,horn(f,.38),t,.012,p)
# --- room + mix
irn=int(2.6*SR); it=np.arange(irn)/SR
def rev(x,w): 
    o=x.copy()
    for c in (0,1): ir=lp(rng.standard_normal(irn),4200)*np.exp(-it*2.6); ir/=np.sqrt((ir**2).sum()); o[c]+=w*fftconvolve(x[c],ir)[:n]
    return o
fx*=2.6*env([(0,2.),(15.4,2.),(16.4,1),(25,1),(26,1.5),(34,1.5),(35,2),(60,1.8)])
mus=rev(dr,.35)+rev(pad,.4)+rev(fl,.6)+rev(pc,.22)
lev=lp(np.abs(vo).sum(0),4,1); lev=np.clip(lev/ (np.percentile(lev[lev>1e-4],60)),0,1); duck=1-.5*lev
vs=.115/np.sqrt((vo[:,np.abs(vo[0])>.01]**2).mean()); mixd=mus*duck*.5+rev(fx,.12)*(1-.42*lev)*.85+rev(vo*vs,.035)*1.15
mixd*=env([(0,0),(.25,1),(58.6,1),(60,0)]); r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
for a,b in ((0,9),(9,16),(16,25.5),(25.5,34.5),(34.5,42),(42,49.5),(49.5,60)):
    q=slice(int(a*SR),int(b*SR)); print(a,'vo %.1f mus %.1f fx %.1f'%(r(vo[:,q]*vs*1.15),r((mus*duck*.5)[:,q]),r((fx*(1-.42*lev)*.85)[:,q])))
mixd=np.tanh(mixd*1.3)/1.3; wavfile.write(sys.argv[2],SR,(np.clip(mixd.T/np.abs(mixd).max()*.9,-1,1)*32767).astype(np.int16))
