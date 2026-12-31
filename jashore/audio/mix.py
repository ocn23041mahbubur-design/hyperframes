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
VO=[(0,6.25,1.0),(6.46,14.15,9.3),(14.45,20.45,18.8),(20.46,26.76,26.7),(26.79,32.42,35.1),(32.54,37.46,43.1),(37.5,41.44,51.3)]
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
dr*=env([(0,0),(1.5,1),(25,1),(26.3,.3),(33.6,.3),(34.8,1),(49,.85),(51,1),(57,1),(60,0)])
# --- pad
pad=Z()
def chord(notes,t,d,g):
    tt=np.arange(int((d+2)*SR))/SR; e=np.minimum(1,tt/1.6)*np.minimum(1,np.maximum(0,(d+2-tt)/2))
    for i,k in enumerate(notes):
        for det,p in ((-.6,-.6),(.5,.6)):
            f=semi(k)*(1+det*.002); x=sum(np.sin(2*np.pi*f*h*tt+rng.uniform(0,6))/h**1.6 for h in range(1,8)); add(pad,x*e,t,g/len(notes),p)
for no,t,d,g in (([-12,0,4,7],0,4.6,.1),([-7,0,5,9],4.4,4.4,.11),([-12,0,4,7],8.6,3.2,.11),([-3,0,4,9],11.6,3.2,.11),([-5,2,7,11],14.6,3.4,.11),([-7,0,5,9],17.9,2.8,.11),([-12,0,4,7],20.5,2.8,.11),([-5,2,7,11],23.1,2.8,.11),([-12,-9,-5,0],26,4.3,.15),([-16,-9,-4,0],30.1,4.2,.15),([-12,0,4,7],34.5,2.7,.13),([-7,0,5,9],37.,2.,.13),([-5,2,7,11],38.6,1.9,.14),([-12,0,4,7,12],40.2,2.3,.14),([-7,0,5,9],42.4,3.7,.12),([-3,0,4,9],46,3.5,.12),([-3,0,4,9],49.4,2.6,.13),([-7,0,5,9],51.9,2.2,.14),([-5,2,7,14],54,2.2,.16),([-12,0,4,7,12],56.1,3.2,.18)): chord(no,t,d,g)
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
flute([(.3,4,.6),(.9,7,.5),(1.4,9,1.5),(3.,12,.5),(3.5,9,.5),(4.,7,1.6),(5.8,9,.4),(6.2,7,.4),(6.6,5,.5),(7.1,4,1.4)],.11)
flute([(8.7,7,.4),(9.1,9,.4),(9.5,12,1.2),(10.9,14,.4),(11.3,12,.4),(11.7,9,1.3),(13.2,7,.4),(13.6,9,.4),(14.,7,.4),(14.4,4,.5),(14.9,2,1.1),(16.2,4,1.5)],.09)
flute([(18.1,9,.6),(18.7,12,1.6),(20.5,11,.4),(20.9,9,.5),(21.4,7,1.5),(23.1,5,.5),(23.6,4,.5),(24.1,2,.5),(24.6,0,1.1)],.09)
flute([(26.5,3,1.2),(27.9,2,.5),(28.5,0,1.8),(30.6,3,.5),(31.2,5,.5),(31.8,3,.6),(32.4,0,1.5)],.1)
flute([(38.9,12,.4),(39.3,14,.4),(39.7,16,1.5),(41.3,14,.4),(41.7,12,.9)],.11)
flute([(42.9,9,.4),(43.3,12,1.3),(44.8,11,.4),(45.2,9,.4),(45.6,7,1.3),(47.1,9,.4),(47.5,7,.4),(47.9,4,1.3)],.09)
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
seg(9.,17.6,.35,.5,False); seg(34.75,42.1,.65,.9,True); seg(42.3,49.2,.5,.6,False); seg(49.6,56.8,.6,1.,True)
for i,t in enumerate(np.arange(26.2,33.6,1.5)): add(pc,dhol(42,1.3),t,.42)   # slow footsteps
add(pc,dhol(38,2.2),25.85,.6); add(pc,dhol(38,2.),34.35,.8); add(pc,dhol(38,2.),56.95,.8)
# --- ambience
fx=Z()
for c in (0,1):
    w=rng.standard_normal(n); lap=bp(w,250,1100)*(.5+.5*np.sin(2*np.pi*.31*T+c)*np.sin(2*np.pi*.17*T+2*c)); fx[c]+=lap*.05*env([(0,0),(17.6,0),(18.6,1),(25.2,1),(26.2,0),(60,0)])   # river
    fx[c]+=bp(w,300,1500)*.014*(.6+.4*np.sin(2*np.pi*.19*T+c))*env([(0,0),(1,1),(8.4,1),(9.4,.4),(17.6,.3),(25,.3),(26,0),(41.8,0),(42.8,1),(49,.9),(50,0),(60,0)])   # air in the palms and the beds
    boil=env([(0,0),(8.2,0),(9.4,1),(17.2,1),(18.3,0),(60,0)]); fx[c]+=(lp(rng.standard_normal(n),260)*.07*(.7+.3*np.sin(2*np.pi*.9*T+c))+bp(rng.standard_normal(n),350,900)*.018)*boil   # fire
    rn=env([(0,0),(25.2,0),(26.5,1),(33.4,1),(34.7,0),(60,0)]); fx[c]+=(bp(rng.standard_normal(n),1800,8500)*.022+bp(rng.standard_normal(n),350,1300)*.02)*rn*(.85+.15*np.sin(2*np.pi*.21*T+c))   # rain on leaves
    syl=(.55+.45*np.sin(2*np.pi*3.1*T+c)*np.sin(2*np.pi*.83*T+c)); fx[c]+=(bp(rng.standard_normal(n),420,980)*.05*syl+bp(rng.standard_normal(n),1100,2600)*.016*syl)*env([(0,0),(34,0),(35,.55),(37.4,.65),(38.6,1.35),(40.5,1.1),(41.8,.8),(42.6,0),(60,0)])   # crowd
    fx[c]+=(lp(rng.standard_normal(n),420)*.10+bp(rng.standard_normal(n),500,1500)*.014)*(.7+.3*np.sin(2*np.pi*.27*T+2*c))*env([(0,0),(49.3,0),(50.4,1),(58,.8),(60,0)])   # town
