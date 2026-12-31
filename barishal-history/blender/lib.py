"""Procedural asset library (Blender/Cycles) for the Barishal history film."""
import bpy, math, random, os
import numpy as np
from mathutils import Matrix, Vector, noise
R = random.Random(7)
FOG = {}          # set by world(): color, dens, h
tau = math.tau

def reset(seed=7):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    R.seed(seed); _M.clear()
    return bpy.context.scene
_M = {}

# ---------------------------------------------------------------- node helpers
class N:
    def __init__(s, nt): s.nt = nt; s.nt.nodes.clear()
    def __call__(s, typ, _in=None, **kw):
        n = s.nt.nodes.new(typ)
        for k, v in kw.items(): setattr(n, k, v)
        for k, v in (_in or {}).items():
            sock = n.inputs[k]
            if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, sock)
            else: sock.default_value = v
        return n
    def math(s, op, a, b=0.0, clamp=False):
        n = s('ShaderNodeMath', {0: a, 1: b}, operation=op); n.use_clamp = clamp
        return n.outputs[0]
    def mix(s, f, a, b, blend='MIX'):
        n = s('ShaderNodeMix', data_type='RGBA', blend_type=blend)
        for sock, v in ((n.inputs[0], f), (n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, sock)
            else: sock.default_value = v if not isinstance(v, tuple) else rgba(v)
        return n.outputs[2]
    def ramp(s, f, stops):
        n = s('ShaderNodeValToRGB', {0: f}); e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for el, (p, c) in zip(e, stops): el.position = p; el.color = rgba(c) if isinstance(c, tuple) else (c, c, c, 1)
        return n.outputs[0]
    def noise(s, vec, scale, detail=4, rough=.55, **kw):
        return s('ShaderNodeTexNoise', {'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough}, **kw).outputs[0]
def rgba(c): return (*c, 1) if len(c) == 3 else c

def finish(n, shader, fog=True):
    """distance + height fog, camera rays only: free aerial perspective"""
    out = n('ShaderNodeOutputMaterial')
    if fog and FOG:
        d = n('ShaderNodeCameraData').outputs['View Distance']
        z = n('ShaderNodeSeparateXYZ', {0: n('ShaderNodeNewGeometry').outputs['Position']}).outputs[2]
        hz = n.math('EXPONENT', n.math('MULTIPLY', n.math('MAXIMUM', z, 0.), -1/FOG['h']))
        k = n.math('ADD', n.math('MULTIPLY', hz, FOG['low']), FOG['dens'])
        f = n.math('SUBTRACT', 1., n.math('EXPONENT', n.math('MULTIPLY', n.math('MULTIPLY', d, k), -1.)))
        f = n.math('MULTIPLY', f, n('ShaderNodeLightPath').outputs['Is Camera Ray'])
        e = n('ShaderNodeEmission', {0: rgba(FOG['color']), 1: 1.})
        shader = n('ShaderNodeMixShader', {0: f, 1: shader, 2: e.outputs[0]}).outputs[0]
    n.nt.links.new(shader, out.inputs[0])

def mat(name, c1=(.5,.5,.5), c2=None, scale=3., rough=.8, bump=.3, brick=None, moss=0., spec=.3,
        emit=None, metal=0., rand=0., translucent=0., streak=None, bands=None):
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = N(m.node_tree)
    vec = n('ShaderNodeTexCoord').outputs['Object']
    sx = n('ShaderNodeSeparateXYZ', {0: vec})
    c2 = c2 or tuple(x*.6 for x in c1)
    n1 = n.noise(vec, scale, 6, .6)
    col = n.mix(n.ramp(n1, [(.3, 0.), (.7, 1.)]), c1, c2)
    hgt = n1
    if brick:
        bv = n('ShaderNodeCombineXYZ', {0: n.math('ADD', sx.outputs[0], sx.outputs[1]), 1: sx.outputs[2]}).outputs[0]
        b = n('ShaderNodeTexBrick', {'Vector': bv, 'Color1': rgba(c1), 'Color2': rgba(c2), 'Mortar': rgba(tuple(x*.55+.03 for x in c2)),
              'Scale': 1., 'Mortar Size': brick*.05, 'Brick Width': brick, 'Row Height': brick*.32})
        col = n.mix(n.ramp(n1, [(.35, 0.), (.7, .55)]), b.outputs[0], tuple(x*.45 for x in c2))
        hgt = n.math('SUBTRACT', n.math('MULTIPLY', n1, .5), b.outputs[1])
    if streak:   # thatch / planks: stretched noise along given scale vector
        sv = n('ShaderNodeVectorMath', {0: vec, 1: streak}, operation='MULTIPLY').outputs[0]
        st = n.noise(sv, 1., 4, .6)
        col = n.mix(n.ramp(st, [(.35, 0.), (.65, 1.)]), col, tuple(x*.45 for x in c2)); hgt = st
    if bands:
        w = n('ShaderNodeTexWave', {'Vector': vec, 'Scale': bands}, wave_type='BANDS', bands_direction='Z').outputs[1]
        hgt = n.math('ADD', hgt, w); col = n.mix(n.math('MULTIPLY', w, .35), tuple(x*.5 for x in c2), col) if False else col
    if moss:     # rain streaks and damp growth
        mv = n('ShaderNodeVectorMath', {0: vec, 1: (1.3, 1.3, .16)}, operation='MULTIPLY').outputs[0]
        f = n.ramp(n.noise(mv, 1.6, 7, .65), [(.47, 0.), (.66, 1.)])
        col = n.mix(n.math('MULTIPLY', f, moss), col, (.035, .04, .025))
    if rand:
        ri = n('ShaderNodeObjectInfo').outputs['Random']
        hs = n('ShaderNodeHueSaturation', {'Hue': n.math('ADD', .5, n.math('MULTIPLY', n.math('SUBTRACT', ri, .5), rand*.12)),
              'Value': n.math('ADD', 1-rand*.5, n.math('MULTIPLY', ri, rand)), 'Color': col})
        col = hs.outputs[0]
    inp = {'Base Color': col, 'Roughness': rough, 'Specular IOR Level': spec, 'Metallic': metal}
    if bump: inp['Normal'] = n('ShaderNodeBump', {'Height': hgt, 'Strength': bump, 'Distance': .05}).outputs[0]
    if emit: inp['Emission Color'] = rgba(emit[0]); inp['Emission Strength'] = emit[1]
    p = n('ShaderNodeBsdfPrincipled', inp); p.name = 'P'; sh = p.outputs[0]
    if translucent:
        t = n('ShaderNodeBsdfTranslucent', {0: n.mix(.5, col, (.25, .3, .03))}).outputs[0]
        sh = n('ShaderNodeMixShader', {0: translucent, 1: sh, 2: t}).outputs[0]
    finish(n, sh); _M[name] = m
    return m

def emission(m): return m.node_tree.nodes['P'].inputs['Emission Strength']

# ---------------------------------------------------------------- mesh builder
class MB:
    def __init__(s): s.v=[]; s.f=[]; s.mi=[]; s.mats=[]; s.T=Matrix(); s.cur=0; s.smooth=[]; s.sm=False
    def m(s, material, smooth=False):
        if material not in s.mats: s.mats.append(material)
        s.cur = s.mats.index(material); s.sm = smooth; return s
    def at(s, x=0, y=0, z=0, rz=0, sc=1): s.T = Matrix.Translation((x,y,z)) @ Matrix.Rotation(rz,4,'Z') @ Matrix.Scale(sc,4); return s
    def add(s, vs, fs):
        o = len(s.v); s.v += [tuple(s.T @ Vector(p)) for p in vs]
        for f in fs: s.f.append([i+o for i in f]); s.mi.append(s.cur); s.smooth.append(s.sm)
    def box(s, x0,x1,y0,y1,z0,z1):
        s.add([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],
              [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def loft(s, rings, close=True, cap=True):
        n = len(rings[0]); vs = [p for r in rings for p in r]; fs = []
        for i in range(len(rings)-1):
            for j in range(n if close else n-1):
                k = (j+1) % n; fs.append((i*n+j, i*n+k, (i+1)*n+k, (i+1)*n+j))
        if cap and close: fs += [tuple(range(n))[::-1], tuple(range((len(rings)-1)*n, len(rings)*n))]
        s.add(vs, fs)
    def lathe(s, prof, x=0, y=0, seg=16):
        s.loft([[(x+r*math.cos(a), y+r*math.sin(a), z) for a in (tau*i/seg for i in range(seg))] for r, z in prof])
    def tube(s, pts, rad, seg=7):
        rings = []
        for i, p in enumerate(pts):
            p = Vector(p); d = (Vector(pts[min(i+1,len(pts)-1)]) - Vector(pts[max(i-1,0)])).normalized()
            a = d.cross(Vector((0.1,.03,1)) if abs(d.z) < .95 else Vector((1,0,0))).normalized(); b = d.cross(a)
            r = rad[i] if isinstance(rad, (list,tuple)) else rad
            rings.append([tuple(p + a*r*math.cos(tau*k/seg) + b*r*math.sin(tau*k/seg)) for k in range(seg)])
        s.loft(rings)
    def obj(s, name, link=True):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.mi); me.polygons.foreach_set('use_smooth', s.smooth); me.update()
        o = bpy.data.objects.new(name, me)
        if link: bpy.context.collection.objects.link(o)
        return o

def inst(src, x, y, z=0, rz=None, sc=1, tilt=0):
    o = bpy.data.objects.new(src.name, src.data); bpy.context.collection.objects.link(o)
    o.location = (x,y,z); o.scale = (sc,)*3
    o.rotation_euler = (R.uniform(-tilt,tilt), R.uniform(-tilt,tilt), R.uniform(0,tau) if rz is None else rz)
    return o

# ---------------------------------------------------------------- world / light / camera
def world(sun_el, sun_az, sky=1., sun=3., suncol=(1,.8,.6), fog=(.6,.6,.6), dens=.002, low=.0, h=6., clouds=.5,
          cloudcol=(1,1,1), cloudark=(.4,.42,.5), tint=None, haze=6., soft=1.5):
    """sun_az: degrees, 0 = +Y, clockwise. fog = scene-linear colour at the horizon."""
    FOG.clear(); FOG.update(color=fog, dens=dens, low=low, h=h)
    sc = bpy.context.scene; w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; n = N(w.node_tree)
    s = n('ShaderNodeTexSky', sky_type='MULTIPLE_SCATTERING')
    s.sun_disc = False; s.sun_elevation = math.radians(sun_el); s.sun_rotation = math.radians(sun_az); s.aerosol_density = 2.
    d = n('ShaderNodeTexCoord').outputs['Generated']; x = n('ShaderNodeSeparateXYZ', {0: d}).outputs
    col = n.mix(1., s.outputs[0], (sky,)*3, 'MULTIPLY')
    if tint: col = n.mix(tint[1], col, tint[0])
    zz = n.math('ADD', n.math('MAXIMUM', x[2], 0.), .12)
    uv = n('ShaderNodeCombineXYZ', {0: n.math('DIVIDE', x[0], zz), 1: n.math('DIVIDE', x[1], zz)}).outputs[0]
    off = n('ShaderNodeVectorMath', {0: uv, 1: (0,0,0)}, operation='ADD'); off.name = 'cloudoff'
    c = n.noise(off.outputs[0], 1.1, 9, .58)
    a = n.ramp(c, [(max(0,.62-clouds*.35), 0.), (.78-clouds*.2, 1.)])
    cc = n.mix(n.ramp(n.noise(off.outputs[0], 2.1, 6, .6), [(.35, 0.), (.65, 1.)]), cloudark, cloudcol)
    col = n.mix(n.math('MULTIPLY', a, .9), col, cc)
    # glow round the sun
    sd = Vector((math.sin(math.radians(sun_az))*math.cos(math.radians(sun_el)), math.cos(math.radians(sun_az))*math.cos(math.radians(sun_el)), math.sin(math.radians(sun_el))))
    dot = n('ShaderNodeVectorMath', {0: d, 1: tuple(sd)}, operation='DOT_PRODUCT').outputs[1]
    g = n.math('POWER', n.math('MAXIMUM', dot, 0.), 60.); g2 = n.math('POWER', n.math('MAXIMUM', dot, 0.), 2500.)
    col = n.mix(1., col, n.mix(g, (0,0,0), tuple(x*sun*.35 for x in suncol)), 'ADD')
    col = n.mix(1., col, n.mix(g2, (0,0,0), tuple(x*sun*3 for x in suncol)), 'ADD')
    f = n.math('EXPONENT', n.math('MULTIPLY', n.math('MAXIMUM', x[2], 0.), -haze))
    col = n.mix(f, col, n.mix(n.math('MULTIPLY', g, .7), fog, tuple(min(1.5,fog[i]+suncol[i]*sun*.2) for i in range(3))))
    bg = n('ShaderNodeBackground', {0: col, 1: 1.}); bg.name = 'BG'
    n('ShaderNodeOutputWorld', {0: bg.outputs[0]})
    l = bpy.data.lights.new('Sun', 'SUN'); l.energy = sun; l.color = suncol; l.angle = math.radians(soft)
    o = bpy.data.objects.new('Sun', l); bpy.context.collection.objects.link(o)
    o.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler()
    return o, bg, off

def camera(lens=35, fstop=None, focus=20):
    c = bpy.data.cameras.new('C'); c.lens = lens; c.clip_end = 5000
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus
    o = bpy.data.objects.new('C', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o
    return o
def look(c, pos, tgt):
    c.location = pos; c.rotation_euler = (Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def lerp(a, b, u): return tuple(x+(y-x)*u for x, y in zip(a, b))
def ease(u): u = min(1, max(0, u)); return u*u*(3-2*u)

def lamp(x,y,z, e, col=(1,.6,.25), r=.15):
    l = bpy.data.lights.new('L','POINT'); l.energy=e; l.color=col; l.shadow_soft_size=r
    o = bpy.data.objects.new('L',l); bpy.context.collection.objects.link(o); o.location=(x,y,z); return o

# ---------------------------------------------------------------- water
def water(size=1500, col=(.05,.055,.03), rough=.04, chop=.35, wscale=.5, ocean=None, y0=0):
    m = bpy.data.materials.new('water'); m.use_nodes = True; n = N(m.node_tree)
    pos = n('ShaderNodeNewGeometry').outputs['Position']
    def wave(sc, st, sp):
        v = n('ShaderNodeVectorMath', {0: pos, 1: (0,0,0)}, operation='ADD'); v.name = f'off{sp}'
        q = n('ShaderNodeVectorMath', {0: v.outputs[0], 1: st}, operation='MULTIPLY').outputs[0]
        return n.noise(q, sc, 3, .55)
    h = n.math('ADD', n.math('MULTIPLY', wave(wscale, (.55,1.4,1), 1), 1.), n.math('MULTIPLY', wave(wscale*4.3, (.8,1.2,1), 2), .28))
    d = n('ShaderNodeCameraData').outputs['View Distance']
    st = n.math('DIVIDE', chop, n.math('ADD', 1., n.math('MULTIPLY', d, .006)))
    nor = n('ShaderNodeBump', {'Height': h, 'Strength': st, 'Distance': .6}).outputs[0]
    base = rgba(col)
    if ocean:   # foam on steep crests
        z = n('ShaderNodeSeparateXYZ', {0: pos}).outputs[2]
        fo = n.math('MULTIPLY', n.ramp(n.math('DIVIDE', z, ocean['scale']*1.3), [(.5, 0.), (1., 1.)]), n.ramp(n.noise(pos, 1.1, 8, .72), [(.52, 0.), (.68, .9)]))
        base = n.mix(fo, col, (.55,.6,.6))
        rough = n.math('ADD', rough, n.math('MULTIPLY', fo, .6))
    p = n('ShaderNodeBsdfPrincipled', {'Base Color': base, 'Roughness': rough, 'IOR': 1.33, 'Normal': nor}).outputs[0]
    finish(n, p)
    b = MB().m(m, True)
    if ocean:
        N_=ocean['n']; L=ocean['size']
        b.add([(L*(i/N_-.5), L*(j/N_-.5)+y0, 0) for j in range(N_+1) for i in range(N_+1)],
              [(j*(N_+1)+i, j*(N_+1)+i+1, (j+1)*(N_+1)+i+1, (j+1)*(N_+1)+i) for j in range(N_) for i in range(N_)])
        b.add([(-size,-size,-2.5),(size,-size,-2.5),(size,size,-2.5),(-size,size,-2.5)], [(0,1,2,3)])
        o = b.obj('Water')
    else:
        b.add([(-size,-size,0),(size,-size,0),(size,size,0),(-size,size,0)], [(0,1,2,3)]); o = b.obj('Water')
    def upd(t):
        for sp, v in ((1,(.35,.5,.12)),(2,(-.3,.7,.3))):
            m.node_tree.nodes[f'off{sp}'].inputs[1].default_value = tuple(c*t for c in v)
    return o, upd

def gerstner(waves):
    """returns height+slope function shared by the storm sea and everything floating on it"""
    def h(x, y, t):
        return sum(A*math.sin((x*dx+y*dy)*tau/L + w*t + p) for A,L,dx,dy,w,p in waves)
    return h

# ---------------------------------------------------------------- terrain
def terrain(x0,x1,y0,y1, res, hf, material, name='Terrain'):
    nx=int((x1-x0)/res); ny=int((y1-y0)/res); b=MB().m(material, True)
    b.v=[(x0+(x1-x0)*i/nx, y0+(y1-y0)*j/ny, hf(x0+(x1-x0)*i/nx, y0+(y1-y0)*j/ny)) for j in range(ny+1) for i in range(nx+1)]
    for j in range(ny):
        for i in range(nx):
            k=j*(nx+1)+i; b.f.append((k,k+1,k+nx+2,k+nx+1)); b.mi.append(0); b.smooth.append(True)
    return b.obj(name)
def fbm(x,y,s=1.,o=4): return noise.fractal((x*s,y*s,3.1), 1., 2., o)
def ground_mat(name='ground', grass=(.06,.09,.02), dry=(.13,.12,.04), mud=(.12,.085,.05), level=.5, band=.35):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=N(m.node_tree)
    pos=n('ShaderNodeNewGeometry').outputs['Position']; z=n('ShaderNodeSeparateXYZ',{0:pos}).outputs[2]
    a=n.noise(pos,.35,6,.6); f=n.noise(pos,9,5,.7)
    g=n.mix(n.ramp(a,[(.35,0.),(.65,1.)]),grass,dry); g=n.mix(n.ramp(f,[(.35,.0),(.65,.6)]),g,tuple(c*.35 for c in grass))
    mu=n.mix(n.ramp(f,[(.3,0.),(.7,1.)]),mud,tuple(c*.6 for c in mud))
    e=n.math('ADD',z,n.math('MULTIPLY',n.math('SUBTRACT',a,.5),1.2))
    k=n.ramp(n.math('DIVIDE',n.math('SUBTRACT',e,level-band),band*2),[(0.,0.),(1.,1.)])
    col=n.mix(k,mu,g); wet=n.ramp(z,[(.0,0.),(.35,1.)]); col=n.mix(wet,tuple(c*.35 for c in mud),col)
    ro=n.math('ADD',.3,n.math('MULTIPLY',wet,.6))
    p=n('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':ro,'Specular IOR Level':.25,'Normal':n('ShaderNodeBump',{'Height':f,'Strength':.6,'Distance':.12}).outputs[0]}).outputs[0]
    finish(n,p); return m

# ---------------------------------------------------------------- plants
def palm(h=11, wind=0., name='palm', fronds=24, lean=1.5):
    b=MB(); trunk=mat('trunk',(.2,.16,.11),(.1,.08,.06),2.,.9,.9,bands=2.6)
    leaf=mat('palmleaf',(.07,.12,.022),(.035,.07,.014),1.5,.38,0,rand=.5,translucent=.3,spec=.5)
    dead=mat('palmdead',(.2,.13,.05),(.1,.06,.03),2.,.8,0,translucent=.2)
    pts=[(lean*(u**1.8)+wind*h*.32*u*u, .25*math.sin(u*4), h*u*(1-.12*wind*u)) for u in (i/12 for i in range(13))]
    b.m(trunk,True).tube(pts,[.24-.11*i/12+(.14 if i==0 else 0) for i in range(13)],8)
    top=Vector(pts[-1])
    b.m(mat('coco',(.12,.13,.03),(.08,.05,.02),3.,.5,0),True)
    for i in range(7):
        a=R.uniform(0,tau); c=top+Vector((.32*math.cos(a),.32*math.sin(a),-.3-R.random()*.2)); r=.15
        b.loft([[tuple(c+Vector((r*math.sin(p)*math.cos(q),r*math.sin(p)*math.sin(q),r*1.2*math.cos(p)))) for q in (tau*k/7 for k in range(7))] for p in (.2,.8,1.57,2.3,2.95)])
    for i in range(fronds):
        a=i*2.39996+R.uniform(-.15,.15); el=1.25-1.75*(i/fronds)+R.uniform(-.1,.1); L=R.uniform(3.6,4.7)
        d=Vector((math.cos(a),math.sin(a),0)); p=top.copy(); path=[p.copy()]; dirs=[]
        e=el; S=16
        for k in range(S):
            v=d*math.cos(e)+Vector((0,0,math.sin(e))); 
            if wind: v=(v+Vector((wind*1.7*(k/S+.25),0,0))).normalized()
            p=p+v*(L/S); path.append(p.copy()); dirs.append(v); e-=.11+.05*k/S
        mt=dead if (i>fronds-4) else leaf
        b.m(mt).tube([tuple(q) for q in path],[.035*(1-k/(S+3)) for k in range(S+1)],3)
        for k in range(2,S):
          for hs in (0,.5):
            q=path[k].lerp(path[k+1],hs); v=dirs[k]; u=(k+hs)/S
            side=v.cross(Vector((0,0,1))); side=side.normalized() if side.length>.01 else Vector((1,0,0)); up=side.cross(v)
            ll=1.0*math.sin(math.pi*min(1,u*.86+.16))**.7+.12
            for sg in (-1,1):
                w=(side*sg*.85+v*.5+up*(.12-R.uniform(.1,.55))+Vector((wind*.8,0,0))).normalized()
                t1=q+w*ll*.55+Vector((0,0,-.03)); t2=q+w*ll+Vector((0,0,-.24*ll)); hw=v*.034
                b.add([tuple(q-hw*.5),tuple(q+hw*.5),tuple(t1+hw),tuple(t1-hw),tuple(t2)],[(0,1,2,3),(3,2,4)])
    return b.obj(name,False)

def tree(h=9, spread=4.5, n=9000, name='tree', col=(.05,.085,.018), wind=0., ls=.2):
    b=MB(); bark=mat('bark',(.13,.1,.07),(.06,.045,.03),2.,.95,.8)
    leaf=mat('leaf'+name,col,tuple(c*.5 for c in col),.8,.45,0,rand=.5,translucent=.3,spec=.4)
    tips=[]; b.m(bark,True)
    def grow(p,d,L,r,lev):
        pts=[tuple(p)]; q=p.copy()
        for k in range(4):
            d=(d+Vector((R.uniform(-.2,.2)+wind*.15,R.uniform(-.2,.2),R.uniform(-.02,.14)))).normalized(); q=q+d*L/4; pts.append(tuple(q))
        b.tube(pts,[r*(1-.1*k) for k in range(5)],7 if lev<2 else 4)
        if lev>=3: tips.append(q); return
        for k in range(R.choice((3,3,4))):
            a=R.uniform(0,tau); nd=(d*.75+Vector((math.cos(a),math.sin(a),R.uniform(.0,.5)))*(.6+spread*.03)).normalized()
            grow(q,nd,L*R.uniform(.62,.8),r*.6,lev+1)
    grow(Vector((0,0,-.2)),Vector((0,0,1)),h*.27,h*.03,0)
    b.m(leaf)
    for i in range(n):
        t=tips[i%len(tips)]*R.uniform(.8,1.02); v=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,.75))); v=v.normalized()*(R.random()**.4)*spread*.36
        c=t+v; a=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,.4)-.3)).normalized(); s=a.cross(Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1)))).normalized()
        l=ls*R.uniform(.7,1.3); b.add([tuple(c),tuple(c+a*l*.5+s*l*.28),tuple(c+a*l),tuple(c+a*l*.5-s*l*.28)],[(0,1,2,3)])
    return b.obj(name,False)

