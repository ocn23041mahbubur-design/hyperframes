"""Extra assets for the Gazipur film, on top of the shared Blender library in ../barishal-history/blender."""
import sys, os
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(H,'../../barishal-history/blender')]
from lib import *
import lib
S=math.sin; C=math.cos

def scatter(src,n,xf,yf,hf,sc=(.8,1.2),tilt=.04,avoid=None,rz=None):
    out=[]; k=0
    while len(out)<n and k<n*30:
        k+=1; x,y=xf(),yf()
        if avoid and avoid(x,y): continue
        out.append(inst(R.choice(src),x,y,hf(x,y)-.05,rz,R.uniform(*sc),tilt))
    return out

def sal(h=20, name='sal', n=15000, col=(.06,.1,.02), crown=.5):
    """tall straight sal (gajari): bare pole below, oval crown of broad leaves above"""
    b=MB(); bark=mat('salbark',(.17,.12,.085),(.07,.05,.038),1.6,.95,1.,streak=(5,5,.5)); leaf=mat('leaf'+name,col,tuple(c*.5 for c in col),.8,.42,0,rand=.55,translucent=.35,spec=.45)
    lx,ly=R.uniform(-.5,.5),R.uniform(-.5,.5); P=[(lx*S(u*3),ly*S(u*2.4),h*u-.2) for u in (i/12 for i in range(13))]
    b.m(bark,True).tube(P,[h*(.0135-.0105*i/12)+(.09 if i==0 else 0) for i in range(13)],9); tips=[]
    for i in range(34):
        u=crown+(1-crown)*(i/34)**.85; z=h*u; a=i*2.4+R.uniform(-.4,.4); w=h*.17*S(math.pi*min(1,(u-crown)/(1-crown)*.85+.17))**.7+.4
        p=Vector((lx*S(u*3),ly*S(u*2.4),z-.2)); d=Vector((C(a),S(a),R.uniform(.35,.8))); pts=[tuple(p+d*w*k/3+Vector((0,0,-.05*k*k))) for k in range(4)]
        b.m(bark,True).tube(pts,[.075,.05,.035,.015],4); tips+=[(Vector(q),w*.36) for q in pts[1:]]+[(Vector(pts[3]),w*.4)]
    b.m(leaf)
    for i in range(n):
        t,s=tips[i%len(tips)]; v=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,.7))).normalized()*(R.random()**.45)*s*1.35; c=t+v
        a=Vector((R.gauss(0,1),R.gauss(0,1),-.5+R.gauss(0,.5))).normalized(); q=a.cross(Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1)))).normalized(); l=R.uniform(.2,.36)
        b.add([tuple(c),tuple(c+a*l*.45+q*l*.32),tuple(c+a*l),tuple(c+a*l*.45-q*l*.32)],[(0,1,2,3)])
    return b.obj(name,False)

def litter(name, cols, n=90, r=1.3):
    b=MB()
    for i in range(n):
        b.m(mat(f'lit{cols[i%len(cols)]}',cols[i%len(cols)],None,3,.8,0)); a=R.uniform(0,tau); q=r*R.random()**.5; x,y=q*C(a),q*S(a); a=R.uniform(0,tau); l=R.uniform(.07,.16); dx,dy=C(a)*l,S(a)*l
        b.add([(x,y,.015),(x+dx*.5-dy*.35,y+dy*.5+dx*.35,.05+R.random()*.04),(x+dx,y+dy,.02),(x+dx*.5+dy*.35,y+dy*.5-dx*.35,.03)],[(0,1,2,3)])
    return b.obj(name,False)

