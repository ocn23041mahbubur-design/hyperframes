"""History of Bangladesh - procedural Blender film.
usage: python film.py OUTDIR [--stills t,t,..] [--range f0 f1] [--samples n] [--scale pct] [--blend file]
Every frame is a pure function of time: update(t) poses the whole scene, then Cycles renders it."""
import bpy, math, random, json, os, sys, argparse, io, time
import numpy as np
from mathutils import Vector
import uharfbuzz as hb, pathops
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from PIL import Image, ImageDraw
H=os.path.dirname(os.path.abspath(__file__)); A=H+'/assets/'
ap=argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--stills'); ap.add_argument('--range',nargs=2,type=int)
ap.add_argument('--samples',type=int,default=3); ap.add_argument('--scale',type=int,default=100); ap.add_argument('--blend')
a=ap.parse_args(); os.makedirs(a.out,exist_ok=True)
TL=json.load(open(H+'/timeline.json')); FPS=TL['fps']; SH={s['id']:dict(s,t0=s['s0'],t1=s['s1']) for s in TL['shots']}
def warp(t):   # film time -> scene time (scenes are staged in s0..s1, the edit stretches them to t0..t1)
    for s in TL['shots']:
        ks=s.get('knots') or [[s['t0'],s['s0']],[s['t1'],s['s1']]]
        for (a,x),(b,y) in zip(ks,ks[1:]):
            if t<b: return x+(t-a)*(y-x)/(b-a)
    return TL['shots'][-1]['s1']
R=random.Random(71); pi=math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; COL=S.collection
def clamp(x,a=0,b=1): return max(a,min(b,x))
def ease(x): x=clamp(x); return x*x*x*(x*(6*x-15)+10)
def lerp(a,b,k): return a+(b-a)*k
def hexc(h): 
    v=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple(((c+.055)/1.055)**2.4 if c>.04045 else c/12.92 for c in v)+(1,)

# ---------- materials (all share one fog group so eras can change the air) ----------
fog=bpy.data.node_groups.new('Fog','ShaderNodeTree')
fog.interface.new_socket('Shader',in_out='INPUT',socket_type='NodeSocketShader'); fog.interface.new_socket('Shader',in_out='OUTPUT',socket_type='NodeSocketShader')
n=fog.nodes; l=fog.links
gi=n.new('NodeGroupInput'); go=n.new('NodeGroupOutput'); cd=n.new('ShaderNodeCameraData'); mr=n.new('ShaderNodeMapRange')
mr.inputs['From Min'].default_value=38; mr.inputs['From Max'].default_value=125; mr.interpolation_type='SMOOTHSTEP'
FOGE=n.new('ShaderNodeEmission'); mx=n.new('ShaderNodeMixShader'); lp=n.new('ShaderNodeLightPath'); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'
l.new(cd.outputs['View Distance'],mr.inputs['Value']); l.new(mr.outputs[0],mu.inputs[0]); l.new(lp.outputs['Is Camera Ray'],mu.inputs[1])
l.new(mu.outputs[0],mx.inputs[0]); l.new(gi.outputs[0],mx.inputs[1]); l.new(FOGE.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],go.inputs[0])
M={}
def mat(h,kind='d',rough=.35,strength=1,img=None,vc=False):
    k=(h,kind,rough,strength,img,vc)
    if k in M: return M[k]
    m=bpy.data.materials.new(str(k)); m.use_nodes=True; t=m.node_tree; t.nodes.clear()
    o=t.nodes.new('ShaderNodeOutputMaterial'); g=t.nodes.new('ShaderNodeGroup'); g.node_tree=fog
    if kind=='e': b=t.nodes.new('ShaderNodeEmission'); b.inputs['Strength'].default_value=strength
    elif kind=='p': b=t.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=rough
    else: b=t.nodes.new('ShaderNodeBsdfDiffuse')
    ci=b.inputs[0]
    if img: im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(img); t.links.new(im.outputs[0],ci)
    elif vc: v=t.nodes.new('ShaderNodeVertexColor'); v.layer_name='Col'; t.links.new(v.outputs[0],ci)
    else: ci.default_value=hexc(h)
    t.links.new(b.outputs[0],g.inputs[0]); t.links.new(g.outputs[0],o.inputs[0]); M[k]=m; return m

# ---------- geometry helpers ----------
def obj(name,v,f,m,loc=(0,0,0),rot=0,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(m)
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me); o.location=loc; o.rotation_euler=(0,0,rot); COL.objects.link(o); return o
def inst(src,loc,s=1,rot=0):
    o=bpy.data.objects.new(src.name,src.data); o.location=loc; o.scale=(s,s,s); o.rotation_euler=(0,0,rot); COL.objects.link(o); return o
