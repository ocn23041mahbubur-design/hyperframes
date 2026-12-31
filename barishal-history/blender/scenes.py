"""Seven shots. Each builder returns (length_seconds, update(t))."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import lib
S = math.sin
CUTS = [0, 8.7, 17.0, 27.3, 36.1, 44.4, 52.2, 60.0]; XF = .5; FPS = 24

def flora(wind=0., leafcol=(.05,.085,.018)):
    P=[palm(R.uniform(9,13),wind,f'palm{i}',lean=R.uniform(.6,2.6)) for i in range(4)]
    T=[tree(R.uniform(8,11),R.uniform(4,5.5),15000,f'tree{i}',(leafcol,(.065,.1,.02),(.04,.075,.022))[i],wind) for i in range(3)]
    global BU; BU=[bush(f'bush{i}') for i in range(3)]
    return P,T
def scatter(src, n, xf, yf, hf, zmin=.3, sc=(.8,1.2), tilt=.05, avoid=None, rz=None):
    out=[]; tries=0
    while len(out)<n and tries<n*30:
        tries+=1; x,y=xf(),yf(); z=hf(x,y)
        if z<zmin or (avoid and avoid(x,y)): continue
        out.append(inst(R.choice(src),x,y,z-.05,rz,R.uniform(*sc),tilt))
    return out
def bobber(o, t, amp=.05, ph=0., rz=0.):
    o.rotation_euler=(.018*S(t*1.1+ph),.035*S(t*.9+ph*2),o.get('rz',0)+rz); o.location.z=o.get('z0',-.12)+amp*S(t*1.3+ph)
def place(src,x,y,rz,sc=1.,z=-.12):
    o=inst(src,x,y,z,rz,sc); o['rz']=rz; o['z0']=z; return o
def rider(src, boat, x,y,z, rz=0, sc=1.):
    o=inst(src,x,y,z,rz,sc); o.parent=boat; return o
def folk():
    return dict(pole=person('pole',(.6,.55,.45),(.1,.14,.28),pole=True,bare=True), man=person('man',(.62,.6,.55),(.3,.1,.07)), man2=person('man2',(.62,.6,.55),(.62,.6,.55)),
                sari=person('sari',(.5,.06,.04),(.5,.06,.04),sari=True), sari2=person('sari2',(.55,.33,.05),(.55,.33,.05),sari=True), sit=person('sit',(.5,.45,.35),(.12,.16,.3),pose='sit',bare=True))
def birds(n, c, spread, material=None):
    m=material or mat('bird',(.05,.05,.05),None,1,.8,0); out=[]
    b=MB().m(m); b.add([(0,.42,0),(.07,0,.03),(0,-.4,0),(-.07,0,.03)],[(0,1,2,3)]); body=b.obj('bird',False)
    wl=MB().m(m); wl.add([(0,.13,0),(.5,.1,0),(.98,-.12,0),(.45,-.1,0),(0,-.13,0)],[(0,1,2,3,4)]); wing=wl.obj('wing',False)
    for i in range(n):
        o=inst(body,c[0]+R.gauss(0,spread[0]),c[1]+R.gauss(0,spread[1]),c[2]+R.gauss(0,spread[2]),0,1.); l=inst(wing,0,0,0,0); r=inst(wing,0,0,0,0); r.scale=(-1,1,1); l.parent=r.parent=o
        out.append((o,l,r,Vector(o.location),R.uniform(0,6),R.uniform(8,10)))
    def upd(t,v):
        v=Vector(v)
        for o,l,r,p,ph,f in out:
            o.location=p+v*t+Vector((0,0,.4*S(t*1.2+ph))); o.rotation_euler=(0,0,math.atan2(-v.x,v.y)); a=.55*S(t*f+ph)+.12; l.rotation_euler=(0,-a,0); r.rotation_euler=(0,a,0)
    return upd

# 1 ------------------------------------------------------------ dawn on the delta
def s1():
    world(4.5,8,sky=.35,sun=4.2,suncol=(1,.52,.22),fog=(.72,.42,.25),dens=.0028,low=.006,h=5,clouds=.62,cloudcol=(1.0,.55,.33),cloudark=(.25,.2,.27),haze=5)
    hf=lambda x,y:(abs(x+10*S(y*.013))-38-8*fbm(x,y,.02))*.10+.5*fbm(x,y,.12) if abs(x)<400 else 3
    hh=lambda x,y:min(hf(x,y),1.7+.5*fbm(x,y,.05))
    terrain(-150,150,-10,420,1.6,hh,ground_mat()); _,w=water(col=(.045,.04,.025),chop=.3)
    P,T=flora(); side=lambda:R.choice((-1,1))*R.uniform(34,100)
    scatter(P,150,side,lambda:R.uniform(25,400),hh); scatter(T,150,side,lambda:R.uniform(25,400),hh,.9)
    scatter(BU,330,lambda:R.choice((-1,1))*R.uniform(38,75),lambda:R.uniform(20,330),hh,.7,(.7,1.5)); G=[grass(f'g{i}',70,1.1) for i in range(3)]; scatter(G,1500,lambda:R.choice((-1,1))*R.uniform(28,60),lambda:R.uniform(10,130),hh,.05,(.7,1.5))
    H=[hut(f'h{i}') for i in range(2)]; scatter(H,12,lambda:R.choice((-1,1))*R.uniform(46,62),lambda:R.uniform(50,230),hh,.9,(.9,1.1),0,rz=1.3)
    F=folk(); A=nouka('A',10,2.1,sail=(.42,.13,.05),cargo=True); B=nouka('B',10,2.1,sail=(.55,.42,.27)); C=nouka('C',7,1.5,hood=False); D=nouka('D',8,1.8)
    bs=[(place(A,8.5,44,.35),(-.45,.9)),(place(B,-13,74,-.25),(.3,.9)),(place(A,17,125,.3),(-.3,.8)),(place(B,-4,165,.1),(0,.8)),(place(D,-24,48,2.8),(0,0)),(place(C,-5.2,24,-.5),(.45,.75))]
    rider(F['pole'],bs[5][0],0,-2.5,.42); rider(F['sit'],bs[5][0],0,1.2,.42); rider(F['pole'],bs[0][0],-.2,-4.0,.62); rider(F['man'],bs[1][0],.1,-4.1,.62); p0=[Vector(b.location) for b,_ in bs]
    bu=birds(14,(-16,95,20),(9,8,2.4)); c=camera(32)
    def u(t):
        w(t); bu(t,(3.2,-1.5,.1))
        for i,(b,v) in enumerate(bs): b.location=p0[i]+Vector((v[0]*t,v[1]*t,0)); bobber(b,t,.05,i*1.7)
        e=ease(t/9.4)*.6+t/9.4*.4; look(c,lerp((-1,0,1.5),(1.5,13,5.2),e),lerp((1,60,5.5),(2,80,7.),e))
    setup(exposure=.1); return u

# 2 / 3 -------------------------------------------------------- Chandradwip and the flood
def town(wind, storm=False):
    hh=lambda x,y:min((y-24-5*fbm(x,y,.03))*.17+.35*fbm(x,y,.15),(1.1 if storm else 2.4)+.4*fbm(x,y,.04))
    terrain(-150,170,8,240,1.4,hh,ground_mat())
    P,T=flora(wind); keep=lambda x,y:(abs(x-6)<9 and y<66) or (abs(x+17)<7 and y<56)
    m=inst(spire(),6,52,2.3,0); k=inst(chala(),-17,47,2.1,.12); H=[hut(f'h{i}') for i in range(3)]
    spots=[(-34,42,.2),(-44,50,-.3),(-31,56,.1),(24,43,-.15),(35,47,.2),(29,59,.4),(46,43,-.1),(58,50,.3),(-58,43,.1),(-70,52,.2),(72,46,0)]
    hs=[inst(R.choice(H),x,y,hh(x,y)+.3,rz,R.uniform(.9,1.12)) for x,y,rz in spots]
    near=lambda x,y:keep(x,y) or any((x-a)**2+(y-b)**2<34 for a,b,_ in spots)
    rz=0 if wind else None
    ps=scatter(P,95,lambda:R.uniform(-110,120),lambda:R.uniform(36,120),hh,.5 if storm else 1.2,avoid=near,rz=rz); ts=scatter(T,95,lambda:R.uniform(-120,130),lambda:R.uniform(64,190),hh,.5 if storm else 1.2,avoid=near,rz=rz)
    if not storm: scatter(BU,170,lambda:R.uniform(-100,110),lambda:R.uniform(52,90),hh,1.3,(.8,1.7),avoid=near)
    return hh,near,ps,ts,hs
def s2():
    world(15,-118,sky=.42,sun=8.5,suncol=(1,.7,.38),fog=(.55,.47,.38),dens=.0011,low=.001,h=6,clouds=.25,cloudcol=(1.,.82,.65),cloudark=(.42,.4,.44))
    hh,near,ps,ts,hs=town(0.); _,w=water(col=(.055,.05,.03),chop=.3)
    G=[grass(f'g{i}',70,.7) for i in range(3)]; scatter(G,2600,lambda:R.uniform(-55,65),lambda:R.uniform(22,50),hh,.12,(.6,1.3),avoid=lambda x,y:abs(x-6)<4)
    bn=banana(); scatter([bn],40,lambda:R.uniform(-75,80),lambda:R.uniform(38,66),hh,1.4,(1,1.5),avoid=near)
    st=mat('terratrim'); b=MB().at(6,46.5,2.3); ghat(b,st,7,16,.2,1.25); b.obj('ghat')
    F=folk(); A=nouka('A',10,2.1,sail=(.42,.13,.05),cargo=True); B=nouka('B',10,2.1); C=nouka('C',7,1.5,hood=False)
    bs=[place(A,-15,18,-1.35,1.1),place(B,16,24.5,.25),place(B,20,24,.1),place(C,-9,25,-.3),place(C,-12,24.4,.15),place(B,-27,22.5,.3),place(A,40,20,1.3)]; rider(F['pole'],bs[0],-.2,-4,.62); rider(F['sit'],bs[0],0,3.9,.75); rider(F['pole'],bs[6],-.2,-4,.62); p0=[Vector(b.location) for b in bs]
    walk=[]
    for i,(k,x,y,r) in enumerate([('sari',4.5,41,0),('man',7.3,39,0),('man2',5.6,44.4,3.1),('sari2',-3,40,1.4),('man',-9,41,-1.4),('sari',14,38,1.),('man',17.5,35.5,2.8),('man2',-12,38,.4),('pole',22,36,2.),('sari2',27,38,.5)]):
        o=inst(F[k],x,y,hh(x,y)+.02,r); walk.append((o,Vector(o.location),r))

        walk[-1]=(o,Vector(o.location),r)
    bu=birds(16,(20,70,25),(8,8,2.5)); c=camera(30)
    def u(t):
        w(t); bu(t,(-3.4,-.6,.1)); bs[0].location=p0[0]+Vector((.55*t,.08*t,0)); bs[6].location=p0[6]+Vector((-.6*t,0,0))
        for i,b in enumerate(bs): bobber(b,t,.04,i*1.3)
        for i,(o,p,r) in enumerate(walk):
            if i in (3,4,5): o.location=p+Vector((-math.sin(r),math.cos(r),0))*.6*t+Vector((0,0,.03*abs(S(t*5+i))))
        e=ease(t/8.8)*.5+t/8.8*.5; look(c,lerp((-17,-6,2.3),(1.5,1,6.2),e),lerp((-1,48,8.4),(5,52,10.5),e))
    setup(exposure=-.1); return u
def s3():
    sun,bg,off=world(24,160,sky=.07,sun=.5,suncol=(.7,.82,1),fog=(.06,.075,.085),dens=.0062,low=.004,h=6,clouds=1.25,cloudcol=(.1,.12,.135),cloudark=(.014,.018,.024),tint=((.05,.06,.07),.8),haze=3,soft=15)
    hh,near,ps,ts,hs=town(.95,True)
    rr=random.Random(5); W=[]
    for i in range(26):
        L=2.6*1.19**i if i<17 else rr.uniform(14,34); a=rr.gauss(.25,.55); A=.0135*L**1.02*(1 if L<30 else .75); W.append((A,L,math.cos(a),S(a),-math.sqrt(9.8*tau/L)*.9,rr.uniform(0,tau)))
    oc=dict(n=330,size=190,scale=1.5); o,wu=water(col=(.028,.034,.03),rough=.12,chop=.8,wscale=.9,ocean=oc,y0=55)
    n=(oc['n']+1)**2; co=np.empty(n*3+12); o.data.vertices.foreach_get('co',co); base=co.reshape(-1,3).copy(); LV=3.15
    def sea(x,y,t):
        z=0.; dx=0.; dy=0.; damp=1/(1+np.exp((y-58)/9))*.72+.28
        for A,L,cx,cy,w,p in W: f=(x*cx+y*cy)*tau/L+w*t+p; z=z+A*np.sin(f); dx=dx+A*cx*np.cos(f)*.8; dy=dy+A*cy*np.cos(f)*.8
        return z*damp,dx*damp,dy*damp
    A=nouka('A',9,2.); B=nouka('B',7,1.5,hood=False); F=folk(); bt=[(place(A,-3.5,19,-1.0),0),(place(B,17,30,.5),2.)]; rider(F['sit'],bt[0][0],0,-3.3,.5); rider(F['sit'],bt[0][0],.1,3.,.5)
    sm=folk(); 
    for x,y,k in ((3.2,48.4,'man'),(4.1,48.3,'sari'),(7.4,48.3,'sari2'),(8.4,48.4,'man2')): inst(sm[k],x,y,3.3,R.uniform(-.6,.6)+3.1)
    # debris: thatch roofs adrift, logs
    lg=MB().m(mat('trunk'),True); lg.tube([(0,-3,0),(.2,0,.05),(0,3.2,0)],[.2,.17,.12]); lg=lg.obj('log',False); deb=[(place(lg,rr.uniform(-20,28),rr.uniform(16,40),rr.uniform(0,3)),rr.uniform(0,6)) for _ in range(9)]
    # lightning bolt
    bm=mat('bolt',(1,1,1),None,1,1,0,emit=((.75,.85,1),60)); b=MB().m(bm); p=Vector((-52,230,125)); pts=[tuple(p)]
    while p.z>2:
        p=p+Vector((rr.gauss(.25,3.),rr.gauss(0,1),-rr.uniform(3,6))); pts.append(tuple(p))
        if rr.random()<.28:
            q=p.copy(); br=[tuple(q)]
            for _ in range(rr.randint(3,6)): q=q+Vector((rr.gauss(2.5,2.),0,-rr.uniform(2,4))); br.append(tuple(q))
            b.tube(br,.09,4)
    b.tube(pts,.2,5); bolt=b.obj('bolt'); fl=bpy.data.lights.new('F','SUN'); fl.color=(.75,.85,1); fl.angle=.05; fo=bpy.data.objects.new('F',fl); bpy.context.collection.objects.link(fo); fo.rotation_euler=(math.radians(-62),0,math.radians(-14))
    c=camera(28); rot=[Vector(q.rotation_euler) for q in ps+ts]
    def u(t):
        wu(t*2.2); z,dx,dy=sea(base[:n,0],base[:n,1],t); q=base.copy(); q[:n,0]+=dx; q[:n,1]+=dy; q[:n,2]=z+LV; o.data.vertices.foreach_set('co',q.ravel()); o.data.update()
        def ride(b,ph,vx,vy,k=1.):
            x0,y0=b['x0']+vx*t,b['y0']+vy*t; zc=sea(x0,y0,t)[0]; g=1.6; zx=(sea(x0+g,y0,t)[0]-sea(x0-g,y0,t)[0])/2/g; zy=(sea(x0,y0+g,t)[0]-sea(x0,y0-g,t)[0])/2/g
            b.location=(x0,y0,LV+zc-.05); nr=Vector((-zx*k,-zy*k,1)).normalized(); qn=Vector((0,0,1)).rotation_difference(nr); b.rotation_mode='QUATERNION'; from mathutils import Quaternion
            b.rotation_quaternion=qn@Quaternion((0,0,1),b['rz']+.12*S(t*.8+ph))
        for b,ph in bt+deb:
            if 'x0' not in b: b['x0']=b.location.x; b['y0']=b.location.y
            ride(b,ph,.9 if b.data.name.startswith('log') else .55,.1)
        gust=.5+.5*S(t*1.7)+.3*S(t*4.1)
        for i,(p,r) in enumerate(zip(ps+ts,rot)): p.rotation_euler=(r.x+.02*S(t*3+i),r.y+.07+.055*gust+.02*S(t*5.3+i*1.7),r.z)
        off.inputs[1].default_value=(-t*.11,t*.02,t*.03); f=flash(t); fl.energy=6*f; bg.inputs[1].default_value=1+2.6*f; bolt.hide_render=f<.25
        e=t/10.8; sh=.05; look(c,(-9+9*e+sh*S(t*7.3),-2+5*e,6.1+.5*S(t*.9)+sh*S(t*9.1)),(3+2.5*e+sh*S(t*6.1),52,9.6+.6*e+sh*S(t*8.2)))
    setup(exposure=1.05); return u
def flash(t):
    f=0
    for t0,a in ((1.9,1.),(2.08,.6),(5.6,.8),(5.75,1.),(8.6,.7)):
        d=t-t0
        if 0<=d<.6: f=max(f,a*math.exp(-d*9))
    return f

# 4 ------------------------------------------------------------ Durga Sagar
def s4():
    world(26,-112,sky=.42,sun=8.,suncol=(1,.82,.58),fog=(.46,.54,.58),dens=.0009,low=.0008,h=5,clouds=.22,cloudcol=(1.05,1.0,.95),cloudark=(.5,.56,.65))
    def hh(x,y):
        d=max(abs(x)/92,abs(y-92)/84); r=(abs(x/92)**5+abs((y-92)/84)**5)**.2; h=(r-1)*42+.25*fbm(x,y,.12); h=min(h,3.+.4*fbm(x,y,.05))
        i=2.-((x-8)**2/20**2+(y-98)**2/13**2)*2.0+.3*fbm(x,y,.15); return min(max(h,min(i,1.6),-1.5),2.85 if abs(x+1)<10 and y>-4 else 9)
    terrain(-190,190,-40,300,1.6,hh,ground_mat(grass=(.06,.105,.02))); _,w=water(col=(.018,.045,.035),chop=.16,wscale=.8)
    P,T=flora(leafcol=(.05,.1,.018)); isl=lambda:R.gauss(8,8); av=lambda x,y:y<14 and abs(x)<26
    scatter(T,16,isl,lambda:R.gauss(98,5),hh,.7,(.75,1.05)); scatter(P,11,isl,lambda:R.gauss(98,5),hh,.6,(.75,1.))
    out=lambda x,y:av(x,y) or (abs(x)<96 and 8<y<176)
    scatter(P,150,lambda:R.uniform(-130,130),lambda:R.uniform(4,220),hh,1.6,avoid=out); scatter(T,230,lambda:R.uniform(-150,150),lambda:R.uniform(4,270),hh,1.6,avoid=out)
    scatter(BU,380,lambda:R.uniform(-125,125),lambda:R.uniform(4,215),hh,1.2,(.8,1.8),avoid=out); scatter(BU,26,lambda:R.gauss(8,9),lambda:R.gauss(98,6),hh,.4,(.7,1.2)); G=[grass(f'g{i}',80,.55) for i in range(3)]; scatter(G,1500,lambda:R.uniform(-34,34),lambda:R.uniform(-6,12),hh,.1,(.6,1.3),avoid=lambda x,y:abs(x+1)<7.6)
    LL=[lily(f'l{i}',i<3) for i in range(5)]
    for i in range(420):
        x,y=R.uniform(-32,34),12+abs(R.gauss(0,11))
        if (abs(x+1)>8 or y>23) and hh(x,y)<-.1: inst(R.choice(LL),x,y,0,None,R.uniform(.8,1.3))
    br=mat('ghatbrick',(.36,.15,.085),(.24,.1,.06),1.2,.85,.6,brick=.5,moss=.5); tr=mat('ghattrim',(.5,.42,.32),(.36,.3,.22),1.5,.8,.3,moss=.6)
    b=MB(); b.at(-1,6,3.0,math.pi); ghat(b,br,13,16,.26,.62); b.at(-1,6,0)
    b.m(tr).box(-6.5,6.5,-6,0,2.6,3.05)
    for s in (-1,1):
        b.m(br).box(s*7-.55,s*7+.55,-6,1.5,0,3.7); b.m(tr).box(s*7-.7,s*7+.7,-6.1,1.6,3.7,3.86)
        b.m(br).box(s*7-.55,s*7+.55,1.5,6.5,-1,1.9); b.m(tr).box(s*7-.7,s*7+.7,1.5,6.6,1.9,2.05); b.m(br).box(s*7-.8,s*7+.8,6.5,8.1,-1,2.3); b.m(tr).box(s*7-.95,s*7+.95,6.4,8.2,2.3,2.5); b.m(tr,True).lathe([(.3,2.5),(.22,2.62),(.42,2.8),(.52,3.0),(.45,3.2),(.22,3.34),(.26,3.42),(.12,3.5),(.03,3.8)],s*7,7.3,20)
    b.obj('ghat'); F=folk()
    for k,x,y,r in (('sari',-3.2,9.6,.2),('sari2',-2.2,9.9,-.4),('man',2.7,8.2,.3),('sit',3.9,11.4,.1),('sari',4.,7.1,3.),('man2',-4.8,7.1,-.4)): inst(F[k],x,y,3.0-.26*math.floor((y-6)/.62)-.26,r)
    C=nouka('C',7,1.5,hood=False); bt=place(C,18,46,1.3); rider(F['pole'],bt,0,-2.5,.42); rider(F['sari'],bt,0,1.2,.42)
    bu=birds(34,(34,78,15),(15,10,3.),mat('duck',(.3,.24,.18),None,1,.7,0)); c=camera(28)
    def u(t):
        w(t*.8); bu(t,(-6,.8,.25)); bt.location.x=18-.6*t; bobber(bt,t,.03); e=ease(t/9.3)*.55+t/9.3*.45
        look(c,lerp((-3.5,-6.5,5.2),(.5,-1.5,9.2),e),lerp((0,30,.9),(4,60,.0),e))
    setup(exposure=-.25); return u

# 5 ------------------------------------------------------------ 1801, the river port
def steamer():
    hl=mat('hullblack',(.03,.03,.032),(.05,.035,.025),2,.45,.2); rd=mat('hullred',(.25,.04,.025),None,2,.6,.2); wh=mat('white',(.68,.64,.55),(.55,.5,.42),1.5,.6,.15,moss=.35); wd=mat('deck',(.3,.2,.11),(.2,.13,.07),2,.7,.3,streak=(6,.5,6)); dk=mat('dark',(.012,.01,.008),None,1,.9,0); L=38;b=MB()
    hull(b,L,6.4,1.7,1.0,hl,inner=wd,flat=.4); b.m(wd).box(-3,3,-15.5,15.5,1.5,1.62)
    for z,y0,y1,w in ((1.62,-13,12,2.3),(4.3,-11,9,2.1)):
        b.m(wh).box(-w,w,y0,y1,z,z+2.5); b.m(wd).box(-3.1,3.1,y0-1.8,y1+2.2,z+2.5,z+2.68); b.m(wh)
        for i in range(int((y1-y0+4)/2.1)):
            y=y0-1.6+i*2.1
            for s in (-1,1): b.lathe([(.06,z),(.06,z+2.5)],s*2.95,y,6)
        for s in (-1,1):
            for q in (.35,.65,.95): b.m(wh).tube([(s*2.95,y0-1.6,z+q),(s*2.95,y1+2,z+q)],.022,4)
            b.m(dk)
            for i in range(int((y1-y0)/1.5)): b.box(s*w-.03,s*w+.03,y0+.5+i*1.5,y0+1.35+i*1.5,z+1.,z+1.95)
    b.m(wh).box(-1.4,1.4,4,7.4,6.98,9.1); b.box(-1.7,1.7,3.7,7.7,9.1,9.22); b.m(dk).box(-1.2,1.2,7.39,7.43,7.9,8.7)
    b.m(hl,True).lathe([(.75,6.9),(.72,12.6),(.85,12.65),(.85,13.0),(.6,13.0)],0,.3,20); b.m(rd,True).lathe([(.77,11.2),(.76,11.9)],0,.3,20)
    for s in (-1,1): b.m(wh,True).loft([[(xx,-1.5+3.1*q*math.cos(a),1.35+3.1*q*math.sin(a)) for a in (math.pi*i/16 for i in range(17))] for xx,q in ((s*3.1,1),(s*4.8,1),(s*4.8,.86),(s*3.2,.86))],close=False)
    b.m(wd).tube([(0,14,1.6),(0,14,10)],.08); o=b.obj('steamer',False)
    p=MB(); p.m(rd)
    for k in range(12):
        a=tau*k/12; c_,s_=math.cos(a),S(a)
        for xx in (-.75,.75): p.tube([(xx,0,0),(xx,2.55*c_,2.55*s_)],.05,4)
        u,v=Vector((0,c_,s_)),Vector((0,-s_,c_)); p.add([tuple(Vector((x,0,0))+u*r+v*.03) for x,r in ((-.8,1.85),(.8,1.85),(.8,2.6),(-.8,2.6))],[(0,1,2,3)])
    return o,p.obj('paddle',False)
def puffs(n, dark=.05):
    m=bpy.data.materials.new('smoke'); m.use_nodes=True; nn=N(m.node_tree); uv=nn('ShaderNodeTexCoord').outputs['Object']
    r=nn('ShaderNodeVectorMath',{0:uv},operation='LENGTH').outputs[1]; ob=nn('ShaderNodeObjectInfo'); q=nn('ShaderNodeVectorMath',{0:uv,1:nn('ShaderNodeCombineXYZ',{0:nn.math('MULTIPLY',ob.outputs['Random'],50.)}).outputs[0]},operation='ADD').outputs[0]
    a=nn.math('MULTIPLY',nn.math('SUBTRACT',1.,r,True),nn.ramp(nn.noise(q,2.2,6,.6),[(.36,0.),(.66,1.)])); a=nn.math('MULTIPLY',a,ob.outputs['Alpha'],True)
    s=nn('ShaderNodeMixShader',{0:a,1:nn('ShaderNodeBsdfTransparent').outputs[0],2:nn('ShaderNodeBsdfDiffuse',{0:(dark,dark,dark*1.05,1)}).outputs[0]}).outputs[0]; finish(nn,s,False)
    b=MB().m(m); b.add([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)]); src=b.obj('puff',False); P=[inst(src,0,0,0,0) for _ in range(n)]
    for o in P: o.visible_shadow=False
    def upd(t,orig,vel,cam,life=7.):
        for i,o in enumerate(P):
            age=(t+life*i/n+20)%life; tb=t-age; h=Vector(orig(tb)); j=random.Random(int(round((t-age)*n/life))+i*77); u=age/life
            o.location=h+Vector(vel)*age+Vector((j.uniform(-.7,.7)*u*3,j.uniform(-.5,.5)*u*3,2.4*(1-math.exp(-age*.8))+j.uniform(0,.8)*u)); sc=.75+age*.85; o.scale=(sc,)*3
            d=(cam.matrix_world.translation if False else cam.location)-o.location; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.color=(1,1,1,2.2*(1-u)**1.3*min(1,age*2.5+.2))
    return upd
def s5():
    world(22,128,sky=.42,sun=8.,suncol=(1,.78,.5),fog=(.55,.5,.42),dens=.0011,low=.001,h=6,clouds=.35,cloudcol=(1.02,.92,.8),cloudark=(.45,.45,.5))
    hh=lambda x,y:min((y-38-2*fbm(x,y,.03))*.6+.2*fbm(x,y,.2),2.7+.25*fbm(x,y,.05)); terrain(-190,190,30,250,1.7,hh,ground_mat()); _,w=water(col=(.06,.055,.033),chop=.34)
    wall=mat('ochre',(.62,.42,.19),(.52,.34,.15),.7,.85,.2,moss=.6); wh=mat('limewash',(.7,.64,.52),(.58,.52,.42),1.,.85,.2,moss=.65); red=mat('redbrick',(.34,.12,.07),(.24,.085,.05),1.,.85,.5,brick=.4,moss=.5)
    a=colonial('office',wall,wh,11,3.1,2); a.location=(-8,58,2.6); b_=colonial('ware',red,wh,8,3.2,1,4.6,14,portico=False,louv=(.1,.05,.03)); b_.location=(34,54,2.6); c_=colonial('bung',wh,wh,7,3.,2,4,portico=False); c_.location=(-50,60,2.6); d_=colonial('w2',red,wh,7,3.2,1,4.4,14,portico=False,louv=(.1,.05,.03)); d_.location=(66,60,2.6)
    q=MB(); q.at(0,44,2.75); ghat(q,red,190,8,.42,.55); q.m(wh).box(-95,95,-.1,6,-.5,.06)
    for i in range(48): q.m(wh,True).lathe([(.16,0),(.16,.7),(.22,.75),(.1,1.0)],-94+i*4,.4,8)
    q.obj('quay')
    # timber jetty
    wd=mat('jetty',(.2,.14,.09),(.11,.08,.05),2,.8,.4,streak=(6,.8,6)); j=MB(); j.m(wd).box(12,16,24,45,1.75,1.95)
    for y in range(24,45,3):
        for x in (12.2,15.8): j.lathe([(.16,-2),(.15,2.7)],x,y,8)
    for i in range(16): x,y,z=R.uniform(12.6,15),R.uniform(26,42),1.95; e=R.uniform(.3,.5); j.at(x,y,z,R.uniform(-.3,.3)); j.box(-e,e,-e,e,0,e*1.6)
    j.at(); j.obj('jetty')
    P,T=flora(); av=lambda x,y:any(abs(x-a)<b and y<f for a,b,f in ((-8,21,73),(34,17,72),(-50,14,74),(66,15,78))); scatter(P,80,lambda:R.uniform(-130,130),lambda:R.uniform(51,130),hh,2,avoid=av); scatter(T,130,lambda:R.uniform(-150,150),lambda:R.uniform(56,190),hh,2,avoid=av)
    st,pd=steamer(); s=place(st,-34,27,-math.pi/2,1.,-.75); pp=[inst(pd,0,0,0,0) for _ in (0,1)]
    for o,x in zip(pp,(-3.95,3.95)): o.parent=s; o.location=(x,-1.5,1.35); o.rotation_euler=(0,0,0)
    F=folk(); A=nouka('A',9,2.,sail=(.55,.42,.27)); B=nouka('B',8.5,1.9,cargo=True); C=nouka('C',7,1.5,hood=False)
    bs=[place(B,3,14.,-1.1),place(A,38,24,1.2),place(B,9.5,33,.1),place(B,18.4,35,.05),place(C,20.8,37,.15),place(B,-8,34.4,1.5),place(C,-20,35,1.6),place(A,-60,34,-1.3)]; rider(F['pole'],bs[0],-.2,-3.4,.55); rider(F['sit'],bs[0],0,3.4,.55); p0=[Vector(b.location) for b in bs]
    ks=list(F)
    for i in range(34):
        x=R.uniform(-45,50); inst(F[R.choice(['man','man2','sari','sari2','man'])],x,R.uniform(45,51),2.82)
    for y in (27,31,36,40): inst(F['man'],R.uniform(12.8,15.2),y,1.95)
    for y in (-9,-4,3,8,11): rider(F[R.choice(['man','man2'])],s,R.choice((-2.6,2.6)),y,4.48,R.uniform(0,6))
    fp=MB(); fp.m(wh,True).lathe([(.09,2.7),(.05,15)],-22,47,8); fp.obj('pole'); c=camera(27); sm=puffs(46)
    X=lambda t:-32+1.4*t
    def u(t):
        w(t); s.location.x=X(t); s.location.z=-.75+.04*S(t); s.rotation_euler=(.004*S(t*.8),.008*S(t*.9),-math.pi/2)
        for o in pp: o.rotation_euler=(-t*2.4,0,0)
        bs[0].location=p0[0]+Vector((.35*t,.05*t,0)); bs[1].location=p0[1]+Vector((-.5*t,0,0))
        for i,b in enumerate(bs): bobber(b,t,.06,i*1.3)
        e=ease(t/8.8)*.4+t/8.8*.6; look(c,lerp((-13,-12,4.4),(-3,-7,7.6),e),lerp((-10,44,6.2),(1,48,6.4),e)); sm(t,lambda q:(X(q)+.3,27,12.4),(-.9,.25,0),c)
    setup(exposure=-.1); bpy.context.scene.cycles.transparent_max_bounces=24; return u

# 6 ------------------------------------------------------------ Brojomohun College, lamps at dusk
def s6():
    world(1.5,-78,sky=.2,sun=.9,suncol=(1,.45,.25),fog=(.15,.13,.18),dens=.0018,low=.003,h=4,clouds=.7,cloudcol=(.4,.21,.2),cloudark=(.06,.07,.12),haze=5,soft=4)
    hh=lambda x,y:.12*fbm(x,y,.1); terrain(-120,120,-40,180,1.7,hh,ground_mat(level=-3,grass=(.045,.08,.018)))
    red=mat('redbrick',(.4,.115,.06),(.3,.085,.045),1.,.85,.5,brick=.36,moss=.45); cr=mat('cream',(.72,.63,.46),(.6,.52,.38),1.,.8,.2,moss=.5)
    lit=[mat(f'lit{i}',(.5,.3,.12),None,1,.6,0,emit=((1,.42,.1),0.)) for i in range(7)]
    a=colonial('bm',red,cr,13,3.1,2,4.5,12,lit=lit); a.location=(0,34,0); ls=[]
    for i in range(13):
        for f in range(2): 
            if (i+f)%2==0 or f==0: l=lamp(-13*1.55+(i+.5)*3.1,35.6,.7+f*4.5+3.4,0.); ls.append((l,(i*7+f*4)%7))
    pa=mat('path',(.33,.2,.13),(.24,.14,.09),1.5,.9,.4,brick=.3); b=MB(); b.m(pa).box(-2.2,2.2,-30,29,.0,.13); b.box(-24,24,26.5,30,.0,.12)
    for s in (-1,1): b.m(cr).box(s*2.35-.12,s*2.35+.12,-30,26.5,.0,.24)
    b.obj('path'); lp=[]; ir=mat('iron',(.02,.02,.022),None,3,.4,.1,metal=.6); gl=mat('lampglass',(.9,.7,.4),None,1,.4,0,emit=((1,.6,.24),0.)); b=MB()
    for y in (2,11,20):
        for x in (-3.3,3.3):
            b.m(ir,True).lathe([(.16,0),(.12,.3),(.05,.5),(.045,3.0),(.1,3.05)],x,y,10); b.m(gl).lathe([(.1,3.08),(.17,3.5)],x,y,6); b.m(ir).lathe([(.21,3.5),(.03,3.75)],x,y,6); lp.append(lamp(x,y,3.32,0.,r=.16))
    b.obj('lamps')
    P,T=flora(); scatter(T,70,lambda:R.uniform(-100,100),lambda:R.uniform(52,130),hh,-2,(1,1.4)); scatter(P,34,lambda:R.uniform(-80,80),lambda:R.uniform(49,90),hh,-2,(1.1,1.4))
    for x,y in ((-17,13),(18,15),(-25,24),(27,25),(-34,8),(35,10)): inst(R.choice(T),x,y,0,None,R.uniform(.85,1.05))
    G=[grass(f'g{i}',110,.2,.5,(.07,.12,.025)) for i in range(3)]; scatter(G,5200,lambda:R.uniform(-22,22),lambda:R.uniform(-7,27),hh,-2,(.7,1.2),avoid=lambda x,y:abs(x)<2.6)
    w1=(.66,.63,.57); ppl=[person('st1',w1,w1),person('st2',(.3,.28,.24),w1),person('st3',w1,(.3,.3,.32))]; bk=mat('book',(.3,.05,.04),None,2,.7,0); B=MB().m(bk); B.box(-.12,.12,-.03,.03,-.16,.16); B=B.obj('book',False); wk=[]
    for i,(x,y,r,v) in enumerate(((-.9,9.5,0,.85),(-.2,9.9,0,.85),(.9,17,0,.7),(1.1,25,3.14,.8),(-1.,21,3.14,.75),(-6.5,28.,1.5,.6),(9,28.2,-1.5,.6),(-5.4,20,.4,0),(-6.1,20.7,-2.2,0),(6.5,16,2.,0),(6.9,16.9,-.9,0))):
        o=inst(R.choice(ppl),x,y,.12 if abs(x)<2.2 or y>26.5 else .02,r); q=rider(B,o,.27,.12,.98); wk.append((o,Vector(o.location),r,v))
    c=camera(28)
    def u(t):
        for i,m in enumerate(lit): emission(m).default_value=1.7*ease((t-.7-i*.42)/.5)
        for l,i in ls: l.data.energy=75*ease((t-.7-i*.42)/.5)
        for i,l in enumerate(lp): l.data.energy=60*ease((t-.3-(i//2)*.35)/.4)
        emission(gl).default_value=4*ease((t-.3)/.8)
        for i,(o,p,r,v) in enumerate(wk): o.location=p+Vector((-S(r),math.cos(r),0))*v*t+Vector((0,0,.035*abs(S(t*4.6+i)) if v else 0)); o.rotation_euler=(0,.02*S(t*4.6+i) if v else 0,r)
        e=ease(t/8.3)*.4+t/8.3*.6; look(c,lerp((-.9,-9,1.7),(.2,.5,3.3),e),lerp((-1,34,5.6),(0,34,5.6),e))
    setup(exposure=.8); return u

# 7 ------------------------------------------------------------ the launch, tonight
def launch(name='launch', L=76, decks=4):
    wh=mat('lwhite',(.72,.74,.76),(.62,.64,.66),1.,.45,.05); bl=mat('lblue',(.03,.1,.3),None,1,.4,.05); rd=mat('lred',(.4,.03,.025),None,1,.45,.05); st=mat('steel',(.4,.42,.44),None,2,.4,0,metal=.4)
    gl=[mat(f'lw{i}',(.4,.35,.25),None,1,.3,0,emit=(c,e)) for i,(c,e) in enumerate((((1,.6,.25),1.3),((1,.75,.45),1.6),((.65,.85,1),1.2),((1,.45,.15),.9)))]; tube=mat('ltube',(1,1,1),None,1,.5,0,emit=((.75,.9,1),4)); red=mat('neonr',(1,.1,.1),None,1,.5,0,emit=((1,.08,.06),10)); grn=mat('neong',(.1,1,.3),None,1,.5,0,emit=((.1,1,.35),8)); dk=mat('dark',(.012,.01,.008),None,1,.9,0)
    b=MB(); W=13; hull(b,L,W,2.6,2.0,bl,inner=st,flat=.35); b.m(rd,True)
    us=[2*i/40-1 for i in range(41)]
    for s in (-1,1): b.m(wh,True).tube([(s*(W/2)*max(.03,1-abs(u)**2.6)+s*.05,u*L/2,2.45+2*abs(u)**2.6) for u in us],.16,6)
    z=2.6
    for d in range(decks):
        y0=-L*.43+d*1.6; y1=L*.36-d*3.4; w=W/2-.35; h=2.75; b.m(wh).box(-w,w,y0,y1,z,z+.22); b.box(-w+1.5,w-1.5,y0+2,y1-2,z,z+h)
        for s in (-1,1):
            n=int((y1-y0-5)/1.25)
            for i in range(n):
                y=y0+2.6+i*1.25; b.m(R.choice(gl) if R.random()<.88 else dk).box(s*(w-1.5)-.03,s*(w-1.5)+.03,y,y+.8,z+.95 if i%4 else z+.3,z+2.15)
            b.m(wh)
            for i in range(int((y1-y0)/2.5)+1): y=y0+i*2.5; b.box(s*w-.06,s*w+.06,y-.06,y+.06,z,z+h)
            for q in (.4,.75,1.1): b.tube([(s*w,y0,z+q),(s*w,y1,z+q)],.03,4)
            b.m(tube)
            for i in range(int((y1-y0)/5)): y=y0+2+i*5; b.box(s*(w-.75)-.05,s*(w-.75)+.05,y,y+1.3,z+h-.12,z+h-.05)
        f=y1-2; b.m(wh)
        for i in range(7): x=-w+2.1+i*(2*w-4.2)/7; b.m(R.choice(gl)).box(x+.1,x+(2*w-4.2)/7-.1,f,f+.04,z+1.,z+2.2)
        z+=h
    b.m(wh).box(-w,w,-L*.40,L*.36-decks*3.4+3,z,z+.2); yb=L*.36-decks*3.4-2.; b.box(-3.6,3.6,yb-6,yb,z,z+2.5); b.m(gl[2])
    for i in range(6): b.box(-3.3+i*1.1,-2.35+i*1.1,yb,yb+.04,z+1.1,z+2.1)
    b.m(wh).box(-4.4,4.4,yb-6.4,yb+.8,z+2.5,z+2.7); b.m(tube).box(-4.3,4.3,yb+.78,yb+.84,z+2.52,z+2.68)
    for s in (-1,1): b.m(rd,True).lathe([(.75,z),(.7,z+3.6),(.8,z+3.7),(.8,z+4.1)],s*2.2,-L*.22,16); b.m(red if s<0 else grn).box(s*4.45-.06,s*4.45+.06,yb-.4,yb,z+1.6,z+2.0)
    b.m(st,True).tube([(0,yb-3,z+2.7),(0,yb-3,z+7)],.07); b.m(tube,True).lathe([(.16,z+7),(.16,z+7.3)],0,yb-3,8)
    b.m(red)
    for i in range(16): b.box(-w-.02,-w+.03,-L*.36+i*3.1,-L*.36+i*3.1+1.6,4.95,5.15); b.box(w-.03,w+.02,-L*.36+i*3.1,-L*.36+i*3.1+1.6,4.95,5.15)
    return b.obj(name,False)
def s7():
    world(1,32,sky=.13,sun=.35,suncol=(1,.4,.2),fog=(.095,.08,.13),dens=.0011,low=.0014,h=8,clouds=.75,cloudcol=(.27,.12,.13),cloudark=(.025,.032,.075),haze=5,soft=6)
    hh=lambda x,y:min((y-118-3*fbm(x,y,.03))*.5,2.6); terrain(-330,330,105,330,3.2,hh,ground_mat()); _,w=water(col=(.022,.028,.036),chop=.42,rough=.05)
    win=[mat(f'cw{i}',(.3,.25,.2),None,1,.4,0,emit=(c,e)) for i,(c,e) in enumerate((((1,.55,.2),1.3),((1,.75,.45),1.3),((.65,.85,1),1.1),((1,.4,.12),.9)))]; dk=mat('cdark',(.02,.025,.035),None,1,.2,0,spec=.6)
    wl=[mat(f'cb{i}',c,None,.3,.85,.1,moss=.5) for i,c in enumerate(((.42,.38,.33),(.3,.32,.36),(.45,.3,.24),(.36,.4,.36)))]; b=MB()
    for row,(y,n) in enumerate(((126,46),(142,40),(165,34))):
        x=-250.
        while x<250:
            bw=R.uniform(8,15); fl=R.choice((2,3,3,4,5,6,8) if row else (2,2,3,3,4,5)); d=R.uniform(9,13); h=fl*3.2; b.at(x,y+R.uniform(-2,3),2.4); b.m(R.choice(wl)).box(0,bw,0,d,0,h); b.box(-.25,bw+.25,-.25,.1,h,h+.9)
            for f in range(fl):
                b.m(wl[0]).box(-.2,bw+.2,-.7,0,f*3.2-.12,f*3.2)
                for i in range(int(bw/2)): b.m(R.choice(win) if R.random()<.42 else dk).box(.5+i*2,1.7+i*2,-.03,0,f*3.2+.9,f*3.2+2.3)
            if R.random()<.5: b.m(wl[1],True).lathe([(1.,h),(1.,h+1.9),(.2,h+2.2)],bw*.6,d*.5,10)
            x+=bw+R.uniform(.3,3)
    # mosque with dome and minarets
    b.at(34,120,2.5); mw=mat('mosque',(.7,.72,.7),(.6,.62,.6),1,.6,.1); g2=win[1]; b.m(mw).box(-13,13,0,16,0,8.5); b.box(-13.5,13.5,-.4,.2,8.3,9.1)
    for i in range(7): b.m(g2).box(-11.6+i*3.4,-9.4+i*3.4,-.06,0,1,6)
    b.m(mw,True); dm=lambda r,z:[(r*1.,z),(r*1.,z+r*.3)]+[(r*1.1*math.cos(a)**.8,z+r*.3+r*1.15*S(a)) for a in (math.pi/2*i/9 for i in range(9))]+[(.1,z+r*1.55),(.06,z+r*2)]; b.lathe(dm(5.2,8.5),0,8,28)
    for x in (-9,9): b.lathe(dm(2.4,8.5),x,8,18)
    for x in (-15.5,15.5): b.m(mw,True).lathe([(1.3,0),(1.1,20),(1.8,20.3),(1.8,21),(1.,21.2),(.95,25),(1.2,25.2),(.1,28.5)],x,1,14); b.m(win[0]).lathe([(1.84,20.45),(1.84,20.75)],x,1,14)
    b.at(); b.obj('city')
    q=MB(); q.m(wl[1]).box(-240,240,117,121,-1,2.6); tb=mat('ltube',(1,1,1),None,1,.5,0,emit=((.75,.9,1),4)); sd=mat('sod',(1,.6,.2),None,1,.5,0,emit=((1,.5,.14),14))
    for i in range(44): x=-236+i*11; q.m(wl[1]).tube([(x,118,2.6),(x,118,9),(x,116.4,9.6)],.09,5); q.m(sd).box(x-.35,x+.35,115.8,116.8,9.45,9.6)
    q.obj('quay'); P,T=flora(); scatter(P,36,lambda:R.uniform(-220,220),lambda:R.uniform(121,125),lambda x,y:2.4,0,(.8,1.1)); scatter(T,24,lambda:R.uniform(-220,220),lambda:R.uniform(121,125),lambda x,y:2.4,0,(.5,.7))
    LA=launch(); s=place(LA,-22,62,-math.pi/2+.32,1.,-1.3); s2_=[place(LA,92+i*19,104,.06*(i-1)+math.pi,.82,-1.) for i in range(3)]
    fl=[lamp(0,0,0,0) for _ in range(0)]; F=folk(); C=nouka('C',7,1.5,hood=False); D=nouka('D',8,1.8); bs=[place(C,9.5,17.5,-1.2),place(D,-15,27,1.9),place(D,28,40,1.1),place(C,44,58,1.4),place(D,-48,70,1.6)]; ln=[]
    lm=mat('lantern',(1,.6,.2),None,1,.5,0,emit=((1,.45,.1),12)); lb=MB().m(lm,True); lb.lathe([(.05,0),(.11,.06),(.11,.22),(.05,.28)],0,0,8); lb=lb.obj('lan',False)
    for i,b in enumerate(bs): rider(F['pole'],b,0,-2.6,.42); rider(lb,b,.0,1.7,.95 if i in (0,3) else 1.); l=lamp(0,1.7,1.5,22,(1,.52,.18),.1); l.parent=b
    rider(F['sit'],bs[0],0,.6,.42); p0=[Vector(b.location) for b in bs]; bp=Vector(s.location); fd=Vector((math.cos(.32),S(.32),0)); 
    bow=lamp(0,0,0,900,(.85,.93,1),.5); c=camera(26)
    def u(t):
        w(t*1.1); s.location=bp+fd*2.5*t; s.location.z=-1.3+.05*S(t); s.rotation_euler=(0,.006*S(t*.8),-math.pi/2+.32); bow.location=s.location+fd*41+Vector((0,0,6))
        for i,b in enumerate(bs): b.location=p0[i]+Vector(((-.3,.3,-.3,.2,.2)[i]*t,0,0)); bobber(b,t,.09,i*1.9)
        e=ease(t/8.); look(c,lerp((3,-4,2.6),(6,-9,9.5),e),lerp((-2,60,8.),(8,70,17.),e))
    setup(exposure=.7); return u

def build(i):
    lib.reset(10+i); return [s1,s2,s3,s4,s5,s6,s7][i-1]()
def frames(i):
    """shot-local frame count, including the cross-fade tail"""
    a,b=round(CUTS[i-1]*FPS),round(CUTS[i]*FPS); return b-a+(round(XF*FPS) if i<7 else 0)
if __name__=='__main__':
    import time
    a=sys.argv[1:]; i=int(a[0]); out=a[1]; os.makedirs(out,exist_ok=True); t0=time.time(); u=build(i); print('built',i,round(time.time()-t0,1),flush=True)
    s=bpy.context.scene; mode=a[2] if len(a)>2 else 'all'
    if mode=='all': fr=range(frames(i))
    else: fr=[int(float(x)*FPS) for x in mode.split(',')]
    if len(a)>3: s.cycles.samples=int(a[3])
    for f in fr:
        p=f'{out}/s{i}_{f:04d}.jpg'
        if mode=='all' and os.path.exists(p): continue
        t0=time.time(); u(f/FPS); shoot(p+'.tmp.jpg'); os.replace(p+'.tmp.jpg',p); print(i,f,round(time.time()-t0,1),flush=True)
