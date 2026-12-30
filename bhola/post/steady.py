# usage: steady.py <frames-in> <frames-out> [first count shot]   motion-compensated temporal smoothing (reduces shimmer on fine detail)
import sys,os,glob,shutil,cv2,numpy as np
from multiprocessing import Pool
I,O=sys.argv[1:3]; cv2.setNumThreads(1)
def rd(k,f): return cv2.imread(f'{I}/s{k}_{f:04d}.jpg')
def one(a):
    k,f,n=a; c=rd(k,f); g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY); h,w=g.shape; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); acc=c.astype(np.float32); W=np.ones((h,w,1),np.float32); cb=cv2.GaussianBlur(acc,(0,0),3)
    for d in (-2,-1,1,2):
        if not 0<=f+d<n: continue
        o=rd(k,f+d); fl=cv2.GaussianBlur(D.calc(g,cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),None),(0,0),2)
        p=cv2.remap(o,xx+fl[...,0],yy+fl[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        e=np.abs(cv2.GaussianBlur(p,(0,0),3)-cb).max(2,keepdims=True)   # local mismatch (moving objects, uncovered areas) switches the neighbour off
        m=np.exp(-(e/9)**2)*(.8 if abs(d)==1 else .45); acc+=p*m; W+=m
    cv2.imwrite(f'{O}/s{k}_{f:04d}.jpg',np.clip(acc/W+.5,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':
    os.makedirs(O,exist_ok=True); J=[]
    for k in range(1,8):
        n=len(glob.glob(f'{I}/s{k}_*.jpg')); r=range(n)
        if len(sys.argv)>3:
            a,b,q=map(int,sys.argv[3:6]); r=range(a,a+b) if q==k else ()
        J+=[(k,f,n) for f in r]
    with Pool(4) as p: p.map(one,J,chunksize=4)
