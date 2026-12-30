"""Gazipur, seven shots. Each builder returns update(t), a pure function of shot-local time."""
import sys, os, json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from assets import *
import lib
CUTS=json.load(open(os.path.join(H,'../cuts.json'))); XF=.5; FPS=24
DUR=[CUTS[i+1]-CUTS[i]+XF for i in range(7)]
def walkers(L):
    """[(object, heading, speed)] -> update"""
    W=[(o,Vector(o.location),r,v) for o,r,v in L]
    def u(t):
        for i,(o,p,r,v) in enumerate(W):
            if v: o.location=p+Vector((-S(r),C(r),0))*v*t+Vector((0,0,.03*abs(S(t*4.8+i)))); o.rotation_euler=(0,.02*S(t*4.8+i),r)
    return u
def birds(n,c,sp):
    m=mat('bird',(.05,.05,.05),None,1,.8,0); b=MB().m(m); b.add([(0,.42,0),(.07,0,.03),(0,-.4,0),(-.07,0,.03)],[(0,1,2,3)]); body=b.obj('bird',False); wl=MB().m(m); wl.add([(0,.13,0),(.5,.1,0),(.98,-.12,0),(.45,-.1,0),(0,-.13,0)],[(0,1,2,3,4)]); wing=wl.obj('wing',False); out=[]
    for i in range(n):
        o=inst(body,c[0]+R.gauss(0,sp[0]),c[1]+R.gauss(0,sp[1]),c[2]+R.gauss(0,sp[2]),0); l=inst(wing,0,0,0,0); r=inst(wing,0,0,0,0); r.scale=(-1,1,1); l.parent=r.parent=o; out.append((o,l,r,Vector(o.location),R.uniform(0,6),R.uniform(8,10)))
    def u(t,v):
        for o,l,r,p,ph,f in out: o.location=p+Vector(v)*t+Vector((0,0,.4*S(t*1.2+ph))); o.rotation_euler=(0,0,math.atan2(-v[0],v[1])); a=.55*S(t*f+ph)+.12; l.rotation_euler=(0,-a,0); r.rotation_euler=(0,a,0)
    return u
RED=((.17,.062,.028),(.115,.04,.02))

# 1 ------------------------------------------------------------ Bhawal sal forest at dawn
def s1():
    world(11,14,sky=.5,sun=11,suncol=(1,.72,.4),fog=(.74,.66,.40),dens=.0024,low=.005,h=6,clouds=.35,cloudcol=(1,.75,.5),cloudark=(.45,.42,.42),haze=4)
    cx=lambda y:3.2*S(y*.045)+.02*y; hh=lambda x,y:.35*fbm(x,y,.06)+.1*fbm(x,y,.4)-.22*math.exp(-((x-cx(y))/1.7)**2)+.012*max(0,abs(x)-20)
    terrain(-70,70,-14,170,.8,hh,ground_mat(grass=(.075,.07,.02),dry=(.17,.085,.035),mud=RED[0],level=.0,band=.3))
    T=[sal(R.uniform(17,22),f'sal{i}',14000,((.07,.115,.02),(.09,.13,.025),(.06,.1,.022),(.11,.12,.025))[i]) for i in range(4)]; av=lambda x,y:abs(x-cx(y))<(3.6 if y<12 else 2.9)
    TT=scatter(T,300,lambda:R.uniform(-60,60),lambda:R.uniform(3,165),hh,(.8,1.15),.03,av)
    Y=[sal(R.uniform(3.5,5),f'yng{i}',2600,(.08,.14,.025),.25) for i in range(2)]; scatter(Y,170,lambda:R.uniform(-32,32),lambda:R.uniform(4,95),hh,(.6,1.3),.06,lambda x,y:abs(x-cx(y))<5 or (y<14 and abs(x)<9))
    B=[bush(f'bush{i}',1.3,1.8,1700,(.06,.11,.022)) for i in range(3)]; scatter(B,240,lambda:R.uniform(-32,32),lambda:R.uniform(3,100),hh,(.35,.9),.05,lambda x,y:abs(x-cx(y))<3)
    G=[grass(f'g{i}',55,.45,.4,(.09,.14,.03)) for i in range(3)]; scatter(G,2600,lambda:R.uniform(-16,16),lambda:R.uniform(-3,48),hh,(.5,1.3),.05,lambda x,y:abs(x-cx(y))<1.5)
    L=[litter(f'l{i}',((.24,.11,.035),(.3,.17,.05),(.16,.08,.03),(.12,.13,.03))) for i in range(3)]; scatter(L,900,lambda:R.uniform(-14,14),lambda:R.uniform(-4,50),lambda x,y:hh(x,y)+.06,(.8,1.3),0)
    shafts(17,lambda:R.uniform(-16,16),lambda:R.uniform(12,60),17,(-.32,-1.,-.95),e=.085,trunks=[(o.location.x,o.location.y) for o in TT])
    A=person('w1',(.5,.06,.05),(.5,.06,.05),sari=True); D=person('w2',(.55,.36,.06),(.55,.36,.06),sari=True); M=person('m',(.6,.58,.52),(.12,.18,.32)); wk=walkers([(inst(k,cx(y)+dx,y,hh(cx(y),y)+.03,r),r,v) for k,dx,y,r,v in ((A,-.35,19,-.08,.75),(D,.4,19.8,-.08,.75),(M,.1,34,3.1,.8))])
    bd=birds(9,(-8,70,15),(7,8,1.5)); c=camera(27)
    def u(t):
        e=t/DUR[0]; q=ease(e)*.5+e*.5; y=-7+9.5*q; bd(t,(2.6,-2.,.1)); wk(t); look(c,(cx(y)-.4,y,1.0+1.1*q),(cx(26)+.4,y+24,4.6+1.4*q))
    setup(exposure=.75); bpy.context.scene.cycles.transparent_max_bounces=20; return u

