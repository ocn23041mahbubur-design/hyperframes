"""Extra assets for the Jashore film, on top of the Barishal, Gazipur and Bhola libraries."""
import sys, os
sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../bhola/blender')]
from bhola_assets import *
import lib
W1=(.66,.63,.57)

# ---------------------------------------------------------------- people
def arms(o,name,l,r,extra=None,sleeve=None):
    """copy of a standing figure with new arms; l, r = [elbow, hand] in figure space (None = keep off)"""
    me=o.data; n=len(me.vertices); p=list(range(n))
    def f(i):
        while p[i]!=i: p[i]=p[p[i]]; i=p[i]
        return i
    for q in me.polygons:
        a=f(q.vertices[0])
        for v in q.vertices[1:]: p[f(v)]=a
    box={}
    for v in me.vertices: k=f(v.index); b=box.setdefault(k,[9,-9,9,-9]); b[0]=min(b[0],abs(v.co.x)); b[2]=min(b[2],v.co.z); b[3]=max(b[3],v.co.z)
    drop={k for k,b in box.items() if b[0]>.125 and b[2]>.78 and b[3]<1.5}; b=MB(); b.mats=list(me.materials); b.v=[tuple(v.co) for v in me.vertices]
    for q in me.polygons:
        if f(q.vertices[0]) not in drop: b.f.append(list(q.vertices)); b.mi.append(q.material_index); b.smooth.append(q.use_smooth)
    sk=lib._M['skin']
    for s,a in ((-1,l),(1,r)):
        if not a: continue
        e,h=a; mid=tuple((x+y)/2 for x,y in zip(e,h)); b.m(sleeve or sk,True).tube([(s*.18,0,1.4),tuple((x*.5+y*.5) for x,y in zip((s*.2,0,1.4),e)),e],[.058,.05,.044],8); b.m(sk,True).tube([e,mid,h],[.04,.034,.028],8); ball(b,*h,.034,.034,.045,8)
    if extra: extra(b)
    return b.obj(name,False)
def people():
    """everyday figures: standing, sitting, and a few with working arms"""
    c=lambda k:lib._M['c%s'%(k,)]; P={}
    for k,a,b_,s in (('man',(.62,.6,.55),(.3,.1,.07),0),('man2',W1,W1,0),('man3',(.12,.2,.3),(.4,.37,.3),0),('man4',(.33,.24,.13),(.1,.14,.28),0),('sari',(.5,.06,.04),(.5,.06,.04),1),('sari2',(.55,.33,.05),(.55,.33,.05),1),('sari3',(.04,.24,.2),(.04,.24,.2),1),('sari4',(.3,.08,.25),(.3,.08,.25),1),('sari5',W1,(.45,.4,.34),1)): P[k]=person(k,a,b_,sari=bool(s)); P[k]['shirt']=a
    P['sit']=person('sit',(.5,.45,.35),(.12,.16,.3),pose='sit',bare=True); P['sit2']=person('sit2',(.5,.06,.04),(.5,.06,.04),pose='sit',sari=True); P['sit3']=person('sit3',W1,(.3,.1,.07),pose='sit'); return P
def cheer(P,k,i):
    j=R.uniform(-.06,.06); return arms(P[k],f'ch{k}{i}',((-.3,.05,1.62+j),(-.24,.1,1.95+j)),((.3,.05,1.62-j),(.26,.12,1.97-j)) if i%2 else ((.25,-.01,1.15),(.24,.1,.92)),sleeve=lib._M['c%s'%(tuple(P[k]['shirt']),)])
def bundle(b,c,z=1.98,r=.24):
    b.m(mat('bn%s'%(c,),c,tuple(q*.6 for q in c),5,.95,.6),True); b.loft([ring(.02*S(p*5),0,z+r*.62*C(p),max(.01,r*S(p)*(1+.07*S(p*4))),max(.01,r*.92*S(p)),14) for p in (3.1,2.7,2.2,1.8,1.4,1.,.6,.3,.05)]); b.tube([(0,0,z+r*.55),(.05,.02,z+r*.8)],[.05,.075],7)