def bush(name='bush', h=2.2, w=2.6, n=2600, col=(.045,.08,.018)):
    b=MB().m(mat('leaf'+name,col,tuple(c*.45 for c in col),.8,.5,0,rand=.6,translucent=.3,spec=.4))
    bl=[(R.gauss(0,w*.35),R.gauss(0,w*.35),R.uniform(.25,.65)*h) for _ in range(6)]
    for i in range(n):
        c0=Vector(R.choice(bl)); v=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized()*(R.random()**.35)*w*.34; c=c0+v
        a=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,.6))).normalized(); s=a.cross(Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1)))).normalized(); l=R.uniform(.14,.3)
        b.add([tuple(c),tuple(c+a*l*.5+s*l*.28),tuple(c+a*l),tuple(c+a*l*.5-s*l*.28)],[(0,1,2,3)])
    return b.obj(name,False)

def banana(name='banana'):
    b=MB(); g=mat('banana',(.09,.16,.03),(.05,.1,.02),1.,.4,0,rand=.3,translucent=.4)
    b.m(g,True).tube([(0,0,0),(.03,0,1.2),(0,.03,2.3)],[.14,.11,.07],7)
    for i in range(9):
        a=i*2.4; d=Vector((math.cos(a),math.sin(a),0)); s=Vector((-d.y,d.x,0)); e=1.25-.09*i; p=Vector((0,0,2.2)); row=[]
        for k in range(9):
            w=.3*math.sin(math.pi*min(1,(k+.6)/9))**.6; row.append([tuple(p-s*w+Vector((0,0,.09))),tuple(p),tuple(p+s*w+Vector((0,0,.09)))])
            p=p+(d*math.cos(e)+Vector((0,0,math.sin(e))))*.28; e-=.2
        b.loft(row,close=False)
    return b.obj(name,False)