# 2 / 3 -------------------------------------------------------- Bhawal Rajbari
def rajbari(lit=None):
    wall=mat('rwall',(.66,.5,.33),(.56,.41,.26),.7,.85,.2,moss=.5); tr=mat('limewash',(.74,.68,.57),(.62,.56,.46),1.,.85,.2,moss=.55); lv=(.05,.13,.09)
    a=colonial('main',wall,tr,13,3.3,2,4.9,13,lit=lit,louv=lv); a.location=(0,60,.3)
    for s in (-1,1):
        w=colonial('wing',wall,tr,9,3.2,2,4.4,11,lit=lit,portico=False,louv=lv); w.location=(s*36.2,63.5,.3); w.scale.x=s
        t=MB(); t.m(wall).box(-2.4,2.4,-1.8,3,0,11.2); t.m(tr).box(-2.6,2.6,-2,3.2,11.2,11.6); t.box(-2.6,2.6,-2,3.2,5.4,5.7)
        for z in (1.4,6.5): t.m(tr).box(-.95,.95,-1.92,-1.78,z,z+3.2); t.m(lit[1] if lit else mat('louver%s'%(lv,),lv)).box(-.75,.75,-1.97,-1.9,z+.15,z+3.)
        t.m(tr,True).lathe([(2.3,11.6),(2.3,12.3),(2.45,12.5),(2.25,13.2),(1.6,14.2),(.6,14.9),(.2,15.2),(.25,15.5),(.05,16.4)],0,.6,20); o=t.obj('tower'); o.location=(s*23.8,60,.3)
def s2():
    world(20,-118,sky=.4,sun=9.5,suncol=(1,.79,.52),fog=(.55,.53,.47),dens=.0010,low=.001,h=6,clouds=.35,cloudcol=(1.04,.95,.84),cloudark=(.48,.5,.56))
    hh=lambda x,y:-1.6 if (abs(x)<34 and 2<y<22) else min(.28,-1.6+(max(abs(x)-34,2-y,y-22,0))*.9)+.05*fbm(x,y,.2)
    terrain(-140,140,-30,190,1.,hh,ground_mat(grass=(.07,.12,.022),dry=(.1,.13,.03),level=-.3,band=.3)); _,w=water(col=(.03,.05,.035),chop=.10,wscale=.8); rajbari()
    pa=mat('path',(.36,.17,.1),(.27,.12,.07),1.5,.9,.4,brick=.3); tr=mat('limewash'); b=MB(); b.m(pa).box(-3,3,24,57,.2,.36); b.box(-44,44,24,27.2,.2,.35); b.m(tr)
    for x in (-3.15,3.15): b.box(x-.12,x+.12,27.2,57,.2,.5)
    b.box(-36,36,22.7,23.1,-.6,.75)
    for i in range(25): x=-36+i*3; b.box(x-.22,x+.22,22.65,23.15,-.6,1.0); b.m(tr,True).lathe([(.12,1.0),(.2,1.15),(.16,1.35),(.03,1.45)],x,22.9,10); b.m(tr)
    b.obj('path')
    P=[palm(R.uniform(10,13),0,f'palm{i}',lean=R.uniform(.2,.8)) for i in range(3)]; T=[tree(R.uniform(9,12),5,15000,f'tree{i}',((.05,.09,.018),(.065,.105,.02))[i]) for i in range(2)]; z=lambda x,y:.25
    for y in (31,38,45,52):
        for s in (-1,1): inst(R.choice(P),s*7.5,y,.25,None,R.uniform(.62,.72))
    scatter(T,70,lambda:R.choice((-1,1))*R.uniform(0,115),lambda:R.uniform(84,130),z,(1,1.5)); scatter(T,20,lambda:R.choice((-1,1))*R.uniform(60,95),lambda:R.uniform(24,80),z,(.9,1.3))
    B=[bush(f'bush{i}',1.2,1.5,1800,(.05,.1,.02)) for i in range(2)]
    for x in range(-42,43,4):
        if abs(x)>5: inst(R.choice(B),x,54.5,.25,None,.8)
    fl=[bush(f'fl{i}',.7,.9,900,c) for i,c in enumerate(((.5,.03,.05),(.6,.3,.03),(.55,.12,.3)))]
    for s in (-1,1):
        for y in range(28,56,2): inst(R.choice(fl),s*4.4,y,.22,None,.8)
    LL=[lily(f'l{i}',i<3) for i in range(5)]; scatter(LL,150,lambda:R.choice((-1,1))*abs(R.gauss(23,7)),lambda:R.uniform(3,21.5),lambda x,y:.05,(.8,1.2),0,lambda x,y:abs(x)>33)
    w1=(.66,.63,.57); F=[person('p1',w1,w1),person('p2',(.5,.06,.04),(.5,.06,.04),sari=True),person('p3',(.6,.5,.3),w1),person('p4',(.05,.2,.35),(.05,.2,.35),sari=True)]
    wk=walkers([(inst(F[k],x,y,.36,r),r,v) for k,x,y,r,v in ((0,-1,33,0,.8),(2,.2,33.6,0,.8),(1,1.6,46,3.14,.7),(3,-1.8,48,3.14,.65),(0,-14,25.4,1.57,.7),(1,12,25.2,-1.57,.6),(2,19,25.8,0,0),(3,19.9,26,1.9,0),(0,-26,25.6,-1.2,0))]); bd=birds(12,(14,72,24),(8,6,2)); c=camera(27)
    def u(t):
        w(t*.7); wk(t); bd(t,(-3.2,-.8,.1)); e=t/DUR[1]; q=ease(e)*.5+e*.5; look(c,lerp((-9,-2,1.5),(1.5,6,8.8),q),lerp((-1,60,6.2),(0,60,6.6),q))
    setup(exposure=-.3); return u

