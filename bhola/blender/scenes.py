"""Bhola, seven shots. Each builder returns update(t), a pure function of shot-local time."""
import sys, os, json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bhola_assets import *
import lib
H=os.path.dirname(os.path.abspath(__file__))   # the star import above also brings in the Gazipur folder as H
CUTS=json.load(open(os.path.join(H,'../cuts.json'))); XF=.5; FPS=24
DUR=[9.5,7.5,9.7,12.6,7.5,7.1,9.6]   # seconds each camera move takes; a shot may cut before its move ends or drift on after it
W1=(.66,.63,.57)
def folk(): return dict(pole=person('pole',(.6,.55,.45),(.1,.14,.28),pole=True,bare=True),man=person('man',(.62,.6,.55),(.3,.1,.07)),man2=person('man2',W1,W1),sari=person('sari',(.5,.06,.04),(.5,.06,.04),sari=True),sari2=person('sari2',(.55,.33,.05),(.55,.33,.05),sari=True),sari3=person('sari3',(.04,.24,.2),(.04,.24,.2),sari=True),sit=person('sit',(.5,.45,.35),(.12,.16,.3),pose='sit',bare=True),sit2=person('sit2',(.5,.06,.04),(.5,.06,.04),pose='sit',sari=True),sit3=person('sit3',W1,(.3,.1,.07),pose='sit'))

# 1 ------------------------------------------------------------ the island in the Meghna mouth, dawn
def s1():
    world(9,36,sky=.45,sun=9,suncol=(1,.62,.32),fog=(.74,.58,.44),dens=.0007,low=.0006,h=9,clouds=.6,cloudcol=(1.05,.66,.42),cloudark=(.34,.32,.4),haze=5)
    I=((40,300,190,95,3.4),(-135,205,62,26,2.),(150,175,46,17,1.6))
    def hh(x,y):
        q=max(k*(1-((x-a)/w)**2-((y-b)/d)**2) for a,b,w,d,k in I); return max(-1.5,min(q*2.2+1.6*fbm(x,y,.018)*(q>-.6)+.2*fbm(x,y,.2),2.6+.5*fbm(x,y,.04)))
    terrain(-230,260,140,420,1.9,hh,ground_mat(grass=(.07,.125,.025),dry=(.13,.14,.04),level=.45,band=.4)); _,w=water(col=(.06,.058,.036),chop=.34)
    P,T=flora(); inl=lambda:R.uniform(-150,230); rg=lambda z0:(lambda x,y:hh(x,y)<z0)
    scatter(P,190,inl,lambda:R.uniform(200,390),hh,(.8,1.2),.05,rg(1.2)); scatter(T,330,inl,lambda:R.uniform(212,390),hh,(.8,1.3),.05,rg(1.7)); scatter(br.BU,260,inl,lambda:R.uniform(170,300),hh,(.8,1.7),.05,rg(.9))
    Hs=[hut(f'h{i}') for i in range(3)]; scatter(Hs,34,lambda:R.uniform(-90,170),lambda:R.uniform(212,262),hh,(1.,1.25),0,rg(1.3),None)
    F=folk(); A=trawler('A'); B=trawler('B',(.5,.09,.05),(.75,.6,.12),cabin=(.1,.3,.45)); N1=nouka('N1',10,2.1,sail=(.42,.13,.05)); N2=nouka('N2',10,2.1,sail=(.6,.48,.32)); N3=nouka('N3',7,1.5,hood=False)
    D=[(place(A,9,30,.55,1.,-.45),.55,1.7),(place(B,-20,66,-1.15,1.,-.45),-1.15,1.5),(place(A,58,120,1.35,1.,-.45),1.35,1.4),(place(N1,-9,96,-.3),-.3,.8),(place(N2,24,82,.4),.4,.8),(place(N2,-62,140,-1.2),-1.2,.7),(place(N1,84,160,1.1),1.1,.7),(place(N3,-7.5,25,-.6),-.6,.5),(place(B,-90,120,1.5,1.,-.45),1.5,1.4)]
    rider(F['man'],D[0][0],.5,-1.2,.7,.3); rider(F['sit'],D[0][0],-.7,1.6,.72); rider(F['man2'],D[0][0],-.5,3.1,.75); rider(F['man'],D[1][0],.3,-1,.7); rider(F['pole'],D[7][0],0,-2.5,.42); rider(F['sit'],D[7][0],0,1.2,.42); p0=[Vector(b.location) for b,_,_ in D]
    wk=mat('wake',(.6,.6,.56),None,3,.6,.2); gl=birds(16,(4,62,13),(13,12,3)); 
    for o in bpy.data.objects:
        if o.name.startswith(('bird','wing')): pass
    c=camera(28)
    def u(t):
        w(t); gl(t,(-2.6,1.8,.1))
        for i,(b,r,v) in enumerate(D): b.location=p0[i]+Vector((-S(r),C(r),0))*v*t; bobber(b,t,.07,i*1.7)
        e=t/DUR[0]; q=ease(e)*.6+e*.4; look(c,lerp((-1,-6,1.9),(7,46,34),q),lerp((3,80,6.5),(22,196,1),q))
    setup(exposure=-.3); return u