def grass(name='grass', n=60, h=.6, r=.45, col=(.09,.13,.03)):
    b=MB().m(mat('gr'+name,col,tuple(c*.55 for c in col),2.,.6,0,rand=.5,translucent=.35))
    for i in range(n):
        a=R.uniform(0,tau); q=R.random()**.5*r; x,y=q*math.cos(a),q*math.sin(a); a=R.uniform(0,tau); L=h*R.uniform(.5,1.2); be=R.uniform(.1,.55)*L
        dx,dy=math.cos(a),math.sin(a); w=.014
        b.add([(x-dy*w,y+dx*w,0),(x+dy*w,y-dx*w,0),(x+dx*be*.35+dy*w,y+dy*be*.35-dx*w,L*.6),(x+dx*be*.35-dy*w,y+dy*be*.35+dx*w,L*.6),(x+dx*be,y+dy*be,L)],[(0,1,2,3),(3,2,4)])
    return b.obj(name,False)

def lily(name='lily', flower=True):
    b=MB().m(mat('pad',(.05,.11,.03),(.08,.09,.03),2.,.25,.2,rand=.5,spec=.5),True)
    for i in range(6):
        a=R.uniform(0,tau); q=R.uniform(.1,1.1); x,y=q*math.cos(a),q*math.sin(a); r=R.uniform(.22,.42); a0=R.uniform(0,tau)
        ring=[(x+r*math.cos(a0+.15+k*(tau-.3)/16),y+r*math.sin(a0+.15+k*(tau-.3)/16),.03+R.uniform(0,.03)) for k in range(17)]
        b.add([(x,y,.02)]+ring,[(0,k+1,k+2) for k in range(16)])
    if flower:
        pk=mat('shapla',(.85,.35,.5),(.9,.6,.7),3.,.5,0,translucent=.4)
        for f in range(2):
            x,y=R.uniform(-.7,.7),R.uniform(-.7,.7); b.m(pk)
            for lay,(cnt,el,L) in enumerate(((9,.35,.24),(8,.8,.22),(6,1.2,.17))):
                for k in range(cnt):
                    a=tau*k/cnt+lay*.3; d=Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el))); s=Vector((-math.sin(a),math.cos(a),0)); o=Vector((x,y,.14))
                    b.add([tuple(o),tuple(o+d*L*.5+s*.035),tuple(o+d*L),tuple(o+d*L*.5-s*.035)],[(0,1,2,3)])
            b.m(mat('stamen',(.8,.5,.05),None,3,.6,0)).lathe([(.02,.14),(.035,.2),(.01,.23)],x,y,8)
    return b.obj(name,False)