# ---------------------------------------------------------------- date palm, sap pots
def thile(b,x,y,z,s=1.,rope=True):
    """round-bellied clay sap pot"""
    b.m(mat('clay',(.40,.17,.085),(.27,.105,.052),3,.75,.35,streak=(2,2,26)),True); b.lathe([(r*s,z+h*s) for r,h in ((.03,0),(.1,.015),(.155,.08),(.17,.15),(.145,.225),(.085,.265),(.07,.29),(.098,.315),(.102,.325),(.08,.325),(.06,.29))],x,y,20)
    if rope: b.m(mat('rope',(.45,.36,.2),None,9,.9,.4),True).tube([(x+.083*s*C(a),y+.083*s*S(a),z+.285*s) for a in (tau*i/14 for i in range(15))],.011*s,5)
def datepalm(name,h=6.,pot=True,n=46,col=(.075,.115,.045)):
    """Phoenix sylvestris: rough trunk with old leaf bases, notched face, round stiff grey-green crown"""
    b=MB(); tk=mat('dtrunk',(.17,.125,.085),(.075,.055,.04),3.5,.95,1.); st=mat('dstub',(.21,.15,.095),(.1,.07,.045),5,.95,.8); lf=mat('dleaf',col,tuple(c*.5 for c in col),1.5,.42,0,rand=.35,translucent=.25,spec=.5); dd=mat('palmdead',(.2,.13,.05),(.1,.06,.03),2.,.8,0,translucent=.2)
    lx,ly=R.uniform(-.35,.35),R.uniform(-.2,.2); ax=lambda u:Vector((lx*S(u*2.6),ly*S(u*3.1),h*u-.15)); m=22
    b.m(tk,True).tube([tuple(ax(i/m)) for i in range(m+1)],[.175+.02*S(i*1.9)+(.1 if i==0 else 0)+(.05*max(0,i/m-.85)/.15) for i in range(m+1)],12); b.m(st)
    for i in range(int(h*30)):
        u=.04+.95*i/(h*30); a=i*2.39996; p=ax(u); d=Vector((C(a),S(a),0)); s=Vector((-S(a),C(a),0)); q=p+d*.15; L=R.uniform(.05,.1)+.08*max(0,u-.8)/.2; t=q+d*L+Vector((0,0,L*1.1)); w=.055
        b.add([tuple(q-s*w),tuple(q+s*w),tuple(q+s*w*.8+Vector((0,0,.07))),tuple(q-s*w*.8+Vector((0,0,.07))),tuple(t-s*w*.55),tuple(t+s*w*.55)],[(0,1,5,4),(4,5,2,3),(0,4,3),(1,2,5)])
    if pot:   # shaved, pale tapping face towards -y, with the pot tied under it
        u=.9; p=ax(u); b.m(mat('notch',(.6,.4,.2),(.42,.24,.1),7,.7,.3),True); b.loft([[(p.x+.15*w*S(a),p.y-.13-.085*C(a)*w,p.z+z) for a in (-1.2,-.7,-.2,.2,.7,1.2)] for z,w in ((-.32,.75),(-.2,1.05),(.0,1.15),(.2,1.),(.3,.7))],close=False)
        b.m(mat('bamboo',(.3,.22,.1),(.2,.13,.06),3.,.6,.2),True).tube([(p.x,p.y-.2,p.z-.2),(p.x,p.y-.33,p.z-.3)],.012,5); thile(b,p.x,p.y-.36,p.z-.72,1.15); b.m(mat('rope'),True).tube([(p.x+.08,p.y-.36,p.z-.4),(p.x+.14,p.y-.12,p.z-.14),(p.x-.14,p.y-.12,p.z-.14),(p.x-.08,p.y-.36,p.z-.4)],.01,5)
    top=ax(1.)
    for i in range(n):
        a=i*2.39996+R.uniform(-.12,.12); el=1.4-1.85*(i/n)**1.05+R.uniform(-.08,.08); L=R.uniform(1.9,2.5); d=Vector((C(a),S(a),0)); q=top+d*.08; path=[q.copy()]; dr=[]; e=el; K=12
        for k in range(K): v=d*C(e)+Vector((0,0,S(e))); q=q+v*(L/K); path.append(q.copy()); dr.append(v); e-=.028+.075*k/K
        b.m(dd if i>n-5 else lf).tube([tuple(x) for x in path],[.02*(1-k/(K+2)) for k in range(K+1)],3)
        for k in range(1,K):
            for hs in (0,.34,.67):
                q=path[k].lerp(path[k+1],hs); v=dr[k]; u=(k+hs)/K; sd=v.cross(Vector((0,0,1))); sd=sd.normalized() if sd.length>.01 else Vector((1,0,0)); up=sd.cross(v); ll=.5*S(math.pi*min(1,u*.8+.18))**.7+.06
                for sg in (-1,1): w=(sd*sg*.75+v*.65+up*R.uniform(-.1,.5)).normalized(); t1=q+w*ll*.5; hw=v*.016; b.add([tuple(q-hw),tuple(q+hw),tuple(t1+hw),tuple(q+w*ll-Vector((0,0,.05*ll))),tuple(t1-hw)],[(0,1,2,3,4)])
    o=b.obj(name,False); o['notch']=tuple(ax(.9)); return o