def s3():
    sun,bg,off=world(33,-35,sky=.03,sun=.55,suncol=(.5,.68,1),fog=(.028,.04,.066),dens=.0042,low=.008,h=3.5,clouds=.6,cloudcol=(.075,.095,.14),cloudark=(.012,.018,.032),tint=((.012,.02,.045),.75),haze=5,soft=2)
    hh=lambda x,y:.1+.12*fbm(x,y,.12); terrain(-120,120,-20,170,1.4,hh,mat('soil',(.06,.075,.025),(.1,.07,.04),.5,.95,.6))
    lit=[mat(f'lit{i}',(.4,.25,.1),None,1,.6,0,emit=((1,.5,.16),(0,1.5,0,0,1.1,0,.8)[i])) for i in range(7)]; rajbari(lit)
    for x in (-13,-3,4,16): lamp(x,61.6,4.2,90,(1,.55,.2),.2)
    T=[tree(R.uniform(9,12),5,16000,f'tree{i}',(.05,.085,.018)) for i in range(2)]; P=[palm(12,0,'palm0',lean=.6)]; z=lambda x,y:.1
    scatter(T,45,lambda:R.uniform(-100,100),lambda:R.uniform(84,125),z,(1,1.5)); scatter(T,12,lambda:R.choice((-1,1))*R.uniform(26,55),lambda:R.uniform(22,50),z,(.8,1.1)); scatter(P,12,lambda:R.choice((-1,1))*R.uniform(9,40),lambda:R.uniform(40,54),z,(.7,.9))
    bn=tree(11,8,26000,'banyan',(.05,.085,.02)); inst(bn,-6.2,9.5,0,1.,1.05); rb=MB().m(mat('bark',(.13,.1,.07),(.06,.045,.03),2.,.95,.8),True)
    for i in range(26): a=R.uniform(0,tau); q=R.uniform(.2,1.) if i<16 else R.uniform(1.6,3.2); x,y=-6.2+q*C(a),9.5+q*S(a); rb.tube([(x+.4*C(a)*(q<1),y+.4*S(a)*(q<1),-.1),(x+.05,y,1.6),(x-.1*C(a),y-.1*S(a),R.uniform(3.5,5.5))],[.13 if q<1 else .05,.09 if q<1 else .035,.05],6)
    rb.obj('roots'); G=[grass(f'g{i}',60,.3,.4,(.07,.11,.03)) for i in range(3)]; scatter(G,2600,lambda:R.uniform(-15,15),lambda:R.uniform(-2,34),hh,(.5,1.2),.05,lambda x,y:math.hypot(x+.2,y-6.8)<1.9)
    sd,jt=sadhu(); o=inst(sd,-1.35,7.7,.22,-2.05); j=inst(jt,-1.35,7.7,.22,-2.05); b=MB(); b.m(mat('mat',(.3,.2,.08),(.2,.12,.05),4,.9,.5)).box(-2.1,-.65,7.1,8.3,.12,.21)
    st=mat('iron',(.05,.045,.04),None,3,.45,.1,metal=.6); b.m(st,True).tube([(-1.95,8.35,0),(-1.9,8.4,2.15)],.018,6)
    for dx in (-.14,0,.14): b.tube([(-1.9,8.4,2.1),(-1.9+dx,8.4,2.2),(-1.9+dx*1.05,8.4,2.5)],[.014,.014,.004],5)
    wd=mat('char',(.05,.03,.02),None,4,.9,.6)
    for i in range(7): a=i*.9; b.m(wd,True).tube([(.05+.5*C(a),6.7+.5*S(a),.16),(.05-.12*C(a),6.7-.12*S(a),.42)],[.055,.04],6)
    b.m(mat('ember',(.3,.05,.01),None,5,.9,.5,emit=((1,.14,.02),1.6)),True).loft([ring(.05,6.7,.13,.3,.3),ring(.05,6.7,.2,.22,.22),ring(.05,6.7,.25,.05,.05)]); b.obj('dhuni')
    fm=bpy.data.materials.new('flame'); fm.use_nodes=True; n=N(fm.node_tree); uv=n('ShaderNodeTexCoord').outputs['Object']; X=n('ShaderNodeSeparateXYZ',{0:uv}).outputs; of=n('ShaderNodeVectorMath',{0:uv,1:(0,0,0)},operation='ADD'); of.name='of'
    ns=n.noise(of.outputs[0],3.4,4,.6); wv=n.math('ADD',X[0],n.math('MULTIPLY',n.math('MULTIPLY',n.math('SUBTRACT',ns,.5),1.0),X[2])); wid=n.math('MULTIPLY',n.math('SUBTRACT',1.02,X[2],True),.36); k=n.math('SUBTRACT',1.,n.math('DIVIDE',n.math('ABSOLUTE',wv),n.math('MAXIMUM',wid,.01)),True); k=n.math('MULTIPLY',k,n.ramp(ns,[(.3,.15),(.6,1.)]))
    em=n('ShaderNodeEmission',{0:n.ramp(k,[(0.,(1,.1,.01)),(.45,(1,.36,.05)),(1.,(1,.75,.3))]),1:n.math('MULTIPLY',n.math('POWER',k,1.4),4.5)}).outputs[0]; finish(n,n('ShaderNodeAddShader',{0:n('ShaderNodeBsdfTransparent').outputs[0],1:em}).outputs[0],False); fo=[]
    for i in range(3): b=MB().m(fm); b.add([(-.5,0,0),(.5,0,0),(.5,0,1.05),(-.5,0,1.05)],[(0,1,2,3)]); f=b.obj('flame'); f.location=(.05+(i-1)*.1,6.7+(i-1)*.07,.18); f.scale=(.9,1,(.8,1.1,.7)[i]); f.visible_shadow=False; f.visible_diffuse=False; fo.append(f)
    fire=lamp(.05,6.6,.75,0,(1,.42,.12),.22); w1=(.6,.57,.5); K=[person('v1',w1,w1),person('v2',(.45,.06,.05),(.45,.06,.05),sari=True),person('v3',(.35,.25,.15),w1),person('v4',(.1,.2,.35),(.1,.2,.35),sari=True),person('v5',(.45,.42,.38),(.12,.16,.3))]
    for k_,x,y in ((0,1.9,8.9),(1,2.7,8.3),(2,3.3,7.5),(4,1.1,9.6),(3,.2,10.1),(0,3.9,8.9),(4,2.9,10),(1,-.6,11),(2,4.3,7.9)): inst(K[k_],x,y,.12,math.atan2(x+.6,-(y-7.4))+R.uniform(-.2,.2),R.uniform(.94,1.03))
    ln=mat('lantern',(1,.6,.2),None,1,.5,0,emit=((1,.5,.14),1.6)); b=MB().m(ln,True); b.lathe([(.05,0),(.085,.05),(.085,.2),(.04,.25)],2.32,8.72,8); b.obj('lan'); lamp(2.3,8.5,1.1,9,(1,.55,.2),.08)
    hc=[(inst(K[k_],x,y,.12,r),r,v) for k_,x,y,r,v in ((0,7,30,2.9,.8),(2,8,31,2.9,.8),(3,-9,38,3.4,.7))]; wk=walkers(hc); lt=lamp(7.4,29.6,1.2,14,(1,.55,.2),.08); c=camera(34)
    def u(t):
        fl=.8+.13*S(t*11)+.09*S(t*17.3+1)+.07*S(t*29+2); fire.data.energy=95*fl; fire.location=(.05+.04*S(t*13),6.6+.03*S(t*9),.78+.05*S(t*15)); of.inputs[1].default_value=(0,t*.4,-t*2.1); wk(t); lt.location=(7.4-.2*t,29.6-.78*t,1.2)
        for i,f in enumerate(fo): f.scale[2]=(.8,1.1,.7)[i]*(.92+.13*S(t*(9+i*2.3)+i))
        off.inputs[1].default_value=(t*.012,0,0); e=t/DUR[2]; q=ease(e)*.5+e*.5; look(c,lerp((3.4,-3.6,1.9),(.55,1.3,1.55),q),lerp((-.2,14,3.3),(-.75,9,1.75),q))
    setup(exposure=1.05); bpy.context.scene.cycles.transparent_max_bounces=12; return u