# ---------------------------------------------------------------- people (distant figures)
def person(name, shirt=(.6,.55,.45), lungi=(.12,.16,.3), pose='stand', pole=False, bare=False, sari=False):
    b=MB(); skin=mat('skin',(.2,.105,.06),(.15,.08,.045),4.,.55,0); hair=mat('hair',(.012,.01,.01),None,4,.5,0)
    cl=mat('c%s'%(shirt,),shirt,tuple(c*.75 for c in shirt),5.,.9,.2); lu=mat('c%s'%(lungi,),lungi,tuple(c*.7 for c in lungi),5.,.9,.2)
    def ring(cx,cy,z,rx,ry,n=12): return [(cx+rx*math.cos(tau*k/n),cy+ry*math.sin(tau*k/n),z) for k in range(n)]
    dz=0
    if pose=='sit':
        dz=-.52; b.m(lu,True).loft([ring(0,.12,.02,.3,.34),ring(0,.12,.16,.31,.35),ring(0,.04,.3,.2,.2),ring(0,0,.42,.16,.12)])
    else:
        for s in (-1,1): b.m(skin,True).tube([(s*.09,0,.02),(s*.1,0,.45)],[.045,.06]); b.box(s*.09-.045,s*.09+.045,-.06,.18,0,.06)
        lo=.08 if sari else .22
        b.m(lu,True).loft([ring(0,.01,lo,.21,.17),ring(0,0,.6,.19,.14),ring(0,0,.98,.165,.115)])
    b.T=b.T@Matrix.Translation((0,0,dz))
    b.m(skin if bare else cl,True).loft([ring(0,0,.93,.165,.115),ring(0,0,1.1,.16,.11),ring(0,0,1.3,.2,.125),ring(0,0,1.42,.19,.1),ring(0,0,1.48,.08,.07)])
    b.m(skin,True).tube([(0,0,1.44),(0,.01,1.56)],[.055,.052])
    b.loft([ring(0,.02+.02*0,1.66+.115*math.cos(p)*1.1,max(.004,.085*math.sin(p)),max(.004,.1*math.sin(p))) for p in (3.1,2.6,2.1,1.57,1.0,.5,.05)])
    b.m(hair,True).loft([ring(0,-.012,1.675+.12*math.cos(p),max(.004,.094*math.sin(p)),max(.004,.105*math.sin(p))) for p in (1.75,1.3,.8,.4,.05)])
    if sari: b.m(cl,True).loft([ring(0,-.05,1.3,.2,.1),ring(0,-.05,1.55,.13,.12),ring(0,-.03,1.79,.085,.1)])
    arm=cl if not bare else skin
    if pole:
        b.m(arm,True).tube([(-.2,0,1.4),(-.2,.2,1.25),(-.04,.36,1.35)],[.05,.045,.035]); b.tube([(.2,0,1.4),(.22,.2,1.12),(.02,.36,1.0)],[.05,.045,.035])
        b.m(mat('bamboo',(.3,.22,.1),(.2,.13,.06),3.,.6,.2),True).tube([(-.1,.4,3.1),(.02,.37,1.2),(.18,.32,-1.2)],.022,6)
    else:
        for s in (-1,1): b.m(arm,True).tube([(s*.2,0,1.4),(s*.25,-.01,1.15)],[.052,.045]); b.m(skin,True).tube([(s*.25,-.01,1.15),(s*.24,.1,.92)],[.04,.032])
    return b.obj(name,False)