class G:  # merges many primitives into one mesh
    def __init__(s): s.v=[]; s.f=[]
    def add(s,v,f): k=len(s.v); s.v+=v; s.f+=[tuple(i+k for i in q) for q in f]; return s
    def box(s,x,y,z,w,d,h,tw=None,td=None):
        tw=w if tw is None else tw; td=d if td is None else td
        v=[(x+i*w/2,y+j*d/2,z) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]+[(x+i*tw/2,y+j*td/2,z+h) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
        return s.add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def lathe(s,x,y,z,prof,n=16):
        v=[(x+r*math.cos(2*pi*i/n),y+r*math.sin(2*pi*i/n),z+h) for r,h in prof for i in range(n)]
        f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
        return s.add(v,f+[tuple(range((len(prof)-1)*n,len(prof)*n))])
    def cyl(s,x,y,z,r,h,n=12,r2=None): return s.lathe(x,y,z,[(r,0),(r if r2 is None else r2,h)],n)
    def dome(s,x,y,z,r,k=1,n=14,fin=0):
        p=[(r*math.cos(q),r*k*math.sin(q)) for q in [i*pi/2/6 for i in range(6)]]+[(.02*r,r*k)]
        if fin: p=p[:-1]+[(r*.07,r*k),(r*.07,r*k+fin*.4),(r*.16,r*k+fin*.5),(.01,r*k+fin)]
        return s.lathe(x,y,z,p,n)
    def beam(s,p,q,w):
        p,q=Vector(p),Vector(q); d=(q-p).normalized(); u=d.cross(Vector((0,0,1)));
        if u.length<.01: u=Vector((1,0,0))
        u=u.normalized()*w/2; t=d.cross(u).normalized()*w/2
        v=[tuple(c+i*u+j*t) for c in(p,q) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
        return s.add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def arch(s,x,y,z,w,h,axis='x',n=8):  # dark pointed-arch panel, facing -y (or +-x)
        pts=[(-w/2,0),(w/2,0),(w/2,h*.6)]+[(w/2*math.cos(q),h*.6+h*.4*math.sin(q)**.8) for q in[i*pi/n for i in range(1,n)]]+[(-w/2,h*.6)]
        return s.add([(x+p,y,z+q) if axis=='x' else (x,y+p,z+q) for p,q in pts],[tuple(range(len(pts)))])
    def make(s,m,loc=(0,0,0),smooth=False,rot=0): return obj('part',s.v,s.f,m,loc,rot,smooth)
POPS=[]
def pop(o,t,mode='z',d=.55): POPS.append((o,t,mode,d,tuple(o.scale))); return o

# ---------- text: HarfBuzz shaping -> 2D curves (Bangla conjuncts come out right) ----------
FC={}
def font(p):
    if p not in FC:
        f=TTFont(A+p); f.flavor=None; b=io.BytesIO(); f.save(b); FC[p]=(f.getGlyphSet(),f.getGlyphOrder(),hb.Font(hb.Face(b.getvalue())),f['head'].unitsPerEm)
    return FC[p]
def curve(name,polys,ext,m,loc=(0,0,0),bevel=0):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=ext; c.bevel_depth=bevel; c.bevel_resolution=0
    for p in polys:
        s=c.splines.new('POLY'); s.points.add(len(p)-1); s.points.foreach_set('co',[q for x,y in p for q in(x,y,0,1)]); s.use_cyclic_u=True
    c.materials.append(m); o=bpy.data.objects.new(name,c); o.location=loc; COL.objects.link(o); return o
def text(t,size,ext,m,loc,upright=True,center=True):
    gs,order,hf,u=font('noto-serif-bengali-%s-700-normal.woff2'%('bengali' if ord(t[0])>0x900 else 'latin'))
    bf=hb.Buffer(); bf.add_str(t); bf.guess_segment_properties(); hb.shape(hf,bf); x=0; polys=[]
    for i,p in zip(bf.glyph_infos,bf.glyph_positions):
        pt=pathops.Path(); gs[order[i.codepoint]].draw(pt.getPen(glyphSet=gs)); pt.simplify(fix_winding=True); pen=DecomposingRecordingPen(gs); pt.draw(pen); cur=[]; ox,oy=x+p.x_offset,p.y_offset
        for op,ar in pen.value:
            if op=='moveTo': cur=[ar[0]]
            elif op=='lineTo': cur.append(ar[0])
            elif op=='qCurveTo':
                pts=list(ar)
                if pts[-1] is None: pts=pts[:-1]; st=((pts[0][0]+pts[-1][0])/2,(pts[0][1]+pts[-1][1])/2); cur=[st]; pts.append(st)
                for k in range(len(pts)-1):
                    c=pts[k]; e=pts[k+1] if k==len(pts)-2 else((c[0]+pts[k+1][0])/2,(c[1]+pts[k+1][1])/2); s=cur[-1]
                    cur+=[tuple((1-q)**2*s[z]+2*q*(1-q)*c[z]+q*q*e[z] for z in(0,1)) for q in(.25,.5,.75,1)]
            elif op=='curveTo':
                s=cur[-1]; c1,c2,e=ar
                cur+=[tuple((1-q)**3*s[z]+3*q*(1-q)**2*c1[z]+3*q*q*(1-q)*c2[z]+q**3*e[z] for z in(0,1)) for q in(.2,.4,.6,.8,1)]
            elif op in('closePath','endPath') and len(cur)>2:
                if cur[0]==cur[-1]: cur=cur[:-1]
                polys.append([((px+ox)*size/u,(py+oy)*size/u) for px,py in cur])
        x+=p.x_advance
    w=x*size/u
    if center: polys=[[(px-w/2,py) for px,py in p] for p in polys]
    o=curve('txt_'+t,polys,ext,m,loc,bevel=.03 if size>2 else 0)
    if upright: o.rotation_euler=(pi/2,0,0)
    return o

# ---------- maps ----------
topo=json.load(open(A+'countries-10m.json')); sc,tr=topo['transform']['scale'],topo['transform']['translate']; arcs=[]
for q in topo['arcs']:
    x=y=0; o=[]
    for d in q: x+=d[0]; y+=d[1]; o.append((x*sc[0]+tr[0],y*sc[1]+tr[1]))
    arcs.append(o)
def country(cid):
    g=next(z for z in topo['objects']['countries']['geometries'] if z.get('id')==cid)
    ps=[g['arcs']] if g['type']=='Polygon' else g['arcs']; out=[]
    for p in ps:
        for r in p:
            c=[]
            for i in r: q=arcs[i] if i>=0 else arcs[~i][::-1]; c+=q[1:] if c else q
            out.append(c[:-1])
    return out
def area(p): return abs(sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p))))/2
def proj(k,lon0,lat0): return lambda q:((q[0]-lon0)*math.cos(math.radians(lat0))*k,(q[1]-lat0)*k)
def cmap(cid,pr,ext,m,loc,amin=.004): return curve('map'+cid,[[pr(q) for q in p] for p in country(cid) if area(p)>amin],ext,m,loc)

# ---------- flags ----------
def flag_png(path,war):
    W,Hh=1000,600; im=Image.new('RGB',(W,Hh),(0,106,78)); d=ImageDraw.Draw(im); cx,cy,r=450,300,200
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(244,42,65))
    if war:   # the 1971 flag carried a gold map of the country
        pr=proj(52,90.35,23.75)
        for p in country('050'):
            if area(p)>.004: d.polygon([(cx+x,cy-y) for x,y in map(pr,p)],fill=(244,195,60))
    im.save(path)