def shafts(n, xf, yf, top, dirv, col=(1,.72,.38), e=.10, trunks=()):
    """cheap god-rays: additive soft-edged sheets seen only by the camera"""
    m=bpy.data.materials.new('shaft'); m.use_nodes=True; q=N(m.node_tree); uv=q('ShaderNodeTexCoord').outputs['UV']; x=q('ShaderNodeSeparateXYZ',{0:uv}).outputs
    ed=q.math('SINE',q.math('MULTIPLY',x[0],math.pi)); ed=q.math('POWER',ed,2.); up=q.math('SINE',q.math('MULTIPLY',q.math('POWER',x[1],.6),math.pi))
    em=q('ShaderNodeEmission',{0:rgba(col),1:q.math('MULTIPLY',q.math('MULTIPLY',ed,up),q.math('MULTIPLY',q('ShaderNodeLightPath').outputs['Is Camera Ray'],e))}).outputs[0]
    finish(q,q('ShaderNodeAddShader',{0:q('ShaderNodeBsdfTransparent').outputs[0],1:em}).outputs[0],False)
    d=Vector(dirv).normalized(); out=[]
    for i in range(n):
        
        for _ in range(200):   # keep every sheet clear of the trunks, otherwise they get a hard cut line
            w=R.uniform(.5,2.); p=Vector((xf(),yf(),0)); hit=False
            for x,y in trunks:
                z=(y-p.y)*d.z/d.y
                if -1<z<14 and abs(p.x+z*d.x/d.z-x)<w+.35: hit=True; break
            if not hit: break
        me=bpy.data.meshes.new('sh'); t=p-d*(top/-d.z)*-1; t=p+(-d)*(top/abs(d.z)); s=Vector((1,0,0))*w
        me.from_pydata([tuple(p-s),tuple(p+s),tuple(t+s),tuple(t-s)],[],[(0,1,2,3)]); u=me.uv_layers.new()
        for k,c in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[k].uv=c
        me.materials.append(m); o=bpy.data.objects.new('sh',me); bpy.context.collection.objects.link(o); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; out.append(o)
    return out

# ---------------------------------------------------------------- people
def ring(cx,cy,z,rx,ry,n=12): return [(cx+rx*C(tau*k/n),cy+ry*S(tau*k/n),z) for k in range(n)]
def seated(name, cloth, scarf):
    """operator on a stool, hands forward on the machine; faces +y"""
    b=MB(); sk=mat('skin',(.2,.105,.06),(.15,.08,.045),4.,.55,0); hr=mat('hair',(.012,.01,.01),None,4,.5,0); c=mat('c%s'%(cloth,),cloth,tuple(q*.75 for q in cloth),5.,.9,.2); d=mat('c%s'%(scarf,),scarf,tuple(q*.75 for q in scarf),5.,.9,.2); st=mat('stool',(.05,.05,.055),None,2,.5,0)
    b.m(st).box(-.17,.17,-.17,.17,.4,.45)
    for x in (-.14,.14):
        for y in (-.14,.14): b.box(x-.015,x+.015,y-.015,y+.015,0,.4)
    b.m(c,True).loft([ring(0,.02,.44,.2,.19),ring(0,.0,.56,.19,.15),ring(0,0,.72,.155,.11),ring(0,.02,.92,.195,.12),ring(0,.04,1.04,.18,.1),ring(0,.05,1.1,.07,.06)])
    for s in (-1,1):
        b.tube([(s*.09,.0,.51),(s*.11,.4,.52),(s*.11,.44,.45),(s*.11,.42,.12)],[.09,.075,.07,.065],8); b.m(sk,True).tube([(s*.11,.42,.12),(s*.11,.5,.05)],[.04,.04])
        b.m(c,True).tube([(s*.19,.03,1.02),(s*.24,.12,.84),(s*.2,.24,.79)],[.058,.05,.045],8); b.m(sk,True).tube([(s*.2,.24,.79),(s*.1,.44,.8)],[.036,.028],7); b.m(c,True)
    b.m(sk,True).tube([(0,.05,1.07),(0,.09,1.18)],[.052,.05]); b.loft([ring(0,.13+.05*(1-0),1.26+.125*C(p),max(.004,.083*S(p)),max(.004,.098*S(p))) for p in (3.1,2.6,2.1,1.57,1.0,.5,.05)])
    b.m(d,True).loft([ring(0,.02,.93,.2,.12),ring(0,.05,1.06,.17,.12),ring(0,.1,1.15,.112,.108,12),ring(0,.13,1.25,.108,.112),ring(0,.14,1.33,.094,.1),ring(0,.145,1.385,.058,.062),ring(0,.147,1.402,.008,.008)])
    return b.obj(name,False)