# ---------------------------------------------------------------- big roadside rain trees
def raintree(name,h=17.,sp=13.,n=34000):
    b=MB(); bark=mat('rbark',(.12,.1,.08),(.05,.042,.034),1.2,.95,1.,streak=(3,3,.5),moss=.5); lf=mat('leaf'+name,(.05,.09,.024),(.026,.05,.014),.8,.45,0,rand=.3,translucent=.3,spec=.4); tips=[]; b.m(bark,True)
    b.tube([(0,0,-.3),(.05,0,.5),(.1,.05,1.6),(.05,.1,3.),(0,.05,4.2)],[1.35,.95,.78,.74,.85],14)
    for i in range(7): a=i*tau/7+R.uniform(-.2,.2); b.tube([(1.9*C(a),1.9*S(a),-.25),(1.1*C(a),1.1*S(a),.2),(.62*C(a),.62*S(a),1.3)],[.12,.28,.2],8)
    def grow(p,d,L,r,lev):
        pts=[tuple(p)]; q=p.copy()
        for k in range(5): d=(d+Vector((R.uniform(-.2,.2),R.uniform(-.2,.2),R.uniform(-.08,.1)-(.05 if lev else .0)))).normalized(); q=q+d*L/5; pts.append(tuple(q))
        b.tube(pts,[r*(1-.09*k) for k in range(6)],9 if lev<2 else 4)
        if lev>=3: tips.append(q); return
        if lev==2: tips.append(q-d*L*.3)
        for k in range(3): a=R.uniform(0,tau); grow(q,(d*.8+Vector((C(a)*.75,S(a)*.75,R.uniform(-.05,.4)))).normalized(),L*R.uniform(.6,.75),r*.55,lev+1)
    for i in range(5): a=i*tau/5+R.uniform(-.3,.3); grow(Vector((.2*C(a),.2*S(a),3.9)),Vector((C(a),S(a),R.uniform(.75,1.25))).normalized(),h*.36,.46,0)
    b.m(lf)
    for i in range(n):
        t=tips[i%len(tips)]; v=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,.42))).normalized()*(R.random()**.45)*sp*.16; v.z*=.6; c=t+v
        a=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,.3)-.2)).normalized(); s=a.cross(Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1)))).normalized(); l=R.uniform(.2,.4); b.add([tuple(c),tuple(c+a*l*.5+s*l*.27),tuple(c+a*l),tuple(c+a*l*.5-s*l*.27)],[(0,1,2,3)])
    return b.obj(name,False)