for i in range(150): q=np.arange(int(.02*SR))/SR; add(fx,bp(rng.standard_normal(len(q)),1200,7000)*np.exp(-q*350),rng.uniform(8.8,17.8),.10*rng.random()**2,rng.uniform(-.6,.6))   # crackle
for i in range(150): d=rng.uniform(.04,.09); q=np.arange(int(d*SR))/SR; f0=rng.uniform(180,420); add(fx,np.sin(2*np.pi*(f0*q+f0*5*q**2))*np.sin(np.pi*q/d)**1.5,rng.uniform(8.8,17.8),.012*rng.uniform(.4,1),rng.uniform(-.6,.6))   # bubbles
for i in range(7): q=np.arange(int(.35*SR))/SR; add(fx,bp(rng.standard_normal(len(q)),400,3000)*np.exp(-q*9)*np.minimum(1,q/.03),18.6+i*1.05+rng.uniform(-.1,.1),.035,-.4)   # pole and oar
for i in range(90): q=np.arange(int(.09*SR))/SR; add(fx,(lp(rng.standard_normal(len(q)),500)*np.exp(-q*50)+bp(rng.standard_normal(len(q)),700,2600)*.3*np.exp(-q*35)),rng.uniform(26,34),.05*rng.uniform(.4,1),rng.uniform(-.6,.6))   # feet in mud
def thunder(d=3.6): t=np.arange(int(d*SR))/SR; x=rng.standard_normal(len(t)); return lp(x,150)*4*np.exp(-t*1.1)*(1+.7*np.sin(2*np.pi*2.7*t+1)*np.exp(-t))*np.minimum(1,t/.05)
add(fx,thunder(),25.7,.07,-.4); add(fx,thunder(),33.0,.05,.4)
def cheer(d,f): t=np.arange(int(d*SR))/SR; f_=f*(1+.25*np.sin(np.pi*np.clip(t/d,0,1))); p=2*np.pi*np.cumsum(f_)/SR; return bp(sum(np.sin(h*p+rng.uniform(0,6))/h**.6 for h in range(1,12)),450,2400)*np.sin(np.pi*t/d)**.6
for i in range(60): t=rng.choice([rng.uniform(34.7,37.6),rng.uniform(38.3,41.5)],p=[.3,.7]); add(fx,cheer(rng.uniform(.4,.9),rng.uniform(150,330)),t,.008,rng.uniform(-.9,.9))   # voices in the crowd
for i in range(80):   # birds
    t=rng.choice([rng.uniform(.4,8.6),rng.uniform(18,25),rng.uniform(42.6,49)],p=[.42,.24,.34]); f0=rng.uniform(2300,4200)
    for j in range(rng.integers(2,5)): tt=np.arange(int(.09*SR))/SR; add(fx,np.sin(2*np.pi*(f0*tt+rng.uniform(-6000,9000)*tt**2))*np.sin(np.pi*tt/.09)**2,t+j*.13,.011,rng.uniform(-.8,.8))