# ---------------------------------------------------------------- boats
def hull(b, L, W, H, rise, m, n=28, k=9, inner=None, t=.06, flat=.55):
    def sec(u, off):
        w=(W/2)*max(.03,(1-abs(u)**2.6))-off; keel=rise*.82*abs(u)**3.2+off*.5; top=H+rise*abs(u)**2.6; w=max(w,.015)
        return [(w*math.copysign(abs(s)**flat,s), u*L/2, keel+(top-keel)*abs(s)**2.6) for s in (2*i/(k-1)-1 for i in range(k))]
    us=[2*i/n-1 for i in range(n+1)]
    b.m(m,True).loft([sec(u,0) for u in us],close=False); b.m(inner or m,True).loft([sec(u,t) for u in us],close=False)
    for s in (0,-1): b.tube([Vector(sec(u,0)[s])+Vector((0,0,.0)) for u in us],.05,5)

def nouka(name='nouka', L=9, W=1.9, sail=None, hood=True, cargo=False):
    b=MB(); wd=mat('boatwood',(.075,.045,.028),(.03,.02,.014),1.5,.55,.5,streak=(9,.8,9)); inn=mat('boatin',(.2,.13,.075),(.1,.065,.04),2.,.75,.4,streak=(10,.8,3))
    hull(b,L,W,.62,L*.11,wd,inner=inn)
    b.m(inn).box(-W*.4,W*.4,-L*.36,L*.36,.34,.4)
    if hood:
        th=mat('hood',(.36,.26,.13),(.2,.13,.06),4.,.9,.8,streak=(2,14,14)); y0,y1=-L*.24,L*.1; r=W*.45
        for rr,mm in ((r,th),(r-.04,th)): b.m(mm,True).loft([[(rr*math.cos(a),y,.5+1.12*r*math.sin(a)) for a in (math.pi*i/14 for i in range(15))] for y in (y0+(y1-y0)*j/6 for j in range(7))],close=False)
        for y in (y0,(y0+y1)/2,y1): b.m(mat('bamboo',(.3,.22,.1),(.2,.13,.06),3.,.6,.2),True).tube([(1.03*r*math.cos(a),y,.5+1.16*r*math.sin(a)) for a in (math.pi*i/12 for i in range(13))],.025,5)
    if cargo:
        b.m(mat('sack',(.36,.28,.17),(.25,.18,.1),3,.95,.4),True)
        for i in range(14):
            x,y,z=R.uniform(-.5,.5),R.uniform(L*.13,L*.27),.5+.22*(i//6); b.loft([[(x+.24*q*math.cos(tau*k/9),y+.36*q*math.sin(tau*k/9),z+dz) for k in range(9)] for q,dz in ((.5,0),(1,.06),(1,.17),(.5,.24))])
    if sail:
        bm=mat('bamboo',(.3,.22,.1),(.2,.13,.06),3.,.6,.2); mh=L*.72; my=L*.13
        b.m(bm,True).tube([(0,my,.3),(0,my,mh)],[.07,.045])
        sm=mat('sail%s'%(sail,),sail,tuple(c*.55 for c in sail),.8,.9,.25,translucent=.45,streak=(.2,.2,3.2))
        w0,w1,z0,z1=L*.24,L*.2,L*.17,L*.68; b.tube([(-w1-.2,my+.1,z1),(w1+.2,my+.1,z1)],.04); b.tube([(-w0-.1,my+.1,z0),(w0+.1,my+.1,z0)],.035)
        G=14; rows=[]
        for j in range(G+1):
            v=j/G; w=w0+(w1-w0)*v; rows.append([(w*(2*i/G-1),my+.1+L*.12*math.sin(math.pi*v)**.8*(1-.55*(2*i/G-1)**2)+.03*math.sin(i*2.1+j),z0+(z1-z0)*v) for i in range(G+1)])
        b.m(sm,True).loft(rows,close=False)
        for s in (-1,1): b.m(bm).tube([(0,my,mh-.1),(s*W*.45,-L*.3,.7)],.012,3)
    b.m(wd,True).tube([(.35,-L*.4,1.9),(.45,-L*.52,.6),(.5,-L*.56,-.3)],[.03,.035,.03]); b.box(.42,.5,-L*.6,-L*.53,-.7,.35)
    return b.obj(name,False)

# ---------------------------------------------------------------- buildings
def arcade(b, wall, trim, bays, bw, z0, fh, depth=.45, ow=.34, spring=.5, sill=0., seg=10, col=False):
    """row of real arched openings in the xz-plane, front at y=0, going +y by depth"""
    for i in range(bays):
        x=i*bw; cx=x+bw/2; r=bw*ow; zs=z0+fh*spring; zt=z0+fh
        b.m(wall).box(x,cx-r,0,depth,z0,zt); b.box(cx+r,x+bw,0,depth,z0,zt)
        if sill: b.box(cx-r,cx+r,.08,depth-.08,z0,z0+sill)
        top=[(cx-r*math.cos(math.pi*k/seg),zs+r*math.sin(math.pi*k/seg)) for k in range(seg+1)]
        vs=[];fs=[]
        for (xx,zz) in top: vs+=[(xx,0,zz),(xx,0,zt),(xx,depth,zz),(xx,depth,zt)]
        for k in range(seg): o=k*4; fs+=[(o,o+4,o+5,o+1),(o,o+2,o+6,o+4),(o+2,o+3,o+7,o+6)]
        b.add(vs,fs)
        b.m(trim)
        o1=[];
        for k in range(seg+1):
            a=math.pi*k/seg; o1.append([(cx-(r+q)*math.cos(a),y,zs+(r+q)*math.sin(a)) for q,y in ((0,.02),(0,-.05),(.14,-.05),(.14,0))])
        b.loft(o1,close=False); b.box(cx-r-.16,cx-r+.02,-.06,depth*.5,zs-.12,zs); b.box(cx+r-.02,cx+r+.16,-.06,depth*.5,zs-.12,zs)
        if col: b.lathe([(.26,z0),(.26,z0+.2),(.19,z0+.28),(.165,zs-.35),(.24,zs-.2),(.24,zs-.12)],x+(0 if i else .0),-.12,12)

def colonial(name, wall, trim, bays=9, bw=3., floors=2, fh=4.3, deep=11, lit=None, portico=True, pedi=True, louv=(.05,.13,.09)):
    b=MB(); W=bays*bw; x0=-W/2; dark=mat('inner',(.3,.25,.18),(.2,.17,.12),1.,.9,.1); lo=mat('louver%s'%(louv,),louv,None,2.,.6,.3,streak=(.3,.3,16))
    b.at(x0,0,0); b.m(trim).box(-.6,W+.6,-.6,deep+.5,0,.7)
    for f in range(floors):
        z=.7+f*fh; b.at(x0,0,0); arcade(b,wall,trim,bays,bw,z,fh-.35,ow=.33,spring=.56,sill=.9 if f else 0)
        b.m(trim).box(-.2,W+.2,-.22,.6,z+fh-.35,z+fh-.05); b.box(-.35,W+.35,-.38,.6,z+fh-.05,z+fh)
        b.m(dark).box(0,W,2.7,2.9,z,z+fh-.35); b.box(0,W,.4,2.8,z+fh-.4,z+fh-.3)
        b.m(trim).box(0,W,.3,2.8,z-.06,z+.02)
        for i in range(bays):    # doors / windows at the back of the veranda
            cx=(i+.5)*bw; g=lit[(i+f*bays)%len(lit)] if lit else lo
            b.m(trim).box(cx-.78,cx+.78,2.6,2.72,z,z+2.95); b.m(g).box(cx-.62,cx+.62,2.56,2.62,z+.1,z+2.8)
            b.m(trim).box(cx-.03,cx+.03,2.52,2.57,z+.1,z+2.8); b.box(cx-.62,cx+.62,2.52,2.57,z+1.95,z+2.02)
        b.m(wall).box(0,.45,.4,deep,z,z+fh); b.box(W-.45,W,.4,deep,z,z+fh); b.box(0,W,deep-.4,deep,z,z+fh)
        for s,xx in ((-1,0),(1,W)):
            for j in range(3):
                y=2.6+j*2.9; a,c=(xx-.04,xx+.02) if s<0 else (xx-.02,xx+.04); b.m(trim).box(a-.05 if s<0 else a,c if s<0 else c+.05,y,y+1.5,z+1,z+3.1); b.m(lo).box(a-.09 if s<0 else a,c if s<0 else c+.09,y+.13,y+1.37,z+1.1,z+3)
    zt=.7+floors*fh; b.m(trim).box(0,W,0,deep,zt-.05,zt+.05)
    b.m(wall)
    for i in range(bays+1): b.box(i*bw-.22 if i else 0,i*bw+.22 if i<bays else W,-.05,.4,zt,zt+1.15)
    b.m(trim)
    for i in range(int(W/.42)): b.lathe([(.07,zt),(.1,zt+.25),(.05,zt+.45),(.07,zt+.75)],.21+i*.42,.17,6)
    b.box(-.1,W+.1,-.08,.42,zt+.75,zt+.92)
    if portico:
        pw=bw*3; b.at(-pw/2,-3.6,0); b.m(trim).box(-.4,pw+.4,-.5,3.8,0,.7)
        for f in range(floors):
            z=.7+f*fh; arcade(b,wall,trim,3,bw,z,fh-.35,ow=.35,spring=.55,col=True,sill=.9 if f else 0); b.m(trim).box(-.35,pw+.35,-.42,3.7,z+fh-.35,z+fh)
            for xx in (0,pw-.45): b.m(wall).box(xx,xx+.45,.4,3.7,z+fh*.75,z+fh-.35); b.box(xx,xx+.45,.4,.8,z,z+fh-.35)
        for k in range(5): b.m(trim).box(.4,pw-.4,-.5-.38*(k+1),-.5,0,.7-.14*(k+.0)-.05)
        if pedi:
            zz=zt; h=2.1; b.m(wall).add([(-.2,-.1,zz),(pw+.2,-.1,zz),(pw/2,-.1,zz+h),(-.2,3.6,zz),(pw+.2,3.6,zz),(pw/2,3.6,zz+h)],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2)])
            b.m(trim)
            for s in (0,1):
                xa=-.4 if s==0 else pw+.4; b.loft([[(xa,-.4,zz),(xa,-.4,zz+.28),(xa,3.6,zz+.28),(xa,3.6,zz)],[(pw/2,-.4,zz+h),(pw/2,-.4,zz+h+.3),(pw/2,3.6,zz+h+.3),(pw/2,3.6,zz+h)]])
            b.loft([[(pw/2+q*math.cos(a),-.2,zz+.85+q*math.sin(a)) for q in (.3,.45)] for a in (tau*k/20 for k in range(21))],close=False)
    return b.obj(name)