# ---------------------------------------------------------------- flag of 1971
BD=[(88.45,26.6),(88.85,26.25),(89.1,26.35),(89.6,26.15),(89.85,25.9),(89.8,25.3),(90.4,25.15),(91.2,25.2),(92.0,25.18),(92.45,24.95),(92.2,24.5),(91.85,24.15),(91.4,24.1),(91.2,23.7),(91.35,23.1),(91.6,22.95),(91.8,23.4),(91.95,23.72),(92.25,23.65),(92.35,23.0),(92.6,22.0),(92.65,21.3),(92.3,20.8),(92.0,21.3),(91.8,22.1),(91.72,22.5),(91.4,22.8),(90.95,22.6),(90.7,22.1),(90.2,21.8),(89.8,21.85),(89.1,21.7),(89.0,22.4),(88.9,23.0),(88.6,23.3),(88.6,23.65),(88.75,24.0),(88.4,24.35),(88.05,24.6),(88.4,24.95),(88.95,25.2),(88.8,25.5),(88.1,25.85),(88.15,26.3)]
def flag71(L=3.2,nx=170):
    """green field, red disc, yellow outline map (in use until January 1972); returns object + wave(t)"""
    gn=mat('fgreen',(.0,.12,.062),(.0,.11,.056),.5,.8,0); rd=mat('fred',(.62,.006,.035),(.58,.005,.032),.5,.8,0); ye=mat('fyel',(.8,.5,.04),(.76,.47,.035),.5,.8,0); W=L*.6; ny=int(nx*.6)
    pl=[((a-90.35)*.91*.0605+.45*L/L,(c-23.7)*.0605) for a,c in BD]
    def inside(x,y):
        k=False; j=len(pl)-1
        for i in range(len(pl)):
            (xi,yi),(xj,yj)=pl[i],pl[j]
            if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi: k=not k
            j=i
        return k
    b=MB(); b.v=[(L*i/nx,0,W*j/ny) for j in range(ny+1) for i in range(nx+1)]; b.mats=[gn,rd,ye]
    for j in range(ny):
        for i in range(nx): k=j*(nx+1)+i; x,y=(i+.5)/nx,((j+.5)/ny-.5)*.6; b.f.append((k,k+1,k+nx+2,k+nx+1)); b.smooth.append(True); b.mi.append(2 if inside(x,y) else 1 if math.hypot(x-.45,y)<.2 else 0)
    o=b.obj('flag71'); base=np.array(b.v,np.float32); u=base[:,0]/L; v=base[:,2]/W
    def wave(t,ph=0.):
        q=base.copy(); a=u**.8; q[:,1]=L*(.085*a*np.sin(u*8.5-t*6.2+ph+v*.9)+.035*a*np.sin(u*17-t*9+v*2.4)); q[:,2]=base[:,2]-L*.12*u**1.6+L*.025*a*np.sin(u*7-t*5+ph); q[:,0]=base[:,0]*.95; o.data.vertices.foreach_set('co',q.ravel()); o.data.update()
    return o,wave

# ---------------------------------------------------------------- flowers (each source is a small patch of plants)
def _pet(b,o,d,s,n,L,w,cup=.25):
    b.add([tuple(o),tuple(o+d*L*.45+s*w-n*cup*L*.1),tuple(o+d*L*.85+s*w*.75+n*cup*L*.35),tuple(o+d*L+n*cup*L*.5),tuple(o+d*L*.85-s*w*.75+n*cup*L*.35),tuple(o+d*L*.45-s*w-n*cup*L*.1)],[(0,1,2,3,4,5)])