# 2 ------------------------------------------------------------ Bhola Gazi's ferry
def s2():
    world(17,-62,sky=.42,sun=10,suncol=(1,.72,.42),fog=(.62,.56,.4),dens=.0022,low=.003,h=6,clouds=.3,cloudcol=(1.04,.9,.72),cloudark=(.46,.46,.5))
    cx=lambda y:5*S((y-14)*.03); hh=lambda x,y:max(-1.4,min((abs(x-cx(y))-7.2-.9*fbm(x,y,.09))*.42+.15*fbm(x,y,.3),1.5+.4*fbm(x,y,.06)))
    terrain(-90,90,-14,190,1.,hh,ground_mat(grass=(.075,.12,.024),level=.4)); _,w=water(col=(.05,.055,.028),chop=.16,wscale=.8)
    P,T=flora(); bn=banana(); lo=lambda z0:(lambda x,y:hh(x,y)<z0 or (y<11 and abs(x-cx(y))<13) or (9<y<22 and abs(x-cx(y))<15)); sd=lambda a,b:(lambda:R.choice((-1,1))*R.uniform(a,b))
    scatter(P,75,sd(8,50),lambda:R.uniform(14,150),hh,(.75,1.15),.05,lo(1.)); scatter(T,120,sd(11,75),lambda:R.uniform(16,170),hh,(.8,1.25),.05,lo(1.2)); scatter([bn],70,sd(8.6,34),lambda:R.uniform(13,80),hh,(.9,1.5),.05,lo(.8)); scatter(br.BU,170,sd(8,40),lambda:R.uniform(12,110),hh,(.5,1.2),.05,lo(.55))
    G=[grass(f'g{i}',70,.8) for i in range(3)]; scatter(G,2300,sd(6.4,17),lambda:R.uniform(0,60),hh,(.5,1.3),.05,lambda x,y:hh(x,y)<.02); LL=[lily(f'l{i}',i<3) for i in range(5)]; scatter(LL,85,sd(4.6,7.),lambda:R.uniform(3,70),lambda x,y:.05,(.7,1.1),0,lambda x,y:hh(x,y)>-.15 or 12<y<20)
    Hs=[hut(f'h{i}') for i in range(3)]
    for x,y,r in ((15,25,1.2),(19,38,1.5),(-15.5,31,-1.3),(-18,48,-1.5),(14,56,1.4),(-24,22,-1.2)): inst(R.choice(Hs),cx(y)+x,y,hh(cx(y)+x,y)+.1,r,1.05)
    bm=mat('bamboo',(.3,.22,.1),(.2,.13,.06),3.,.6,.2); b=MB()   # bamboo landing stages on both banks
    for s in (-1,1):
        xc=cx(16)
        for i in range(9): b.m(bm,True).tube([(xc+s*4.4,15.1+i*.22,.5),(xc+s*9.6,15.1+i*.22,1.25)],.075,6)
        for x in (4.6,6.4,8.2): 
            for y in (14.95,17.05): b.m(bm,True).tube([(xc+s*x,y,-1.4),(xc+s*x,y,1.55+(x-4.6)*.14)],.05,6)
        b.tube([(xc+s*4.6,17.05,1.5),(xc+s*9.4,17.05,2.2)],.035,6)
    b.obj('stage'); F=folk(); mz,hd=mazi(); K=nouka('K',8.6,1.9,hood=False); N=nouka('N',8.5,1.9); fb=place(K,cx(16)-2.1,16.2,-math.pi/2+.1,1.,-.12); rider(mz,fb,-.12,-3.1,.55,.15); rider(hd,fb,-.12,-3.1,.55,.15)
    for k,x,y,r in (('sit3',.3,-.9,.2),('sit2',-.32,.0,-.2),('sit',.28,.9,.1),('sari3',0,2.1,.1)): rider(F[k],fb,x,y,.42,r)
    zz=lambda x:.62+(abs(x)-4.4)*.145
    for k,x,y,r in (('man2',5.6,15.9,1.5),('sari',7.1,16.3,1.6),('man',-7.4,15.8,-1.4),('sari2',8.6,15.8,1.7)): inst(F[k],cx(16)+x,y,zz(x),r)
    ot=place(N,cx(48)-1.5,48,.2); rider(F['pole'],ot,-.2,-3.3,.55); wk=walkers([(inst(F['sari3'],cx(30)+10.6,30,hh(cx(30)+10.6,30)+.02,3.0),3.0,.7)]); bd=birds(9,(-6,70,17),(7,8,2)); c=camera(33); x0=fb.location.x
    def u(t):
        w(t*.8); fb.location.x=x0+.34*t; bobber(fb,t,.025); ot.location.y=48-.45*t; bobber(ot,t,.03,2); wk(t); bd(t,(2.8,-.8,.1)); e=t/DUR[1]; q=ease(e)*.5+e*.5; look(c,lerp((-4.2,1.2,1.25),(-1.6,4.6,2.5),q),lerp((-.9,18,1.75),(.3,18,1.9),q))
    setup(exposure=.05); return u