# 4 ------------------------------------------------------------ Jagroto Chowrangi, 19 March
def s4():
    sun,bg,off=world(7,-62,sky=.24,sun=4.6,suncol=(1,.52,.28),fog=(.32,.21,.18),dens=.0024,low=.003,h=6,clouds=.85,cloudcol=(.85,.27,.13),cloudark=(.1,.065,.09),haze=5,soft=2)
    pv=mat('pave',(.2,.185,.17),(.14,.13,.12),.6,.75,.3); tl=mat('plaza',(.36,.2,.14),(.28,.14,.1),1.,.7,.3,brick=.6); cm=mat('cement'if False else 'pcement',(.5,.48,.44),(.4,.38,.34),1.,.8,.3,moss=.6); dk=mat('plaque',(.03,.03,.032),(.05,.05,.05),1,.3,.1)
    b=MB(); b.m(pv).box(-160,160,-60,220,-.4,0); b.m(tl,False); b.lathe([(11,-.1),(11,.28),(10.6,.28),(0,.28)],0,26,48); cu=mat('curb',(.6,.58,.52),(.5,.48,.42),2,.8,.2); b.m(cu).lathe([(11.35,-.1),(11.35,.42),(11.,.42),(11.,.2)],0,26,48)
    b.at(0,26,.28); b.m(cm); 
    for k,(w,z0,z1) in enumerate(((4.2,0,.4),(3.6,.4,.8),(3.,.8,1.2))): b.box(-w,w,-w,w,z0,z1)
    b.loft([[(sx*w,sy*w,z) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))] for w,z in ((1.85,1.2),(1.7,1.7),(1.6,1.75),(1.38,6.6),(1.75,6.8),(1.8,7.3),(1.7,7.32))]); b.m(dk).add([(-1.05,-1.615,2.3),(1.05,-1.615,2.3),(.95,-1.5,5.6),(-.95,-1.5,5.6)],[(0,1,2,3)]); b.m(cu)
    for i in range(13): z=2.55+i*.23; b.box(-.8,.8-(i%3)*.12,-1.63+.0348*(z-2.3)*1.0-.0,-1.60+.0348*(z-2.3),z,z+.055)
    b.at(); b.obj('plaza'); f=fighter(); f.location=(0,26,7.55); bk=MB().m(cm); bk.box(-1.2,1.2,25,27,7.55,7.68); bk.obj('foot')
    fl=[bush(f'fl{i}',.55,.8,800,c) for i,c in enumerate(((.6,.03,.03),(.65,.35,.03),(.7,.65,.6)))]
    for i in range(46): a=tau*i/46; inst(R.choice(fl),9.7*C(a),26+9.7*S(a),.28,None,.9)
    for i in range(34): inst(R.choice(fl),R.uniform(-3,3),22.3-R.random()*1.1+.7,.3 if True else 0,None,R.uniform(.3,.55))
    T=[tree(R.uniform(8,11),5,15000,f'tree{i}',(.05,.085,.018)) for i in range(2)]; z=lambda x,y:0; scatter(T,60,lambda:R.uniform(-110,110),lambda:R.uniform(75,140),z,(1,1.5),avoid=lambda x,y:abs(x)<9); wl=[mat(f'cb{i}',c,None,.3,.85,.1,moss=.12) for i,c in enumerate(((.46,.42,.37),(.33,.35,.39),(.47,.34,.28)))]; wd=mat('cdark',(.02,.025,.035),None,1,.2,0,spec=.6); wy=mat('wy',(.3,.25,.2),None,1,.4,0,emit=((1,.62,.28),1.4)); q=MB()
    for s in (-1,1):
        x=14.
        while x<105:
            w=R.uniform(8,14); h=R.choice((2,3,3,4,5))*3.2; q.at(s*x-(w if s<0 else 0),66+R.uniform(0,6),0); q.m(R.choice(wl)).box(0,w,0,10,0,h+.8)
            for j in range(int(h/3.2)):
                q.m(wl[0]).box(-.2,w+.2,-.6,0,j*3.2-.1,j*3.2+.05); q.m(wd)
                for i in range(int(w/2)): q.m(wy if R.random()<.3 else wd).box(.5+i*2,1.7+i*2,-.04,0,j*3.2+.9,j*3.2+2.3)
            x+=w+R.uniform(.4,3)
    q.obj('city'); pl=mat('steelleg',(.22,.24,.26),None,2,.4,0,metal=.5); FL=[]; b=MB()
    for x,y,h,L in ((-6.5,20.5,7.2,2.7),(6.5,20.5,7.2,2.7),(-11.8,29,8.4,3),(11.8,29,8.4,3)): b.m(pl,True).lathe([(.06,0),(.04,h),(.08,h+.05),(.01,h+.15)],x,y,8); o,w=flag(L); o.location=(x+.05,y,h-L*.6-.1); FL.append((w,x))
    b.obj('poles'); w1=(.66,.63,.57); K=[person('p1',w1,w1),person('p2',(.45,.05,.04),w1),person('p3',(.02,.18,.09),(.02,.18,.09),sari=True),person('p4',(.55,.05,.04),(.55,.05,.04),sari=True),person('p5',(.15,.2,.3),(.1,.1,.12))]; W=[]
    for i in range(46):
        x=R.uniform(-9,9); y=R.uniform(11,20.2)
        if abs(x)<1.3: x+=2.2*math.copysign(1,x)
        W.append((inst(K[i%5],x,y,.28 if math.hypot(x,y-26)<11 else 0,R.uniform(-.35,.35),R.uniform(.94,1.04)),0,0))
    for k,x,y in ((0,-.45,12.5),(3,.4,12.7)): W.append((inst(K[k],x,y,.02,0),0,.62))
    hf=[]
    for i in range(9):
        x=R.uniform(-8,8); y=R.uniform(11.5,17); o,w=flag(.62); st=MB().m(mat('bamboo',(.3,.22,.1),(.2,.13,.06),3.,.6,.2),True); st.tube([(0,0,-1.),(0,0,.42)],.012,5); s=st.obj('st'); s.location=(x,y,2.35); o.parent=s; o.location=(.01,0,.03); hf.append((w,s,i))
    wk=walkers(W); bd=birds(18,(16,60,24),(10,8,3)); c=camera(30)
    def u(t):
        for w,x in FL: w(t,x)
        for w,s,i in hf: w(t*1.2,i); s.rotation_euler=(.1*S(t*2.1+i),.16*S(t*2.4+i*2),0)
        wk(t); bd(t,(-3.4,-1.,.15)); off.inputs[1].default_value=(t*.02,t*.01,0); e=t/DUR[3]; q=ease(e)*.6+e*.4; a=lerp((-3.4,4.5,1.75),(4.6,11.5,8.2),q); look(c,a,lerp((0,26,6.6),(.05,26,10.3),q))
    setup(exposure=.35); return u