def sadhu():
    b=lib.person('sadhu',(.5,.45,.35),(.55,.17,.025),pose='sit',bare=True); q=MB(); hr=mat('jata',(.05,.035,.025),(.02,.015,.01),6,.9,.8,streak=(14,14,2)); q.m(hr,True).loft([ring(0,-.1,.55,.13,.05),ring(0,-.1,.8,.17,.07),ring(0,-.07,1.02,.14,.09),ring(0,-.03,1.16,.112,.115),ring(0,-.02,1.26,.1,.11),ring(0,-.02,1.31,.06,.07),ring(0,-.02,1.40,.075,.075),ring(0,-.02,1.45,.02,.02)])
    q.loft([ring(0,.1,1.09,.066,.05),ring(0,.125,1.0,.06,.045),ring(0,.13,.88,.035,.03),ring(0,.125,.78,.008,.008)])
    q.m(mat('saffron',(.6,.19,.03),(.45,.12,.02),4,.9,.3),True).tube([(-.2,.02,.9),(-.05,.13,.74),(.12,.12,.55),(.24,0,.42)],[.06,.075,.07,.06],8); q.m(mat('mala',(.12,.04,.02),None,3,.6,0),True).tube([(.13*S(a),.1+.03*C(a),.72+.2*C(a)) for a in (tau*i/18 for i in range(19))],.013,5)
    return b,q.obj('jata',False)

# ---------------------------------------------------------------- Jagroto Chowrangi
def fighter(sc=3.05):
    """barefoot freedom fighter, grenade in the right hand, rifle in the left; faces -y. parts are fused by voxel remesh"""
    m=mat('cement',(.56,.54,.5),(.44,.42,.385),1.3,.8,.35,moss=.45); b=MB().m(m,True)
    def ball(x,y,z,rx,ry,rz): b.loft([ring(x,y,z+rz*C(p),max(.004,rx*S(p)),max(.004,ry*S(p)),14) for p in (3.1,2.7,2.2,1.8,1.4,1.0,.6,.05)])
    def limb(P,r): b.tube(P,r,12)
    for s,fy in ((-1,-.12),(1,.1)):
        limb([(s*.1,0,.98),(s*.17,fy*.45,.72),(s*.2,fy*.75,.52),(s*.215,fy*.8+.03,.36),(s*.225,fy*.85+.02,.12),(s*.23,fy*.85,.05)],[.12,.1,.074,.078,.046,.045]); ball(s*.2,fy*.75-.03,.52,.062,.06,.07); ball(s*.215,fy*.8+.05,.37,.06,.06,.12)
        b.loft([[(s*.235+w*x,fy*.85+y,z) for x,z in ((-1,.0),(1,.0),(.8,h),(-.8,h))] for y,w,h in ((.09,.04,.06),(-.03,.05,.08),(-.14,.06,.045),(-.2,.045,.02))])
    b.loft([ring(0,0,1.1,.165,.12,20),ring(0,0,1.02,.19,.14,20),ring(0,0,.88,.235,.165,20),ring(0,-.01,.72,.3,.19,20),ring(0,-.01,.6,.325,.2,20),ring(0,-.01,.58,.29,.17,20)]); limb([(-.17,-.09,1.05),(0,-.15,1.04),(.17,-.09,1.05)],.035); limb([(.02,-.16,1.03),(.05,-.2,.86),(.03,-.19,.72)],[.045,.04,.02])
    b.loft([ring(0,0,1.02,.155,.11,20),ring(0,0,1.12,.15,.1,20),ring(0,.0,1.25,.19,.125,20),ring(0,.0,1.38,.232,.14,20),ring(0,.01,1.47,.215,.115,20),ring(0,.01,1.53,.1,.08,20)])
    for s in (-1,1): ball(s*.095,-.105,1.385,.1,.055,.07); ball(s*.05,-.095,1.2,.045,.03,.045); ball(s*.05,-.09,1.12,.042,.028,.04); ball(s*.25,.0,1.45,.085,.08,.09)
    limb([(-.25,0,1.46),(-.36,.02,1.32),(-.44,.02,1.19),(-.5,-.08,1.08),(-.54,-.2,.99)],[.075,.076,.056,.056,.036]); ball(-.33,-.01,1.34,.062,.065,.08); ball(-.555,-.235,.965,.052,.055,.055)
    limb([(.25,0,1.46),(.37,.03,1.33),(.45,.02,1.21),(.45,-.12,1.24),(.42,-.27,1.3)],[.075,.076,.056,.055,.037]); ball(.34,0,1.35,.062,.065,.08); ball(.41,-.3,1.32,.055,.055,.06)
    limb([(0,.01,1.5),(0,-.005,1.6)],[.085,.075]); ball(0,-.015,1.675,.088,.103,.12); ball(0,-.055,1.605,.056,.055,.05); ball(0,.015,1.72,.1,.11,.095); ball(0,-.122,1.655,.016,.022,.03); ball(-.55,-.26,.96,.042,.042,.055)
    for s in (-1,1): ball(s*.09,-.005,1.665,.014,.022,.032); ball(s*.035,-.1,1.7,.03,.018,.01)
    b.v=[(x*sc,y*sc,z*sc) for x,y,z in b.v]; o=b.obj('fighter'); r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.034; r.use_smooth_shade=True; q=o.modifiers.new('s','SMOOTH'); q.factor=.5; q.iterations=4
    g=MB().m(m,True); T=lambda x,y,z:(x*sc,y*sc,z*sc)
    g.tube([T(.46,-.31,.86),T(.44,-.31,1.05)],[.07*sc*.62,.05*sc*.6],8); g.tube([T(.44,-.31,1.05),T(.37,-.32,1.72)],.026*sc,8); g.tube([T(.375,-.32,1.68),T(.335,-.32,2.08)],.012*sc,8); g.tube([T(.425,-.32,1.18),T(.42,-.42,1.12)],[.022*sc,.018*sc],6)
    b2=g.obj('rifle'); b2.parent=o; return o