def spire(name='math', h=22., w=6.4):
    """tall curvilinear Bengal 'math' (after the Mahilara Sarkar Math form)"""
    br=mat('terracotta',(.33,.125,.06),(.2,.075,.04),1.2,.85,.7,brick=.5,moss=.75); tr=mat('terratrim',(.36,.16,.085),(.22,.09,.05),2.,.85,.4,moss=.6); dk=mat('dark',(.012,.01,.008),None,1,.9,0)
    b=MB(); b.m(tr).box(-w*.75,w*.75,-w*.75,w*.75,-1,.5); b.box(-w*.66,w*.66,-w*.66,w*.66,.5,1.)
    bh=5.2; o=w/2
    for q in range(4):
        b.at(0,0,0,q*math.pi/2); b.T=b.T@Matrix.Translation((-o,-o,1.)); arcade(b,br,tr,3,w/3,0,bh,depth=.5,ow=.27,spring=.45)
        b.T=Matrix.Rotation(q*math.pi/2,4,'Z')@Matrix.Translation((0,0,1)); b.m(tr)
        for xx in (-o,-o+w/3,o-w/3,o): b.box(xx-.16,xx+.16,-o-.14,-o+.1,0,bh)
        for zz in (bh*.8,bh*.88): b.box(-o,o,-o-.09,-o,zz,zz+.1)
        for i in range(26): b.box(-o+.1+i*w/26,-o+.1+i*w/26+.11,-o-.07,-o,bh*.82,bh*.87)
    b.at(); b.m(dk).box(-o+.55,o-.55,-o+.55,o-.55,1,1+bh)
    # curved cornice + spire, ribbed cross-section
    def ring(s,z,bow=0):
        pts=[]
        for q in range(4):
            c,sn=math.cos(q*math.pi/2),math.sin(q*math.pi/2)
            for i in range(12):
                u=i/6-1; rib=1+.045*(1 if (i%4 in (1,2)) else 0)+.05*(1 if 4<=i<=7 else 0); x,y=u*s,-s*rib; pts.append((x*c-y*sn,x*sn+y*c,z+bow*(1-u*u)))
        return pts
    z0=1+bh; b.m(tr).loft([ring(o*1.0,z0-.1,0),ring(o*1.12,z0+.1,.25),ring(o*1.14,z0+.35,.3),ring(o*.95,z0+.55,.2)])
    H=h-z0-1.5; rings=[]; S=34
    for i in range(S+1):
        u=i/S; s=o*.93*(1-u**2.3*.62-u*.17); zz=z0+.3+H*u; rings+= [ring(s,zz),ring(s,zz+H/S*.62),ring(s*1.045,zz+H/S*.66),ring(s*1.045,zz+H/S*.96)]
    b.m(br).loft(rings)
    s=o*.93*.21; z=z0+.3+H*(1+1/S); b.m(tr,True).lathe([(s*1.2,z-.1),(s*1.75,z+.25),(s*1.8,z+.5),(s*1.2,z+.75),(s*.5,z+.9),(s*.6,z+1.15),(s*.2,z+1.4),(s*.28,z+1.6),(.05,z+1.9),(.04,z+2.9)],0,0,24)
    return b.obj(name,False)