def _frame(n): a=n.cross(Vector((.13,.2,1)) if abs(n.z)<.9 else Vector((1,.1,0))).normalized(); return a,n.cross(a)
def fmat(k,c): return mat(k,c,tuple(q*.72 for q in c),30,.6,0,rand=.25,translucent=.35,spec=.2)
LEAFG=dict(c1=(.05,.105,.028),c2=(.028,.06,.016))
def gerbera(name,c,n=9,r=.3):
    b=MB(); lf=mat('gleaf',LEAFG['c1'],LEAFG['c2'],6,.5,0,rand=.3,translucent=.3); p1=fmat('ger%s'%(c,),c); ey=mat('geye',(.09,.05,.02),(.2,.13,.03),60,.8,.4)
    for i in range(n):
        a=R.uniform(0,tau); q=r*R.random()**.5; x,y=q*C(a),q*S(a); b.m(lf)
        for k in range(8): e=R.uniform(0,tau); d=Vector((C(e),S(e),R.uniform(.35,.9))).normalized(); s,n_=_frame(d); _pet(b,Vector((x,y,0)),d,s,Vector((0,0,-1)),R.uniform(.2,.32),.04,.5)
        for k in range(R.choice((1,2,2))):
            h=R.uniform(.38,.56); lx,ly=R.gauss(0,.05),R.gauss(0,.05); t=Vector((x+lx,y+ly,h)); b.m(lf,True).tube([(x,y,0),(x+lx*.4,y+ly*.4,h*.5),tuple(t)],[.006,.005,.005],5); nn=Vector((R.gauss(0,.3),-.45+R.gauss(0,.25),1)).normalized(); u,v=_frame(nn); b.m(p1)
            for lay,(m,L,w,cu) in enumerate(((20,.064,.0085,.12),(18,.052,.008,.3))):
                for j in range(m): e=tau*(j+.5*lay)/m; d=u*C(e)+v*S(e); _pet(b,t+nn*.003*lay,d,nn.cross(d),nn,L*R.uniform(.93,1.05),w,cu)
            b.m(ey,True).loft([[tuple(t+nn*z+(u*C(e)+v*S(e))*q_) for e in (tau*j/10 for j in range(10))] for q_,z in ((.021,.002),(.019,.011),(.008,.015))])
    return b.obj(name,False)
def rosebush(name,c,n=4,r=.26):
    b=MB(); lf=mat('rleaf',(.04,.085,.026),(.02,.045,.014),6,.4,0,rand=.3,translucent=.25,spec=.5); p1=fmat('ros%s'%(c,),c); b.m(lf)
    for i in range(n):
        a=R.uniform(0,tau); q=r*R.random()**.5; x,y=q*C(a),q*S(a)
        for st in range(3):
            h=R.uniform(.42,.72); lx,ly=R.gauss(0,.09),R.gauss(0,.09); P=[Vector((x+lx*u*u,y+ly*u*u,h*u)) for u in (0,.35,.7,1)]; b.m(lf,True).tube([tuple(p) for p in P],[.007,.006,.005,.004],4); b.m(lf)
            for k in range(20): u=R.uniform(.12,.93); p=Vector((x+lx*u*u,y+ly*u*u,h*u)); e=R.uniform(0,tau); d=Vector((C(e),S(e),R.uniform(-.2,.6))).normalized(); s,_=_frame(d); _pet(b,p+d*.03,d,s,Vector((0,0,-1)),R.uniform(.05,.085),.02,.3)
            t=P[-1]; nn=Vector((R.gauss(0,.3),-.25+R.gauss(0,.25),1)).normalized(); u_,v_=_frame(nn); b.m(p1)
            for lay,(m,L,w,tl) in enumerate(((6,.047,.024,.35),(5,.043,.022,.9),(5,.038,.018,1.5),(3,.034,.013,2.6))):
                for j in range(m): e=tau*j/m+lay*.6; d=u_*C(e)+v_*S(e); dd=(d+nn*tl).normalized(); _pet(b,t+d*.004,dd,nn.cross(d),(nn-d*.6).normalized(),L,w,.3)
    return b.obj(name,False)