for t0,p in ((2.6,-.6),(5.9,.5)):   # doel-like whistle
    for j,f in enumerate((2100,2500,2300,2800,2450)): q=np.arange(int(.16*SR))/SR; add(fx,np.sin(2*np.pi*(f*q+500*q**2))*np.sin(np.pi*q/.16),t0+j*.19,.014,p)
def bell(): t=np.arange(int(.7*SR))/SR; return sum(np.sin(2*np.pi*f*t)*a for f,a in ((2350,1),(3720,.6),(5480,.35)))*np.exp(-t*7)
for t,p in ((49.95,-.6),(50.1,-.6),(50.25,-.6),(53.3,.5),(53.45,.5),(56.5,-.2),(56.65,-.2)): add(fx,bell(),t,.016,p)   # rickshaw bells
def horn(fs,d): t=np.arange(int(d*SR))/SR; e=np.minimum(1,t/.12)*np.minimum(1,(d-t)/.35); return lp(sum(np.tanh(1.6*np.sin(2*np.pi*f*t*(1-.02*np.exp(-t*9))+i)) for i,f in enumerate(fs)),1500)*e
for t,f,p in ((49.9,[392,494],-.6),(50.6,[330,415],.5),(55.9,[370,466],-.4)): add(fx,horn(f,.38),t,.012,p)
# --- room + mix
irn=int(2.6*SR); it=np.arange(irn)/SR
def rev(x,w): 
    o=x.copy()
    for c in (0,1): ir=lp(rng.standard_normal(irn),4200)*np.exp(-it*2.6); ir/=np.sqrt((ir**2).sum()); o[c]+=w*fftconvolve(x[c],ir)[:n]
    return o
fx*=2.6*env([(0,1.8),(8.5,1.8),(9.5,1.5),(17.5,1.5),(18.5,1.9),(25,1.9),(26.3,1.4),(34,1.4),(35,1.2),(42,1.3),(43,2.),(60,1.8)])
mus=rev(dr,.35)+rev(pad,.4)+rev(fl,.6)+rev(pc,.22)
lev=lp(np.abs(vo).sum(0),4,1); lev=np.clip(lev/ (np.percentile(lev[lev>1e-4],60)),0,1); duck=1-.5*lev
vs=.115/np.sqrt((vo[:,np.abs(vo[0])>.01]**2).mean()); mixd=mus*duck*.5+rev(fx,.12)*(1-.42*lev)*.85+rev(vo*vs,.035)*1.15
mixd*=env([(0,0),(.25,1),(58.6,1),(60,0)]); r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
for a,b in ((0,8.5),(8.5,18),(18,25.8),(25.8,34.3),(34.3,42.3),(42.3,49.5),(49.5,60)):
    q=slice(int(a*SR),int(b*SR)); print(a,'vo %.1f mus %.1f fx %.1f'%(r(vo[:,q]*vs*1.15),r((mus*duck*.5)[:,q]),r((fx*(1-.42*lev)*.85)[:,q])))
mixd=np.tanh(mixd*1.3)/1.3; wavfile.write(sys.argv[2],SR,(np.clip(mixd.T/np.abs(mixd).max()*.9,-1,1)*32767).astype(np.int16))
