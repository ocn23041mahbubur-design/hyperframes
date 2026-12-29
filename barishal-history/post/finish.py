"""frames + titles + mix -> mp4.  usage: finish.py framesdir titlesdir mix.wav out.mp4 [t0,t1,...  -> stills only]"""
import sys, json, subprocess, os, numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy.ndimage import gaussian_filter
H=os.path.dirname(os.path.abspath(__file__)); fr,ti,mix,out=sys.argv[1:5]; W,HH=1920,1080; FPS=24
CUTS=[0,8.7,17.0,27.3,36.1,44.4,52.2,60.0]; C=[round(c*FPS) for c in CUTS]; X=12
SUB=json.load(open(H+'/subtitles.json')); CARDS=[('title',1.6,7.9,.9)]+[(f'ch{i+1}',CUTS[i]+.7,CUTS[i]+(5.6 if i<6 else 3.9),.6) for i in range(1,7)]+[('end',56.9,61,.8)]+[(f'sub{i}',a,b,.15) for i,(a,b,_) in enumerate(SUB)]
# contrast, saturation, (r,g,b) gain, bloom
G=[(1.10,1.12,(1.02,1,.97),.22),(1.16,1.16,(1.04,1,.95),.10),(1.08,.92,(.98,1,1.03),.30),(1.16,1.14,(1.02,1,.97),.10),(1.20,1.14,(1.04,1,.94),.10),(1.10,1.10,(1.02,1,.99),.34),(1.12,1.12,(1,1,1.01),.38)]
yy,xx=np.mgrid[0:HH,0:W]; VIG=(1-.26*np.clip(((xx/W-.5)**2*1.5+(yy/HH-.5)**2*1.7)*2,0,1)**1.3)[...,None].astype(np.float32)
_c={}
def card(k):
    if k not in _c: a=np.asarray(Image.open(f'{ti}/{k}.png').convert('RGBA'),np.float32)/255; _c[k]=(a[...,:3],a[...,3:])
    return _c[k]
def shot(i,f):
    p=f'{fr}/s{i+1}_{f:04d}.jpg'; a=np.asarray(Image.open(p).resize((W,HH),Image.LANCZOS),np.float32)/255; c,s,g,b=G[i]
    sm=np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((W//4,HH//4),Image.BILINEAR),np.float32)/255
    hi=np.clip(sm-.72,0,1)/.28; gl=gaussian_filter(hi,(5,5,0))*.6+gaussian_filter(hi,(18,18,0))*.6
    gl=np.asarray(Image.fromarray((np.clip(gl,0,1)*255).astype(np.uint8)).resize((W,HH),Image.BICUBIC),np.float32)/255
    a=1-(1-np.clip(a,0,1))*(1-np.clip(gl*b*sm.mean()**0,0,1)); a=.42+(a-.42)*c; l=a@np.array([.2126,.7152,.0722],np.float32); a=l[...,None]+(a-l[...,None])*s; a=a*np.array(g,np.float32)
    if i==2: a=rain(a,f)
    return np.clip(a,0,1)
RN={}
def rain(a,f):
    """three depths of wind-driven streaks, scrolled along their own direction"""
    if not RN:
        r=np.random.default_rng(3)
        for k,(num,L,w,al) in enumerate(((2600,26,0,.10),(1100,60,0,.13),(260,130,1,.12))):
            t=np.zeros((HH,W),np.float32)
            for x,y,s in zip(r.integers(0,W,num),r.integers(0,HH,num),r.uniform(.5,1,num)):
                q=np.arange(int(L*s)); t[(y+q)%HH,(x+(q*.42).astype(int))%W]+=al*s
                if w: t[(y+q)%HH,(x+1+(q*.42).astype(int))%W]+=al*s
            RN[k]=gaussian_filter(t,.6 if k<2 else 1.3,mode='wrap')*1.5
    v=sum(np.roll(RN[k],(int(f*sp)%HH,int(f*sp*.42)%W),(0,1)) for k,sp in ((0,57),(1,103),(2,211))); return a+v[...,None]*(np.array([.75,.85,.95],np.float32)-a*.4)
def frame(f):
    i=max(k for k in range(7) if C[k]<=f); a=shot(i,f-C[i])
    if i and f-C[i]<X: u=(f-C[i]+1)/(X+1); u=u*u*(3-2*u); a=shot(i-1,f-C[i-1])*(1-u)+a*u
    a=a*VIG; a+=np.random.default_rng(f).normal(0,.011,(HH,W,1)).astype(np.float32); t=f/FPS
    for k,t0,t1,fd in CARDS:
        o=min(1,(t-t0)/fd,(t1-t)/fd)
        if o>0: o=o*o*(3-2*o); c,m=card(k); m=m*o; a=a*(1-m)+c*m
    a=a*min(1,(f+1)/14,(C[7]-f)/16); return (np.clip(a,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if len(sys.argv)>5:
        for t in sys.argv[5].split(','): Image.fromarray(frame(int(float(t)*FPS))).save(f'{out}_{float(t):05.1f}.jpg',quality=92)
        sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{HH}','-r',str(FPS),'-i','-','-i',mix,'-c:v','libx264','-preset','medium','-b:v','10M','-maxrate','14M','-bufsize','20M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','224k','-t','60','-movflags','+faststart',out],stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for a in pool.imap(frame,range(C[7]),chunksize=4): p.stdin.write(a.tobytes())
    p.stdin.close(); sys.exit(p.wait())