def gladiolus(name,c,n=8,r=.28):
    b=MB(); lf=mat('sleaf',(.06,.12,.035),(.035,.075,.02),4,.45,0,rand=.3,translucent=.3); p1=fmat('gla%s'%(c,),c)
    for i in range(n):
        a=R.uniform(0,tau); q=r*R.random()**.5; x,y=q*C(a),q*S(a); b.m(lf); e0=R.uniform(0,math.pi)
        for k in range(5): e=e0+(k%2)*math.pi+R.gauss(0,.15); d=Vector((C(e)*.24,S(e)*.24,1)).normalized(); s=Vector((-S(e),C(e),0)); _pet(b,Vector((x,y,0)),d,s,Vector((C(e),S(e),0)),R.uniform(.45,.75),.017,.25)
        if R.random()<.85:
            h=R.uniform(.85,1.1); lx,ly=R.gauss(0,.04),R.gauss(0,.04)-.03; P=lambda u:Vector((x+lx*u*u,y+ly*u*u,h*u)); b.m(lf,True).tube([tuple(P(u)) for u in (0,.5,.8,1)],[.007,.006,.004,.002],5); f0=R.uniform(-1.9,-1.2)
            for k in range(11):
                u=.5+.48*k/11; g=1.-.8*(k/11)**1.3; e=f0+(.55 if k%2 else -.55)+R.gauss(0,.1); nn=Vector((C(e),S(e),.55)).normalized(); uu,vv=_frame(nn); t=P(u)+nn*.028; b.m(p1 if g>.35 else lf)
                for j in range(6): z=tau*j/6; d=uu*C(z)+vv*S(z); _pet(b,t,(d+nn*(.55 if g>.6 else 1.6)).normalized(),nn.cross(d),nn,.055*g,.02*g,.2)
    return b.obj(name,False)

# ---------------------------------------------------------------- cycle rickshaw
def rickshaw(name,hood=(.1,.25,.5),pas=None,drv=None):
    b=MB(); st=mat('rkst',(.05,.05,.055),None,2,.4,0,metal=.6); hd=mat('rk%s'%(hood,),hood,None,3,.6,.1); rd=mat('rkred',(.55,.04,.05),None,3,.45,0); ye=mat('rkyel',(.75,.5,.06),None,3,.5,0); W=lambda x,y,r:b.tube([(x,y+r*C(a),r+r*S(a)) for a in (tau*i/20 for i in range(21))],.022,6)
    b.m(st,True); W(-.5,-.55,.35); W(.5,-.55,.35); W(0,1.2,.34)
    for x,y,r in ((-.5,-.55,.35),(.5,-.55,.35),(0,1.2,.34)):
        for i in range(6): a=math.pi*i/6; b.tube([(x,y+r*C(a),r+r*S(a)),(x,y-r*C(a),r-r*S(a))],.005,3)
    for P in ([(-.5,-.55,.35),(.5,-.55,.35)],[(0,-.2,.5),(0,.35,.42),(0,.95,.85)],[(0,.35,.42),(0,.25,.92)],[(0,1.2,.34),(0,1.0,.98)],[(-.25,.85,1.02),(0,1.,1.),(.25,.85,1.02)],[(0,-.2,.5),(0,.25,.85),(0,.98,.92)]): b.tube(P,.02,6)
    b.m(st).box(-.1,.1,.13,.36,.9,.96); b.m(rd).box(-.42,.42,-.75,-.2,.5,.8); b.m(ye).box(-.43,.43,-.2,-.18,.52,.6); b.box(-.4,.4,-.77,-.75,.55,.75); b.m(rd).box(-.42,.42,-.8,-.7,.8,1.2); b.m(st).box(-.35,.35,-.2,.15,.42,.46)
    b.m(hd,True); b.loft([[(.47*C(a),y+.12*S(a)*k,1.0+dz+.62*S(a)*sc) for a in (math.pi*i/12 for i in range(13))] for y,k,dz,sc in ((-.8,-1,-.1,.75),(-.72,0,0,1),(-.45,0,.03,1.08),(-.18,.5,0,1.02))],close=False)
    o=b.obj(name,False); return o