# 3 ------------------------------------------------------------ 12 November 1970
def s3():
    sun,bg,off=world(24,160,sky=.07,sun=.42,suncol=(.6,.76,1),fog=(.045,.06,.075),dens=.0066,low=.005,h=6,clouds=1.25,cloudcol=(.085,.105,.125),cloudark=(.01,.015,.022),tint=((.04,.052,.066),.8),haze=3,soft=15)
    hh=lambda x,y:min((y-30-5*fbm(x,y,.03))*.12+.35*fbm(x,y,.15),1.7+.4*fbm(x,y,.04)); terrain(-150,150,8,220,1.5,hh,ground_mat())
    P,T=flora(.95); Hs=[hut(f'h{i}') for i in range(3)]; lit=[]; sp=[(-19,47,.2),(-7.5,50,-.15),(5,46,.12),(16,52,-.3),(28,47,.2),(-31,52,.3),(-2,62,.1),(12,66,-.2),(-22,64,.1),(38,58,0),(-44,56,.2)]
    for x,y,r in sp: inst(R.choice(Hs),x,y,2.35+R.uniform(-.2,.2),r,R.uniform(1.,1.15),.03)
    near=lambda x,y:hh(x,y)<.5 or any((x-a)**2+(y-b)**2<30 for a,b,_ in sp); ps=scatter(P,85,lambda:R.uniform(-85,85),lambda:R.uniform(42,110),hh,(.85,1.2),.05,near,0); ts=scatter(T,85,lambda:R.uniform(-105,105),lambda:R.uniform(58,170),hh,(.8,1.2),.05,near,0)
    rr=random.Random(11); Wv=[]
    for i in range(26): L=2.6*1.19**i if i<17 else rr.uniform(14,36); a=rr.gauss(1.2,.5); A=.0142*L**1.02*(1 if L<30 else .75); Wv.append((A,L,C(a),S(a),-math.sqrt(9.8*tau/L)*.9,rr.uniform(0,tau)))
    oc=dict(n=330,size=190,scale=1.5); o,wu=water(col=(.03,.034,.028),rough=.12,chop=.8,wscale=.9,ocean=oc,y0=55); n=(oc['n']+1)**2; co=np.empty(n*3+12); o.data.vertices.foreach_get('co',co); base=co.reshape(-1,3).copy(); LV=lambda t:2.35+.13*t
    def sea(x,y,t):
        z=0.;dx=0.;dy=0.;damp=1/(1+np.exp((y-46)/7))*.74+.26
        for A,L,cx,cy,w,p in Wv: f=(x*cx+y*cy)*tau/L+w*t+p; z=z+A*np.sin(f); dx=dx+A*cx*np.cos(f)*.8; dy=dy+A*cy*np.cos(f)*.8
        return z*damp,dx*damp,dy*damp
    F=folk(); ro=[]   # neighbours holding on to a roof ridge, a lantern between them
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); top=lambda x,y:bpy.context.scene.ray_cast(dg,(x,y,40),(0,0,-1))[1].z
    for k,x,y,r in (('sit',3.9,46,3.0),('sit2',4.75,46.05,3.3),('sit3',6.2,46.05,2.9)): ro.append(inst(F[k],x,y,top(x,y)-.12,r,1.12))
    zt=top(5.5,45.7)
    ln=mat('lantern',(1,.6,.2),None,1,.5,0,emit=((1,.45,.12),9)); b=MB().m(ln,True); b.lathe([(.05,0),(.1,.05),(.1,.22),(.04,.28)],5.55,45.55,8); lt=b.obj('lan'); lt.location.z=zt+.1; ll=lamp(5.5,44.7,zt+.75,160,(1,.5,.18),.12)
    lg=MB().m(mat('trunk'),True); lg.tube([(0,-3,0),(.2,0,.05),(0,3.2,0)],[.2,.17,.12]); lg=lg.obj('log',False); K=nouka('K',7,1.5,hood=False); fl=[(inst(lg,rr.uniform(-22,24),rr.uniform(14,38),0,rr.uniform(0,3)),rr.uniform(0,6)) for _ in range(9)]+[(inst(K,-9,23,0,-1.1),1.)]
    for q,_ in fl: q['x0'],q['y0'],q['rz']=q.location.x,q.location.y,q.rotation_euler.z; q.rotation_mode='QUATERNION'
    fd=bpy.data.lights.new('F','SUN'); fd.color=(.75,.85,1); fd.angle=.05; fo=bpy.data.objects.new('F',fd); bpy.context.collection.objects.link(fo); fo.rotation_euler=(math.radians(-62),0,math.radians(-14)); from mathutils import Quaternion
    # wind-driven rain: long thin camera-near streaks
    rm=bpy.data.materials.new('rain'); rm.use_nodes=True; q=N(rm.node_tree); finish(q,q('ShaderNodeAddShader',{0:q('ShaderNodeBsdfTransparent').outputs[0],1:q('ShaderNodeEmission',{0:(.5,.6,.7,1),1:.05}).outputs[0]}).outputs[0],False); RB=[]
    for k in range(4):
        b=MB().m(rm)
        for i in range(420): x,y,z=rr.uniform(-9,9),rr.uniform(3,20),rr.uniform(-7,7); l=rr.uniform(.5,1.1); h=.0035*y/4; b.add([(x,y,z),(x+h,y,z),(x-l*.42+h,y,z+l),(x-l*.42,y,z+l)],[(0,1,2,3)])
        r_=b.obj('rain'); r_.visible_shadow=False; r_.visible_diffuse=False; r_.visible_glossy=False; RB.append(r_)
    c=camera(28); rot=[Vector(q.rotation_euler) for q in ps+ts]
    def flash(t): return max([a*math.exp(-(t-t0)*9) for t0,a in ((1.6,1.),(1.78,.6),(4.9,.8),(5.05,1.),(8.3,.8)) if 0<=t-t0<.6]+[0])
    def u(t):
        wu(t*2.2); z,dx,dy=sea(base[:n,0],base[:n,1],t); q=base.copy(); q[:n,0]+=dx; q[:n,1]+=dy; q[:n,2]=z+LV(t); o.data.vertices.foreach_set('co',q.ravel()); o.data.update()
        for b,ph in fl:
            x0,y0=b['x0']+.7*t,b['y0']+.6*t; zc=sea(x0,y0,t)[0]; g=1.6; zx=(sea(x0+g,y0,t)[0]-sea(x0-g,y0,t)[0])/2/g; zy=(sea(x0,y0+g,t)[0]-sea(x0,y0-g,t)[0])/2/g; b.location=(x0,y0,LV(t)+zc-.05); b.rotation_quaternion=Vector((0,0,1)).rotation_difference(Vector((-zx,-zy,1)).normalized())@Quaternion((0,0,1),b['rz']+.12*S(t*.8+ph))
        gu=.5+.5*S(t*1.7)+.3*S(t*4.1)
        for i,(p,r) in enumerate(zip(ps+ts,rot)): p.rotation_euler=(r.x+.02*S(t*3+i),r.y+.07+.055*gu+.02*S(t*5.3+i*1.7),r.z)
        off.inputs[1].default_value=(-t*.11,t*.02,t*.03); f=flash(t); fd.energy=5*f; bg.inputs[1].default_value=1+2.4*f; ll.data.energy=160*(.85+.15*S(t*13)*S(t*7.1)); lt.rotation_euler.z=0
        e=t/DUR[2]; sh=.05; look(c,(-7+8*e+sh*S(t*7.3),2+8*e,6.4+.5*S(t*.9)+sh*S(t*9.1)),(1.5+2.8*e+sh*S(t*6.1),48,7.2-.2*e+sh*S(t*8.2)))
        for k,r_ in enumerate(RB): v=((t*13+k*3.5)%14)-7; r_.location=c.location+Vector((.42*v,0,-v)); 
    setup(exposure=.75); bpy.context.scene.cycles.transparent_max_bounces=16; return u

