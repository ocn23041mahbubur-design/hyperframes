"""Jashore, seven shots. Each builder returns update(t), a pure function of shot-local time."""
import sys, os, json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from jashore_assets import *
from jashore_assets import _pet,_frame
import lib
HERE=os.path.dirname(os.path.abspath(__file__))   # not H: the star imports bring in other films' folders under that name
CUTS=json.load(open(os.path.join(HERE,'../cuts.json'))); XF=.5; FPS=24
DUR=[CUTS[i+1]-CUTS[i]+XF for i in range(7)]
V=Vector

# 1 ------------------------------------------------------------ winter dawn, rows of date palms
def s1():
    world(8,20,sky=.42,sun=9.5,suncol=(1,.66,.34),fog=(.80,.62,.42),dens=.0026,low=.013,h=2.6,clouds=.25,cloudcol=(1.05,.8,.55),cloudark=(.5,.47,.48),haze=4.5)
    cx=lambda y:.9*S(y*.05); hh=lambda x,y:.12*fbm(x,y,.1)+.05*fbm(x,y,.5)+.35*math.exp(-((abs(x-cx(y))-2.3)/.9)**2)-.02
    terrain(-120,120,-14,230,.9,hh,ground_mat(grass=(.085,.12,.03),dry=(.17,.13,.05),mud=(.13,.095,.055),level=.02,band=.2))
    D=[datepalm(f'd{i}',R.uniform(4.6,7.4),i<4) for i in range(6)]; TP=[]
    for s in (-1,1):
        for k in range(26): y=5+k*5.6+R.uniform(-.8,.8); x=cx(y)+s*(3.0+R.uniform(-.2,.35)); TP.append(inst(D[(k*2+(s>0))%4],x,y,hh(x,y)-.05,R.uniform(-.7,.7),R.uniform(.85,1.12),.03))
    scatter(D,170,lambda:R.uniform(-100,100),lambda:R.uniform(24,200),hh,(.8,1.2),.04,lambda x,y:abs(x-cx(y))<10)
    b=MB(); b.m(mat('mus',(.78,.56,.02),(.66,.45,.015),20,.7,0,rand=.3,translucent=.4))   # mustard in flower
    for i in range(640): a=R.uniform(0,tau); q=.8*R.random()**.5; x,y,z=q*C(a),q*S(a),R.uniform(.5,.86); r=R.uniform(.022,.046); e=R.uniform(0,tau); b.add([(x+r*C(e+k*tau/4),y+r*S(e+k*tau/4),z+R.uniform(-.012,.012)) for k in range(4)],[(0,1,2,3)])
    b.m(mat('muss',(.09,.16,.04),(.05,.1,.025),5,.6,0,rand=.3,translucent=.3))
    for i in range(130): a=R.uniform(0,tau); q=.8*R.random()**.5; x,y=q*C(a),q*S(a); h=R.uniform(.35,.75); dx,dy=R.gauss(0,.06),R.gauss(0,.06); b.add([(x-.012,y,0),(x+.012,y,0),(x+dx,y+dy,h)],[(0,1,2)]); b.add([(x,y,h*.3),(x+dx+.07,y+.03,h*.5),(x+dx*2+.1,y+dy,h*.42)],[(0,1,2)])
    M=b.obj('mustard',False); scatter([M],2600,lambda:R.choice((-1,1))*(4.3+46*R.random()**1.4),lambda:R.uniform(-2,95),hh,(.8,1.2),.04)
    G=[grass(f'g{i}',60,.32,.4,(.1,.15,.035)) for i in range(3)]; scatter(G,1700,lambda:R.choice((-1,1))*R.uniform(1.25,4.2),lambda:R.uniform(-4,60),lambda x,y:hh(x+cx(y),y),(.5,1.2),.05)
    T=[tree(R.uniform(8,11),5,9000,f't{i}',(.05,.08,.02)) for i in range(2)]; scatter(T,110,lambda:R.uniform(-130,130),lambda:R.uniform(150,225),hh,(1,1.5))
    P=people(); wl=[]; bm=mat('bamboo',(.3,.22,.1),(.2,.13,.06),3.,.6,.2)
    def yoke(b):
        b.m(bm,True).tube([(.2,y,1.5-.1*(y/1.1)**2) for y in (i/5*1.1-1.1 for i in range(11))],.02,6)
        for y in (-1.02,1.02):
            for dx in (-.16,.16): thile(b,.2+dx,y,.62,1.05); b.m(mat('rope'),True).tube([(.2+dx,y,.96),(.2,y,1.4)],.007,4)
    ca=arms(P['man4'],'yoke',((-.26,.03,1.15),(-.22,.12,.92)),((.36,.16,1.28),(.22,.3,1.47)),yoke,lib._M['c%s'%((.33,.24,.13),)])
    for o,x,y,r,v in ((ca,-.35,17.5,math.pi+.03,.75),(P['sari5'],.5,33,math.pi,.6),(P['man2'],.1,46,.05,.6)): wl.append((inst(o,cx(y)+x,y,hh(cx(y)+x,y)+.02,r),r,v))
    # the gachhi: roped to the trunk, reaching for the pot
    tp=TP[28]; tp.location.x=cx(tp.location.y)+3.05; tp.rotation_euler=(0,0,.35); q=tp.matrix_basis.copy(); n=q@V(tp.data and D[1]['notch'])
    ga=arms(P['man3'],'gachhi',((-.24,.3,1.5),(-.1,.55,1.72)),((.24,.3,1.32),(.12,.55,1.42)),lambda b:b.m(mat('rope'),True).tube([(.2*C(a)*1.15,.28+.42*S(a),1.02+.07*S(a)) for a in (tau*i/20 for i in range(21))],.018,6),lib._M['c%s'%((.12,.2,.3),)]); a=2.2; g=inst(ga,n.x-.62*S(a)*-1,n.y-.62*C(a),n.z-1.72,a,1.); g.rotation_euler=(.13,0,a)
    g.location=n+V((S(a)*.6,-C(a)*.6,-1.68)); wk=walkers(wl); bd=birds(14,(-6,75,15),(12,14,3)); c=camera(29)
    def u(t):
        wk(t); bd(t,(2.6,-.6,.1)); e=t/DUR[0]; q=ease(e)*.5+e*.5; look(c,lerp((-1.5,-5.5,1.35),(.3,2.6,3.5),q),lerp((.7,14,2.9),(.3,30,3.1),q))
    setup(exposure=.05); return u