# ---------------------------------------------------------------- steam
def steam(n,col=(.8,.76,.7),e=.55):
    m=bpy.data.materials.new('steam'); m.use_nodes=True; q=N(m.node_tree); uv=q('ShaderNodeTexCoord').outputs['Object']; r=q('ShaderNodeVectorMath',{0:uv},operation='LENGTH').outputs[1]; ob=q('ShaderNodeObjectInfo')
    v=q('ShaderNodeVectorMath',{0:uv,1:q('ShaderNodeCombineXYZ',{0:q.math('MULTIPLY',ob.outputs['Random'],50.)}).outputs[0]},operation='ADD').outputs[0]; a=q.math('MULTIPLY',q.math('POWER',q.math('SUBTRACT',1.,r,True),1.3),q.ramp(q.noise(v,1.7,5,.55),[(.42,0.),(.68,1.)])); a=q.math('MULTIPLY',a,ob.outputs['Alpha'],True)
    s=q('ShaderNodeMixShader',{0:a,1:q('ShaderNodeBsdfTransparent').outputs[0],2:q('ShaderNodeEmission',{0:rgba(col),1:e}).outputs[0]}).outputs[0]; finish(q,s,False); b=MB().m(m); b.add([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)]); src=b.obj('steam',False); P=[inst(src,0,0,0,0) for _ in range(n)]
    for o in P: o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
    def upd(t,orig,cam,life=4.,rise=.75,drift=(.18,.1),s0=.3,s1=.32,op=1.):
        for i,o in enumerate(P):
            age=(t+life*i/n+20)%life; k=int(round((t-age)*n/life))+i*77; j=random.Random(k); p=Vector(orig(j)); u=age/life; o.location=p+Vector((drift[0]*age+j.uniform(-.2,.2)*u,drift[1]*age+j.uniform(-.2,.2)*u,rise*age)); sc=s0+age*s1; o.scale=(sc,)*3
            o.rotation_euler=(cam.location-o.location).to_track_quat('Z','Y').to_euler(); o.color=(1,1,1,op*(1-u)**1.2*min(1,age*2.2))
    return upd

# ---------------------------------------------------------------- town houses for the evening shot
class Town:
    def __init__(s):
        s.win=[mat(f'cw{i}',(.3,.25,.2),None,1,.4,0,emit=(c,e)) for i,(c,e) in enumerate((((1,.5,.16),.8),((1,.68,.36),.8),((.6,.82,1),.6),((1,.38,.1),.6)))]; s.dk=mat('cdark',(.02,.025,.035),None,1,.2,0,spec=.6)
        s.wl=[mat(f'cb{i}',c,None,.3,.85,.1,moss=.4) for i,c in enumerate(((.46,.4,.32),(.3,.36,.38),(.46,.3,.22),(.38,.42,.34),(.5,.46,.38)))]; s.b=MB(); s.oc=[]
    def house(s,x,y,bw,d,fl,lit=.45):
        b=s.b; b.at(x,y,0); h=fl*3.2; b.m(R.choice(s.wl)).box(-bw/2,bw/2,0,d,0,h); b.box(-bw/2-.2,bw/2+.2,-.2,.1,h,h+.8)
        for f in range(fl):
            b.m(s.wl[0]).box(-bw/2-.15,bw/2+.15,-.8 if f else -1.1,0,f*3.2+3.0,f*3.2+3.12)
            for i in range(int(bw/2)): b.m(R.choice(s.win) if R.random()<lit else s.dk).box(-bw/2+.4+i*2,-bw/2+1.6+i*2,-.03,0,f*3.2+.9,f*3.2+2.4)
        if R.random()<.5: b.m(s.wl[1],True).lathe([(.8,h),(.8,h+1.5),(.15,h+1.8)],bw*.2,d*.5,10)
        s.oc.append((x,y+d/2,max(bw,d)*.75)); b.at()