def chala(name='chala', w=7, d=5):
    """brick temple with the curved Bengal roof"""
    br=mat('terracotta',(.33,.125,.06),(.2,.075,.04),1.2,.85,.7,brick=.5,moss=.75); tr=mat('terratrim',(.36,.16,.085),(.22,.09,.05),2.,.85,.4,moss=.6); dk=mat('dark',(.012,.01,.008),None,1,.9,0)
    b=MB(); b.m(tr).box(-w*.62,w*.62,-d*.65,d*.65,-1,.6); b.at(-w/2,-d/2,.6); arcade(b,br,tr,3,w/3,0,3.6,ow=.3,spring=.5); b.at(-w/2,d/2,.6); b.m(br).box(0,w,-.4,0,0,3.6); b.at(0,0,.6)
    for s in (-1,1): b.box(s*w/2-.25,s*w/2+.25,-d/2+.1,d/2,0,3.6)
    b.m(dk).box(-w/2+.3,w/2-.3,-d/2+.55,d/2-.3,0,3.5); b.at()
    G=20; rows=[]
    for j in range(G+1):
        v=2*j/G-1; rows.append([(u*w*.58,v*d*.66,4.05+1.9*(1-abs(v)**1.7)-.95*u*u-(.25 if abs(v)>.99 else 0)) for u in (2*i/G-1 for i in range(G+1))])
    b.m(br,True).loft(rows,close=False); b.m(tr,True).loft([[(x,y,z-.3) for x,y,z in r] for r in rows],close=False)
    b.m(br); b.add([(u*w/2,s*w*0+s*0-d/2,4.2) for s in (0,) for u in (-1,1)]+[(w/2,-d/2,3.4),(-w/2,-d/2,3.4)],[(0,1,2,3)])
    for x in (-w*.25,0,w*.25): b.m(tr,True).lathe([(.2,5.7-.9*(x/w*1.7)**2),(.28,5.95),(.1,6.2),(.14,6.35),(.03,6.9)],x,0,10)
    return b.obj(name,False)