# 4 ------------------------------------------------------------ hilsa
def s4():
    world(8,38,sky=.42,sun=9,suncol=(1,.66,.36),fog=(.74,.58,.42),dens=.0014,low=.0016,h=8,clouds=.5,cloudcol=(1.05,.74,.5),cloudark=(.36,.37,.46),haze=5)
    _,w=water(col=(.04,.055,.045),chop=.5,wscale=.6); hh=lambda x,y:min((y-330)*.05+1.2*fbm(x,y,.02),2.4); terrain(-380,380,300,420,4,hh,ground_mat()); P,T=flora(); scatter(P+T,170,lambda:R.uniform(-330,330),lambda:R.uniform(352,410),hh,(.9,1.4))
    A=trawler('A'); B=trawler('B',(.5,.09,.05),(.75,.6,.12),cabin=(.1,.3,.45)); C_=trawler('C',(.06,.3,.2),(.75,.5,.05),cabin=(.55,.5,.42)); F=folk()
    m=place(A,-2.6,11.2,-.1,1.,-.45); nt,FS=fishnet(4.6,2.6,58,34,1.28,nf=30); no=inst(nt,0,0,0,0); no.parent=m; no.location=(1.62,.75,.45); hs=[hilsa(f'hi{i}',R.uniform(.42,.5)) for i in range(3)]; fi=[]
    for p,(a,b_,c_) in FS: o=inst(R.choice(hs),0,0,0,0); o.parent=no; o.location=p; o.rotation_euler=(a,b_,c_); fi.append((o,Vector((a,b_,c_)),R.uniform(0,6)))
    hl=[strip(person('ha0',(.55,.1,.06),(.12,.17,.32),pole=True),'hau0','bamboo'),strip(person('ha1',(.6,.58,.5),(.3,.1,.07),pole=True,bare=True),'hau1','bamboo'),strip(person('ha2',(.1,.3,.42),(.35,.33,.3),pole=True),'hau2','bamboo')]; hm=[]
    for i,(y,k) in enumerate(((-.9,0),(.35,1),(1.6,2),(2.7,1))): o=inst(hl[k],0,0,0,0); o.parent=m; o.location=(1.02,y,.68); o.rotation_euler=(.18,0,-math.pi/2+R.uniform(-.2,.2)); hm.append(o)
    rider(F['man'],m,-.4,-.9,.7,-.6); rider(F['sit'],m,-.8,2.6,.72,-1.)
    bk=mat('bask',(.36,.25,.11),(.22,.15,.07),4,.9,.8,streak=(2,2,30)); q=MB().m(bk,True); q.lathe([(.3,0),(.42,.32),(.45,.34),(.43,.36),(.38,.32),(.28,.05)],0,0,20); bs=q.obj('bask',False)
    for x,y in ((.15,1.1),(-.45,.4),(.1,-.1)):
        o=inst(bs,0,0,0,0); o.parent=m; o.location=(x,y,.7)
        for i in range(16): a=R.uniform(0,tau); f=inst(R.choice(hs),0,0,0,0); f.parent=m; f.location=(x+.18*C(a),y+.18*S(a),1.0+i*.014); f.rotation_euler=(R.uniform(-.35,.35),1.45+R.uniform(-.3,.3),R.uniform(0,tau))
    for i in range(46): f=inst(R.choice(hs),0,0,0,0); f.parent=m; f.location=(R.uniform(-.9,.7),R.uniform(-1.4,3.4),.74+R.random()*.05); f.rotation_euler=(R.uniform(-.1,.1),1.5,R.uniform(0,tau))
    D=[(place(B,16,52,.9,1.,-.45),.9,1.2),(place(C_,-24,64,-1.,1.,-.45),-1.,1.1),(place(B,-44,125,-1.3,1.,-.45),-1.3,1.),(place(C_,34,105,1.2,1.,-.45),1.2,1.),(place(A,4,150,.4,1.,-.45),.4,1.),(place(A,66,170,1.4,1.,-.45),1.4,1.),(place(C_,-84,190,-1.2,1.,-.45),-1.2,1.)]; p0=[Vector(b.location) for b,_,_ in D]
    for b,_,_ in D[:3]: rider(F['man'],b,.5,1.,.7,-1.4); rider(F['man2'],b,-.4,2.6,.7,.4)
    mw=mat('gull',(.8,.8,.78),(.6,.6,.6),3,.7,0); lib._M['bird']=mw; gl=birds(20,(3,24,6.5),(7,8,1.8)); c=camera(30)
    def u(t):
        w(t*1.1); bobber(m,t,.07,0); gl(t,(-1.7,.9,.02))
        for i,(o,a,ph) in enumerate(fi): j=max(0,S(t*(2.1+i%5*.3)+ph))**6; o.rotation_euler=(a.x+.5*j*S(t*24+ph),a.y,a.z+.4*j*S(t*27+ph))
        for i,o in enumerate(hm): k=S(t*2.2+i*.5); o.rotation_euler.x=.16-.14*k; o.location.x=1.02-.05*k
        for i,(b,r,v) in enumerate(D): b.location=p0[i]+Vector((-S(r),C(r),0))*v*t; bobber(b,t,.09,i*1.7+1)
        e=t/DUR[3]; q=ease(e)*.6+e*.4; look(c,lerp((3.6,6.6,1.55),(7.2,-1.5,4.4),q),lerp((-1.,12.5,1.0),(1.6,19,1.6),q))
    setup(exposure=.05); return u