# 5 ------------------------------------------------------------ rice research fields
def s5():
    world(27,-105,sky=.42,sun=8.,suncol=(1,.82,.56),fog=(.52,.56,.55),dens=.0011,low=.001,h=6,clouds=.42,cloudcol=(1.05,1,.94),cloudark=(.5,.56,.65))
    PX,PY=9.,11.; bund=lambda x,y:min(abs((x+PX/2)%PX-PX/2),abs(y%PY-0) if y%PY<PY/2 else PY-y%PY)
    hh=lambda x,y:(.22 if bund(x,y)<.38 else 0)+.03*fbm(x,y,.5) if y<92 else .25; terrain(-75,75,-6,96,.33 if False else .5,hh,ground_mat(grass=(.09,.14,.03),dry=(.15,.13,.05),mud=(.13,.085,.045),level=.12,band=.08)); g=MB().m(mat('far',(.07,.12,.025),(.1,.14,.03),.05,.9,0)); g.box(-300,300,90,400,-1,.2); g.obj('far')
    A=[rice(f'a{i}') for i in range(4)]; B=[rice(f'b{i}',False,34,12 if i%2 else 0) for i in range(4)]; Lo=[rice('la',True,16,9),rice('lb',False,16,0)]; near=[]
    ripe=lambda x,y:(int(math.floor((x+PX/2)/PX))*7+int(y//PY)*5)%8 not in (1,4,6); harvest=lambda x,y:abs(x-1.6)<3 and 11<y<16.5
    y=.7
    while y<88:
        st=.27 if y<22 else (.42 if y<44 else .75); x=-(10+y*.86); 
        while x<10+y*.86:
            if bund(x,y)>.5 and not harvest(x,y) and not (y<3.2 and abs(x+.8)<.8):
                r=ripe(x,y); o=inst(R.choice(A if r else B) if y<44 else Lo[0 if r else 1],x+R.uniform(-.06,.06),y+R.uniform(-.06,.06),.0,None,R.uniform(.88,1.12)*(1 if y<44 else 1.15),.05)
                if y>=22: o.scale=(1.7 if y<44 else 3.,1.7 if y<44 else 3.,o.scale[2])
                if y<9: near.append((o,o.rotation_euler.x,o.rotation_euler.y,x*.55+y*.35))
            x+=st
        y+=st
    # institute building, plot markers, straw bundles
    wh=mat('iwhite',(.7,.69,.64),(.6,.59,.54),.8,.8,.1,moss=.45); br=mat('redbrick',(.36,.13,.075),(.26,.09,.05),1.,.85,.5,brick=.4); gs=mat('cdark',(.03,.045,.06),None,1,.15,0,spec=.7); b=MB()
    for x0,n,fl,y0 in ((-30,14,4,100),(20,9,2,104)):
        W=n*3.4; b.at(x0,y0,.2); b.m(br).box(-1.6,0,-.4,12,0,fl*3.6+1.8); b.m(wh).box(0,W,.6,12,0,fl*3.6)
        for f in range(fl):
            z=f*3.6; b.m(wh).box(-.2,W+.4,-1.1,.7,z+3.15,z+3.6); b.m(gs).box(.2,W-.2,.5,.6,z+.9,z+2.9); b.m(wh)
            for i in range(n+1): b.box(i*3.4-.14,i*3.4+.14,-1.,.62,z,z+3.2)
        b.box(-.3,W+.5,-1.2,12.2,fl*3.6,fl*3.6+.35)
    b.at(); sg=mat('tag',(.75,.74,.7),None,2,.6,0); 
    for i in range(-5,6):
        for j in range(1,6): x=i*PX+.6-PX/2+.2; y=j*PY-.1; b.m(sg).box(x-.17,x+.17,y-.01,y+.01,.85,1.12); b.box(x-.015,x+.015,y,y+.02,.1,.9)
    sw=mat('straw',(.5,.36,.12),(.36,.25,.08),6,.9,.6,streak=(12,12,1)); 
    for i in range(9): x,y=R.uniform(-.8,3.8),R.uniform(12.2,16); a=R.uniform(-.4,.4); b.m(sw,True).tube([(x-.4*C(a),y-.4*S(a),.14),(x,y,.16),(x+.42*C(a),y+.42*S(a),.13)],[.17,.075,.2],9)
    b.obj('inst'); T=[tree(R.uniform(8,11),5,14000,f'tree{i}',((.05,.09,.018),(.065,.1,.02))[i]) for i in range(2)]; P=[palm(12,0,'palm0',lean=.8)]; z=lambda x,y:.2; scatter(T,90,lambda:R.uniform(-120,120),lambda:R.uniform(118,150),z,(1,1.5)); scatter(T,16,lambda:R.choice((-1,1))*R.uniform(48,90),lambda:R.uniform(92,112),z,(.7,1)); scatter(P,12,lambda:R.uniform(-80,80),lambda:R.uniform(94,98),z,(.7,.95))
    wc=(.72,.72,.7); sc=[person('sc1',wc,wc),person('sc2',wc,(.1,.1,.13))]; fm=[person('f1',(.5,.12,.06),(.12,.18,.34)),person('f2',(.55,.4,.08),(.55,.4,.08),sari=True),person('f3',(.12,.3,.2),(.35,.12,.08)),person('f4',(.5,.06,.12),(.5,.06,.12),sari=True)]
    hat=MB().m(mat('hat',(.45,.33,.14),(.3,.2,.08),6,.9,.6),True); hat.lathe([(.3,1.72),(.18,1.8),(.02,1.93)],0,0,16); hat=hat.obj('hat',False)
    inst(sc[0],-3.1,11.05,.22,-1.1); inst(sc[1],-2.2,11.35,.22,1.5); BN=[]
    for k,x,y,r,h in ((0,.2,14,.5,1),(1,1.4,15.4,-.3,0),(2,2.9,14.6,.2,1),(3,3.5,13.2,.9,0),(0,-12,22.1,1.5,1),(2,14,33.1,-1.5,1),(1,10,22.2,1.4,0)):
        o=inst(fm[k],x,y,.05 if y<17 else .22,r)
        if h: q=inst(hat,0,0,0,0); q.parent=o
        if y<17: BN.append((o,r,len(BN)))
    wk=walkers([(inst(fm[0],-20,22.05,.22,-1.57),-1.57,.8),(inst(fm[3],22,33.05,.22,1.57),1.57,.7)]); bd=birds(16,(10,60,13),(12,10,2.5)); c=camera(29,5.6,14)
    def u(t):
        wk(t); bd(t,(-3.,-1.,.1))
        for o,a,b_,ph in near: g=.05*S(t*1.9-ph)+.03*S(t*3.3-ph*2.1); o.rotation_euler.x=a+g*.5; o.rotation_euler.y=b_+.05+g
        for o,r,i in BN: o.rotation_euler=(-.13-.09*S(t*1.7+i*1.9),0,r)
        e=t/DUR[4]; q=ease(e)*.5+e*.5; look(c,lerp((-2.4,-2.4,1.25),(1.2,.2,3.9),q),lerp((.4,14,1.1),(.6,30,1.4),q)); c.data.dof.focus_distance=9+7*q
    setup(exposure=-.1); return u

# 6 ------------------------------------------------------------ garment factory floor
def s6():
    world(35,90,sky=.5,sun=3,suncol=(1,.9,.75),fog=(.62,.66,.68),dens=.0028,low=0,h=9,clouds=.3); fl=mat('floor',(.42,.44,.42),(.36,.38,.36),.35,.22,.03,spec=.5); wa=mat('fwall',(.66,.68,.66),(.58,.6,.58),.6,.8,.05); ce=mat('fceil',(.6,.62,.62),(.5,.52,.52),.8,.9,.1); tb=mat('ftube',(1,1,1),None,1,.5,0,emit=((.93,.97,1),7)); wn=mat('fwin',(1,1,1),None,1,.5,0,emit=((.85,.93,1),3.2)); st=mat('steelleg',(.22,.24,.26),None,2,.4,0,metal=.5); gl=mat('gline',(.6,.45,.03),None,2,.5,0)
    b=MB(); b.m(fl).box(-11,11,-6,92,-.1,0); b.m(ce).box(-11,11,-6,92,4.7,4.8); b.m(wa).box(-11,11,91,92,0,4.7); b.box(-11,11,-7,-6,0,4.7)
    for s in (-1,1):
        b.m(wa).box(s*11-.1,s*11+.1,-6,92,0,1.2); b.box(s*11-.1,s*11+.1,-6,92,3.5,4.7); b.m(gl).box(s*1.05-.04,s*1.05+.04,-6,91,.0,.004)
        for i in range(25): y=-6+i*4; b.m(wa).box(s*11-.14,s*11+.14,y-.3,y+.3,1.2,3.5); b.m(wn).box(s*11.05-.02,s*11.05+.02,y+.3,y+3.7,1.2,3.5); b.m(st).box(s*10.98-.03,s*10.98+.03,y+1.97,y+2.03,1.2,3.5)
        for y in range(4,90,10): b.m(wa).box(s*7.9-.2,s*7.9+.2,y-.2,y+.2,0,4.7)
    for x in (-8.9,-5.7,-3.4,3.4,5.7,8.9):
        b.m(st).box(x-.1,x+.1,-6,90,3.06,3.12)
        for i in range(32): y=-5+i*3; b.m(tb).box(x-.045,x+.045,y,y+2.2,2.99,3.05)
        for i in range(17): y=-5+i*5.6; b.m(st).box(x-.012,x+.012,y,y+.024,3.1,4.7)
    for y in range(-4,92,6): b.m(st).box(-11,11,y-.1,y+.1,4.45,4.7)
    for x in (-4.3,4.3): b.m(st,True).tube([(x,-6,3.98),(x,90,3.98)],.03,6)
    b.obj('hall')
    for x in (-6,0,6):
        for y in (8,30,55,80): l=bpy.data.lights.new('A','AREA'); l.shape='RECTANGLE'; l.size=5.5; l.size_y=20; l.energy=330; l.color=(.95,.98,1); o=bpy.data.objects.new('A',l); bpy.context.collection.objects.link(o); o.location=(x,y,4.35); o.visible_camera=False; o.visible_glossy=False
    C1=[(.36,.06,.08),(.06,.15,.24),(.36,.24,.08),(.08,.2,.14),(.24,.09,.2),(.42,.24,.19)]; C2=[(.12,.26,.3),(.42,.32,.12),(.4,.12,.17),(.45,.42,.38),(.1,.11,.22)]; SS=[seated(f's{i}',C1[i%6],C2[i%5]) for i in range(10)]; M=machine(); GC=[(.55,.02,.03),(.02,.08,.35),(.62,.6,.55),(.01,.25,.11),(.6,.36,.02)]; CL=[cloth(f'c{i}',c) for i,c in enumerate(GC)]; NR=[]
    for ix,x in enumerate((-9.3,-7.0 if False else -6.5,-5.0,-3.4,-1.9,1.9,3.4,5.0,6.5,9.3)):
        for j in range(52):
            y=.4+j*1.62; inst(M,x,y,0,0); g=(ix//2+j//9)%5; inst(CL[g],x-.33,y+.6,.765,R.uniform(-.2,.2)); inst(CL[g],x-.06,y+.56,.80,R.uniform(-.2,.2),.8)
            if R.random()<.95:
                o=inst(R.choice(SS),x+R.uniform(-.03,.03),y,0,R.uniform(-.06,.06),R.uniform(.96,1.03))
                if y<16: NR.append((o,o.rotation_euler.z,R.uniform(0,6),y))
    SH=[shirt(f'sh{i}',c) for i,c in enumerate(GC)]; RL=[]
    for s in (-1,1):
        for i in range(150): RL.append((inst(SH[(i//10+(s>0)*2)%5],s*4.3,0,3.82,math.pi/2+R.uniform(-.5,.0)*s,.95),i*.6,s))
    sup=person('sup',(.6,.62,.65),(.06,.07,.1)); wk=walkers([(inst(sup,.35,24,0,3.14),3.14,.75),(inst(person('sup2',(.1,.3,.42),(.1,.3,.42),sari=True),-.4,40,0,3.14),3.14,.6),(inst(sup,.2,52,0,0),0,.5)]); c=camera(25)
    def u(t):
        wk(t)
        for o,y0,s in RL: o.location.y=(y0+t*.75)%90-2; o.rotation_euler.x=.06*S(t*2.2+y0*3)
        for o,z,ph,y in NR: o.rotation_euler=(-.03-.035*S(t*2.3+ph),.015*S(t*1.7+ph),z+.04*S(t*1.1+ph))
        e=t/DUR[5]; q=ease(e)*.4+e*.6; look(c,lerp((-.25,-3.6,1.62),(.15,3.4,2.2),q),lerp((-1.3,14,1.35),(.6,24,1.25),q))
    setup(exposure=.15); return u

# 7 ------------------------------------------------------------ from the forest edge to the city lights
def s7():
    world(1,-28,sky=.14,sun=.4,suncol=(1,.42,.2),fog=(.11,.085,.13),dens=.0013,low=.0012,h=10,clouds=.75,cloudcol=(.34,.15,.14),cloudark=(.03,.036,.08),haze=5,soft=6)
    rd=mat('asphalt',(.035,.036,.04),(.025,.026,.03),.4,.45,.2); cc=mat('conc',(.32,.32,.31),(.24,.24,.23),.6,.8,.2,moss=.4); wl_=mat('line',(.7,.7,.65),None,1,.6,0); gr=mat('soil',(.05,.07,.022),(.09,.06,.035),.3,.95,.5); cx=lambda y:14*S((y-60)*.006); b=MB(); b.m(gr).box(-420,420,-60,760,-.6,-.02)
    seg=[y for y in range(-60,701,6)]; fz=lambda y:7.4*ease((y-46)/90.); strip=lambda x0,x1,z,m,h=0:b.m(m).loft([[(cx(y)+x0,y,z-h),(cx(y)+x1,y,z-h),(cx(y)+x1,y,z),(cx(y)+x0,y,z)] if h else [(cx(y)+x0,y,z),(cx(y)+x1,y,z)] for y in seg],close=bool(h))
    strip(-17,17,.02,rd); strip(-20,-17,.2,cc,.3); strip(17,20,.2,cc,.3); 
    fs=[y for y in range(46,701,6)]
    for x0,x1,z,m,h in ((-5,5,0,cc,0),(-4.6,4.6,.03,rd,.1),(-5.1,-4.8,.9,cc,1.),(4.8,5.1,.9,cc,1.)): b.m(m).loft([[(cx(y)+x0,y,max(-.3,fz(y)+z-(h or 1.1))),(cx(y)+x1,y,max(-.3,fz(y)+z-(h or 1.1))),(cx(y)+x1,y,fz(y)+z),(cx(y)+x0,y,fz(y)+z)] for y in fs],close=True)
    for x0 in (-4.95,4.9): b.m(cc).loft([[(cx(y)+x0,y,-.1),(cx(y)+x0,y,fz(y))] for y in fs if y<100],close=False)
    for y in range(152,700,24): b.at(cx(y),y,0); b.m(cc).box(-1.1,1.1,-.9,.9,0,5.2); b.loft([[(-1.1,-.9,4.6),(1.1,-.9,4.6),(1.1,.9,4.6),(-1.1,.9,4.6)],[(-4.2,-1,6.3),(4.2,-1,6.3),(4.2,1,6.3),(-4.2,1,6.3)]])
    for y in range(-55,420,9):
        for x in (-9.2,-13.2,9.2,13.2): b.at(cx(y)+x,y,.03); b.m(wl_).box(-.08,.08,0,3.6,0,.01)
    sd=mat('sod',(1,.6,.2),None,1,.5,0,emit=((1,.56,.2),16)); ld=mat('ledw',(1,1,1),None,1,.5,0,emit=((.8,.9,1),16)); st=mat('steelleg',(.22,.24,.26),None,2,.4,0,metal=.5)
    for i,y in enumerate(range(-32,600,22)):
        for s in (-1,1): b.at(cx(y)+s*18.4,y,.2); b.m(st,True).tube([(0,0,0),(0,0,8.8),(-s*2.2,0,9.5)],.08,5); b.m(sd).box(-s*2.2-.45,-s*2.2+.45,-.2,.2,9.36,9.46)
        b.at(cx(y)+4.95,y+8,fz(y+8)); b.m(st,True).tube([(0,0,0),(0,0,7),(-1.4,0,7.5)],.06,5); b.m(ld).box(-1.85,-1.,-.16,.16,7.38,7.46)
        if -20<y<190: 
            for s in (-1,1): lamp(cx(y)+s*16,y,9,900,(1,.58,.24),.4)
    b.at(); b.obj('road'); win=[mat(f'cw{i}',(.3,.25,.2),None,1,.4,0,emit=(c,e)) for i,(c,e) in enumerate((((1,.55,.2),1.5),((1,.75,.45),1.5),((.65,.85,1),1.3),((1,.42,.13),1.)))]; dk=mat('cdark',(.02,.025,.035),None,1,.2,0,spec=.6); wl=[mat(f'cb{i}',c,None,.3,.85,.1,moss=.12) for i,c in enumerate(((.5,.47,.42),(.34,.37,.42),(.5,.37,.31),(.42,.46,.42)))]
    fw=mat('fw',(.3,.3,.3),None,.8,.4,0,emit=((.72,.88,1),.55)); sg=[mat(f'sg{i}',c,None,1,.5,0,emit=(c,3.5)) for i,c in enumerate(((1,.12,.06),(.1,.9,.4),(.15,.45,1),(1,.6,.1)))]; b=MB()
    for s in (-1,1):
        for row in range(5):
            y=88.+row*7
            while y<640:
                w=R.uniform(11,19); fl=R.choice((3,4,5,6,7,8) if row<2 else (4,5,6,8,9,11)); d=R.uniform(12,17); h=fl*3.3; x0=cx(y)+s*(23+row*22+R.uniform(0,4)); fac=R.random()<.3; b.at(x0,y,0,0); xa,xb=(0,d) if s>0 else (-d,0); b.m(R.choice(wl)).box(xa,xb,0,w,0,h+.9); f0=xa if s>0 else xb
                for f in range(fl):
                    z=f*3.3; far=y>330
                    b.m(wl[0]).box(xa-.15,xb+.15,-.5,0,z-.12,z)
                    if fac: b.m(fw if R.random()<.88 else dk).box(f0-.05,f0+.05,.6,w-.6,z+1.1,z+2.3); b.box(xa+.6,xb-.6,-.05,0,z+1.1,z+2.3)
                    else:
                        n=int(w/(2.2 if not far else 4)); 
                        for i in range(n): b.m(R.choice(win) if R.random()<.45 else dk).box(f0-.04,f0+.04,.5+i*w/n,.5+i*w/n+1.25,z+.9,z+2.3)
                        for i in range(int(d/2.4)): b.m(R.choice(win) if R.random()<.45 else dk).box(xa+.6+i*2.4,xa+1.9+i*2.4,-.04,0,z+.9,z+2.3)
                if row==0 and R.random()<.65: b.m(R.choice(sg)).box(f0-.25,f0+.25,1,w-1,3.4,4.5)
                if R.random()<.4: b.m(wl[1],True).lathe([(1.,h),(1.,h+2.),(.2,h+2.3)],(xa+xb)/2,w*.5,10)
                if fac and R.random()<.5: b.m(cc,True).lathe([(.7,h),(.5,h+11)],(xa+xb)/2,w*.7,10)
                y+=w+R.uniform(1,5)
    b.obj('city'); CR=[car(f'car{i}',c) for i,c in enumerate(((.4,.4,.42),(.35,.02,.02),(.03,.05,.12),(.02,.02,.022),(.5,.48,.42)))]+[car('bus0',(.04,.2,.3),True),car('bus1',(.4,.03,.03),True)]; V=[]
    for lane,dr,z,sp in ((-15.2,1,.03,9),(-11.2,1,.03,12),(-7.4,1,.03,14),(7.4,-1,.03,14),(11.2,-1,.03,12),(15.2,-1,.03,9),(-2.3,1,7.45,17),(2.3,-1,7.45,17)):
        y=-45+R.uniform(0,14)
        while y<560: V.append((inst(R.choice(CR) if z<1 else R.choice(CR[:5]+CR[5:]*2),0,0,z,0),lane,dr,sp,y)); y+=R.uniform(13,34)
    T=[sal(R.uniform(15,18),f'sal{i}',15000,((.06,.115,.02),(.075,.12,.024),(.05,.095,.02))[i],.42) for i in range(3)]; z=lambda x,y:-.1
    scatter(T,210,lambda:R.choice((-1,1))*R.uniform(16,85),lambda:R.uniform(-12,82),z,(.72,1.02),.03,lambda x,y:abs(x-cx(y))<22.5); fil=lamp(-5,-12,20,5200,(.55,.65,1),3.); c=camera(28); bd=birds(14,(-6,60,27),(9,8,2.))
    def u(t):
        bd(t,(3.2,1.2,.15))
        for o,x,dr,sp,y0 in V: y=-45+(y0+45+dr*sp*t)%605; o.location.x=cx(y)+x; o.location.y=y; o.location.z=.03 if abs(x)>5 or y<46 else fz(y)+.06; o.rotation_euler.x=0 if abs(x)>5 else dr*math.atan((fz(y+1)-fz(y-1))/2); o.rotation_euler.z=(0 if dr>0 else math.pi)-math.atan(14*.006*C((y-60)*.006))
        e=t/DUR[6]; q=ease(e*1.08)*.75+min(1,e)*.25; look(c,lerp((-7,-26,4.6),(-1,22,31),q),lerp((-5,40,9.5),(1,150,13),q))
    setup(exposure=.95); return u

def build(i): lib.reset(20+i); return [s1,s2,s3,s4,s5,s6,s7][i-1]()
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