def hut(name='hut', w=6., d=4.2):
    th=mat('thatch',(.3,.21,.1),(.17,.115,.055),2.5,.95,1.,streak=(7,7,1.2),rand=.35); ml=mat('mudwall',(.3,.2,.12),(.22,.14,.08),2.,.95,.4,moss=.3,rand=.3); bm=mat('bamboo',(.3,.22,.1),(.2,.13,.06),3.,.6,.2); dk=mat('dark',(.012,.01,.008),None,1,.9,0)
    b=MB(); b.m(ml).box(-w*.58,w*.58,-d*.7,d*.58,-.8,.45); b.box(-w/2,w/2,-d/2,d/2,.45,2.7)
    b.m(dk).box(-.45,.45,-d/2-.02,-d/2,.45,2.2); b.box(w*.24,w*.36,-d/2-.02,-d/2,1.3,2.)
    for x in (-w*.55,-w*.2,w*.2,w*.55): b.m(bm,True).tube([(x,-d*.68,.4),(x,-d*.68,2.4)],.05,6)
    N_=22
    def ring(u):   # hipped, sagging thatch
        a,c=w*.68*(1-u)+w*.3*u,d*.86*(1-u); z=2.15+2.7*u**1.05; P=[]
        for (xa,ya),(xb,yb) in (((-a,-c),(a,-c)),((a,-c),(a,c)),((a,c),(-a,c)),((-a,c),(-a,-c))):
            for k in range(N_): t=k/N_; P.append((xa+(xb-xa)*t+R.uniform(-.03,.03),ya+(yb-ya)*t+R.uniform(-.03,.03),z-.12*math.sin(math.pi*t)*(1-u)+R.uniform(-.05,.05)))
        return P
    b.m(th,True).loft([[(x,y,z-.28) for x,y,z in ring(0)],ring(0),ring(.33),ring(.66),ring(.97)])
    return b.obj(name,False)

def ghat(b, m, w, steps, rise=.28, run=.6):
    for i in range(steps): b.m(m).box(-w/2,w/2,-run*(i+1),0,-rise*(i+1)-.6,-rise*i)

# ---------------------------------------------------------------- render
def setup(w=int(os.environ.get('W',1280)),h=int(os.environ.get('H',720)),spp=8,exposure=0.,look_='AgX - Medium High Contrast'):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.05
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=4; c.diffuse_bounces=1; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=4
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3; c.sample_clamp_direct=12; c.seed=3
    s.render.use_persistent_data=True; s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=False
    s.view_settings.view_transform='AgX'; s.view_settings.look=look_; s.view_settings.exposure=exposure
    s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=96
def shoot(path): s=bpy.context.scene; s.render.filepath=path; bpy.ops.render.render(write_still=True)