# 5 ------------------------------------------------------------ buffalo char
def s5():
    world(34,-125,sky=.45,sun=9.5,suncol=(1,.9,.72),fog=(.56,.66,.74),dens=.0008,low=.0006,h=8,clouds=.28,cloudcol=(1.1,1.08,1.04),cloudark=(.55,.62,.72))
    hh=lambda x,y:max(-1.2,min((172-y-14*fbm(x,y,.02))*.05,.75+.35*fbm(x,y,.05))) if y>60 else .75+.35*fbm(x,y,.05); terrain(-190,190,-12,230,1.5,hh,ground_mat(grass=(.085,.15,.03),dry=(.13,.17,.04),level=.1)); _,w=water(col=(.06,.075,.06),chop=.3)
    G=[grass(f'g{i}',90,.42,.5,((.1,.18,.035),(.13,.19,.04),(.08,.16,.03))[i]) for i in range(3)]; scatter(G,7600,lambda:R.gauss(0,13),lambda:-5+58*R.random()**1.35,hh,(.5,1.25),.05,lambda x,y:abs(x-.6)<1.7 and .9<y<3.5); scatter(G,3000,lambda:R.uniform(-60,60),lambda:R.uniform(35,110),hh,(.8,1.6))
    P,T=flora(); scatter(T,42,lambda:R.choice((-1,1))*R.uniform(55,150),lambda:R.uniform(110,150),hh,(.7,1.1)); hz=lambda x,y:2.; terrain(-420,420,420,480,8,lambda x,y:min((y-430)*.1,2),ground_mat('gm2')); scatter(T,120,lambda:R.uniform(-360,360),lambda:R.uniform(446,475),hz,(1.,1.5))
    wv=[buffalo(f'bw{i}',False,S(tau*i/10)) for i in range(10)]; gz_=[buffalo('bg0',True,.4),buffalo('bg1',True,-.6),buffalo('bg2',False,.3)]; W=[]; av=[]
    for x,y,r in ((-3.4,14.5,-1.35),(3.8,17,-1.45),(-8.,20.5,-1.3),(.4,24,-1.4),(8.,24.5,-1.5),(-13,30,-1.4),(-2,33,-1.3)): W.append((inst(wv[0],x,y,hh(x,y)-.02,r,R.uniform(.95,1.1)),r,.62,R.random())); av.append((x,y))
    n=0
    while n<46:
        x,y=R.gauss(2,24),R.uniform(16,82)
        if any((x-a)**2+((y-b)*1.)**2<13 for a,b in av): continue
        av.append((x,y)); inst(gz_[R.choice((0,0,1,2))],x,y,hh(x,y)-.02,R.uniform(0,tau),R.uniform(.85,1.1)); n+=1
    p0=[Vector(o.location) for o,_,_,_ in W]
    # clay pots of set curd on a bamboo platform
    bm=mat('bamboo',(.3,.22,.1),(.2,.13,.06),3.,.6,.2); z0=hh(.6,2.2)+.46; b=MB()
    for i in range(20): b.m(bm,True).tube([(-.95,1.45+i*.082,z0),(2.15,1.45+i*.082,z0+R.uniform(-.006,.006))],.04,7)
    for x in (-.75,.6,1.95):
        for y in (1.5,3.): b.tube([(x,y,z0-.7),(x,y,z0+.02)],.05,7)
    b.obj('macha'); cl=mat('clay',(.42,.17,.085),(.3,.115,.055),3,.75,.35,streak=(2,2,26)); cu=mat('curd',(.84,.81,.72),(.78,.74,.62),7,.45,.25,spec=.4); b=MB(); b.m(cl,True).lathe([(.1,0),(.17,.04),(.215,.12),(.2,.2),(.17,.235),(.195,.262),(.2,.275),(.18,.275),(.158,.24)],0,0,30); b.m(cu,True).lathe([(.168,.238),(.12,.2425),(.06,.244),(.004,.2445)],0,0,30); pt=b.obj('pot',False)
    for i,(x,y) in enumerate(((-.55,1.95),(-.08,2.25),(.38,1.9),(.86,2.2),(1.32,1.93),(1.78,2.25),(-.6,2.6),(.36,2.62),(1.3,2.66))): inst(pt,x,y,z0+.04,None,R.uniform(.95,1.08))
    F=folk(); ht=MB().m(mat('hatm',(.5,.38,.18),(.36,.26,.12),4,.9,.6,streak=(9,9,9)),True); ht.lathe([(.3,1.74),(.16,1.84),(.02,1.97)],0,-.01,20); ht=ht.obj('hat',False); wl=[]
    for k,x,y,r in (('pole',6.,15.2,-1.45),('man',-9.5,24.5,-1.4)): o=inst(F[k],x,y,hh(x,y),r); h=inst(ht,0,0,0,0); h.parent=o; wl.append((o,r,.62))
    wk=walkers(wl); eg=mat('egret',(.85,.85,.82),None,3,.6,0); b=MB().m(eg,True); b.loft([ry(y,z,x,h) for y,z,x,h in ((-.2,.3,.01,.01),(-.1,.33,.05,.06),(.05,.36,.06,.07),(.14,.42,.03,.04))]); b.tube([(0,.12,.4),(0,.2,.52),(0,.15,.62),(0,.2,.7),(0,.25,.7)],[.03,.018,.016,.024,.012],7); b.m(mat('beak',(.7,.45,.05),None,3,.5,0)).tube([(0,.25,.7),(0,.34,.685)],[.01,.002],5); b.m(mat('dark',(.012,.01,.008),None,1,.9,0)); [b.tube([(s*.025,.0,.32),(s*.025,.01,0)],.006,4) for s in (-1,1)]; eo=b.obj('egret',False)
    for i in range(20): x,y=R.gauss(0,12),R.uniform(11,45); inst(eo,x,y,hh(x,y)+.05,None,1.05)
    for i in (0,3): o=inst(eo,0,0,0,0); o.parent=W[i][0]; o.location=(0,-.3,1.43)
    lib._M['bird']=eg; bd=birds(12,(6,46,9),(9,9,2)); c=camera(30)
    def u(t):
        w(t); bd(t,(-3,.4,.1)); wk(t)
        for i,(o,r,v,ph) in enumerate(W): gait(wv,o,p0[i],r,v,t,ph,1.45)
        e=t/DUR[4]; q=ease(e)*.7+e*.3; look(c,lerp((.5,-.15,2.0),(1.5,-2.2,4.6),q),lerp((.55,3.6,1.15),(0,24,1.3),min(1,q*1.25)))
    setup(exposure=-.3); return u