TMP=a.out.rstrip('/')+'_tex'; os.makedirs(TMP,exist_ok=True); flag_png(TMP+'/f71.png',1); flag_png(TMP+'/f.png',0)
FLAGS=[]
def flag(loc,w,png,polh,t=None):
    x,y,z=loc; pole=G().cyl(0,0,0,.028*w,polh,10).dome(0,0,polh,.05*w).make(mat('d8d2c4'),loc)
    nx,ny=28,16; h=w*.6
    v=[(i/nx*w,0,j/ny*h) for j in range(ny+1) for i in range(nx+1)]; f=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    o=obj('flag',v,f,mat('ffffff',img=png),(x,y,z+polh-h-.05*w),0,True); uv=o.data.uv_layers.new()
    for lp in o.data.loops: vi=lp.vertex_index; uv.data[lp.index].uv=((vi%(nx+1))/nx,(vi//(nx+1))/ny)
    FLAGS.append((o,w,np.array(v))); return pole,o

# ================= RIVER WORLD =================
SP=36; ids=['mahasthan','paharpur','sixty','lalbagh','plassey','language','war','padma','end']; X={k:i*SP for i,k in enumerate(ids)}
def ry(x): return 1.6*math.sin(x*.09)
def rw(x): return 5.2+ 26*ease((x-X['padma']+26)/18)*(1-ease((x-X['padma']-16)/14))
def height(x,y):
    d=abs(y-ry(x))-rw(x); h=.55*ease((d+1.2)/2.4)-1.2*(1-ease((d+3)/3))
    return h
xs=np.arange(-50,X['end']+70,1.5); ys=np.concatenate([np.arange(-34,24,1.),np.arange(24,130,4.)])
v=[(x,y,height(x,y)) for y in ys for x in xs]; nx=len(xs)
f=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(len(ys)-1) for i in range(nx-1)]
gr=obj('ground',v,f,mat('ground',vc=True)); ca=gr.data.color_attributes.new('Col','FLOAT_COLOR','CORNER')
gs=[hexc(c) for c in('5f9a45','79ad4c','4d8740','93b552','b9b04f','6ba54a')]; sand=hexc('cdb588'); buf=[]
for p in gr.data.polygons:
    x,y,z=p.center
    c=sand if abs(y-ry(x))-rw(x)<.9 else gs[int(abs(math.sin(x//6*12.9+y//5*78.2)*43758))%6]
    buf+=list(c)*len(p.vertices)
ca.data.foreach_set('color',buf)
wm=bpy.data.materials.new('water'); wm.use_nodes=True; t=wm.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=hexc('1f6a70'); b.inputs['Roughness'].default_value=.12
no=t.nodes.new('ShaderNodeTexNoise'); no.noise_dimensions='4D'; no.inputs['Scale'].default_value=1.1; no.inputs['Detail'].default_value=1; tc=t.nodes.new('ShaderNodeNewGeometry'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.5,1.4,1)
bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.16; g=t.nodes.new('ShaderNodeGroup'); g.node_tree=fog
t.links.new(tc.outputs['Position'],mp.inputs[0]); t.links.new(mp.outputs[0],no.inputs['Vector']); t.links.new(no.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal'])
t.links.new(b.outputs[0],g.inputs[0]); t.links.new(g.outputs[0],t.nodes['Material Output'].inputs[0]); WATER=no
obj('water',[(-60,-60,0),(X['end']+90,-60,0),(X['end']+90,140,0),(-60,140,0)],[(0,1,2,3)],wm)
# trees: two-material meshes, instanced
def tree(kind):
    a_=G(); b_=G()
    if kind=='palm':
        for i in range(6): a_.cyl(.05*i*i*.35,0,i*.75,.15-.012*i,.78,7)
        cx=.05*36*.35
        for k in range(9):
            q=2*pi*k/9; pts=[(r,4.5+.7*math.sin(r*1.5)-.33*r*r) for r in(0,.6,1.2,1.8,2.2)]
            for (r0,z0),(r1,z1),w0,w1 in zip(pts,pts[1:],(.08,.3,.3,.18),(.3,.3,.18,.02)):
                c,s=math.cos(q),math.sin(q); b_.add([(cx+r0*c-w0*s,r0*s+w0*c,z0),(cx+r0*c+w0*s,r0*s-w0*c,z0),(cx+r1*c+w1*s,r1*s-w1*c,z1),(cx+r1*c-w1*s,r1*s+w1*c,z1)],[(0,1,2,3)])
    else:
        a_.cyl(0,0,0,.2,1.5,7,.12)
        for x,y,z,r in((0,0,2.3,1.25),(.8,.2,1.9,.85),(-.75,-.1,2,.9),(.1,-.6,1.8,.8)): b_.lathe(x,y,z,[(r*math.cos(q),r*.85*math.sin(q)) for q in[-1.4,-.8,-.2,.4,1,1.45]],9)
    me=a_.make(mat('6b4a30')); k=len(a_.f); base=len(a_.v); a_.add(b_.v,b_.f)
    bpy.data.objects.remove(me); o=obj(kind,a_.v,a_.f,mat('6b4a30')); o.data.materials.append(mat({'palm':'3f8a3c','round':'3b7a3a','mango':'2f6632'}[kind]))
    for i,p in enumerate(o.data.polygons): p.material_index=int(i>=k)
    o.location=(0,-300,-50); return o
TR=[tree('palm'),tree('round'),tree('mango')]
def hut(x,y,r,s=1):
    g=G().box(0,0,0,2.2,1.6,1.1).make(mat('b58a5c'),(x,y,.5),rot=r); q=G().box(0,0,1.05,2.9,2.3,1.1,1.5,.05).make(mat('8f6f3a'),(x,y,.5),rot=r)
    g.scale=q.scale=(s,s,s)
for i in range(620):
    x=R.uniform(-45,X['end']+60); y=R.uniform(-30,105) if i%5 else R.uniform(8,30)
    st=min(ids,key=lambda k:abs(X[k]-x)); dx=x-X[st]
    if abs(y-ry(x))-rw(x)<1.8 or y<0 and y>-19: continue
    if abs(dx)<14.5 and 0<y<31: continue
    if st=='padma' and y>24 and y<50 and abs(dx)<30: continue
    k=R.choice([0,0,1,1,2]); inst(TR[k],(x,y,.4),R.uniform(.8,1.35),R.uniform(0,6.3))
for i in range(len(ids)-1):
    for k in range(4): 
        x=X[ids[i]]+18+R.uniform(-3.5,3.5); y=R.uniform(9,24)
        if abs(y-ry(x))-rw(x)>2: hut(x,y,R.uniform(-.5,.5),R.uniform(.9,1.2))

def hull(L,B,D,m,loc,sheer=.6,n=16,full=.55):
    v=[];f=[];k=9
    for i in range(n+1):
        u=i/n*2-1; w=B/2*(1-abs(u)**2.6)**full+.02; top=D+sheer*abs(u)**2.5; bot=(sheer*.9)*abs(u)**3.5
        for j in range(k): q=pi*j/(k-1); v.append((u*L/2,-w*math.cos(q),top-(top-bot)*math.sin(q)**.7))
    for i in range(n):
        for j in range(k-1): p=i*k+j; f.append((p,p+k,p+k+1,p+1))
        f.append((i*k+k-1,(i+1)*k+k-1,(i+1)*k,i*k)) if D>1 else None
    return obj('hull',v,f,m,loc,0,True)
def empty(loc): o=bpy.data.objects.new('e',None); o.location=loc; COL.objects.link(o); return o
def nouka(sail,s=1):
    e=empty((0,0,0)); ps=[hull(5.4,1.25,.42,mat('4a2f20'),(0,0,-.12),1.0)]
    ps.append(G().box(0,0,.28,3.6,.9,.06).make(mat('a87b4a')))
    c=G(); 
    for i in range(9):
        q0,q1=pi*i/9,pi*(i+1)/9; c.add([(xx,-.52*math.cos(q),.33+.72*math.sin(q)) for xx,q in((-1.6,q0),(.1,q0),(.1,q1),(-1.6,q1))],[(0,1,2,3)])
    ps.append(c.make(mat('c79a55'))); ps.append(G().cyl(.65,0,.2,.04,3.3,6).make(mat('5b3c26')))
    sv=[(.65+.0,(j/8-.5)*0,0) for j in range(1)]; g=G(); nn=8
    g.add([(.7-1.7*(i/nn-.5)*1.0,-.35*math.sin(pi*i/nn)*math.sin(pi*(.15+.8*j/nn)),1.05+2.3*j/nn) for j in range(nn+1) for i in range(nn+1)],[(j*(nn+1)+i,j*(nn+1)+i+1,(j+1)*(nn+1)+i+1,(j+1)*(nn+1)+i) for j in range(nn) for i in range(nn)])
    ps.append(g.make(mat(sail),smooth=True)); ps.append(person(-2.0,0,.35,'e9e2d0',.62))
    for p in ps: p.parent=e
    e.scale=(s,s,s); return e
PM={}
def person(x,y,z,c,s=1):
    g=G().lathe(0,0,0,[(.26,0),(.3,.5),(.2,1.0),(.09,1.12)],8); k=len(g.f); g.dome(0,0,1.27,.17,1,8).lathe(0,0,1.1,[(.03,0),(.17,.17)],8)
    if c not in PM:
        o=obj('person',g.v,g.f,mat(c)); o.data.materials.append(mat('6a4530'))
        for i,p in enumerate(o.data.polygons): p.material_index=int(i>=k)
        PM[c]=o; o.location=(0,-300,-50)
    return inst(PM[c],(x,y,z),s)
NOUKA=nouka('d9642e',1.15); EXTRA=[(nouka('efe6d2',.9),X['mahasthan']+17,3,.25),(nouka('c43c3c',.9),X['lalbagh']+17,3,-.3),(nouka('e8b84a',1),X['padma']+3,3,.35),(nouka('efe6d2',1),X['padma']+12,9,-.3),(nouka('c43c3c',.9),X['end']+19,2,.2)]

def yearsign(id,x=-8.6,y=9.2,size=3.3,col='f3ead6'):
    ls=SH[id]['year'].split('\n')
    for i,l in enumerate(ls): pop(text(l,size*(1 if i else 1.0 if len(ls)==1 else .62),.32,mat(col),(X[id]+x,y,.55 if i==len(ls)-1 else size*.95+.55)),SH[id]['t0']+.15+.12*(len(ls)-1-i),'u',.7)
BR='b5623c'; BR2='9c4f30'; BR3='c97a4e'; DK='3a2018'
def T(id,d): return SH[id]['t0']+d
# --- Mahasthangarh: rampart city
x0,y0=X['mahasthan']+5,18.5; z=.5
w=G(); W,D=17,12
for sx,sy,ww,dd in((0,-1,W,1.1),(0,1,W,1.1),(-1,0,1.1,D),(1,0,1.1,D)):
    if sy==-1:
        for q in(-1,1): w.box(q*(W/4+.7),-D/2,0,W/2-1.4,1.2,2.2,W/2-1.4,.9)
    else: w.box(sx*W/2,sy*D/2,0,ww,dd,2.2,ww*.99 if ww>2 else .9,dd*.99 if dd>2 else .9)
pop(w.make(mat(BR),(x0,y0,z)),T('mahasthan',.1))
c=G()
for i in range(23):
    q=-W/2+i*W/22
    if abs(q)>1.4: c.box(q,-D/2,2.2,.42,.5,.4)
    c.box(q,D/2,2.2,.42,.5,.4)
for i in range(16):
    for s in(-1,1): c.box(s*W/2,-D/2+i*D/15,2.2,.5,.42,.4)
pop(c.make(mat(BR3),(x0,y0,z)),T('mahasthan',.7))
b=G()
for i in(-1,-.5,.5,1):
    for j in(-1,1): b.lathe(i*W/2,j*D/2,0,[(1.15,0),(1,2.9),(1.12,2.9),(1.12,3.2)],14)
for s in(-1,1): b.box(s*1.5,-D/2,0,1,1.7,3.3)
b.box(0,-D/2,2.6,4,1.5,.8)
pop(b.make(mat(BR2),(x0,y0,z)),T('mahasthan',.45))
m_=G()
for i in range(4): m_.box(1.5,1.5,i*.75,7-i*1.6,6-i*1.35,.75)
m_.lathe(1.5,1.5,3,[(1.15,0),(1.15,.3),(1.05,.9),(.6,1.4),(.25,1.5),(.25,1.8),(.4,1.85),(.02,2.8)],16)
pop(m_.make(mat(BR3),(x0,y0,z)),T('mahasthan',.95))
for i,(hx,hy) in enumerate([(-6,-3),(-6,0),(-6,3),(-3.6,-3.4),(6.4,-3.2),(6.5,2.6),(-3.3,3.6)]):
    pop(G().box(0,0,0,1.6,1.3,1).make(mat('c69a66'),(x0+hx,y0+hy,z)),T('mahasthan',1.1+i*.07)); pop(G().box(0,0,0,2.1,1.8,.95,1,.05).make(mat('80683a'),(x0+hx,y0+hy,z+1)),T('mahasthan',1.3+i*.07))
yearsign('mahasthan',-8.4,9.0,3.0)
# --- Paharpur: cruciform stepped temple in a court of cells
x0,y0=X['paharpur']+4.5,20
c=G(); W=19
for i in range(20):
    for j in(-1,1): c.box(-W/2+i*W/19,j*7.2,0,.86,1.3,.9 if j<0 else 1.2)
for i in range(14):
    for j in(-1,1): c.box(j*W/2,-6.5+i,0,1.3,.86,1.1)
pop(c.make(mat(BR2),(x0,y0,z)),T('paharpur',.1))
for i,(aa,bb,h,zz) in enumerate([(12,5.2,1.0,0),(9.6,4.2,1.3,1.0),(7.2,3.4,1.5,2.3),(5,2.7,1.3,3.8)]):
    g=G(); k=.82
    for e_,(ww,dd) in enumerate(((aa,bb),(bb,aa*k),((aa+bb)/2,(aa*k+bb)/2))): g.box(0,0,0,ww,dd,h-.18); g.box(0,0,h-.18-e_*.03,ww+.3,dd+.3,.18)
    pop(g.make(mat((BR,BR3,BR,BR3)[i]),(x0,y0,z+zz)),T('paharpur',.4+.22*i))
    pn=G(); 
    for q in range(-int(bb),int(bb)+1): pn.box(q*.48,-aa*k/2-.02,h*.3,.26,.08,h*.35)
    pop(pn.make(mat('e2a474'),(x0,y0,z+zz)),T('paharpur',.6+.22*i))
g=G().box(0,0,0,2.5,2.5,1.9,2.2,2.2)
for i in range(5): g.box(0,0,1.9+i*.42,2.6-i*.45,2.6-i*.45,.42,2.35-i*.45,2.35-i*.45)
g.lathe(0,0,4,[(.35,0),(.5,.25),(.15,.55),(.02,1.3)],12); pop(g.make(mat(BR2),(x0,y0,z+5.1)),T('paharpur',1.3))
g=G(); 
for i in range(6): g.box(0,-5.0-i*.38,0,2,.4,1-i*.16)
pop(g.make(mat('d8936a'),(x0,y0,z)),T('paharpur',.8))
for i in range(6): pop(person(x0-4+i*1.0,y0-9.6,z,'d9812f',.75),T('paharpur',1.5+.08*i),'u',.4)
yearsign('paharpur',-8.8,9.6)
# --- Sixty Dome Mosque
x0,y0=X['sixty']+4,18.5; W,D,Hh=17,9.5,3.1
pop(G().box(0,0,0,W+1.6,D+1.6,.3).box(0,0,.3,W,D,Hh).box(0,0,Hh+.2,W+.25,D+.25,.2).make(mat('b96a45'),(x0,y0,z)),T('sixty',.1))
g=G()
for i in range(11): g.arch((i-5)*1.42,-D/2-.03,.3,.85 if i!=5 else 1.15,1.9 if i!=5 else 2.4)
for i in range(7):
    for s in(-1,1): g.arch(s*(W/2+.03),(i-3)*1.25,.3,.7,1.8,'y')
pop(g.make(mat(DK),(x0,y0,z)),T('sixty',.55))
for i in range(11):
    g=G()
    for j in range(7):
        px,py=(i-5)*1.45,(j-3)*1.27
        if i==5: g.box(px,py,0,1.35,1.2,.34,1.0,.9); g.box(px,py,.34,1.0,.9,.42,.7,.04)
        else: g.dome(px,py,0,.5,1.0,12)
    pop(g.make(mat('cf8257'),(x0,y0,z+Hh+.4),i!=5),T('sixty',.75+.07*abs(i-5)*1.6),'z',.45)
for sx in(-1,1):
    for sy in(-1,1):
        g=G().lathe(0,0,0,[(1.05,0),(.92,3.9),(1.08,3.9),(1.08,4.15),(.85,4.15),(.8,5.0 if sy<0 else 4.4)],16).dome(0,0,5.0 if sy<0 else 4.4,.88,.9,16)
        pop(g.make(mat('ad5c3a'),(x0+sx*W/2,y0+sy*D/2,z)),T('sixty',.35))
yearsign('sixty',-8.6,9.4)
# --- Lalbagh: tomb of Bibi Pari and garden
x0,y0=X['lalbagh']+4.5,19.5; CR='ead9bd'; CR2='d6bd96'
pop(G().box(0,0,0,12,10,.5).box(0,0,.5,9,7.5,3.6).box(0,0,4.1,9.5,8,.25).make(mat(CR),(x0,y0,z)),T('lalbagh',.1))
g=G(); g2=G()
for i in(-3,-1.9,0,1.9,3):
    big=i==0; g2.box(i,-3.78,.5,2.2 if big else .95,.1,3.3 if big else 2.9); g.arch(i,-3.86,.5,1.6 if big else .62,2.9 if big else 2.2)
for i in(-2,0,2):
    for s in(-1,1): g.arch(s*4.53,i,.5,1.1,2.3,'y')
pop(g2.make(mat('f6ecd9'),(x0,y0,z)),T('lalbagh',.4)); pop(g.make(mat('6a3b2a'),(x0,y0,z)),T('lalbagh',.55))
g=G()
for i in range(17): g.box(-4.6+i*.575,-3.95,4.35,.3,.15,.45)
pop(g.make(mat(CR2),(x0,y0,z)),T('lalbagh',.75))
g=G().lathe(0,0,0,[(1.9,0),(1.9,.8),(2.05,.8),(2.05,1.0)],8); pop(g.make(mat(CR2),(x0,y0,z+4.35)),T('lalbagh',.8))
pop(G().lathe(0,0,0,[(1.85,0),(2.05,.5),(1.95,1.1),(1.45,1.75),(.7,2.2),(.2,2.45),(.1,2.8),(.24,3.0),(.02,3.7)],20).make(mat('a8703a','p',.4),(x0,y0,z+5.35),True),T('lalbagh',1.0),'u')
for sx in(-1,1):
    for sy in(-1,1):
        pop(G().lathe(0,0,0,[(.62,0),(.55,4.9),(.75,4.9),(.75,5.1),(.5,5.1),(.5,5.9),(.66,5.9)],8).dome(0,0,5.9,.58,1.1,12,.7).make(mat(CR),(x0+sx*4.6,y0+sy*3.85,z)),T('lalbagh',.3))
pop(G().box(0,-7.2,.02,1.3,4.6,.08).make(mat('3d8f98','p',.1),(x0,y0,z)),T('lalbagh',.5)); g=G()
for s in(-1,1): g.box(s*1,-7.2,0,.5,4.6,.12); g.box(s*4.2,-7.2,0,5,.5,.12)
pop(g.make(mat('d9a886'),(x0,y0,z)),T('lalbagh',.5))
for i in range(4):
    for s in(-1,1): pop(G().lathe(0,0,0,[(.1,0),(.42,.4),(.3,1.4),(.02,2.3)],8).make(mat('2f6b3a'),(x0+s*1.75,y0-5.4-i*1.15,z)),T('lalbagh',.9+i*.08),'u')
g=G()
for s in(-1,1): g.box(s*10,4,0,5,1,2.4); g.box(s*12,4,0,1.6,1.6,3.4)
pop(g.make(mat(BR3),(x0,y0,z)),T('lalbagh',.2))
yearsign('lalbagh',-8.6,9.6)
# --- Plassey: company ship, mango grove, cannon
SHIP=empty((0,0,0)); ps=[hull(11,2.9,1.7,mat('3b2519'),(0,0,-.35),1.1,20,.4)]
ps.append(G().box(0,0,1.0,8.6,2.6,.14).box(-4.3,0,1.35,2.2,2.2,.9).make(mat('8a5d38')))
g=G(); 
for i in range(9): g.box(-3.2+i*.8,-1.42,.72,.36,.12,.32)
ps.append(g.make(mat('e6d6b0'))); g=G(); sl=G()
for mxx,hh in((-3,6),(.2,7.6),(3.2,6.2)):
    g.cyl(mxx,0,1,.12,hh,8,.06)
    for lv,(zz,ww,h2) in enumerate(((.18,3.1,.3),(.52,2.5,.25),(.79,1.8,.16))):
        zb,ht=1.2+zz*hh-.4,h2*hh; g.beam((mxx,-ww/2,zb+ht),(mxx,ww/2,zb+ht),.09); nn=6
        sl.add([(mxx+.15+.6*math.sin(pi*(.1+.8*j/nn))*math.sin(pi*(.12+.76*i/nn)),(i/nn-.5)*ww*(1.08-.12*j/nn),zb+ht*j/nn) for j in range(nn+1) for i in range(nn+1)],[(j*(nn+1)+i,j*(nn+1)+i+1,(j+1)*(nn+1)+i+1,(j+1)*(nn+1)+i) for j in range(nn) for i in range(nn)])
g.beam((5,0,1.6),(7.2,0,2.6),.12); ps.append(g.make(mat('4b3020'))); ps.append(sl.make(mat('efe5cc'),smooth=True))
for i in range(9): ps.append(G().box(-5.45-.7,0,2.55+i*.13,1.7,.03,.13).make(mat('c22f36' if i%2==0 else 'f2eee6')))
ps.append(G().cyl(-5.3,0,1.6,.05,2.2,6).make(mat('4b3020')))
for p in ps: p.parent=SHIP
SHIP.scale=(1.15,)*3; SHIP.rotation_euler=(0,0,-.35)
x0=X['plassey']
for i in range(13):
    px,py=[(-3,18),(0,20),(3.5,18.5),(7,20.5),(10.5,18),(13,21),(-6.5,21),(1.8,23.5),(5.2,24),(9,24.5),(-3.3,24),(-10,20),(12.5,25)][i]
    pop(inst(TR[2],(x0+px,py,.45),1.55,i*1.3),T('plassey',.1+.05*i),'u')
for i in range(4):
    px=x0+-1.5+i*3.2; py=11.5; e=G().lathe(0,0,0,[(.2,0),(.26,.1),(.2,.6),(.15,2.0),(.2,2.05),(.2,2.2)],10).make(mat('2e2f33','p',.35),(px,py+.7,1.35)); e.rotation_euler=(pi/2-.12,0,.12); pop(e,T('plassey',.8+.12*i),'u')
    pop(G().box(0,.3,0,.5,1.7,.55).make(mat('6a4a2c'),(px,py,.75)),T('plassey',.7+.12*i))
    wl=[]
    for s in(-1,1): 
        o=G().cyl(0,0,-.06,.55,.12,14).make(mat('4a3320'),(px+s*.45,py,1.05)); o.rotation_euler=(0,pi/2,0); pop(o,T('plassey',.75+.12*i),'u')
SMOKE=[]
for i in range(4):
    for k in range(5):
        r=1; o=G().lathe(0,0,0,[(r*math.cos(q),r*math.sin(q)) for q in[-1.45,-.8,-.2,.4,1,1.45]],10).make(mat('cfc9c4'),(0,0,-50),True); SMOKE.append((o,x0-1.5+i*3.2,11.5,2.5+i*.625,k))
yearsign('plassey',-9.2,9.6)
# --- Shaheed Minar
x0,y0=X['language']+4.5,18.5; WH='f4f1ea'
g=G()
for i in range(5): g.box(0,-i*.45,0,17-i*0+i*.5,8+i*.0,.9-i*.18)
pop(g.make(mat('a8382f'),(x0,y0,z)),T('language',.1)); 
def minar(w,h,bend,bars,px,py,ang,t0):
    g=G(); th=.32; k=h*.66 if bend else h
    ys_=lambda zz:0 if zz<=k else -(zz-k)*math.tan(bend)
    def seg(xa,za,zb): g.beam((xa,ys_(za),za),(xa,ys_(zb),zb),th)
    for s in(-1,1): seg(s*w/2,0,k); (seg(s*w/2,k,h) if bend else None)
    g.beam((-w/2-th/2,ys_(h),h),(w/2+th/2,ys_(h),h),th)
    for s in range(1,bars+1):
        xx=-w/2+s*w/(bars+1); g.beam((xx,0,0),(xx,0,k),.09); (g.beam((xx,0,k),(xx,ys_(h),h),.09) if bend else None)
    o=g.make(mat(WH),(x0+px,y0+py,z+.9),rot=ang); pop(o,t0,'z',.8)
minar(3.6,8.6,.55,5,0,1.6,0,T('language',.4))
for s in(-1,1): minar(2.1,5.9,0,3,s*3.7,1.2,s*-.25,T('language',.65)); minar(1.8,4.6,0,3,s*6.4,.5,s*-.5,T('language',.85))
o=G().cyl(0,0,-.1,2.35,.2,48).make(mat('d3172b','e',strength=1.1),(x0,y0+2.5,z+4.9)); o.rotation_euler=(pi/2,0,0); pop(o,T('language',1.25),'u',.8)
for i in range(46):
    c=R.choice(['e8552d','f0b429','d3172b','f4f1ea']); q=R.uniform(-5.5,5.5); pop(G().dome(0,0,0,.2,.8,7).make(mat(c),(x0+q,y0-2.6-R.uniform(0,1.1)-1.0,z+.72)),T('language',1.5+.02*i),'u',.3)
for i in range(16): pop(person(x0-7.4+i*.98+R.uniform(-.15,.15),y0-7.4-R.uniform(0,1.2),z,R.choice(['f1ede4','f1ede4','20242c','e6ded0']),.95),T('language',1.0+.05*i),'u',.35)
LET=[]
for i,ch in enumerate('অআকখঙবমল'):
    o=text(ch,1.9,.1,mat('ffd98a','e',strength=1.6),(0,0,-50)); LET.append((o,x0-9.5+i*2.55,y0-2.5+R.uniform(-1,1),R.uniform(0,6),.12*i))
yearsign('language',-8.5,8.6,3.0)
# --- National Martyrs' Memorial + 1971 flag
x0,y0=X['war']+4.5,20
for i in range(7):
    k=i/6; h=3.0+9.6*k**1.15; w=8.2-6.0*k**.8; d=.95; g=G(); th=.16; yb=i*.62
    for s in(-1,1):
        n_=10; pr=[]
        for j in range(n_+1): u=j/n_; pr.append((s*w*u,-0+yb+d*u*1.6, h*(1-u)**(1.75)))
        v=[(x,y-th,0) for x,y,_ in pr]+[(x,y-th,zz) for x,y,zz in pr]+[(x,y+th,0) for x,y,_ in pr]+[(x,y+th,zz) for x,y,zz in pr]; m1=n_+1; f=[]
        for j in range(n_): f+=[(j,j+1,m1+j+1,m1+j),(2*m1+j,3*m1+j,3*m1+j+1,2*m1+j+1),(m1+j,m1+j+1,3*m1+j+1,3*m1+j)]
        g.add(v,f)
    pop(g.make(mat(('d9d2c6','c8c0b2')[i%2]),(x0,y0,z+.3)),T('war',.3+.32*i),'z',.8)
pop(G().box(0,1.5,0,19,8.5,.3).box(0,-6,0,4,7,.12).make(mat('b5583e'),(x0,y0,z)),T('war',.1))
for i in range(9):
    for s in(-1,1): pop(G().lathe(0,0,0,[(.1,0),(.36,.3),(.25,1),(.02,1.6)],8).make(mat('2c6a3a'),(x0+s*2.6,y0-3.4-i*.7,z)),T('war',.8+.05*i),'u')
fp=flag((X['war']-5.2,14.5,.5),4.6,TMP+'/f71.png',9.4); FLAG71=fp[1]; pop(fp[0],T('war',.6))
CONF=[]
for i in range(150): CONF.append((G().box(0,0,0,.2,.02,.13).make(mat(R.choice(['0a8a60','f42a41','f4c33c'])),(0,0,-50)),X['war']+R.uniform(-13,17),R.uniform(6,22),R.uniform(9,17),R.uniform(0,6),R.uniform(.9,1.7)))
for i in range(22): pop(person(X['war']-9+i*1.05+R.uniform(-.2,.2),9.6+R.uniform(0,1.6),z,R.choice(['2f7a4f','f1ede4','c23b34','3b5f8a','d99a35']),.9),T('war',5.0+.04*i),'u',.35)
yearsign('war',-9.4,9.4)
# --- Padma Bridge: two decks, warren truss, runs diagonally across the water
BRIDGE=br=empty((X['padma']+4,17,0)); br.rotation_euler=(0,0,.30); L=150; ps=[]
BPS=[]
def bp(o): o.parent=br; BPS.append(o); return o
bp(G().box(0,0,5.6,L,2.6,.28).box(0,-1.3,5.88,L,.1,.3).box(0,1.3,5.88,L,.1,.3).box(0,0,3.2,L,1.7,.22).make(mat('d9d6cf')))
g=G(); q=1.9; nseg=int(L/q)
for s in(-1,1):
    for i in range(nseg): xx=-L/2+i*q; g.beam((xx,s*.9,3.4 if i%2 else 5.6),(xx+q,s*.9,5.6 if i%2 else 3.4),.2)
bp(g.make(mat('7d8b93'))); g=G()
for i in range(-5,6):
    g.box(i*13.3,0,-1,3.0,3.6,1.7); g.box(i*13.3,0,.7,1.0,2.4,1.9); g.box(i*13.3,0,2.4,1.5,3.0,.8)
bp(g.make(mat('b9b5ac'))); g=G()
for i in range(26): g.cyl(-L/2+i*6,1.2,5.9,.05,1.7,6); g.box(-L/2+i*6,.85,7.55,.12,.75,.07)
bp(g.make(mat('8f989c')))
CARS=[]
for i in range(20):
    big=i%4==0; c=R.choice(['c8322f','f0f0ea','2d6fa3','e2a22b','2c7a52']); g=G().box(0,0,0,2.0 if big else 1.0,.62,.95 if big else .32); (None if big else g.box(-.05,0,.32,.6,.55,.28,.45,.5))
    CARS.append((bp(g.make(mat(c),(0,0,5.95))),i*7.3,1 if i%2 else -1,R.uniform(3.6,4.6)))
TRAIN=[]
for i in range(7): TRAIN.append(bp(G().box(0,0,0,5.2,1.1,1.3).box(0,-.56,.6,4.6,.02,.4).make(mat('1f7a4f' if i else 'd6a12c'),(0,0,3.44))))
g=G()
for i in range(34): 
    w=R.uniform(1.8,3.6); g.box(X['padma']-50+i*3.4,72+R.uniform(0,14),.3,w,w,R.uniform(4,17))
BPS.append(g.make(mat('8fa3ad')))
o=text(SH['padma']['year'],3.6,.32,mat('f3ead6'),(X['padma']-6.8,5.4,.02)); pop(o,T('padma',.15),'u',.7)
# --- End: flag over a lily pond
fe=flag((X['end']+1.6,14,.5),8.6,TMP+'/f.png',13.0)
def lily(x,y,s,c):
    g=G(); v=[(0,0,.03)]+[(.9*math.cos(q),.9*math.sin(q),.03) for q in[.25+i*(2*pi-.5)/14 for i in range(15)]]; g.add(v,[(0,i,i+1) for i in range(1,15)]); o=g.make(mat('3d8c4a'),(x,y,0)); o.scale=(s,)*3; o.rotation_euler=(0,0,R.uniform(0,6))
    if c:
        g=G()
        for ring,(nn,til,ln) in enumerate(((8,.45,.62),(7,.9,.55),(5,1.25,.45))):
            for i in range(nn):
                q=2*pi*i/nn+ring*.4; cc,ss=math.cos(q),math.sin(q); rr,hh=ln*math.cos(til),ln*math.sin(til); b_=.13
                g.add([(0,0,.08),(rr*.55*cc-b_*ss,rr*.55*ss+b_*cc,.08+hh*.5),(rr*cc,rr*ss,.08+hh),(rr*.55*cc+b_*ss,rr*.55*ss-b_*cc,.08+hh*.5)],[(0,1,2,3)])
        o=g.make(mat('fbf4f4'),(x+.2,y,0)); o.scale=(s*1.25,)*3; o=G().dome(0,0,.12,.11,1.2,8).make(mat('f2b632'),(x+.2,y,0)); o.scale=(s*1.25,)*3
for i in range(46): 
    x=X['end']+R.uniform(-14,17); y=ry(x)+R.uniform(-4.4,3.6); lily(x,y,R.uniform(.55,.95),i%2==0)

# ================= MAP TABLES =================
def dark(o): return o
MB=Vector((0,-600,0)); pr=proj(2.15,90.3,23.75); sea=mat('1d5a68','p',.3)
def tab(c,m): obj('sea',[(c.x-300,c.y-300,-.02),(c.x+300,c.y-300,-.02),(c.x+300,c.y+300,-.02),(c.x-300,c.y+300,-.02)],[(0,1,2,3)],m)
tab(MB,mat('2f8396','p',.35))
for cid in('356','104'): cmap(cid,pr,.12,mat('b9a77c'),MB+Vector((0,0,.1)),.02)
BD=cmap('050',pr,.42,mat('2fa05a'),MB+Vector((0,0,.45)),.003)
RIV=[]
def ribbon(pts,w,zt,m):
    P_=[Vector(pr(p)) for p in pts]; dense=[]
    for i in range(len(P_)-1):
        p0,p1,p2,p3=P_[max(i-1,0)],P_[i],P_[i+1],P_[min(i+2,len(P_)-1)]
        for j in range(8): u=j/8; dense.append(.5*((2*p1)+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3))
    v=[];f=[]
    for i,p in enumerate(dense):
        d=(dense[min(i+1,len(dense)-1)]-dense[max(i-1,0)]).normalized(); q=Vector((-d.y,d.x))*w*(.7+.6*i/len(dense)); v+=[(*(p+q),0),(*(p-q),0)]
        if i: f.append((2*i-2,2*i-1,2*i+1,2*i))
    o=obj('river',v,f,m,MB+Vector((0,0,zt))); RIV.append((o,len(f))); return o
rm=mat('9fe0ea','e',strength=.85)
ribbon([(89.75,25.85),(89.68,25.3),(89.7,24.7),(89.72,24.2),(89.8,23.82)],.09,.9,rm)
ribbon([(88.35,24.45),(88.75,24.3),(89.15,24.02),(89.8,23.82),(90.2,23.5),(90.6,23.25)],.09,.905,rm)
ribbon([(92.0,24.85),(91.3,24.55),(90.98,24.05),(90.65,23.5),(90.6,23.25),(90.62,22.9),(90.85,22.4)],.1,.91,rm)
o=G().cyl(0,0,0,.09,.9,8).dome(0,0,.9,.24,1,14).make(mat('f42a41'),MB+Vector((*pr((90.41,23.78)),.87))); pop(o,2.6,'u',.5)
# partition
MP=Vector((0,-1200,0)); p2=proj(.46,80,24.5); tab(MP,mat('27323f','p',.4))
for cid,c,h in(('356','c9a77a',.16),('524','6f7480',.08),('064','6f7480',.08),('104','6f7480',.08),('144','6f7480',.08),('004','6f7480',.08),('156','5d626e',.05),('364','6f7480',.08)):
    cmap(cid,p2,h,mat(c),MP+Vector((0,0,h)),.05)
PK=cmap('586',p2,.3,mat('2f8a57'),MP+Vector((0,0,.3)),.05); EB=cmap('050',p2,.3,mat('35a566'),MP+Vector((0,0,.3)),.02)
A0,B0=p2((69.5,29.5)),p2((90.2,24.3)); DOT=[]
for i in range(23):
    u=(i+.5)/23; q=(lerp(A0[0],B0[0],u),lerp(A0[1],B0[1],u),.75+1.9*math.sin(pi*u)); DOT.append(pop(G().dome(0,0,0,.085,1,8).make(mat('f42a41','e',strength=1.3),MP+Vector(q)),46.6+.055*i,'u',.25))
def flat(s,size,lon,lat,z_,t,c): z_=.76 if z_>.5 else z_; o=text(s,size,.03,mat(c),MP+Vector((*p2((lon,lat)),z_)),upright=False); pop(o,t,'u',.5)
flat('ভারত',1.5,79,21.5,.36,45.9,'4a3318'); flat('পশ্চিম',.66,69.3,29.2,.64,46.2,'ffffff'); flat('পাকিস্তান',.66,68.4,27.2,.64,46.3,'ffffff')
flat('পূর্ব বাংলা',.8,90.8,18.8,.3,47.9,'ffffff')
o=text('১৯৪৭',2.2,.2,mat('f3ead6'),MP+Vector((*p2((88.5,9.5)),.55))); o.rotation_euler=(1.0,0,0); pop(o,45.3,'u',.7)

# ================= LIGHT, AIR, CAMERA =================
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; t=wd.node_tree; bg=t.nodes['Background']; tc=t.nodes.new('ShaderNodeTexCoord'); sx=t.nodes.new('ShaderNodeSeparateXYZ'); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.0; mr.inputs['From Max'].default_value=.42
SKY=t.nodes.new('ShaderNodeMix'); SKY.data_type='RGBA'; t.links.new(tc.outputs['Generated'],sx.inputs[0]); t.links.new(sx.outputs[2],mr.inputs[0]); t.links.new(mr.outputs[0],SKY.inputs[0]); t.links.new(SKY.outputs[2],bg.inputs[0])
ld=bpy.data.lights.new('sun','SUN'); SUN=bpy.data.objects.new('sun',ld); COL.objects.link(SUN); ld.angle=.02
# t: horizon, zenith, sun colour, sun energy, elevation, azimuth
AIR=[(0,'f2c79a','5f9db0','ffe2b8',3.6,48,-40),(7.4,'f2c79a','5f9db0','ffe2b8',3.6,48,-40),(7.5,'f7bd84','6fa3bd','ffd2a0',3.6,30,-50),(13.5,'f7bd84','6fa3bd','ffd2a0',3.6,30,-50),(16.5,'f5cd7d','69a4b6','ffdca6',3.9,36,-35),(21.5,'f5cd7d','69a4b6','ffdca6',3.9,36,-35),(24,'bfe3e4','3f96c4','fff0d8',4.1,48,-30),(29,'bfe3e4','3f96c4','fff0d8',4.1,48,-30),(31.5,'f8c283','5c8bb8','ffd9a4',3.9,36,-55),(36.5,'f8c283','5c8bb8','ffd9a4',3.9,36,-55),(39,'9a8f9c','4a4f68','e8cfc0',2.5,32,-35),(44.99,'8f8794','454a62','e8cfc0',2.4,32,-35),(45,'3d4654','232b38','ffe9cc',3.4,45,-40),(52.49,'3d4654','232b38','ffe9cc',3.4,45,-40),(52.5,'8a5f78','2b3157','ffc4a0',2.4,28,-45),(59,'c06a62','2b3157','ffb890',2.4,24,-45),(61.5,'a8573f','43303c','ff9f70',2.5,26,-40),(64.4,'a8573f','43303c','ff9f70',2.5,26,-40),(66,'fbd291','459bcb','fff0d0',4.1,42,-40),(69,'fbd291','459bcb','fff0d0',4.1,42,-40),(72,'c5e6ec','459fd0','fff4e0',4.0,44,-45),(77,'c5e6ec','459fd0','fff4e0',4.0,44,-45),(79.5,'ffd39a','5f9cc0','ffd8a0',3.9,34,-60),(86,'ffcf96','6a96b8','ffd29a',3.9,30,-60)]
AIR=[(k[0],np.array(hexc(k[1])),np.array(hexc(k[2])),np.array(hexc(k[3])),*k[4:]) for k in AIR]
cam=bpy.data.cameras.new('cam'); cam.lens=28.5; cam.clip_end=600; CAM=bpy.data.objects.new('cam',cam); COL.objects.link(CAM); S.camera=CAM
def P(id,dx,y,z,tx,ty,tz): return ((X[id]+dx,y,z),(X[id]+tx-.4,ty,tz-1.1))
# hold start / hold end poses, eased between; long holds keep drifting
KEY=[]
def hold(id,a_,b_,lead=.95,tail=1.25): KEY.append((SH[id]['t0']+lead,*a_)); KEY.append((SH[id]['t1']-tail,*b_))
hold('mahasthan',P('mahasthan',-2,-15,8.5,.5,14,3.2),P('mahasthan',2.5,-12.5,9.5,1,15,3.0),0)
hold('paharpur',P('paharpur',-3,-14.5,9.5,.4,15,3.9),P('paharpur',2,-12.5,8,.8,15,4.0))
hold('sixty',P('sixty',-3,-14,10.5,.3,15,2.6),P('sixty',0,-12,13,.6,15,2.0))
hold('lalbagh',P('lalbagh',-3,-14.5,7.5,.4,15,3.8),P('lalbagh',2,-12.5,7,.8,15,3.9))
hold('plassey',P('plassey',-3,-15,6.5,.5,11,3.4),P('plassey',2,-13,5.6,1,12,3.4),tail=0)
hold('language',P('language',-2.5,-14,5.5,.4,15,4.0),P('language',1.5,-11.5,4.8,.8,15,4.2),0)
hold('war',P('war',-3,-15.5,4.5,.3,15,5.0),P('war',1.5,-13.5,6.2,.4,15,4.8))
hold('padma',P('padma',-3,-16,6.5,.5,14,3.5),P('padma',3,-15,8.5,2,15,3.6))
hold('end',P('end',-1,-13.5,2.6,.6,14,6.2),P('end',.5,-15.5,3.3,.6,14,6.6),1.2,0)
def camera(t):
    if t<7.5:
        k=ease(t/7.2); q=lerp(0,1,.75*k+.25*t/7.5); az=lerp(-.55,-.02,q); r=lerp(15,19.5,q); h=lerp(7.5,16.5,q)
        return MB+Vector((r*math.sin(az)+.0,-r*math.cos(az)*.9,h)),MB+Vector((lerp(0,-4.4,q),lerp(.3,-.2,q),.3))
    if 45<=t<52.5: q=(t-45)/7.5; q=.6*ease(q)+.4*q; return MP+Vector((lerp(-2,2,q),lerp(-14.5,-12.2,q),lerp(15.5,13.6,q))),MP+Vector((lerp(0,1.2,q),-1.6,0))
    ks=[k for k in KEY if (k[0]<45)==(t<45)]
    if t<=ks[0][0]: return Vector(ks[0][1]),Vector(ks[0][2])
    for u,w in zip(ks,ks[1:]):
        if t<=w[0]:
            q=(t-u[0])/(w[0]-u[0]); travel=abs(u[2][0]-w[2][0])>10
            q=ease(q) if travel else q+.0
            p,tg=Vector(u[1]).lerp(Vector(w[1]),q),Vector(u[2]).lerp(Vector(w[2]),q)
            if travel: p.z+=1.6*math.sin(pi*q); 
            return p,tg
    return Vector(ks[-1][1]),Vector(ks[-1][2])
def boatx(t):
    c=camera(clamp(t,7.5,44.99) if t<48 else max(t,52.5))[1].x; return c+7.8+.5*math.sin(t*.45)+5.5*ease((t-37.5)/3)*(t<48)
STAT=[]
def cull(t):
    # skip whole stretches of the world that the camera cannot see
    global STAT
    if not STAT:
        dyn={o.name for o,*_ in POPS+SMOKE+LET+CONF}|{o.name for o in BPS}|{o.name for o,_ in RIV}|{FLAG71.name}
        for o in list(COL.objects):
            if o.name in dyn or o.type not in('MESH','CURVE') or o.name.startswith(('ground','water','sea')) : continue
            if o.parent or o.location.z<-20: continue
            STAT.append((o,Vector(o.location)))
    c=camera(t)[0]
    for o,l in STAT:
        h=abs(l.x-c.x)>(300 if l.y<-250 else 40+.75*max(0,l.y+14)) or abs(l.y-c.y)>(400 if l.y<-250 else 200)
        if o.hide_render!=h: o.hide_render=h
def update(t):
    cull(t)
    i=max(j for j in range(len(AIR)) if AIR[j][0]<=t); u,w=AIR[i],AIR[min(i+1,len(AIR)-1)]; k=ease((t-u[0])/max(w[0]-u[0],.001)); L=[lerp(u[j],w[j],k) for j in range(1,7)]
    FOGE.inputs[0].default_value=L[0]; SKY.inputs[6].default_value=L[0]; SKY.inputs[7].default_value=L[1]; bg.inputs[1].default_value=1.12; ld.color=L[2][:3]; ld.energy=L[3]
    SUN.rotation_euler=(math.radians(90-L[4]),0,math.radians(L[5]))
    p,tg=camera(t); CAM.location=p; CAM.rotation_euler=(tg-p).to_track_quat('-Z','Y').to_euler()
    for o,t0,mode,d,s in POPS:
        q=clamp((t-t0)/d); e=1+2.2*(q-1)**3+1.2*(q-1)**2 if q<1 else 1; hid=e<.06; e=max(e,.06)
        if o.hide_render!=hid: o.hide_render=hid
        ns=(s[0],s[1],s[2]*e) if mode=='z' else (s[0]*e,s[1]*e,s[2]*e)
        if tuple(o.scale)!=ns: o.scale=ns
    WATER.inputs['W'].default_value=t*.35
    bx=boatx(t); NOUKA.location=(bx,ry(bx)-.2,.02+.05*math.sin(t*2.1)); NOUKA.rotation_euler=(.03*math.sin(t*1.7),.03*math.sin(t*1.3),.1*math.cos(bx*.09))
    NOUKA.location.z=-60 if t<7.5 or 45<=t<52.5 or t>77.5 and False else NOUKA.location.z
    for o,x,y,vx in EXTRA: o.location=(x+vx*((t%40)-10)*1.0*.4,y,.03*math.sin(t*1.9+x)); o.rotation_euler=(.03*math.sin(t*1.5+x),0,0 if vx>0 else pi)
    q=ease((t-37.6)/5.5); SHIP.location=(X['plassey']+lerp(17,6.2,q),5.2-lerp(.5,2.2,q),.04*math.sin(t*1.4)); SHIP.rotation_euler=(.02*math.sin(t*1.2),0,pi-.12)
    for o,x,y,dt,j in SMOKE:
        s=t-37.5-dt; 
        if s<0 or s>4.5: o.hide_render=True; continue
        o.hide_render=False; g=.1+(.42+.08*j)*(1-math.exp(-1.6*s)); g*=clamp((4.5-s)/2); o.location=(x+.35*s+.25*math.sin(j*2.1),y-1.6-1.6*(1-math.exp(-2.5*s))*(.5+.16*j),1.5+.35*s+.2*j); o.scale=(g,g,g)
    for o,x,y,ph,dt in LET:
        s=t-54.4-dt; o.hide_render=s<=0
        if s>0: g=ease(s/.7); o.location=(x+.25*math.sin(t+ph),y,6.2+2.9*(1-math.exp(-.8*s))+.9*math.sin(ph)+.15*math.sin(t*1.4+ph)); o.scale=(g,g,g); o.rotation_euler=(pi/2,0,.25*math.sin(t*.9+ph))
    # flag of 1971 climbs the pole for victory
    k=ease((t-64.6)/1.6); FLAG71.location.z=.5+lerp(2.2,9.4-4.6*.6-.23,k); FLAG71.hide_render=t<61.2 or t>75
    for o,x,y,h,ph,sp in CONF:
        s=t-65.4-(ph*.08); o.hide_render=s<=0 or s>6
        if s>0: o.location=(x+.6*math.sin(s*2+ph),y,max(.6,h-sp*s*1.6)); o.rotation_euler=(s*3+ph,s*2.3+ph*2,ph)
    for (o,w,v) in FLAGS:
        if o is not FLAG71 and t<73 or o is FLAG71 and not 60<t<75: continue
        n=v.copy(); u=v[:,0]/w; ph=u*8.5-t*5.2+v[:,2]/w*1.2; n[:,1]+=w*.075*u**.8*np.sin(ph); n[:,0]-=w*.03*u; n[:,2]+=w*.022*u*np.sin(ph*.7+1)-w*.05*u*u
        o.data.vertices.foreach_set('co',n.ravel()); o.data.update()
    for o,x,dr,sp in CARS: o.location=((x*dr+dr*sp*(t-70)+75+150*3)%150-75,dr*.62,5.9); o.rotation_euler=(0,0,0 if dr>0 else pi)
    for i,o in enumerate(TRAIN): o.location.x=-30+8.5*(t-71)-i*5.5
    BRIDGE.location.z=-10*(1-ease((t-69.0)/1.9))
    for o in BPS: o.hide_render=t<69
    k=ease(t/1.8); BD.location.z=lerp(-.5,.45,k)
    for i,(o,nf) in enumerate(RIV):
        s=clamp((t-1.6-.25*i)/.9); o.hide_render=s<=0; o.scale=(1,1,1)
    k=ease((t-45.5)/1.0); PK.location.z=EB.location.z=lerp(.02,.42,k)

r=S.render; r.engine='CYCLES'; r.resolution_x=1280; r.resolution_y=720; r.resolution_percentage=a.scale; r.use_persistent_data=True; r.image_settings.file_format='JPEG'; r.image_settings.quality=96
r.threads_mode='FIXED' if os.environ.get('TH') else 'AUTO'; r.threads=int(os.environ.get('TH',4)); c=S.cycles; c.samples=a.samples; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoising_prefilter='FAST'; c.denoising_quality='FAST'; c.max_bounces=2; c.diffuse_bounces=int(os.environ.get('DB',0)); c.glossy_bounces=1; c.transmission_bounces=0; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.12
S.frame_end=int(TL['duration']*FPS)-1; r.fps=FPS
if a.blend: update(66.9); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend),compress=True); sys.exit()
fr=[int(float(x)*FPS) for x in a.stills.split(',')] if a.stills else range(*a.range)
for f in fr:
    p=f'{a.out}/{f:05d}.jpg'
    if os.path.exists(p) and not a.stills: continue
    t0=time.time(); update(warp(f/FPS)); tu=time.time()-t0; r.filepath=p[:-4]+'.part.jpg'; bpy.ops.render.render(write_still=True); os.replace(r.filepath,p); print('F',f,round(tu,2),round(time.time()-t0,2),flush=True)