def flag(L=3.2):
    """10:6 Bangladesh flag, disc centred at 9/20 of the length; returns object + wave(t)"""
    gn=mat('fgreen',(.0,.12,.062),(.0,.11,.056),.5,.8,0); rd=mat('fred',(.62,.006,.035),(.58,.005,.032),.5,.8,0); nx,ny=170,102; W=L*.6
    b=MB(); b.v=[(L*i/nx,0,W*j/ny) for j in range(ny+1) for i in range(nx+1)]; b.mats=[gn,rd]
    for j in range(ny):
        for i in range(nx): k=j*(nx+1)+i; b.f.append((k,k+1,k+nx+2,k+nx+1)); b.smooth.append(True); b.mi.append(1 if math.hypot(L*((i+.5)/nx-.45),W*((j+.5)/ny-.5))<L*.2 else 0)
    o=b.obj('flag'); base=np.array(b.v,np.float32); u=base[:,0]/L; v=base[:,2]/W
    def wave(t,ph=0.):
        q=base.copy(); a=u**.8; q[:,1]=L*(.085*a*np.sin(u*8.5-t*6.2+ph+v*.9)+.035*a*np.sin(u*17-t*9+v*2.4)); q[:,2]=base[:,2]-L*.16*u**1.6+L*.025*a*np.sin(u*7-t*5+ph); q[:,0]=base[:,0]*.95
        o.data.vertices.foreach_set('co',q.ravel()); o.data.update()
    return o,wave

# ---------------------------------------------------------------- rice
def rice(name, ripe=True, blades=38, pan=17, h=.95):
    g=(.36,.26,.05) if ripe else (.085,.17,.025); b=MB().m(mat('rl'+name,g,tuple(c*.6 for c in g),2.,.55,0,rand=.45,translucent=.45)); 
    for i in range(blades):
        a=R.uniform(0,tau); q=R.random()**.5*.13; x,y=q*C(a),q*S(a); a+=R.uniform(-.7,.7); L=h*R.uniform(.7,1.1); be=R.uniform(.12,.55)*L; dx,dy=C(a),S(a); w=.0075; P=[]
        for k in range(5): u=k/4; ww=w*(1-u*.9); xx,yy,zz=x+dx*be*u*u,y+dy*be*u*u,L*(u-.18*u**3*(be/L*2)); P.append(((xx-dy*ww,yy+dx*ww,zz),(xx+dy*ww,yy-dx*ww,zz)))
        b.loft([list(p) for p in P],close=False)
    if pan:
        c=(.52,.34,.075) if ripe else (.2,.26,.05); b.m(mat('rp'+name,c,tuple(q*.7 for q in c),6.,.6,0,rand=.3,translucent=.2))
        for i in range(pan):
            a=R.uniform(0,tau); dx,dy=C(a),S(a); x,y=R.uniform(-.09,.09),R.uniform(-.09,.09); z=h*R.uniform(.82,1.02); p=Vector((x+dx*.08,y+dy*.08,z)); e=.9
            for k in range(11):
                d=Vector((dx*C(e),dy*C(e),S(e))); p=p+d*.021; e-=.23
                for s in (-1,1): q=Vector((-dy*s,dx*s,-.35))*.013; o=p+q; b.add([tuple(o),tuple(o+d*.011+q*.6),tuple(o+d*.026-Vector((0,0,.006))),tuple(o+d*.012-q*.6)],[(0,1,2,3)])
    return b.obj(name,False)