# 2 ------------------------------------------------------------ boiling the sap down
def s2():
    world(20,-58,sky=.42,sun=10,suncol=(1,.74,.44),fog=(.72,.62,.46),dens=.003,low=.007,h=4,clouds=.25,cloudcol=(1.04,.92,.76),cloudark=(.5,.5,.52))
    hh=lambda x,y:.05*fbm(x,y,.3)+.02*fbm(x,y,1.4)+(.25*fbm(x,y,.08) if y>14 else 0); terrain(-60,60,-8,120,.5,hh,mat('yard',(.24,.17,.105),(.16,.11,.07),.9,.95,.5,spec=.1))
    P=people(); D=[datepalm(f'd{i}',R.uniform(5,7),True) for i in range(4)]; scatter(D,44,lambda:R.uniform(-45,45),lambda:R.uniform(17,75),hh,(.85,1.15),.04); inst(D[0],-6.4,10.5,0,.2); inst(D[1],7.6,12.5,0,-.3)
    T=[tree(9,5,14000,f't{i}',(.05,.085,.02)) for i in range(2)]; scatter(T,55,lambda:R.uniform(-55,55),lambda:R.uniform(42,110),hh,(.9,1.4)); bn=banana(); scatter([bn],9,lambda:R.uniform(9,16),lambda:R.uniform(11,18),hh,(.9,1.4)); hu=hut('hut'); inst(hu,-10.,17.5,.1,.35,1.); inst(hu,11.5,24,.1,-.3,1.)
    G=[grass(f'g{i}',50,.25,.4,(.1,.15,.035)) for i in range(3)]; scatter(G,1500,lambda:R.uniform(-28,28),lambda:R.uniform(10.5,45),hh,(.5,1.3),.05)
    # long earthen stove with a flat tin pan of sap
    X,Y=.3,5.2; mud=mat('stove',(.3,.2,.125),(.19,.125,.08),2.2,.95,.8); b=MB(); b.m(mud,True); rr=lambda w,d,z,k=28:[(X+w*(abs(C(a))**.45)*math.copysign(1,C(a)),Y+d*(abs(S(a))**.45)*math.copysign(1,S(a)),z) for a in (tau*i/k for i in range(k))]
    b.loft([rr(1.75,.98,-.1),rr(1.72,.95,.2),rr(1.62,.86,.5),rr(1.55,.8,.54)]); em=mat('ember',(.3,.05,.01),None,5,.9,.5,emit=((1,.16,.015),1.5)); dk=mat('soot',(.012,.01,.008),None,1,.95,0)
    for x in (-.85,.05,.95): b.m(dk,True).loft([[(X+x+.27*C(a),Y-.965-.0*q,.23+.2*S(a)) for a in (tau*i/16 for i in range(16))] for q in (0,1)]); b.m(em,True).loft([[(X+x+r*C(a),Y-.972,.15+r*.45*S(a)) for a in (tau*i/14 for i in range(14))] for r in (.2,.02)])
    tin=mat('tin',(.4,.38,.35),(.14,.12,.1),4,.35,.2,metal=.75); b.m(tin); w,d=1.42,.7
    for k in ((-w,w,-d,-d+.025),(-w,w,d-.025,d),(-w,-w+.025,-d,d),(w-.025,w,-d,d)): b.box(X+k[0],X+k[1],Y+k[2],Y+k[3],.5,.78)
    b.m(mat('bamboo',(.3,.22,.1),(.2,.13,.06),3.,.6,.2),True)
    for i in range(34): a=R.uniform(-.5,.5); x=X+R.uniform(1.5,3.2); y=Y-1.6-R.random()*.8; z=.04+.045*(i//8); b.tube([(x-.6*C(a),y-.6*S(a),z),(x+.6*C(a),y+.6*S(a),z+R.uniform(-.02,.03))],R.uniform(.018,.035),6)
    b.obj('stove'); sp=bpy.data.materials.new('sap'); sp.use_nodes=True; q=N(sp.node_tree); uv=q('ShaderNodeTexCoord').outputs['Object']; of=q('ShaderNodeVectorMath',{0:uv,1:(0,0,0)},operation='ADD'); of.name='of'; vo=q('ShaderNodeTexVoronoi',{'Vector':of.outputs[0],'Scale':34.}).outputs[0]; ns=q.noise(of.outputs[0],2.6,5,.6); fo=q.math('MULTIPLY',q.ramp(ns,[(.5,0.),(.62,1.)]),q.ramp(vo,[(.05,1.),(.6,.55)]))
    finish(q,q('ShaderNodeBsdfPrincipled',{'Base Color':q.mix(fo,(.20,.062,.008),(.62,.36,.13)),'Roughness':.16,'Specular IOR Level':.6,'Normal':q('ShaderNodeBump',{'Height':q.math('ADD',q.math('MULTIPLY',vo,-.35),ns),'Strength':.45,'Distance':.02}).outputs[0]}).outputs[0]); b=MB().m(sp,True); b.add([(X-w,Y-d,.7),(X+w,Y-d,.7),(X+w,Y+d,.7),(X-w,Y+d,.7)],[(0,1,2,3)]); b.obj('sap')
    fi=[lamp(X+x,Y-1.35,.3,0,(1,.42,.12),.12) for x in (-.85,.05,.95)]
    # platform with patali slabs on banana leaf, and the morning's pots
    b=MB(); bm=mat('bamboo'); z0=.62
    for i in range(17): b.m(bm,True).tube([(-1.5,1.55+i*.066,z0),(1.55,1.55+i*.066,z0+R.uniform(-.005,.005))],.033,7)
    for x in (-1.3,1.35):
        for y in (1.6,2.55): b.tube([(x,y,-.1),(x,y,z0)],.045,7)
    lf=mat('bleaf',(.075,.16,.035),(.045,.1,.02),2,.4,.3,streak=(1.5,26,1),translucent=.3)
    for x,y,r in ((-.75,1.95,.12),(.05,2.0,-.1),(.72,1.9,.2)): b.at(x,y,z0+.036,r); b.m(lf,True).loft([[(u*.5,v*.3*(1-abs(u)**4*.6),.012*S(u*5+v*3)+.012*v*v) for v in (-1,-.5,0,.5,1)] for u in (i/6-1 for i in range(13))],close=False)
    b.at(); pg=mat('patali',(.135,.042,.010),(.07,.02,.005),9,.42,.4,spec=.45)
    def slab(x,y,z,r,h=.05): b.m(pg,True).lathe([(r*.0+.001,z),(r*.93,z),(r,z+.012),(r*.98,z+h-.012),(r*.9,z+h),(r*.5,z+h+.004),(.001,z+h+.002)],x,y,26)
    for x,y,k in ((-1.02,1.86,3),(-.72,2.02,2),(-.46,1.83,3),(-.12,2.05,2),(.17,1.86,3),(.43,2.1,1),(.62,1.8,2),(.95,1.95,3)):
        for i in range(k): slab(x+R.gauss(0,.012),y+R.gauss(0,.012),z0+.055+i*.055,.125+R.uniform(-.008,.008))
    b.obj('patali'); b=MB(); [thile(b,-1.15+i*.36,2.42+.03*S(i*3),z0+.03,.92) for i in range(7)]
    for x,y in ((-2.3,3.9),(-2.7,4.3),(-2.25,4.5),(-2.75,3.75),(-3.1,4.0),(-2.5,4.05),(2.75,4.9),(3.1,5.2),(2.8,5.5)): thile(b,x,y,.0,1.05)
    b.obj('pots'); gc=mat('gamcha',(.5,.05,.04),(.35,.03,.03),6,.9,.4); ladle=lambda b:(b.m(gc,True).loft([ring(0,-.02,z_,rx,ry_,18) for z_,rx,ry_ in ((1.7,.099,.112),(1.725,.118,.13),(1.76,.118,.128),(1.785,.1,.11),(1.8,.07,.08),(1.806,.01,.01))]),b.tube([(-.13,-.1,1.42),(-.12,.11,1.36),(-.13,.13,1.05)],[.05,.045,.05],8),b.m(bm,True).tube([(-.1,.12,1.28),(-.02,.5,1.02),(.1,1.12,.7)],.017,6))
    st=arms(P['man4'],'stir',((-.33,.1,1.2),(-.1,.14,1.27)),((.3,.2,1.16),(-.02,.46,1.05)),ladle,lib._M['c%s'%((.33,.24,.13),)]); so=inst(st,1.05,6.95,.0,math.pi-.12); inst(P['sit2'],-1.75,4.25,.0,-.85); wm=inst(P['sari3'],-2.6,6.6,0,-2.1); inst(P['sit3'],3.3,4.3,0,1.0); kd=[inst(P['man3'],-3.6,7.4,0,-2.2,.62),inst(P['sari2'],3.1,8.1,0,2.4,.66)]
    wk=walkers([(inst(P['man2'],-6,14,.05,-1.4),-1.4,.6)]); sm=steam(30); s2_=steam(9,(.5,.46,.42),.4); bd=birds(7,(-10,60,14),(8,8,2)); c=camera(33)
    def u(t):
        of.inputs[1].default_value=(.1*S(t*1.3),.08*S(t*1.7+1),t*.75); wk(t); bd(t,(2.4,.4,.1)); ph=t*2.0; so.location=(1.0+.28*S(ph),6.95,.0); so.rotation_euler=(.05,.02*S(ph),math.pi-.12+.16*C(ph))
        for i,l in enumerate(fi): l.data.energy=9*(.8+.13*S(t*(11+i))+.09*S(t*17.3+i*2))
        e=t/DUR[1]; q=ease(e)*.6+e*.4; look(c,lerp((-1.05,-.05,1.28),(.75,1.0,2.25),q),lerp((-.05,3.1,.7),(.35,5.6,.75),q)); sm(t,lambda j:(X+j.uniform(-1.3,.35),Y+j.uniform(-.5,.4),.78),c,3.6,.62,(-.3,.12),.2,.22,1.5); s2_(t,lambda j:(X+1.6,Y+.2,.5),c,5,.7,(.3,.15),.15,.35,.4)
    setup(exposure=.0); bpy.context.scene.cycles.transparent_max_bounces=40; return u

# 3 ------------------------------------------------------------ Sagardari, the Kapotaksha
def s3():
    world(26,-60,sky=.44,sun=9.5,suncol=(1,.82,.58),fog=(.62,.64,.56),dens=.0014,low=.0018,h=7,clouds=.4,cloudcol=(1.08,1.,.9),cloudark=(.52,.56,.62))
    hh=lambda x,y:max(-1.5,min((y-27-1.8*fbm(x,y,.05))*.32,2.1+.18*fbm(x,y,.08))) if y>10 else max(-1.5,min((1.5-y+1.*fbm(x,y,.1))*.3,1.))
    terrain(-140,140,-14,180,1.1,hh,ground_mat(grass=(.085,.14,.03),dry=(.13,.15,.045),level=.75)); _,w=water(col=(.05,.062,.034),chop=.16,wscale=.8)
    yw=mat('dutt',(.70,.52,.24),(.56,.39,.17),.6,.85,.15,moss=.28); tr=mat('dtrim',(.80,.77,.69),(.66,.62,.54),.8,.8,.1,moss=.25); hs=colonial('duttbari',yw,tr,9,2.9,2,3.9,10,portico=True,pedi=True,louv=(.12,.05,.03)); hs.location=(5,55,2.05)
    gm=mat('ghatm',(.52,.42,.34),(.36,.28,.22),1.2,.8,.4,moss=.5); b=MB(); b.at(3,33.4,2.05); ghat(b,gm,7,12,.27,.62); b.at()
    for s in (-1,1): b.m(gm).box(3+s*3.8-.3,3+s*3.8+.3,30.5,34,1,2.6); b.box(3+s*3.8-.4,3+s*3.8+.4,30.4,34.1,2.6,2.72); b.lathe([(.32,2.72),(.36,2.9),(.2,3.),(.28,3.3),(.05,3.55)],3+s*3.8,31,14)
    b.m(mat('path',(.42,.24,.15),(.3,.16,.1),1.,.9,.3,brick=.4)).box(1.4,4.6,34,51,1.9,2.22); b.obj('ghat')
    F,T=flora(); bad=lambda x,y:hh(x,y)<1.3 or (-13<x<23 and 26<y<72) ; scatter(T,120,lambda:R.uniform(-110,110),lambda:R.uniform(31,150),hh,(.85,1.35),.04,bad); scatter(F,46,lambda:R.uniform(-90,90),lambda:R.uniform(30,110),hh,(.8,1.15),.04,bad); scatter(br.BU,150,lambda:R.uniform(-100,100),lambda:R.uniform(27,60),hh,(.4,1.),.05,lambda x,y:hh(x,y)<.8 or -10<x<20)
    inst(T[0],-9.5,39,2,1.,1.15); inst(T[1],18.5,41,2,2.,1.1); inst(F[0],-4.5,36.5,2,.5,.85); inst(F[2],12.4,37,2,3.6,.9)
    G=[grass(f'g{i}',60,.55,.4,(.1,.16,.035)) for i in range(3)]; scatter(G,1500,lambda:R.uniform(-45,45),lambda:R.uniform(26.5,33),hh,(.5,1.3),.05,lambda x,y:hh(x,y)<.02 or -1<x<7); scatter(G,500,lambda:R.uniform(-12,12),lambda:R.uniform(-3,2.6),hh,(.5,1.1),.05,lambda x,y:hh(x,y)<.02 or abs(x+.5)<2.5); LL=[lily(f'l{i}',i<3) for i in range(5)]; scatter(LL,44,lambda:R.uniform(-15,15),lambda:R.uniform(4,10.5),lambda x,y:.05,(.8,1.15),0,lambda x,y:abs(x+.8)<2.2)
    fl=[rosebush('rb0',(.5,.02,.03)),gerbera('gb0',(.75,.35,.03))]
    for i in range(60): s=(-1,1)[i%2]; inst(fl[i%2],3+s*2.1,34.6+i*.27,2.1,None,1.1)
    P=people(); N1=nouka('N1',9,1.95); N2=nouka('N2',10,2.1,sail=(.5,.2,.08)); A=place(N1,-7.5,17.5,-math.pi/2+.12); rider(P['sit2'],A,.1,1.8,.45,1.4); pl=person('pole',(.6,.55,.45),(.1,.14,.28),pole=True,bare=True); rider(pl,A,-.1,-3.4,.55,.1); B=place(N2,34,23,1.35); wl=[]
    for k,x,y,z,r,v in (('man2',2.4,41,2.24,0,.55),('sari',3.3,41.6,2.24,0,.55),('sari3',3.8,46,2.24,math.pi,.5),('man',2.3,47,2.24,math.pi,.5),('man3',4.9,33.7,2.05,math.pi+.4,0),('sari2',1.2,33.6,2.05,math.pi-.3,0),('man4',9,38.5,2.1,1.2,0)): wl.append((inst(P[k],x,y,z,r),r,v))
    inst(P['sit3'],4.6,32.1,1.27,math.pi); wk=walkers(wl); bd=birds(9,(-12,70,20),(9,9,3)); c=camera(31); x0=A.location.x
    def u(t):
        w(t*.7); A.location.x=x0+.7*t; bobber(A,t,.03); B.location.x=34-.5*t; bobber(B,t,.03,2); wk(t); bd(t,(2.8,-.5,.05)); e=t/DUR[2]; q=ease(e)*.5+e*.5; look(c,lerp((-5.6,.2,1.9),(-1.2,9.5,4.3),q),lerp((2.2,40,4.6),(3.7,52,6.),q))
    setup(exposure=-.1); return u

# 4 ------------------------------------------------------------ Jessore Road, 1971
def s4():
    world(38,150,sky=.24,sun=.9,suncol=(.8,.88,1),fog=(.34,.375,.375),dens=.0075,low=.004,h=8,clouds=1.2,cloudcol=(.5,.53,.55),cloudark=(.2,.22,.245),tint=((.3,.33,.35),.75),haze=3,soft=25)
    hh=lambda x,y:.1*fbm(x,y,.2)+.03*fbm(x,y,.9)-.07*math.exp(-((abs(x)-.95)/.32)**2)-(.55*math.exp(-((abs(x)-9.5)/1.8)**2))+.08*(abs(x)<3)
    rd=bpy.data.materials.new('mudroad'); rd.use_nodes=True; n=N(rd.node_tree); ps=n('ShaderNodeNewGeometry').outputs['Position']; X=n('ShaderNodeSeparateXYZ',{0:ps}).outputs; ns=n.noise(ps,.55,6,.6); f=n.noise(ps,7,5,.7); ro=n.ramp(n.math('ADD',n.math('ABSOLUTE',X[0]),n.math('MULTIPLY',ns,2.2)),[(.0,0.),(1.,1.)]); k=n.ramp(n.math('DIVIDE',n.math('ADD',n.math('ABSOLUTE',X[0]),n.math('MULTIPLY',ns,2.4)),10.),[(.42,0.),(.56,1.)]); pu=n.math('MULTIPLY',n.ramp(ns,[(.44,1.),(.52,0.)]),n.math('SUBTRACT',1.,k)); col=n.mix(n.ramp(f,[(.3,0.),(.7,1.)]),(.145,.105,.07),(.085,.06,.042)); gr=n.mix(n.ramp(f,[(.3,0.),(.7,1.)]),(.055,.085,.024),(.03,.045,.015)); col=n.mix(k,col,gr); col=n.mix(pu,col,(.05,.04,.03))
    finish(n,n('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':n.math('SUBTRACT',.62,n.math('MULTIPLY',pu,.56)),'Specular IOR Level':.5,'Normal':n('ShaderNodeBump',{'Height':f,'Strength':n.math('SUBTRACT',.6,n.math('MULTIPLY',pu,.57)),'Distance':.08}).outputs[0]}).outputs[0]); terrain(-70,70,-12,190,.6,hh,rd)
    RT=[raintree(f'rt{i}',R.uniform(16,19)) for i in range(3)]
    for s in (-1,1):
        for k in range(12): inst(RT[(k+(s>0))%3],s*R.uniform(6.2,7.),6.5+k*13+(6 if s>0 else 0)+R.uniform(-1,1),-.1,R.uniform(0,tau),R.uniform(.92,1.1))
    F,T=flora(); scatter(T,70,lambda:R.choice((-1,1))*R.uniform(26,65),lambda:R.uniform(30,170),hh,(.8,1.2)); G=[grass(f'g{i}',60,.42,.4,(.075,.125,.03)) for i in range(3)]; scatter(G,2800,lambda:R.choice((-1,1))*R.uniform(3.4,15),lambda:R.uniform(-3,55),hh,(.5,1.3),.05); scatter(br.BU,60,lambda:R.choice((-1,1))*R.uniform(9,24),lambda:R.uniform(12,90),hh,(.4,1.))
    P=people(); cl=((.42,.37,.28),(.3,.12,.1),(.16,.2,.26),(.4,.3,.14),(.25,.27,.2)); q=[]
    for i,k in enumerate(('man','sari','sari5','man4','sari3','man3','sari4','man2')): s=1 if i%2 else -1; up=((s*.33,.03,1.6),(s*.2,.04,1.93)); dn=((-s*.26,.0,1.15),(-s*.23,.12,.93)); q.append(arms(P[k],f'ld{i}',up if s<0 else dn,up if s>0 else dn,(lambda c_:lambda b:bundle(b,c_,2.0,R.uniform(.2,.27)))(cl[i%5]),lib._M['c%s'%(tuple(P[k]['shirt']),)]))
    old=arms(P['man2'],'old',((-.3,.12,1.15),(-.2,.38,1.08)),((.27,0,1.13),(.24,.1,.92)),lambda b:b.m(mat('bamboo',(.3,.22,.1),(.2,.13,.06),3.,.6,.2),True).tube([(-.2,.4,1.2),(-.22,.42,0)],.018,6)); hold=arms(P['sari2'],'hold',((-.3,.12,1.12),(.05,.27,1.1)),((.3,.14,1.16),(-.02,.27,1.22)),lambda b:(b.m(mat('bn%s'%(cl[0],),cl[0],tuple(x*.6 for x in cl[0]),5,.95,.6),True),b.tube([(-.2,.24,1.14),(0,.27,1.2),(.17,.24,1.27)],[.07,.1,.08],10),b.m(lib._M['hair'],True),ball(b,.2,.23,1.36,.065,.07,.075)))
    A=[]; wl=[]; y=9.
    while y<78:
        for x in (-1.9,-.95,0,.95,1.9):
            if R.random()<.22 or (y<13 and x<-.6): continue
            z=R.random(); o=R.choice(q) if z<.55 else hold if z<.68 else old if z<.78 else R.choice((P['man'],P['sari'],P['sari5'],P['man4'])); xx=x+R.uniform(-.28,.28); yy=y+R.uniform(-.6,.6); v=R.uniform(.62,.8); r=math.pi+R.uniform(-.06,.06); wl.append((inst(o,xx,yy,hh(xx,yy)+.03,r,R.uniform(.93,1.03)),r,v))
            if R.random()<.27: xx+=.42; wl.append((inst(R.choice((P['man3'],P['sari4'],P['man'],P['sari3'])),xx,yy+.1,hh(xx,yy)+.03,r,R.uniform(.55,.7)),r,v))
        y+=R.uniform(1.4,2.1)
    # ox cart in the column
    def cart():
        wd=mat('cartw',(.2,.13,.075),(.11,.07,.04),2,.85,.6,streak=(8,.6,8)); b=MB().m(wd); b.box(-.7,.7,-1.4,1.3,.85,.93)
        for s in (-1,1):
            b.m(wd,True).tube([(s*.86,.75*C(a),.75+.75*S(a)) for a in (tau*i/24 for i in range(25))],.055,6); [b.tube([(s*.86,0,.75),(s*.86,.72*C(a),.75+.72*S(a))],.026,5) for a in (tau*i/10 for i in range(10))]; b.tube([(s*.55,-1.4,.9),(s*.2,3.1,1.1)],.05,6)
        b.tube([(-.9,0,.75),(.9,0,.75)],.06,6); b.tube([(-.95,3.05,1.18),(.95,3.05,1.18)],.05,6); b.m(mat('mattc',(.36,.27,.14),(.24,.17,.08),6,.95,.8,streak=(3,22,3)),True).loft([[(.78*C(a),y_,.95+1.05*S(a)) for a in (math.pi*i/14 for i in range(15))] for y_ in (-1.35,-.7,0,.7,1.1)],close=False)
        for x,y_,z,r in ((-.3,1.0,1.05,.24),(.3,.95,1.02,.2)): b.m(mat('bn%s'%(cl[3],),cl[3],tuple(q_*.6 for q_ in cl[3]),5,.95,.6),True); ball(b,x,y_,z,r,r,r)
        return b.obj('cart',False)
    ct=inst(cart(),1.35,0,0,math.pi); bz=[buffalo(f'bz{i}',False,S(tau*i/10)) for i in range(10)]; hdm=lib._M['hide']; ox=[inst(bz[0],0,0,0,math.pi,.92) for _ in range(2)]; inst(P['sit'],0,0,0,0).parent=ct; ct.children[0].location=(0,1.25,.95); CY=17.5
    gone=[k for k in wl if k[0].location.x>.12 and k[0].location.y<CY+3.2]; wl=[k for k in wl if k not in gone]   # room for the cart
    for k in gone: bpy.data.objects.remove(k[0])
    rm=bpy.data.materials.new('rain'); rm.use_nodes=True; g=N(rm.node_tree); finish(g,g('ShaderNodeAddShader',{0:g('ShaderNodeBsdfTransparent').outputs[0],1:g('ShaderNodeEmission',{0:(.7,.76,.8,1),1:.09}).outputs[0]}).outputs[0],False); RB=[]
    for k_ in range(4):
        b=MB().m(rm)
        for i in range(330): x,y,z=R.uniform(-8,8),R.uniform(2.5,18),R.uniform(-6,6); l=R.uniform(.35,.75); h=.0028*y/4; b.add([(x,y,z),(x+h,y,z),(x-l*.1+h,y,z+l),(x-l*.1,y,z+l)],[(0,1,2,3)])
        r_=b.obj('rain'); r_.visible_shadow=False; r_.visible_diffuse=False; r_.visible_glossy=False; RB.append(r_)
    wk=walkers(wl); c=camera(32)
    def u(t):
        wk(t); y=CY-.68*t; ct.location=(1.35,y,.05)
        for i,o in enumerate(ox): o.data=bz[int((t/1.5+i*.37)*10)%10].data; o.location=(1.35+(-.55,.55)[i],y-3.6,.02)
        e=t/DUR[3]; q=ease(e)*.5+e*.5; look(c,lerp((-3.7,-1.2,1.3),(-3.0,.6,3.0),q),lerp((.5,17,2.5),(.35,22,2.6),q))
        for k_,r_ in enumerate(RB): v=((t*11+k_*3)%12)-6; r_.location=c.location+V((.1*v,0,-v))
    setup(exposure=.95); bpy.context.scene.cycles.transparent_max_bounces=14; return u