# 6 ------------------------------------------------------------ Char Kukri-Mukri
def s6():
    world(22,24,sky=.5,sun=11,suncol=(1,.84,.55),fog=(.6,.66,.42),dens=.0030,low=.004,h=6,clouds=.35,cloudcol=(1,.92,.78),cloudark=(.5,.54,.55),haze=4)
    cx=lambda y:-3.4+2.6*S(y*.09)-.02*y; hh=lambda x,y:max(-.8,.34+.13*fbm(x,y,.12)+.05*fbm(x,y,.5)-1.1*math.exp(-((x-cx(y))/2.1)**2))
    terrain(-70,70,-12,150,.7,hh,mat('mudflat',(.105,.08,.054),(.055,.042,.029),.8,1.,.5,spec=0.)); _,w=water(col=(.05,.055,.032),chop=.09,wscale=1.2)
    K=[keora(R.uniform(10,13),f'ke{i}',16000,((.06,.105,.024),(.075,.12,.028),(.05,.09,.026))[i]) for i in range(3)]; av=lambda x,y:abs(x-cx(y))<3.1 or (y<28 and -2<x<8.5 and y<24)
    TT=scatter(K,235,lambda:R.uniform(-55,55),lambda:R.uniform(9,135),lambda x,y:hh(x,y)-.05,(.75,1.15),.05,av); BR=[breathers(f'br{i}',75,1.15) for i in range(4)]; scatter(BR,900,lambda:R.uniform(-22,24),lambda:R.uniform(-2,55),hh,(.7,1.15),0,lambda x,y:hh(x,y)<.03 or (1<x<6.5 and 9.5<y<17.5 and R.random()<.8))
    B=[bush(f'bu{i}',1.3,1.8,1700,(.065,.115,.024)) for i in range(3)]; scatter(B,130,lambda:R.uniform(-40,40),lambda:R.uniform(18,95),hh,(.5,1.2),.05,lambda x,y:abs(x-cx(y))<3.4 or (y<27 and -1<x<9)); G=[grass(f'g{i}',60,.38,.45,(.12,.19,.04)) for i in range(3)]; scatter(G,1500,lambda:R.uniform(-6,22),lambda:R.uniform(7,46),hh,(.5,1.2),.05,lambda x,y:hh(x,y)<.2 or fbm(x,y,.16)<-.02)
    shafts(15,lambda:R.uniform(-15,17),lambda:R.uniform(14,55),16,(-.42,-1.,-1.15),col=(1,.85,.5),e=.075,trunks=[(o.location.x,o.location.y) for o in TT])
    dw=[chital(f'dw{i}',k=S(tau*i/10)*1.3) for i in range(10)]; da=[chital(f'da{i}',antler=True,k=S(tau*i/10)*1.3) for i in range(10)]; dg=chital('dg','graze',k=.5); dg2=chital('dg2','graze',k=-.6); W=[]
    for vs,x,y,r,v,ph in ((da,5.6,13.2,1.42,.42,0),(dw,7.6,15.,1.5,.42,.4),(dw,9.4,13.8,1.38,.42,.7)): W.append((vs,inst(vs[0],x,y,hh(x,y),r,1.08),r,v,ph))
    for o,x,y,r,s in ((dg,1.1,11.6,-.9,1.),(dg2,.2,16.2,2.1,1.),(dw[2],1.9,17.6,2.6,1.),(dg,6.2,20.5,1.2,1.),(da[4],3.4,22.5,-2.5,1.08),(dg2,-.4,24.5,.8,.95),(dg,9.5,24,2.,1.),(dw[7],2.7,12.7,2.3,.72)): inst(o,x,y,hh(x,y)-.01,r,s)
    p0=[Vector(q[1].location) for q in W]; bd=birds(7,(4,46,8),(8,7,1.5)); c=camera(35)
    def u(t):
        w(t*.5); bd(t,(-2.2,-.7,.05))
        for i,(vs,o,r,v,ph) in enumerate(W): gait(vs,o,p0[i],r,v,t,ph,1.05); o.location.z=hh(o.location.x,o.location.y)
        e=t/DUR[5]; q=ease(e)*.4+e*.6; look(c,lerp((-4.6,-1.5,1.0),(-.6,2.6,1.55),q),lerp((1.6,14,1.6),(2.9,15,1.55),q))
    setup(exposure=-.45); bpy.context.scene.cycles.transparent_max_bounces=20; return u