# ---------------------------------------------------------------- factory
def machine():
    wh=mat('mwhite',(.7,.71,.7),(.62,.63,.62),2,.35,.05); tp=mat('mtop',(.42,.45,.42),(.36,.39,.37),2,.4,.05); st=mat('steelleg',(.22,.24,.26),None,2,.4,0,metal=.5); dk=mat('mdark',(.02,.02,.022),None,1,.5,0); bl=mat('mblue',(.03,.12,.32),None,1,.4,0); b=MB()
    b.m(tp).box(-.55,.55,.3,.86,.73,.765); b.m(st)
    for x in (-.5,.5): b.box(x-.02,x+.02,.34,.38,0,.73); b.box(x-.02,x+.02,.78,.82,0,.73); b.box(x-.025,x+.025,.26,.88,0,.04)
    b.box(-.5,.5,.78,.81,.2,.24); b.m(wh).box(-.22,.3,.5,.68,.765,.81); b.box(.16,.29,.51,.67,.81,1.02); b.box(-.2,.29,.53,.65,.99,1.1); b.box(-.22,-.12,.53,.65,.87,1.1); b.m(bl).box(-.05,.14,.525,.53,1.02,1.07); b.m(dk).tube([(-.17,.59,.88),(-.17,.59,.81)],.008,5); b.T=Matrix.Translation((.32,.59,1.0))@Matrix.Rotation(math.pi/2,4,'Y'); b.m(dk,True).lathe([(.075,0),(.075,.03),(.02,.035)],0,0,16); b.at()
    b.m(st).tube([(.4,.8,.76),(.4,.8,1.42)],.01,5); b.m(mat('ledm',(1,1,1),None,1,.5,0,emit=((1,.95,.85),6))).box(-.12,-.02,.52,.54,.985,.99)
    for i,c in enumerate(((.6,.05,.05),(.05,.25,.5))): b.m(mat(f'spool{i}',c,None,2,.7,0),True).lathe([(.035,1.2),(.028,1.33),(.01,1.34)],.33+i*.14,.8,8)
    return b.obj('machine',False)
def cloth(name,c):
    b=MB().m(mat('cl%s'%(c,),c,tuple(q*.65 for q in c),4,.9,.3),True); g=11
    for lay in range(3): b.loft([[(-.2+.4*i/g+.02*S(j*2+lay),-.15+.3*j/g,.02+lay*.028+.02*S(i*1.3+lay)*S(j*1.1+lay*2)) for i in range(g+1)] for j in range(g+1)],close=False)
    return b.obj(name,False)
def shirt(name,c):
    m=mat('cl%s'%(c,),c,tuple(q*.65 for q in c),4,.9,.3); b=MB().m(m,True); e=lambda z,w,d:[(w*C(a)*(1+.03*C(a*7+z*9)),d*S(a),z) for a in (tau*k/22 for k in range(22))]
    b.loft([e(-.8,.25,.05),e(-.5,.245,.05),e(-.25,.24,.055),e(-.1,.23,.045),e(-.03,.12,.035),e(0,.075,.03)],cap=False)
    for s in (-1,1): b.tube([(s*.19,0,-.1),(s*.33,0,-.3)],[.07,.075],10)
    b.m(mat('steelleg'),True).tube([(-.18,0,-.06),(0,0,.03),(.18,0,-.06)],.007,4); b.tube([(0,0,.03),(0,0,.16)],.006,4); return b.obj(name,False)

