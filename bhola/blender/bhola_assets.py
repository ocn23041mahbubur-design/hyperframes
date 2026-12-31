"""Extra assets for the Bhola film, on top of the Barishal library and the Gazipur assets."""
import sys, os, importlib.util
H=os.path.dirname(os.path.abspath(__file__)); GZ=os.path.join(H,'../../gazipur/blender'); BR=os.path.join(H,'../../barishal-history/blender'); sys.path[:0]=[GZ,BR]
from assets import *
import lib
def _load(name,p):
    s=importlib.util.spec_from_file_location(name,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
gz=_load('gz_scenes',os.path.join(GZ,'scenes.py')); br=_load('br_scenes',os.path.join(BR,'scenes.py')); br.person=person
birds,walkers=gz.birds,gz.walkers; place,bobber,rider,flora,launch=br.place,br.bobber,br.rider,br.flora,br.launch

def ry(y,z,rx,rz,n=14,x=0): return [(x+rx*C(tau*k/n),y,z+rz*S(tau*k/n)) for k in range(n)]
def fuse(b,vox=.03,it=6):
    """voxel-remesh the overlapping parts into one skin; returns an MB holding the result"""
    o=b.obj('tmp'); r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; r.use_smooth_shade=True; q=o.modifiers.new('s','SMOOTH'); q.factor=.5; q.iterations=it
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=o.evaluated_get(dg).to_mesh(); m=MB(); m.m(b.mats[0],True); m.v=[tuple(v.co) for v in me.vertices]; m.f=[list(p.vertices) for p in me.polygons]; m.mi=[0]*len(m.f); m.smooth=[True]*len(m.f)
    bpy.data.objects.remove(o); return m
def ball(b,x,y,z,rx,ry_,rz,n=12): b.loft([ring(x,y,z+rz*C(p),max(.003,rx*S(p)),max(.003,ry_*S(p)),n) for p in (3.1,2.7,2.2,1.8,1.4,1.,.6,.05)])

# ---------------------------------------------------------------- animals (face +y)
def buffalo(name='buffalo', graze=False, k=0.):
    hd=mat('hide',(.022,.02,.02),(.045,.036,.03),2.2,.6,.25,rand=.35); b=MB().m(hd,True); T=b.tube
    b.loft([ry(y,z,x,h) for y,z,x,h in ((-1.22,1.08,.08,.12),(-1.15,1.08,.27,.32),(-.85,1.05,.37,.42),(-.35,.98,.43,.47),(.2,.98,.42,.46),(.62,1.03,.34,.43),(.95,1.06,.2,.3),(1.02,1.06,.06,.1))])
    if graze: nk=[(0,.75,1.12),(0,1.15,.92),(0,1.42,.58)]; h0,h1=(0,1.42,.62),(0,1.66,.13)
    else: nk=[(0,.75,1.12),(0,1.12,1.24),(0,1.36,1.32)]; h0,h1=(0,1.34,1.38),(0,1.82,1.08)
    T(nk,[.3,.23,.17],12); a,c=Vector(h0),Vector(h1); T([tuple(a.lerp(c,u)) for u in (-.12,.1,.4,.75,1.,1.05)],[.1,.16,.145,.105,.115,.06],12)
    for s in (-1,1):
        T([(s*.24,.62,1.),(s*.23,.62+k*s*.12,.55),(s*.22,.6+k*s*.2,.1),(s*.22,.62+k*s*.22,0)],[.15,.082,.055,.08],10); T([(s*.24,-.88,1.05),(s*.25,-.8-k*s*.08,.62),(s*.24,-.96-k*s*.16,.4),(s*.23,-.9-k*s*.2,0)],[.2,.1,.062,.08],10)
    b=fuse(b,.032); b.m(mat('horn',(.05,.045,.04),(.1,.085,.07),8,.4,.4),True); hv=(c-a).normalized(); up=Vector((0,-hv.z,hv.y)) if graze else Vector((0,.35,.94)); up=up.normalized(); bk=-hv
    if graze: up=Vector((0,.85,.5)).normalized()
    p0=a+up*.1
    for s in (-1,1):
        X=Vector((s,0,0)); b.tube([tuple(p0+X*.07),tuple(p0+X*.26+bk*.07-up*.05),tuple(p0+X*.4+bk*.24-up*.05),tuple(p0+X*.42+bk*.44+up*.02),tuple(p0+X*.3+bk*.58+up*.12)],[.05,.048,.038,.024,.006],8)
        b.m(hd,True); e=a+X*.14-up*.02+hv*.04; b.loft([[tuple(e+X*(.0+u*.24)-up*(.03+u*.07)+hv*(w*q)) for q in (-1,0,1)] for u,w in ((0,.02),(.4,.065),(.8,.05),(1,.008))],close=False); b.m(lib._M['horn'],True)
    b.m(hd,True).tube([(0,-1.22,1.22),(.03,-1.32,.95),(.02,-1.3,.55),(.03,-1.32,.4)],[.03,.02,.018,.03],6)
    return b.obj(name,False)

def chital(name='deer', pose='stand', antler=False, k=0.):
    m=bpy.data.materials.get('chital') if 'chital' in lib._M else None
    if not m:
        m=bpy.data.materials.new('chital'); m.use_nodes=True; n=N(m.node_tree); v=n('ShaderNodeTexCoord').outputs['Object']; z=n('ShaderNodeSeparateXYZ',{0:v}).outputs
        vo=n('ShaderNodeTexVoronoi',{'Vector':v,'Scale':9.5,'Randomness':.55}).outputs[0]; sp=n.ramp(vo,[(.2,1.),(.27,0.)]); zz=n.math('MULTIPLY',n.ramp(z[2],[(.6,0.),(.66,1.)]),n.ramp(z[1],[(.0,1.),(.62,1.),(.66,0.)])); base=n.mix(n.ramp(n.noise(v,5,4),[(.3,0.),(.7,1.)]),(.33,.15,.055),(.24,.1,.035))
        base=n.mix(n.ramp(z[2],[(.52,1.),(.6,0.)]),base,(.5,.4,.28)); finish(n,n('ShaderNodeBsdfPrincipled',{'Base Color':n.mix(n.math('MULTIPLY',sp,zz),base,(.8,.72,.58)),'Roughness':.8}).outputs[0]); lib._M['chital']=m
    b=MB().m(m,True); T=b.tube
    b.loft([ry(y,z,x,h) for y,z,x,h in ((-.56,.78,.04,.06),(-.5,.78,.12,.15),(-.3,.76,.155,.19),(0,.72,.16,.185),(.28,.75,.145,.19),(.45,.79,.09,.14),(.5,.8,.03,.05))])
    if pose=='graze': a,c=Vector((0,.8,.32)),Vector((0,.93,.07)); T([(0,.36,.85),(0,.6,.68),(0,.8,.34)],[.12,.08,.055],10)
    else: a,c=Vector((0,.66,1.13)),Vector((0,.9,1.0)); T([(0,.33,.84),(0,.5,.97),(0,.63,1.1)],[.145,.1,.066],10)
    T([tuple(a.lerp(c,u)) for u in (-.18,.1,.45,.85,1.,1.06)],[.04,.072,.06,.036,.034,.015],10)
    for s in (-1,1): T([(s*.085,.32,.78),(s*.085,.33+k*s*.1,.42),(s*.08,.31+k*s*.16,.05),(s*.08,.33+k*s*.17,0)],[.07,.032,.02,.026],8); T([(s*.09,-.4,.8),(s*.095,-.34-k*s*.06,.52),(s*.09,-.47-k*s*.12,.36),(s*.085,-.42-k*s*.16,0)],[.1,.05,.024,.026],8)
    b=fuse(b,.014,4); b.m(m,True); hv=(c-a).normalized(); up=Vector((0,.9,.4)).normalized() if pose=='graze' else Vector((0,.3,.95)).normalized()
    for s in (-1,1):
        X=Vector((s,0,0)); e=a+X*.05+up*.03-hv*.03; b.m(m,True).loft([[tuple(e+(X*.8+up*.55)*(u*.16)+hv*(w*q)) for q in (-1,0,1)] for u,w in ((0,.012),(.4,.035),(.8,.028),(1,.004))],close=False)
        b.m(mat('eye',(.012,.01,.01),None,2,.3,0),True); ball(b,*(tuple(a+X*.06+hv*.07+up*.02)),.012,.016,.014,8)
        if antler:
            q=a+up*.06; P=lambda x,u,h:tuple(q+X*x+up*u-hv*h); b.m(mat('antler',(.3,.2,.11),(.2,.12,.06),9,.6,.4),True).tube([P(.03,0,0),P(.1,.14,.12),P(.2,.34,.16),P(.2,.55,.08),P(.14,.68,.02)],[.017,.016,.014,.01,.004],7); b.tube([P(.05,.03,.02),P(.09,.12,-.08),P(.08,.2,-.12)],[.013,.01,.003],6); b.tube([P(.2,.38,.15),P(.21,.5,.24)],[.011,.003],6)
    b.m(m,True).tube([(0,-.55,.86),(0,-.63,.78),(0,-.63,.66)],[.025,.03,.008],7); return b.obj(name,False)

def hilsa(name='hilsa', L=.46):
    if 'silver' not in lib._M:
        m=bpy.data.materials.new('silver'); m.use_nodes=True; n=N(m.node_tree); v=n('ShaderNodeTexCoord').outputs['Object']; z=n('ShaderNodeSeparateXYZ',{0:v}).outputs[2]; sc=n('ShaderNodeTexVoronoi',{'Vector':v,'Scale':75.}).outputs[0]
        finish(n,n('ShaderNodeBsdfPrincipled',{'Base Color':n.ramp(n.math('ADD',.5,n.math('MULTIPLY',z,6.)),[(.2,(.9,.88,.86)),(.62,(.82,.8,.8)),(.8,(.25,.34,.38)),(1.,(.07,.12,.15))]),'Metallic':.55,'Roughness':.24,'Specular IOR Level':.6,'Normal':n('ShaderNodeBump',{'Height':sc,'Strength':.35,'Distance':.004}).outputs[0]}).outputs[0]); lib._M['silver']=m
    b=MB().m(lib._M['silver'],True); P=((-.5,.0,.004,.006),(-.42,0,.012,.022),(-.3,0,.028,.055),(-.12,-.004,.045,.088),(.08,-.004,.052,.1),(.26,0,.047,.082),(.38,.004,.036,.055),(.46,.008,.02,.03),(.5,.012,.005,.008)); b.loft([ry(y*L,z*L/.46,x*L/.46*.8,h*L/.46*.8,12) for y,z,x,h in P]); q=L/.46
    f=mat('fin',(.45,.45,.42),(.25,.27,.28),20,.4,0); b.m(f).add([(0,-.21*q,0),(0,-.33*q,.095*q),(0,-.27*q,0),(0,-.33*q,-.095*q)],[(0,1,2),(0,2,3)]); b.add([(0,.0,.075*q),(0,-.03*q,.125*q),(0,-.09*q,.066*q)],[(0,1,2)]); b.m(mat('eye',(.012,.01,.01),None,2,.3,0),True)
    for s in (-1,1): ball(b,s*.024*q,.185*q,.012*q,.006*q,.01*q,.01*q,8)
    return b.obj(name,False)

# ---------------------------------------------------------------- boats, nets
def trawler(name, body=(.05,.22,.42), band=(.62,.08,.04), L=13., W=3.3, cabin=(.68,.6,.3)):
    """wooden sea-going fishing boat of the Meghna mouth: high prow, painted planks, aft cabin, flag poles"""
    pl=mat('tr%s'%(body,),body,tuple(c*.55 for c in body),1.2,.5,.5,streak=(9,.5,9)); inn=mat('boatin',(.2,.13,.075),(.1,.065,.04),2.,.75,.4,streak=(10,.8,3)); bd=mat('tr%s'%(band,),band,None,2,.5,.2); wt=mat('trwhite',(.72,.7,.62),(.5,.48,.4),2,.6,.2,moss=.3); cb=mat('tr%s'%(cabin,),cabin,None,1.4,.6,.2,moss=.35); dk=mat('dark',(.012,.01,.008),None,1,.9,0); bm=mat('bamboo',(.3,.22,.1),(.2,.13,.06),3.,.6,.2)
    b=MB(); H_=1.15; rs=1.9; hull(b,L,W,H_,rs,pl,inner=inn,flat=.5); us=[2*i/30-1 for i in range(31)]
    for s in (-1,1):
        for dz,r,mm in ((-.02,.075,bd),(-.2,.04,wt)): b.m(mm,True).tube([(s*((W/2)*max(.03,(1-abs(u)**2.6))+.02),u*L/2,H_+rs*abs(u)**2.6+dz) for u in us],r,6)
    b.m(inn).loft([[(s*(W/2)*(1-abs(u)**2.6)*.8,u*L/2,z) for s,z in ((-1,.6),(1,.6),(1,.7),(-1,.7))] for u in (i/10-.78 for i in range(17))]); b.m(pl,True).tube([(0,L*.49,2.7),(0,L*.53,3.5),(0,L*.55,3.9)],[.12,.09,.04],8)
    y0,y1=-L*.36,-L*.14; b.m(cb).box(-1.05,1.05,y0,y1,.7,2.5); b.m(bd).box(-1.3,1.3,y0-.35,y1+.45,2.5,2.62); b.m(wt).box(-1.07,1.07,y0-.02,y1+.02,1.3,1.38)
    for s in (-1,1):
        for i in range(2): b.m(dk).box(s*1.05-.03,s*1.05+.03,y0+.4+i*1.2,y0+1.1+i*1.2,1.55,2.2)
    b.m(dk).box(-.35,.35,y1-.01,y1+.03,.7,2.2); b.m(dk,True).lathe([(.07,2.6),(.07,3.6),(.1,3.6)],.6,y0+.4,8)
    for x,y,h in ((0,y0+.2,6.2),(-.9,L*.3,5.),(.9,L*.12,4.6)): b.m(bm,True).tube([(x,y,.7),(x+.05,y,h)],[.05,.025],6)
    for i,(x,y,h) in enumerate(((0,y0+.2,6.1),(-.9,L*.3,4.9),(.9,L*.12,4.5))):
        c=((.62,.02,.03),(.8,.55,.05),(.03,.3,.12))[i]; b.m(mat(f'pen{c}',c,None,2,.8,0,translucent=.3)); b.loft([[(x+.05+.75*u,y+.09*S(u*7+i)+.04*S(u*13+i*2),h-.5*v*(1-u*.6)-.12*u) for v in (0,1)] for u in (j/8 for j in range(9))],close=False)
    b.m(mat('netheap',(.05,.2,.16),(.03,.1,.09),22,.95,1.),True)
    for x,y,r in ((-.4,L*.27,.62),(.45,L*.22,.55),(.05,L*.33,.45)): b.loft([ring(x+.05*S(q*9),y,.7+r*.75*C(q),r*S(q)*1.1+.01,r*S(q)+.01,14) for q in (1.57,1.2,.8,.4,.02)])
    b.m(mat('float',(.8,.28,.03),None,3,.6,0),True)
    for i in range(16): a=R.uniform(0,tau); x,y=.05+.75*C(a),L*.27+.95*S(a); ball(b,x,y,.86+R.random()*.35,.07,.07,.09,8)
    return b.obj(name,False)

def fishnet(w=5., d=3.2, nx=58, ny=34, dip=2.6, fish=None, nf=26):
    """net rising from the water to the gunwale along the +x side; returns object with fish as children"""
    m=mat('net',(.1,.38,.3),(.06,.25,.2),5,.7,0); b=MB().m(m); P=lambda u,v:(d*(1-v)**1.15*(1+.05*S(u*9))+.02,w*(u-.5)*(1.25-.25*v)+.05*S(v*9+u*5),dip*v**1.6-.45+.07*S(u*11+v*4)*(1-v))
    for i in range(nx+1): b.tube([P(i/nx,j/14) for j in range(15)],.0045,3)
    for j in range(ny+1): b.tube([P(i/24,j/ny) for i in range(25)],.0045,3)
    b.m(mat('rope',(.45,.36,.2),None,9,.9,.4),True).tube([P(i/24,1) for i in range(25)],.03,6); b.m(mat('float',(.8,.28,.03),None,3,.6,0),True)
    for i in range(9): ball(b,*P((i+.5)/9,.985),.09,.09,.13,8)
    o=b.obj('net',False); F=[]
    for i in range(nf): u,v=R.uniform(.06,.94),R.uniform(.25,.93); p=P(u,v); F.append((Vector(p)+Vector((.03,0,.05)),(R.uniform(-.5,.5),R.uniform(1.0,1.75),R.uniform(0,tau))))
    return o,F

# ---------------------------------------------------------------- mangrove
def breathers(name, n=70, r=1.1):
    b=MB().m(mat('pneu',(.17,.13,.095),(.08,.06,.045),6,.8,.5),True)
    for i in range(n): a=R.uniform(0,tau); q=r*R.random()**.5; x,y=q*C(a),q*S(a); h=R.uniform(.1,.34); lx,ly=R.gauss(0,.02),R.gauss(0,.02); b.tube([(x,y,-.03),(x+lx,y+ly,h*.6),(x+lx*2,y+ly*2,h)],[.017,.013,.003],5)
    return b.obj(name,False)
def keora(h=11,name='keora',n=17000,col=(.055,.095,.024)):
    o=tree(h,5.2,n,name,col,ls=.17); return o

# ---------------------------------------------------------------- Char Fasson tower
def tower(lit=True):
    """free interpretation of the 225 ft watch tower: flared ribs, glazed shaft, viewing gallery and dome"""
    wh=mat('twhite',(.7,.72,.74),(.6,.62,.65),1,.4,.05); gl=mat('tglass',(.03,.07,.1),None,1,.08,0,spec=.9,emit=((.35,.6,1),.12)); wm=mat('twarm',(1,.7,.4),None,1,.4,0,emit=((1,.62,.28),1.7)); cl=mat('tcool',(.5,.7,1),None,1,.4,0,emit=((.45,.7,1),1.6)); st=mat('steelleg',(.22,.24,.26),None,2,.4,0,metal=.5); b=MB(); n=8; HT=54.; rr=lambda z:3.3+6.2*math.exp(-z/9.5)
    oc=lambda r,z,q=0.:[(r*C(tau*(k+.5)/n+q),r*S(tau*(k+.5)/n+q),z) for k in range(n)]
    b.m(gl).loft([oc(2.75,0),oc(2.75,HT)])
    for i in range(14):
        z=4+i*3.7; r=max(3.35,min(rr(z)-.1,6.2)); b.m(wh).loft([oc(r,z-.16),oc(r+.12,z),oc(r,z+.16)]); b.m(wm if i%3 else cl)
        for k in range(n):
            if R.random()<.72: a0,a1=tau*(k+.56)/n,tau*(k+1.44)/n; q=2.80; b.add([(q*C(a),q*S(a),zz) for a,zz in ((a0,z+.5),(a1,z+.5),(a1,z+2.6),(a0,z+2.6))],[(0,1,2,3)])
    zs=[HT*i/26 for i in range(27)]
    for k in range(n):
        a=tau*(k+.5)/n; b.m(wh,True).tube([(rr(z)*C(a),rr(z)*S(a),z) for z in zs],[.55-.32*i/26 for i in range(27)],8); b.m(cl,True).tube([((rr(z)+.5-.3*z/HT)*C(a),(rr(z)+.5-.3*z/HT)*S(a),z) for z in zs[1:]],.045,4)
        a2=tau*(k+1.5)/n; b.m(wh,True).tube([((rr(7.5))*C(a+(a2-a)*u)*(1-.05*S(u*math.pi)),(rr(7.5))*S(a+(a2-a)*u)*(1-.05*S(u*math.pi)),2.2+7.2*S(u*math.pi)**.7) for u in (j/12 for j in range(13))],.2,6)
        for z in range(12,int(HT),7):
            p=lambda aa,zz:(rr(zz)*C(aa),rr(zz)*S(aa),zz); b.m(st,True).tube([p(a,z),p(a2,z+6)],.07,5); b.tube([p(a2,z),p(a,z+6)],.07,5)
    b.m(wh).loft([oc(3.4,HT-1.4),oc(6.0,HT+.4),oc(6.2,HT+.5),oc(6.2,HT+1.)]); b.m(wm).loft([oc(5.3,HT+1.),oc(5.3,HT+3.6)]); b.m(wh)
    for k in range(24): a=tau*k/24; b.lathe([(.08,HT+1),(.08,HT+3.7)],5.6*C(a),5.6*S(a),6)
    for zz in (1.6,2.1): b.m(st,True).tube([(6.0*C(tau*k/32),6.0*S(tau*k/32),HT+zz) for k in range(33)],.04,4)
    b.m(wh).loft([oc(6.4,HT+3.6),oc(6.5,HT+4.),oc(4.6,HT+4.4)]); b.m(gl,True).loft([oc(4.,HT+4.4),oc(4.,HT+7.)]); b.m(cl).loft([oc(4.06,HT+4.6),oc(4.06,HT+4.85)]); b.m(wh).loft([oc(4.5,HT+7.),oc(4.5,HT+7.4)])
    b.m(mat('tdome',(.05,.2,.3),(.04,.15,.24),1,.25,0,spec=.7),True).lathe([(3.9*C(q),HT+7.4+3.3*S(q)) for q in (i*math.pi/2/9 for i in range(9))]+[(.25,HT+10.7),(.1,HT+12.3),(.04,HT+15)],0,0,24); return b.obj('tower',False)

def strip(o,name,drop):
    """copy of a mesh source without the faces of one material"""
    me=o.data; b=MB(); b.mats=list(me.materials); b.v=[tuple(v.co) for v in me.vertices]
    for p in me.polygons:
        if b.mats[p.material_index].name.split('.')[0]!=drop: b.f.append(list(p.vertices)); b.mi.append(p.material_index); b.smooth.append(p.use_smooth)
    return b.obj(name,False)
def mazi():
    """old ferryman: cap and white beard on the poling figure"""
    o=person('mazi',(.6,.58,.52),(.14,.2,.34),pole=True); q=MB().m(mat('beard',(.75,.73,.7),(.6,.58,.55),30,.9,.6),True); q.loft([ring(0,.075,1.615,.066,.045),ring(0,.1,1.56,.062,.045),ring(0,.115,1.49,.045,.034),ring(0,.115,1.42,.008,.008)])
    q.m(mat('cap',(.72,.7,.64),(.6,.58,.52),20,.9,.3),True).loft([ring(0,-.02,1.735,.1,.112,18),ring(0,-.02,1.79,.099,.111,18),ring(0,-.02,1.825,.07,.08,18),ring(0,-.02,1.832,.005,.005,18)]); return o,q.obj('mazihead',False)
def gait(vs,o,p,r,v,t,ph,per):
    """swap leg poses so that walking animals do not slide"""
    n=len(vs); o.data=vs[int((t/per+ph)*n)%n].data; o.location=p+Vector((-S(r),C(r),0))*v*t; o.location.z=p.z+.012*S(tau*2*(t/per+ph))