# 7 ------------------------------------------------------------ Char Fasson, evening
def s7():
    world(1.5,-66,sky=.17,sun=.8,suncol=(1,.45,.22),fog=(.17,.13,.17),dens=.0011,low=.0012,h=8,clouds=.72,cloudcol=(.5,.22,.18),cloudark=(.05,.06,.12),haze=5,soft=6)
    TX,TY=17,96; gm=mat('town',(.06,.085,.03),(.1,.075,.05),.12,.95,.5); b=MB().m(gm); b.box(-1400,1400,-60,250,-2,0); b.obj('land'); _,w=water(col=(.03,.036,.045),chop=.4,rough=.3); w_=bpy.data.objects['Water']; w_.location.z=-.6
    rd=mat('asphalt',(.05,.05,.052),(.035,.035,.037),.8,.5,.25,spec=.5); cu=mat('curb',(.5,.48,.43),(.4,.38,.34),2,.8,.2); b=MB(); b.m(rd).box(-3.6,3.6,-60,230,0,.04); b.box(-120,120,60,67,0,.045); b.m(cu)
    for s in (-1,1): b.box(s*3.75-.15,s*3.75+.15,-60,59.8,0,.2); b.box(s*4.9-1,s*4.9+1,-60,59.8,0,.16)
    pv=mat('plaza',(.36,.22,.15),(.28,.15,.1),1.,.6,.3,brick=.6); b.m(pv).lathe([(17,0),(17,.22),(0,.22)],TX,TY,48); b.obj('roads'); tw=inst(tower(),TX,TY,.2,0)
    win=[mat(f'cw{i}',(.3,.25,.2),None,1,.4,0,emit=(c,e)) for i,(c,e) in enumerate((((1,.5,.16),.8),((1,.68,.36),.8),((.6,.82,1),.6),((1,.38,.1),.6)))]; dk=mat('cdark',(.02,.025,.035),None,1,.2,0,spec=.6); wl=[mat(f'cb{i}',c,None,.3,.85,.1,moss=.4) for i,c in enumerate(((.46,.4,.32),(.3,.36,.38),(.46,.3,.22),(.38,.42,.34),(.5,.46,.38)))]; b=MB(); oc=[(TX,TY,19)]
    def house(x,y,bw,d,fl,face):
        rz={'-y':0,'+x':math.pi/2,'-x':-math.pi/2}[face]; b.at(x,y,0,rz); h=fl*3.2; b.m(R.choice(wl)).box(-bw/2,bw/2,0,d,0,h); b.box(-bw/2-.2,bw/2+.2,-.2,.1,h,h+.8)
        for f in range(fl):
            b.m(wl[0]).box(-bw/2-.15,bw/2+.15,-.8 if f else -1.1,0,f*3.2+3.0,f*3.2+3.12)
            for i in range(int(bw/2)): m_=R.choice(win) if R.random()<(.8 if f==0 else .45) else dk; b.m(m_).box(-bw/2+.4+i*2,-bw/2+(1.9 if f==0 else 1.6)+i*2,-.03,0,f*3.2+(.2 if f==0 else .9),f*3.2+2.4)
        if R.random()<.5: b.m(wl[1],True).lathe([(.8,h),(.8,h+1.5),(.15,h+1.8)],bw*.2,d*.5,10)
        oc.append((x,y+(d/2 if face=='-y' else 0),max(bw,d)*.75))
    for s in (-1,1):
        y=2.
        while y<56: bw=R.uniform(7,11); house(s*6.4,y+bw/2,bw,R.uniform(8,11),R.choice((1,2,2,3,3,4)),'-x' if s>0 else '+x') if not (s>0 and y+bw>62) else 0; y+=bw+R.uniform(.5,3)
    for row,yy in enumerate((70,92,118,146,178,212)):
        x=-190.
        while x<190:
            bw=R.uniform(8,14)
            if R.random()<(.62 if row<4 else .4) and abs(x+bw/2)>8 and math.hypot(x+bw/2-TX,yy-TY)>27: house(x+bw/2,yy+R.uniform(-3,3),bw,R.uniform(8,11),R.choice((1,1,2,2,3,4) if row else (1,2,2,3)),'-y')
            x+=bw+R.uniform(1,7)
    b.at(); b.obj('houses')
    P,T=flora(); z=lambda x,y:0; bad=lambda x,y:abs(x)<6.5 or 57<y<69 or any((x-a)**2+(y-c_)**2<(r*.8+1)**2 for a,c_,r in oc); scatter(P,190,lambda:R.uniform(-170,170),lambda:R.uniform(6,244),z,(.75,1.15),.05,bad); scatter(T,300,lambda:R.uniform(-190,190),lambda:R.uniform(14,246),z,(.6,1.),.05,bad)
    sd=mat('sod',(1,.6,.2),None,1,.5,0,emit=((1,.5,.16),14)); st=mat('steelleg',(.22,.24,.26),None,2,.4,0,metal=.5); b=MB()
    for i in range(8):
        for s in (-1,1): y=4+i*13; b.m(st,True).tube([(s*4.3,y,0),(s*4.3,y,6.6),(s*3.1,y,7.1)],.06,6); b.m(sd).box(s*3.-.3,s*3.+.3,y-.12,y+.12,6.95,7.05)
        if i<5: 
            for s in (-1,1): lamp(s*3.,4+i*13,6.7,120,(1,.62,.3),.2)
    b.obj('lamps')
    for k in range(6): a=tau*(k+.5)/6; l=lamp(TX+9*C(a),TY+9*S(a),1.2,900,(.65,.8,1),.5)
    lamp(TX,TY,9,1500,(1,.72,.42),1.); lamp(TX,TY-9,30,1500,(.7,.82,1),1.); lamp(TX,TY-8,52,900,(1,.75,.5),1.)
    CR=[car('c0',(.5,.5,.52)),car('c1',(.35,.03,.03)),car('c2',(.04,.12,.3))]; V=[]   # left-hand traffic
    for i in range(9): dr=R.choice((-1,1)); V.append((inst(R.choice(CR),0,0,0,0),-1.75*dr,dr,R.uniform(4,6),R.uniform(0,150)))
    # battery rickshaws
    q=MB(); g=mat('easy',(.03,.3,.2),None,2,.4,0,spec=.5); q.m(g).box(-.62,.62,-1.1,.9,.3,.95); q.box(-.68,.68,-1.2,1.05,1.75,1.85); q.m(st)
    for x in (-.6,.6):
        for y in (-1.1,.85): q.tube([(x,y,.9),(x,y,1.78)],.025,5)
    q.m(mat('head')).box(-.1,.1,1.18,1.22,.7,.85); q.m(g,True).loft([ry(.9,.7,.5,.4),ry(1.18,.7,.22,.3)]); q.m(mat('tail')).box(-.55,-.35,-1.13,-1.1,.6,.72); q.box(.35,.55,-1.13,-1.1,.6,.72); q.m(mat('mdark',(.02,.02,.022),None,1,.5,0),True)
    for x,y in ((-.55,-.75),(.55,-.75),(0,1.05)): q.T=Matrix.Translation((x,y,.25))@Matrix.Rotation(math.pi/2,4,'Y'); q.lathe([(.25,-.05),(.25,.05)],0,0,12); q.at()
    ez=q.obj('easy',False)
    for i in range(10): dr=(-1,1)[i%2]; V.append((inst(ez,0,0,0,0),-2.4*dr,dr,R.uniform(2.6,3.4),i*13+R.uniform(0,6)))
    F=folk(); L=[]
    for i in range(34): s=R.choice((-1,1)); r=R.choice((0,math.pi)); L.append((inst(F[R.choice(['man','man2','sari','sari2','sari3'])],s*R.uniform(4.3,5.6),R.uniform(3,58),.16,r),r,R.uniform(.6,.95)))
    for i in range(24): a=R.uniform(0,tau); q_=R.uniform(10,16); L.append((inst(F[R.choice(['man','man2','sari','sari2','sari3'])],TX+q_*C(a),TY+q_*S(a),.22,a),a,0))
    wk=walkers(L); bd=birds(12,(0,100,42),(16,14,4)); c=camera(26)
    def u(t):
        w(t); wk(t); bd(t,(-2.8,.6,.1))
        for o,x,dr,sp_,y0 in V: y=-25+(y0+dr*sp_*t)%165; o.location=(x,y,.04); o.rotation_euler=(0,0,0 if dr>0 else math.pi)
        e=t/DUR[6]; q=ease(e*1.06)*.7+e*.3; look(c,lerp((-.6,-10,2.6),(-13,-4,41),q),lerp((5,60,15),(-1,110,30),q))
    setup(exposure=.8); return u

def build(i): lib.reset(40+i); return [s1,s2,s3,s4,s5,s6,s7][i-1]()
def frames(i): a,b=round(CUTS[i-1]*FPS),round(CUTS[i]*FPS); return b-a+(round(XF*FPS) if i<7 else 0)
if __name__=='__main__':
    import time
    a=sys.argv[1:]; i=int(a[0]); out=a[1]; os.makedirs(out,exist_ok=True); t0=time.time(); u=build(i); print('built',i,round(time.time()-t0,1),flush=True)
    s=bpy.context.scene; mode=a[2] if len(a)>2 else 'all'; fr=range(frames(i)) if mode=='all' else [int(float(x)*FPS) for x in mode.split(',')]
    if len(a)>3: s.cycles.samples=int(a[3])
    for f in fr:
        p=f'{out}/s{i}_{f:04d}.jpg'
        if mode=='all' and os.path.exists(p): continue
        t0=time.time(); u(f/FPS); shoot(p+'.tmp.jpg'); os.replace(p+'.tmp.jpg',p); print(i,f,round(time.time()-t0,1),flush=True)