# ---------------------------------------------------------------- city
def car(name,c,bus=False):
    p=mat('car%s'%(c,),c,None,2,.3,0,spec=.6); gl=mat('cglass',(.015,.02,.025),None,1,.1,0,spec=.8); dk=mat('mdark',(.02,.02,.022),None,1,.5,0); hd=mat('head',(1,1,1),None,1,.5,0,emit=((1,.9,.7),45)); tl=mat('tail',(1,.05,.03),None,1,.5,0,emit=((1,.02,.01),5)); iw=mat('buswin',(1,.8,.5),None,1,.5,0,emit=((1,.72,.4),.9)); b=MB()
    L,W,h=(9.5,2.5,2.9) if bus else (4.3,1.75,.95); b.m(p).box(-W/2,W/2,-L/2,L/2,.35,h)
    if bus:
        for s in (-1,1):
            for i in range(7): b.m(iw).box(s*W/2-.02,s*W/2+.02,-L/2+.6+i*1.2,-L/2+1.6+i*1.2,1.5,2.4)
        b.m(iw).box(-1,1,L/2-.02,L/2+.02,1.4,2.4); b.box(-1,1,-L/2-.02,-L/2+.02,1.6,2.4)
    else: b.m(gl).loft([[(x*W/2*q,y,z) for x,y in ((-1,y0),(1,y0),(1,y1),(-1,y1))] for q,y0,y1,z in ((.95,-1.7,1.1,h),(.78,-1.2,.45,1.45))])
    for s in (-1,1):
        b.m(hd).box(s*W*.36-.16,s*W*.36+.16,L/2-.01,L/2+.04,.62,.82); b.m(tl).box(s*W*.4-.14,s*W*.4+.14,-L/2-.04,-L/2+.01,.68,.86); b.m(dk)
        for y in (-L*.32,L*.32): b.T=Matrix.Translation((s*W/2-.1,y,.34))@Matrix.Rotation(math.pi/2,4,'Y'); b.lathe([(.34,-.1),(.34,.1)],0,0,12); b.at()
    return b.obj(name,False)

_person=lib.person
def person(name, shirt=(.6,.55,.45), lungi=(.12,.16,.3), pose='stand', pole=False, bare=False, sari=False):
    """library figure with a proper hairline / veil, ears, nose, eyes and hands"""
    o=_person(name,shirt,lungi,pose,pole,bare,sari); me=o.data; b=MB(); b.mats=list(me.materials); hair=_M_('hair'); cl=_M_('c%s'%(shirt,)); dz=-.52 if pose=='sit' else 0
    b.v=[tuple(v.co) for v in me.vertices]
    for p in me.polygons:
        m=b.mats[p.material_index]; z=sum(b.v[i][2] for i in p.vertices)/len(p.vertices)-dz
        if m==hair or (sari and m==cl and z>1.36 and max(b.v[i][2] for i in p.vertices)-dz>1.5): continue
        b.f.append(list(p.vertices)); b.mi.append(p.material_index); b.smooth.append(p.use_smooth)
    b.at(0,0,dz); sk=_M_('skin'); dk=mat('eye',(.012,.01,.01),None,2,.3,0); ball=lambda x,y,z,rx,ry,rz,n=10:b.loft([ring(x,y,z+rz*C(p),max(.002,rx*S(p)),max(.002,ry*S(p)),n) for p in (3.1,2.6,2.1,1.57,1.0,.5,.05)])
    b.m(sk,True); ball(0,.118,1.645,.014,.018,.024); ball(0,.095,1.60,.03,.022,.012); ball(0,.075,1.572,.035,.035,.025)
    for s in (-1,1):
        b.m(sk,True); ball(s*.086,.012,1.655,.012,.022,.032); b.m(dk,True); ball(s*.033,.098,1.675,.014,.009,.007); ball(s*.034,.099,1.698,.021,.008,.005)
        if not pole: b.m(sk,True); ball(s*.24,.115,.885,.026,.03,.05)
    if sari: b.m(cl,True).loft([ring(0,-.045,1.24,.215,.12,18),ring(0,-.045,1.4,.205,.115,18),ring(0,-.05,1.5,.13,.105,18),ring(0,-.042,1.6,.112,.108,18),ring(0,-.034,1.7,.108,.112,18),ring(0,-.028,1.775,.088,.098,18),ring(0,-.026,1.815,.05,.058,18),ring(0,-.026,1.828,.008,.01,18)])
    else: b.m(hair,True).loft([ring(0,-.022+.0*p,1.7+.103*C(p),max(.002,.092*S(p)),max(.002,.104*S(p)),18) for p in (2.75,2.3,1.9,1.57,1.2,.8,.4,.05)])
    b.at(); return b.obj(name,False)
def _M_(k): return lib._M[k]
