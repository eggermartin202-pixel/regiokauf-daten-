"""Ravna One - kompletter Blender-Aufbau (1 Einheit = 1 cm).
  python build.py            -> ravna-one.blend + ravna-one.glb
  python build.py hero ...   -> rendert zusaetzlich die genannten Szenen
"""
import bpy, math, sys, os, random
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__)); T=D+'/tex/'
OUT=os.environ.get('OUT',D+'/renders'); Q=float(os.environ.get('Q','1')); SPP=int(os.environ.get('SPP','160'))
W,H=7.1,15.2; R=1.22; EY=4.55
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene

# ---------- Materialien ----------
def mat(name,col=(.5,.5,.5),metal=0,rough=.4,coat=0,emit=None,es=0,tex=None,nrm=None,nstr=.5,ior=1.5,film=0,etex=False,aniso=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; I=b.inputs
    I['Base Color'].default_value=(*col,1); I['Metallic'].default_value=metal; I['Roughness'].default_value=rough
    I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.03; I['IOR'].default_value=ior; I['Anisotropic'].default_value=aniso
    if film: I['Thin Film Thickness'].default_value=film; I['Thin Film IOR'].default_value=1.45
    if emit: I['Emission Color'].default_value=(*emit,1); I['Emission Strength'].default_value=es
    if tex:
        t=n.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(T+tex,check_existing=True); t.extension='EXTEND'
        n.links.new(t.outputs['Color'],I['Emission Color' if etex else 'Base Color'])
        if etex: I['Emission Strength'].default_value=es
    if nrm:
        t=n.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(T+nrm,check_existing=True); t.image.colorspace_settings.name='Non-Color'
        nm=n.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=nstr
        n.links.new(t.outputs['Color'],nm.inputs['Color']); n.links.new(nm.outputs['Normal'],I['Normal'])
    return m
M=dict(
 frame=mat('Titan rabenschwarz',(.050,.058,.068),1,.27),
 ring=mat('Titan poliert',(.32,.35,.37),1,.16),
 glass=mat('Frontglas',(.004,.005,.006),0,.05,1),
 screen=mat('Display Hugin',(.002,.002,.003),0,.12,1,tex='screen_home.png',etex=True,es=1.0),
 back=mat('Federglas',(.02,.04,.06),.82,.30,1,tex='feather_col.png',nrm='feather_nrm.png',nstr=.55,film=330),
 egg=mat('Ei-Tuerkis',(.29,.72,.63),0,.35,.4),
 glow=mat('Statusring',(.29,.72,.63),0,.4,emit=(.12,.80,.60),es=1.5),
 dark=mat('Schwarz matt',(.008,.009,.010),0,.5),
 baffle=mat('Objektiv innen',(.012,.013,.015),.6,.35),
 lens=mat('Linse',(.020,.045,.150),.55,.03,1,film=430),
 iris=mat('Linse Kern',(.001,.001,.002),0,.04,1),
 flash=mat('Blitz',(.80,.74,.55),0,.25,1),
 pcb=mat('Platine',(.02,.1,.14),.1,.42,.35,tex='board.png'),
 pkg=mat('Munin Traeger',(.02,.03,.04),0,.38,.2,tex='pkg.png'),
 die=mat('Munin Die',(.1,.1,.2),.75,.20,1,tex='die.png',film=380),
 mem=mat('Speicherstapel',(.030,.036,.044),.35,.22,.6),
 can=mat('Abschirmung',(.50,.52,.54),1,.32),
 ic=mat('IC',(.016,.018,.021),0,.45),
 cap=mat('Kondensator',(.42,.30,.20),0,.4),
 gold=mat('Gold',(.90,.62,.25),1,.25),
 copper=mat('Kupfer',(.86,.43,.26),1,.30),
 batt=mat('Akku',(.045,.055,.062),.2,.42),
 oled=mat('OLED',(.02,.03,.05),.7,.18,1,film=300),
 mid=mat('Mittelrahmen',(.17,.19,.20),1,.42))

# ---------- Geometrie ----------
def outline(w,h,r,n=20,e=2.35):
    p=[]
    for cx,cy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for i in range(n+1):
            a=math.radians(a0+90*i/n); c,s=math.cos(a),math.sin(a)
            p.append((cx*(w/2-r)+r*math.copysign(abs(c)**(2/e),c), cy*(h/2-r)+r*math.copysign(abs(s)**(2/e),s)))
    return p
def loft(name,m,w,h,r,prof,closed=False,loc=(0,0,0),rot=(0,0,0),n=20,uv=None,par=None,e=2.35,sharp=38):
    """prof: Liste (Einzug, z); jede Stufe ist ein versetztes Rundrechteck."""
    V=[];F=[]; k=4*(n+1)
    for d,z in prof:
        V+=[(x,y,z) for x,y in outline(w-2*d,h-2*d,max(r-d,.004),n,e)]
    N=len(prof)
    for i in range(N if closed else N-1):
        a,b=i*k,((i+1)%N)*k
        for j in range(k): F.append((a+j,a+(j+1)%k,b+(j+1)%k,b+j))
    if not closed: F+= [tuple(range(k-1,-1,-1)),tuple(range((N-1)*k,N*k))]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.materials.append(m)
    U=me.uv_layers.new(); uw,uh=uv or (w,h)
    for l in me.loops:
        c=V[l.vertex_index]; U.data[l.index].uv=(c[0]/uw+.5,c[1]/uh+.5)
    me.polygons.foreach_set('use_smooth',[True]*len(F))
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    me.set_sharp_from_angle(angle=math.radians(sharp)); me.update()
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.parent=par
    return o
def disc(name,m,rad,prof,**k): return loft(name,m,2*rad,2*rad,rad,prof,n=28,e=2,**k)
def box(name,m,w,h,z0,z1,r=.05,b=.02,**k):
    return loft(name,m,w,h,r,[(0,z0),(0,z1-b),(b*.3,z1-b*.3),(b,z1)],n=5,**k)
def grp(name,par=None):
    o=bpy.data.objects.new(name,None); sc.collection.objects.link(o); o.parent=par; o.empty_display_size=.4; return o

root=grp('RAVNA ONE')
G={n:grp(n,root) for n in('1 Frontglas','2 OLED','3 Rahmen','4 Platine und Munin','5 Akku','6 Kuehlplatte','7 Rueckglas','8 Auge')}
gF,gO,gR,gP,gA,gK,gB,gE=G.values()
def arc(z0,z1,d,n=7): # weiche Kante von Aussenwand (z0) zur Flaeche (z1)
    return [(d*(1-math.cos(i/n*math.pi/2)),z0+(z1-z0)*math.sin(i/n*math.pi/2)) for i in range(n+1)]

# 1 Frontglas + Anzeige
loft('Frontglas',M['glass'],W-.10,H-.10,R-.05,[(0,.30)]+arc(.32,.38,.09),par=gF)
sw,sh=W-.32,H-.32
o=loft('Anzeige',M['screen'],sw,sh,R-.15,[(0,.3812),(0,.3820)],par=gF)
disc('Frontkamera',M['iris'],.13,[(0,.3822),(.01,.3835)],loc=(0,H/2-.56,0),par=gF)
# 2 OLED
box('OLED Panel',M['oled'],W-.45,H-.45,.235,.295,r=R-.2,b=.01,par=gO)
box('Flexkabel',M['copper'],2.2,.9,.227,.237,r=.1,b=.004,loc=(1.2,-5.9,0),par=gO)
# 3 Rahmen
out=[(.075*(1-math.cos(t))**1.0,.335*math.sin(t)) for t in [math.radians(a) for a in range(-90,91,9)]]
loft('Titanrahmen',M['frame'],W,H,R,out+[(.17,.335),(.17,-.335)],closed=True,par=gR,n=28)
loft('Mittelplatte',M['mid'],W-.3,H-.3,R-.15,[(0,.14),(0,.24)],par=gR)
def side(name,m,sx,y,l,w=.26,t=.05,d=.0): # Element auf der langen Seite
    return loft(name,m,w,l,w/2-.001,[(0,-.1),(0,t*.4),(.012,t*.8),(.035,t)],n=10,e=2,loc=(sx*(W/2-d),y,0),rot=(0,sx*math.pi/2,0),par=gR)
side('Ruftaste Mulde',M['dark'],1,1.6,2.04,.30,.004)
side('Ruftaste',M['ring'],1,1.6,1.98,.24,.030)
side('Schieber Mulde',M['dark'],-1,3.3,1.28,.30,.004)
side('Schieber offen (tuerkis)',M['egg'],-1,3.60,.58,.23,.010)
side('Privatschieber',M['ring'],-1,3.02,.60,.235,.040)
def bottom(name,m,x,w,h,t): return loft(name,m,w,h,h/2-.001,[(0,-.1),(0,t)],n=10,e=2,loc=(x,-H/2,0),rot=(math.pi/2,0,0),par=gR)
bottom('USB-C',M['dark'],0,.90,.30,.003); bottom('USB-C Zunge',M['mid'],0,.66,.08,.005)
for s in(-1,1):
    for i in range(6): bottom(f'Lautsprecher {s*(i+1)}',M['dark'],s*(1.0+i*.24),.12,.12,.003)
# 4 Platine (Bauteile zeigen nach -Z, also zur Rueckseite)
flip=grp('Platine Rueckseite',gP); flip.rotation_euler=(0,math.pi,0)
box('Platine',M['pcb'],6.5,5.6,-.02,.05,r=.6,b=.01,loc=(0,4.4,0),par=flip,uv=(6.5,6.5))
chip=grp('MUNIN 1',flip); chip.location=(-2.12,3.1,.05)
box('Munin Traeger',M['pkg'],1.9,1.9,0,.045,r=.05,b=.008,par=chip)
box('Munin Die',M['die'],.90,.96,.045,.085,r=.015,b=.003,par=chip,loc=(0,-.10,0))
for s in(-1,1):
    for j in(0,1):
        for k in range(4): box(f'Speicher {s} {j} Lage {k}',M['mem'],.30,.45,.045+k*.011,.0545+k*.011,r=.01,b=.0015,par=chip,loc=(s*.65,.145-j*.49,0))
for i in range(16):
    for s in(-1,1): box('Stuetzkondensator',M['cap'],.045,.028,.045,.068,r=.005,b=.004,par=chip,loc=(-.6+i*.08,-.68 if s<0 else -.77,0))
random.seed(5)
ics=[(-2.1,5.15,1.6,1.4,.10,'can'),(-2.0,6.4,1.2,.5,.08,'ic'),(2.12,6.0,1.7,1.2,.10,'can'),(2.12,4.5,1.7,1.3,.10,'can'),(1.75,3.15,.85,.9,.08,'ic'),(2.75,3.15,.6,.8,.07,'ic'),(2.1,2.2,1.5,.45,.07,'ic')]
for i,(x,y,w,h,z,m) in enumerate(ics): box(f'Baustein {i}',M[m],w,h,.05,.05+z,r=.05,b=.015,loc=(x,y,0),par=flip)
c=0
while c<230:
    x,y=random.uniform(-3.1,3.1),random.uniform(1.75,7.0)
    if any(abs(x-a)<w/2+.09 and abs(y-b)<h/2+.09 for a,b,w,h,_,_ in ics+[(-2.12,3.1,2.0,2.0,0,0)]) or (abs(x)<1.02 and abs(y-EY)<2.52): continue
    l,b=random.choice([(.10,.05),(.07,.035),(.16,.09)]); 
    if random.random()<.5:l,b=b,l
    box('SMD',M[random.choice(['cap','cap','ic','gold'])],l,b,.05,.05+min(l,b)*.8,r=.006,b=.006,loc=(x,y,0),par=flip); c+=1
loft('Kameramodul',M['ic'],1.8,4.85,.5,[(0,.05),(0,.19),(.03,.21)],loc=(0,EY,0),par=flip)
for k in(-1,0,1): disc(f'Sensor {k}',M['gold'],.60,[(0,.21),(0,.222)],loc=(0,EY+1.5*k,0),par=flip); box(f'Sensorflaeche {k}',M['oled'],.72,.54,.222,.226,r=.02,b=.001,loc=(0,EY+1.5*k,0),par=flip)
box('Anschlussplatine',M['pcb'],6.1,.85,-.02,.05,r=.2,b=.01,loc=(0,-6.7,0),par=flip,uv=(6.5,6.5))
box('Haptikmotor',M['can'],1.6,.6,.05,.17,r=.08,b=.02,loc=(-1.9,-6.7,0),par=flip)
# 5 Akku
ba=grp('Akku Rueckseite',gA); ba.rotation_euler=(0,math.pi,0)
box('Akkuzelle',M['batt'],6.2,7.3,-.13,.235,r=.18,b=.06,loc=(0,-2.4,0),par=ba)
box('Akku Lasche',M['egg'],.9,.5,.235,.2365,r=.1,b=.001,loc=(2.3,.8,0),par=ba)
def text(s,size,loc,m,par):
    cu=bpy.data.curves.new(s,'FONT'); cu.body=s; cu.size=size; cu.extrude=.001; cu.align_x='CENTER'
    cu.font=bpy.data.fonts.load('/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf',check_existing=True)
    o=bpy.data.objects.new('Text '+s,cu); sc.collection.objects.link(o); o.location=loc; o.parent=par; cu.materials.append(m)
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q=bpy.data.objects.new('Text '+s,me); sc.collection.objects.link(q); q.location=loc; q.parent=par; bpy.data.objects.remove(o); return q
text('4000 mAh',.42,(0,-2.7,.236),M['can'],ba)
# 6 Kuehlplatte
kk=grp('Kuehlplatte Rueckseite',gK); kk.rotation_euler=(0,math.pi,0)
box('Dampfkammer',M['copper'],5.6,6.2,.240,.270,r=.35,b=.01,loc=(0,-1.4,0),par=kk)
box('Dampfkammer Munin-Kontakt',M['copper'],1.9,2.9,.240,.270,r=.25,b=.01,loc=(-2.0,2.75,0),par=kk)
for i in range(11): box(f'Kanal {i}',M['copper'],.16,5.4,.270,.278,r=.07,b=.005,loc=(-2.25+i*.45,-1.4,0),par=kk)
# 7 Rueckglas, 8 Auge
bk=grp('Rueckseite aussen',gB); bk.rotation_euler=(0,math.pi,0)
loft('Federglas',M['back'],W-.10,H-.10,R-.05,[(0,.30)]+arc(.315,.38,.13),par=bk,uv=(W,H),n=28)
text('ravna',.42,(-2.1,-6.55,.3802),M['ring'],bk)
ey=grp('Auge aussen',gE); ey.rotation_euler=(0,math.pi,0); ey.location=(0,EY,0)
def pill(name,m,w,l,prof,**k): return loft(name,m,w,l,w/2,prof,n=28,e=2,par=ey,**k)
PW,PL=1.90,4.95
pill('Kamerarahmen',M['ring'],PW,PL,[(0,.35)]+arc(.42,.455,.035,5)+[(.055,.455),(.065,.445),(.065,.35)],closed=True)
pill('Kameraglas',M['glass'],PW-.12,PL-.12,[(0,.35),(0,.445)])
pill('Statuslicht',M['glow'],PW-.20,PL-.20,[(0,.44),(0,.4465),(.022,.4465),(.022,.44)],closed=True)
def dome(name,m,rad,z,hh,**k): disc(name,m,rad,[(rad*(1-math.cos(t)),z+hh*math.sin(t)) for t in [math.pi/2*i/14 for i in range(14)]],par=ey,**k)
for k,nm in((1,'Ultraweit'),(0,'Haupt'),(-1,'Tele')):
    L=(0,1.5*k,0)
    disc(nm+' Fassung',M['frame'],.665,[(0,.44)]+arc(.452,.468,.02,4)+[(.045,.468),(.075,.450),(.075,.44)],closed=True,par=ey,loc=L)
    disc(nm+' innen',M['baffle'],.60,[(0,.44),(0,.447)],par=ey,loc=L)
    dome(nm+' Linse',M['lens'],{1:.42,0:.54,-1:.50}[k],.447,.018,loc=L)
    if k==-1: loft(nm+' Prisma',M['iris'],.56,.44,.07,[(0,.462),(0,.4665)],n=6,par=ey,loc=L)
    else:
        q=.20 if k else .30
        disc(nm+' Blende',M['frame'],q+.02,[(0,.455),(0,.467),(.018,.468),(.018,.455)],closed=True,par=ey,loc=L); dome(nm+' Kern',M['iris'],q,.460,.009,loc=L)
disc('Blitz',M['flash'],.075,[(0,.44),(0,.448)],par=ey,loc=(.62,.75,0))
disc('Tiefensensor',M['oled'],.075,[(0,.44),(0,.448)],par=ey,loc=(-.62,.75,0))
disc('Mikrofon',M['dark'],.03,[(0,.44),(0,.4475)],par=ey,loc=(.62,-.75,0))

# ---------- Speichern ----------
args=sys.argv[1:]
if not args or 'save' in args:
    bpy.ops.file.pack_all()

# ---------- Studio ----------
def light(name,loc,tgt,sx,sy,p,col=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=p; l.color=col
    o=bpy.data.objects.new(name,l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
cam=bpy.data.objects.new('Kamera',bpy.data.cameras.new('Kamera')); sc.collection.objects.link(cam); sc.camera=cam
def look(loc,tgt,lens,f=None,focus=None):
    cam.location=loc; cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens; cam.data.clip_end=2000
    cam.data.dof.use_dof=bool(f)
    if f: cam.data.dof.aperture_fstop=f; cam.data.dof.focus_distance=(Vector(focus or tgt)-Vector(loc)).length
w=bpy.data.worlds.new('Studio'); sc.world=w; w.use_nodes=True
def world(c,s): b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=s
EGG=(.36,.66,.61)
def backdrop(floor_z,back_y,col=EGG):
    # Hohlkehle
    prof=[(-160,floor_z)]+[(back_y-20+20*math.sin(t),floor_z+20-20*math.cos(t)) for t in [math.pi/2*i/24 for i in range(25)]]+[(back_y,420)]
    V=[(x,y,z) for y,z in prof for x in(-600,600)]; F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]
    me=bpy.data.meshes.new('Hohlkehle'); me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(mat('Hintergrund',col,0,.75))
    o=bpy.data.objects.new('Hohlkehle',me); sc.collection.objects.link(o); return o
r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.samples=SPP; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=8; c.sample_clamp_indirect=4
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'; sc.view_settings.exposure=.65
r.image_settings.file_format='PNG'
def dup(name,loc,rot,screen=None):
    """Zweites Geraet: verknuepfte Kopie der ganzen Hierarchie."""
    mp={}
    for o in [root]+list(root.children_recursive):
        q=o.copy(); sc.collection.objects.link(q); mp[o]=q
    for o,q in mp.items():
        if o.parent in mp: q.parent=mp[o.parent]
    if screen:
        a=mp[bpy.data.objects['Anzeige']]; a.data=a.data.copy()
        a.data.materials[0]=mat('Display '+screen,(.002,.002,.003),0,.12,1,tex=f'screen_{screen}.png',etex=True,es=1.0)
    q=mp[root]; q.name=name; q.location=loc; q.rotation_euler=rot; return q
def shoot(name,x,y,spp=None):
    r.resolution_x=int(x*Q); r.resolution_y=int(y*Q); r.filepath=f'{OUT}/{name}.png'; c.samples=spp or SPP; bpy.ops.render.render(write_still=True)
def explode(k):
    for g,z in zip(G.values(),(4.6,3.2,1.5,-.6,-.6,-2.8,-4.6,-5.7)): g.location.z=z*k

UP=math.pi/2
def scene_hero():
    root.location=(4.6,2,8.1); root.rotation_euler=(UP,0,math.pi-.42)      # Rueckseite zur Kamera
    dup('Front',(-4.8,-1,8.1),(UP,0,.30))
    backdrop(.5,45); world((.75,.92,.90),.35)
    light('Haupt',(-34,-20,36),(0,0,7),22,14,17000); light('Kante',(30,4,22),(2,0,8),6,34,9000,(.9,1,1)); light('Oben',(6,-10,44),(3,0,8),30,8,7000)
    look((0,-66,12),(0,0,7.9),78); shoot('hero',2400,1350)
def scene_bildschirme():
    root.location=(-4.3,-2,8.1); root.rotation_euler=(UP,0,.07)
    dup('Kamera',(4.3,-2,8.1),(UP,0,-.07),'cam'); dup('App',(-12.9,0,8.1),(UP,0,.2),'app'); dup('Protokoll',(12.9,0,8.1),(UP,0,-.2),'log')
    backdrop(.5,45); world((.75,.92,.90),.35)
    light('Haupt',(-46,-6,40),(0,0,7),22,14,17000); light('Kante',(46,-6,34),(0,0,8),8,30,11000); light('Oben',(0,-8,50),(0,0,8),40,8,9000)
    look((0,-84,10),(0,0,8.1),78); shoot('bildschirme',2400,1200)
def scene_explode():
    explode(1.75); root.rotation_euler=(UP,0,0); root.location=(0,0,9)
    bd=backdrop(-3,70); world((.8,.93,.92),.5)
    light('Haupt',(30,30,46),(0,0,9),34,20,26000); light('Fuell',(34,-30,20),(0,0,9),16,30,9000); light('Kante',(-10,50,30),(0,0,9),30,8,12000)
    bd.rotation_euler=(0,0,-math.pi/2-.95)
    look((58,46,28),(0,0,8.6),74); shoot('explosion',2400,1350)
def scene_chip():
    for n in(gF,gO,gR,gA,gK,gB,gE):
        for o in n.children_recursive: o.hide_render=True
    root.rotation_euler=(0,math.pi,0) # Bauteile nach oben; 1 Einheit = 1 cm
    backdrop(-1.2,40,(.05,.16,.16)); world((.7,.85,.9),.35); cx,cy=-2.12,3.1
    light('Haupt',(cx-6,cy+7,9),(cx,cy,0),7,4,900); light('Streif',(cx+7,cy+1,4),(cx,cy,0),1.2,7,500,(.85,1,.97)); light('Vorn',(cx,cy-8,7),(cx,cy,0),6,1.2,420)
    cam.data.clip_start=.01
    look((cx-1.6,cy-3.7,3.3),(cx+.05,cy-.10,.1),60,4.5,(cx,cy-.2,.13)); shoot('chip',2400,1350)
def scene_kamera():
    root.location=(0,0,8.1); root.rotation_euler=(UP+.10,0,math.pi+.55)
    backdrop(-6,40); world((.75,.92,.90),.35)
    light('Haupt',(-34,0,40),(0,0,11),14,12,12000); light('Kante',(24,-2,20),(0,0,11),.8,26,2600); light('Oben',(4,-8,40),(0,0,12),26,6,6000)
    look((-8,-27,17),(-.2,0,12.0),100); shoot('kamera',1600,1600)
def scene_side():
    root.location=(0,0,.43); root.rotation_euler=(0,math.pi,0)
    root.rotation_euler=(0,0,math.radians(20)); root.location=(0,0,1)
    backdrop(.52,45); world((.75,.92,.90),.4)
    light('Haupt',(-18,14,26),(0,0,0),20,12,9000); light('Seite',(-24,-2,7),(-3,3,1),16,5,3400)
    look((-15.5,-7.5,8.2),(-4.6,1.6,.9),92); shoot('schieber',1600,1600)
for a in args:
    if a!='save': globals()['scene_'+a]()
if not args or 'save' in args:
    # Praesentationsszene in der .blend-Datei
    root.location=(0,0,8.1); root.rotation_euler=(UP,0,math.pi-.42)
    backdrop(.5,45); world((.75,.92,.90),.35); light('Haupt',(-26,-26,34),(0,0,7),26,14,16000); light('Kante',(30,4,22),(2,0,8),6,34,9000); look((0,-62,11),(0,0,7.9),100)
    r.resolution_x,r.resolution_y=1600,1600
    # Explosion animiert: Bild 1 geschlossen, Bild 90 offen
    for f,k in((1,0),(90,1.0)):
        explode(k); [g.keyframe_insert('location',frame=f) for g in G.values()]
    pose=(root.location.copy(),root.rotation_euler.copy()); root.location=(0,0,0); root.rotation_euler=(UP,0,0); root.scale=(.01,)*3
    bpy.ops.object.select_all(action='DESELECT')
    for o in [root]+list(root.children_recursive): o.select_set(True)
    sc.frame_end=90
    bpy.ops.export_scene.gltf(filepath=D+'/ravna-one.glb',export_format='GLB',use_selection=True,export_yup=True,export_image_format='WEBP',export_image_quality=82,export_apply=True,export_animation_mode='SCENE')
    # Acht Einzelanimationen zu einer zusammenfassen ("Aufklappen")
    import json,struct
    p=D+'/ravna-one.glb'; d=open(p,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n]); one=dict(name='Aufklappen',channels=[],samplers=[])
    for an in j['animations']:
        k=len(one['samplers']); one['samplers']+=an['samplers']; one['channels']+=[dict(ch,sampler=ch['sampler']+k) for ch in an['channels']]
    j['animations']=[one]; b=json.dumps(j,separators=(',',':')).encode(); b+=b' '*(-len(b)%4); rest=d[20+n:]
    open(p,'wb').write(d[:8]+struct.pack('<II',20+len(b)+len(rest),len(b))+d[16:20]+b+rest)
    root.location,root.rotation_euler=pose; root.scale=(1,)*3
    sc.frame_end=90; sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=D+'/ravna-one.blend',compress=True)