# 5 ------------------------------------------------------------ 6 December 1971
def collectorate(floors,lit=None):
    """free interpretation of the long red Collectorate with its many doors: one storey in 1971, two today"""
    br=mat('colred',(.40,.12,.065),(.29,.082,.045),.7,.85,.25,brick=.3,moss=.2); tr=mat('coltrim',(.74,.69,.58),(.6,.55,.45),.8,.8,.1,moss=.25); return colonial('collectorate',br,tr,19,2.9,floors,4.4,12,lit,portico=True,pedi=True,louv=(.045,.13,.085))
def s5():
    sun,bg,off=world(27,-48,sky=.46,sun=10,suncol=(1,.83,.58),fog=(.62,.66,.68),dens=.0013,low=.0016,h=8,clouds=.42,cloudcol=(1.1,1.03,.94),cloudark=(.52,.58,.66))
    hh=lambda x,y:.06*fbm(x,y,.1); terrain(-150,150,-20,170,1.5,hh,ground_mat(grass=(.085,.14,.03),dry=(.17,.15,.06),mud=(.2,.14,.09),level=.0,band=.25)); collectorate(1).location=(0,46,.05); pa=mat('path',(.42,.24,.15),(.3,.16,.1),1.,.9,.3,brick=.4); b=MB(); b.m(pa).box(-3,3,-10,41,-.1,.1); cm=mat('pcement',(.55,.52,.46),(.42,.4,.35),1.,.8,.3,moss=.4); b.m(cm)
    for k,wd in enumerate((2.4,1.8,1.2)): b.box(-wd,wd,25-wd,25+wd,0,.35*(k+1))
    b.obj('base'); st=mat('polew',(.6,.6,.58),None,2,.4,0); b=MB(); b.m(st,True).lathe([(.085,1.),(.05,13.2),(.13,13.28),(.12,13.42),(.02,13.5)],0,25,12); b.obj('pole')
    F,T=flora(); z=hh; scatter(T,75,lambda:R.uniform(-120,120),lambda:R.uniform(66,130),z,(1.,1.5)); scatter(T,16,lambda:R.choice((-1,1))*R.uniform(33,70),lambda:R.uniform(26,60),z,(.9,1.2)); scatter(F,16,lambda:R.choice((-1,1))*R.uniform(31,75),lambda:R.uniform(30,60),z,(.8,1.1)); G=[grass(f'g{i}',50,.2,.4,(.1,.16,.035)) for i in range(3)]; scatter(G,1500,lambda:R.choice((-1,1))*R.uniform(3.3,28),lambda:R.uniform(-2,40),hh,(.5,1.2),.05)
    P=people(); W=[]; ks=['man','man2','man3','man4','sari','sari2','sari3','man','man3']; ch=[cheer(P,k,i) for i,k in enumerate(ks)]; dw=mat('gunw',(.13,.065,.03),None,3,.5,.2); dm=mat('gunm',(.03,.03,.033),None,3,.4,0,metal=.6)
    def rifle(b): b.m(dw).add([(.24,.1,1.62),(.28,.1,1.62),(.29,.12,1.98),(.25,.12,1.98),(.24,.16,1.62),(.28,.16,1.62),(.29,.16,1.98),(.25,.16,1.98)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); b.m(dm,True).tube([(.265,.13,1.9),(.31,.16,2.75)],.014,6)
    fr=[arms(P[k],f'fr{i}',((-.27,0,1.15),(-.23,.1,.92)),((.31,.06,1.6),(.27,.13,1.93)),rifle,lib._M['c%s'%(tuple(P[k]['shirt']),)]) for i,k in enumerate(('man3','man4','man'))]; hf=[]; H_=[]
    for i in range(105):
        a=R.uniform(-1.15,1.15); q=R.uniform(4.2,14.5); x,y=q*S(a)*1.15,25-q*C(a)
        if abs(x)<.75 and y<14: x+=1.3*math.copysign(1,x)
        o=inst(R.choice(ch) if i%4 else R.choice(fr) if i%8 else P[R.choice(ks)],x,y,.08,math.atan2(x,25-y)+R.uniform(-.2,.2),R.uniform(.93,1.05)); H_.append((o,R.uniform(0,6),R.uniform(4,6.5),o.rotation_euler.z))
    for i in range(26): x=R.choice((-1,1))*R.uniform(5,20); y=R.uniform(33,40); inst(P[R.choice(ks)],x,y,.08,math.pi+R.uniform(-.6,.6))
    for i,(x,y) in enumerate(((-3.4,13.2),(2.4,12.2),(5.2,15.6),(-6.6,16.5),(-1.6,15.4),(7.8,18.8),(-9.6,19.6),(3.6,18.2))): o,wv=flag71(1.15,70); s=MB().m(mat('bamboo',(.3,.22,.1),(.2,.13,.06),3.,.6,.2),True); s.tube([(0,0,-1.3),(0,0,.75)],.014,5); s=s.obj('st'); s.location=(x,y,2.5); o.parent=s; o.location=(.01,0,.05); hf.append((wv,s,i))
    big,bw=flag71(4.4,260); wk=walkers([(inst(ch[0],-1.0,7.5,.12,0),0,.8),(inst(fr[1],.9,8.4,.12,0),0,.8)]); lib._M['bird']=mat('dove',(.8,.8,.78),(.6,.6,.6),3,.7,0); bd=birds(18,(10,48,15),(10,7,3)); c=camera(29)
    def u(t):
        bw(t); k=ease(t/4.3); big.location=(.09,25,2.3+k*8.1)
        for wv,s,i in hf: wv(t*1.15,i); s.rotation_euler=(.1*S(t*2.1+i),.17*S(t*2.5+i*2),0)
        for o,ph,f,r in H_: j=max(0,S(t*f+ph)); o.location.z=.08+.09*j; o.rotation_euler=(.03*S(t*f+ph),.03*S(t*f*.5+ph),r)
        wk(t); bd(t,(-3.2,-1.2,.5)); e=t/DUR[4]; q=ease(e)*.6+e*.4; look(c,lerp((-4.8,2.2,1.75),(3.0,5.6,4.6),q),lerp((0,27,4.6),(.9,28,7.2),q))
    setup(exposure=-.05); return u

# 6 ------------------------------------------------------------ Gadkhali flower fields
def s6():
    world(24,-68,sky=.44,sun=9.5,suncol=(1,.82,.56),fog=(.70,.68,.58),dens=.0014,low=.0026,h=4,clouds=.32,cloudcol=(1.08,1.,.9),cloudark=(.54,.58,.64))
    bw=1.35; hh=lambda x,y:.02*fbm(x,y,.6)+(.14*(max(0,C(tau*(x/bw)))**.5) if -4<y<70 else 0); terrain(-26,26,-6,72,.16,hh,mat('bedsoil',(.19,.125,.075),(.12,.078,.047),1.6,.95,.8,spec=.1)); terrain(-160,160,-20,260,4,lambda x,y:-.12,ground_mat('far',grass=(.09,.15,.035),level=-.6))
    K=dict(gr=[gerbera(f'gr{i}',(.62,.02,.025)) for i in range(3)],gy=[gerbera(f'gy{i}',(.8,.46,.02)) for i in range(3)],gp=[gerbera(f'gp{i}',(.75,.16,.3)) for i in range(3)],rr=[rosebush(f'rr{i}',(.45,.008,.02)) for i in range(3)],lp=[gladiolus(f'lp{i}',(.78,.22,.36)) for i in range(3)],lw=[gladiolus(f'lw{i}',(.82,.8,.72)) for i in range(2)],lv=[gladiolus(f'lv{i}',(.36,.1,.5)) for i in range(2)],lo=[gladiolus(f'lo{i}',(.82,.27,.05)) for i in range(2)])
    row={-3:'rr',-2:'gy',-1:'gr',0:'gp',1:'gy',2:'gr',3:'rr',4:'rr',5:'lp',6:'lp',7:'lw',8:'lw',9:'lv',10:'lv',11:'lo',-4:'rr',-5:'lw',-6:'lp',-7:'lp',-8:'lo',-9:'lo',-10:'lv',-11:'lw'}; rows=['rr','lp','gy','lw','gr','lv','lo','gp']
    for i in range(-17,18):
        k=row.get(i,rows[i%8]); y=-3.2
        while y<68:
            for dx in (-.24,.24): inst(R.choice(K[k]),i*bw+dx+R.gauss(0,.03),y+R.uniform(-.08,.08),.12,None,R.uniform(.88,1.12),.03)
            y+=.47 if y<30 else .62
    F,T=flora(); scatter(T,90,lambda:R.uniform(-110,110),lambda:R.uniform(88,150),lambda x,y:-.1,(.9,1.4)); D=[datepalm(f'd{i}',R.uniform(5,7),False) for i in range(2)]; scatter(D+F,34,lambda:R.uniform(-80,80),lambda:R.uniform(76,100),lambda x,y:-.1,(.8,1.1)); hu=hut('hut'); [inst(hu,x,y,0,r) for x,y,r in ((-34,80,.3),(19,84,-.2),(42,82,.4))]
    ps=mat('poly',(.72,.75,.76),(.62,.66,.68),3,.35,.15,spec=.5); b=MB()   # poly sheds
    for x0 in (-26,-18.5,8.5,16): b.m(ps,True).loft([[(x0+3.6+3.6*C(a),y,.9+2.3*S(a)) for a in (math.pi*i/14 for i in range(15))] for y in (71.5,79)],close=False); b.m(mat('steelleg',(.22,.24,.26),None,2,.4,0,metal=.5),True); [b.tube([(x0+x,71.5,-.1),(x0+x,71.5,.95)],.05,5) for x in (0,7.2)]
    b.obj('sheds'); P=people()
    def sheaf(c1,c2,at=(.02,.3,1.18)):
        def f(b):
            lf=mat('sleaf'); c0=V(at)
            for i in range(26):
                d=V((R.gauss(.0,.22),R.gauss(.12,.12),1)).normalized(); p=c0-d*.38; q=c0+d*R.uniform(.26,.42); b.m(lf,True).tube([tuple(p),tuple(q)],.006,4); u_,v_=_frame(d); b.m(fmat('sh%s'%(c1 if i%3 else c2,),c1 if i%3 else c2))
                for lay in range(2):
                    for j in range(8): e=tau*j/8+lay*.4; dd=(u_*C(e)+v_*S(e)+d*(.25+lay*.8)).normalized(); _pet(b,q,dd,d.cross(dd).normalized(),d,.055,.02,.2)
        return f

    hug=((-.33,.1,1.14),(-.02,.27,1.1)),((.33,.12,1.16),(.06,.26,1.26))
    w1=arms(P['sari2'],'pk1',*hug,sheaf((.6,.02,.03),(.8,.46,.03)),lib._M['c%s'%((.55,.33,.05),)]); w2=arms(P['sari3'],'pk2',*hug,sheaf((.78,.22,.36),(.82,.8,.72)),lib._M['c%s'%((.04,.24,.2),)]); m1=arms(P['man'],'pk3',*hug,sheaf((.82,.27,.05),(.36,.1,.5)),lib._M['c%s'%((.62,.6,.55),)]); bend=arms(P['sari'],'pk4',((-.24,.26,1.16),(-.12,.45,.95)),((.24,.27,1.14),(.12,.48,.92)),None,lib._M['c%s'%((.5,.06,.04),)])
    ga=lambda i:(i+.5)*bw; wl=[]
    for o,i,y,r,v in ((w1,1,9.5,math.pi,.42),(w2,-3,13.5,math.pi,.4),(m1,3,19,math.pi,.45),(P['man4'],-6,24,0,0),(w1,6,29,math.pi,.4),(w2,-9,33,math.pi,.4)): wl.append((inst(o,ga(i),y,0,r),r,v))
    for i,y,r in ((-2,11.,1.2),(2,14.5,-1.3),(5,21,1.4),(-5,18,-1.4),(-1,24,1.3),(8,26,-1.2)): o=inst(bend,ga(i),y,0,r); o.rotation_euler=(-.28,0,r); o.rotation_mode='ZYX' if False else 'XYZ'
    wk=walkers(wl); bd=birds(8,(8,60,13),(9,9,2)); c=camera(32)
    def u(t):
        wk(t); bd(t,(-2.4,.3,.05)); e=t/DUR[5]; q=ease(e)*.6+e*.4; look(c,lerp((-.72,-3.4,.86),(.7,.6,3.4),q),lerp((.1,2.2,.55),(.3,18,.9),q))
    setup(exposure=-.12); return u

# 7 ------------------------------------------------------------ Jashore town, evening
def s7():
    world(1.5,-60,sky=.17,sun=.8,suncol=(1,.45,.22),fog=(.17,.13,.17),dens=.0011,low=.0012,h=8,clouds=.72,cloudcol=(.5,.22,.18),cloudark=(.05,.06,.12),haze=5,soft=6)
    b=MB().m(mat('town',(.06,.085,.03),(.1,.075,.05),.12,.95,.5)); b.box(-900,900,-80,900,-2,0); b.m(mat('lawn',(.05,.095,.025),(.035,.065,.018),1.5,.9,.6)).box(-32,32,24,47,0,.06); b.obj('land'); rd=mat('asphalt',(.05,.05,.052),(.035,.035,.037),.8,.5,.25,spec=.5); cu=mat('curb',(.5,.48,.43),(.4,.38,.34),2,.8,.2); pv=mat('plaza',(.36,.22,.15),(.28,.15,.1),1.,.6,.3,brick=.6); b=MB(); b.m(rd).box(-400,400,6.5,15.5,0,.04); b.m(cu)
    for y in (5.0,15.5): b.box(-400,400,y,y+1.5,0,.17)
    b.m(pv).box(-4,4,17,48,.02,.1); b.box(-34,34,46.5,53,.02,.11); b.m(mat('lane',(.7,.68,.6),None,1,.7,0)); [b.box(-120+i*5,-117.6+i*5,10.95,11.08,.04,.046) for i in range(48)]; b.obj('roads')
    lit=[mat(f'lit{i}',(.4,.25,.1),None,1,.6,0,emit=((1,.5,.17),(.8,.0,.55,.95,0,.7,.45)[i])) for i in range(7)]; collectorate(2,lit).location=(0,56,.1)
    for i in range(7): lamp(-24+i*8,54.8,4.1,120,(1,.62,.3),.2); lamp(-24+i*8,54.8,8.5,90,(1,.62,.3),.2)
    for x in (-19,-7.5,7.5,19): lamp(x,47,.7,420,(1,.72,.42),.4)
    # low boundary wall with a gate, garden lamps
    wl_=mat('coltrim'); b=MB()
    for s in (-1,1): b.m(wl_).box(*sorted((s*4.6,s*34)),17.6,17.9,0,.8); [b.box(s*(4.6+i*3.2)-.2,s*(4.6+i*3.2)+.2,17.5,18,0,1.35) for i in range(10)]; b.box(s*4.6-.35,s*4.6+.35,17.4,18.1,0,2.6); b.lathe([(.3,2.6),(.36,2.75),(.1,3.1)],s*4.6,17.75,10)
    b.obj('wall'); gl=mat('globe',(1,.8,.5),None,1,.5,0,emit=((1,.7,.36),9)); sm_=mat('steelleg',(.22,.24,.26),None,2,.4,0,metal=.5); sd=mat('sod',(1,.6,.2),None,1,.5,0,emit=((1,.5,.16),14)); b=MB()
    for s in (-1,1):
        for i in range(5): y=20+i*6; b.m(sm_,True).tube([(s*4.7,y,0),(s*4.7,y,2.7)],.045,6); b.m(gl,True); ball(b,s*4.7,y,2.85,.19,.19,.19); lamp(s*4.7,y,2.85,34,(1,.66,.34),.18)
    for i in range(14):
        x=-91+i*14; b.m(sm_,True).tube([(x,16.5,0),(x,16.5,7.4),(x,14.6,7.9)],.07,6); b.m(sd).box(x-.12,x+.12,14.1,14.7,7.78,7.88)
        if abs(x)<50: lamp(x,14.3,7.5,190,(1,.6,.28),.25)
    b.obj('lamps'); W=Town()
    for row,yy in enumerate((84,104,128,156,190,230)):
        x=-230.
        while x<230:
            bw=R.uniform(8,14)
            if R.random()<(.72 if row<4 else .5): W.house(x+bw/2,yy+R.uniform(-3,3),bw,R.uniform(8,11),R.choice((1,2,2,3,3,4,5)))
            x+=bw+R.uniform(1,7)
    for s in (-1,1):
        x=43.
        while x<190:
            bw=R.uniform(8,13); W.house(s*(x+bw/2),21,bw,9,R.choice((2,2,3,3,4)),.6); x+=bw+R.uniform(.4,2.5)
    W.b.obj('houses'); F,T=flora(); z=lambda x,y:0; bad=lambda x,y:any((x-a)**2+(y-q)**2<(r*.8+1)**2 for a,q,r in W.oc) or (abs(x)<36 and 17<y<74); scatter(F,130,lambda:R.uniform(-170,170),lambda:R.uniform(20,240),z,(.75,1.15),.05,bad); scatter(T,240,lambda:R.uniform(-210,210),lambda:R.uniform(20,250),z,(.6,1.),.05,bad)
    for x,y in ((-29,30),(29,31),(-30,41),(30,42)): inst(R.choice(T),x,y,0,None,.95)
    fb=[rosebush('fb0',(.5,.02,.03)),gerbera('fb1',(.8,.46,.03)),gladiolus('fb2',(.8,.3,.4))]
    for i in range(150): s=(-1,1)[i%2]; inst(fb[i%3],s*(5.5+R.random()*1.1),19+i*.18,.05,None,1.2)
    P=people(); q=person('drv0',(.35,.36,.38),(.12,.17,.3)); drv=arms(q,'drv',((-.3,.22,1.2),(-.25,.5,1.05)),((.3,.22,1.2),(.25,.5,1.05)),None,lib._M['c%s'%((.35,.36,.38),)]); RK=[rickshaw(f'rk{i}',c) for i,c in enumerate(((.08,.2,.5),(.5,.06,.12),(.05,.35,.22)))]; CR=[car('c0',(.5,.5,.52)),car('c1',(.35,.03,.03)),car('c2',(.04,.12,.3))]; VV=[]
    def rick(k):
        o=inst(RK[k%3],0,0,0,0); d=inst(drv,0,0,0,0,.95); d.parent=o; d.location=(0,.32,.12)
        for x,p in ((-.2,('sit3','sit')[k%2]),(.2,'sit2')): s=inst(P[p],0,0,0,0,.92); s.parent=o; s.location=(x,-.5,.76)
        h=lamp(0,0,0,3.,(1,.85,.6),.05); h.parent=o; h.location=(0,1.35,.8); return o
    for i in range(12): dr=(-1,1)[i%2]; VV.append((rick(i),8.2 if dr>0 else 13.9,dr,2.5 if dr>0 else 2.3,i*10.8+R.uniform(0,5)))
    for i in range(8): dr=(-1,1)[i%2]; VV.append((inst(CR[i%3],0,0,0,0),9.95 if dr>0 else 12.1,dr,5.4 if dr>0 else 4.8,i*16+R.uniform(0,6)))
    L=[]; ks=['man','man2','man3','sari','sari2','sari3','sari4']
    for i in range(26): r=R.choice((math.pi/2,-math.pi/2)); L.append((inst(P[R.choice(ks)],R.uniform(-32,32),(5.7 if i<5 else 16.3)+R.uniform(-.4,.4),.17,r),r,R.uniform(.6,.95)))
    for i in range(24): r=R.choice((0,math.pi)); L.append((inst(P[R.choice(ks)],R.uniform(-3.2,3.2),R.uniform(20,46),.1,r),r,R.uniform(.5,.8)))
    for i in range(16): L.append((inst(P[R.choice(ks)],R.uniform(-26,26),R.uniform(47.5,51),.11,None),0,0))
    wk=walkers(L); bd=birds(12,(0,90,34),(18,14,4)); c=camera(26)
    def u(t):
        wk(t); bd(t,(-2.8,.6,.1))
        for o,y,dr,v,x0 in VV: x=-65+(x0+dr*v*t)%130; o.location=(x,y,.04); o.rotation_euler=(0,0,-math.pi/2 if dr>0 else math.pi/2)
        e=t/DUR[6]; q=ease(e*1.05)*.7+e*.3; look(c,lerp((5.5,-2.5,2.0),(-13,-5,21),q),lerp((-1,30,5.2),(-9,58,9.5),q))
    setup(exposure=.8); return u

def build(i): lib.reset(60+i); return [s1,s2,s3,s4,s5,s6,s7][i-1]()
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
