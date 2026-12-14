"""Erzeugt assets/props.glb mit Blender (bpy).
Aufruf: python3 build_assets.py   (benötigt `pip install bpy`)
Konvention: Vorderseite zeigt nach -Y, oben ist +Z (wird beim glTF-Export zu +Z vorne / +Y oben).
"""
import bpy, math, os, bmesh
bpy.ops.wm.read_factory_settings(use_empty=True)
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','props.glb')

def mat(name,col,rough=.5,metal=0.,coat=0.):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name);m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if coat: b.inputs['Coat Weight'].default_value=coat
    return m
def srgb(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
WHITE=mat('Kunststoff weiss',srgb('#f1efe9'),.38)
WHITE2=mat('Kunststoff matt',srgb('#e6e3dc'),.6)
DARK=mat('Kunststoff dunkel',srgb('#1c1d20'),.55)
GREY=mat('Kunststoff grau',srgb('#4a4d52'),.5)
STEEL=mat('Stahl',srgb('#cfd2d6'),.28,1)
BRASS=mat('Messing',srgb('#c9a24a'),.3,1)
COPPER=mat('Kupfer',srgb('#d98a4e'),.25,1)
BLUE=mat('Hebel blau',srgb('#2453b5'),.4)
RED=mat('VDE rot',srgb('#c8231b'),.42)
YEL=mat('Signalgelb',srgb('#f2bd00'),.45)
RUB=mat('Gummi',srgb('#222325'),.85)
TEAL=mat('Geraet petrol',srgb('#11707a'),.42)
LCD=mat('Display',srgb('#9fb3a0'),.2)
GLASS=mat('Sichtfenster',srgb('#20262a'),.08)
CABLE=mat('NYM Mantel',srgb('#a3a5a6'),.55)
IND=mat('Anzeige',srgb('#d02020'),.4)

def sel(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def finish(o,m,bev=0.,seg=3,smooth=True):
    if m: o.data.materials.append(m)
    if bev:
        md=o.modifiers.new('bev','BEVEL');md.width=bev;md.segments=seg;md.limit_method='ANGLE';md.harden_normals=True
    if smooth:
        for p in o.data.polygons: p.use_smooth=True
    return o
def box(sx,sy,sz,loc,m,bev=.001,seg=3,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot);o=bpy.context.active_object
    o.scale=(sx,sy,sz);sel(o);bpy.ops.object.transform_apply(scale=True,rotation=False,location=False)
    return finish(o,m,bev,seg)
def cyl(r,d,loc,m,axis='Y',bev=0.,v=32,r2=None,seg=2):
    rot={'X':(0,math.pi/2,0),'Y':(math.pi/2,0,0),'Z':(0,0,0)}[axis]
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,vertices=v,location=loc,rotation=rot)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r2,depth=d,vertices=v,location=loc,rotation=rot)
    o=bpy.context.active_object;finish(o,m,bev,seg);return o
def cut(o,cutter):
    md=o.modifiers.new('cut','BOOLEAN');md.object=cutter;md.operation='DIFFERENCE';md.solver='EXACT'
    sel(o);bpy.ops.object.modifier_apply(modifier='cut');bpy.data.objects.remove(cutter)
def join(objs,name):
    for o in objs:
        sel(o)
        for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join()
    o=bpy.context.active_object;o.name=name;o.data.name=name;return o
def place(o,x):
    o.location.x+=x

# ---------- Reiheneinbaugeräte (Breite 17,6 mm je TE) ----------
TE=.0176
def module(name,te,lever_m,lever_w,extra=None,x=0.):
    w=te*TE-.0006
    parts=[box(w,.045,.09,(0,-.0225,0),WHITE,.0012),
           box(w,.026,.046,(0,-.058,0),WHITE,.0015),
           box(w*.92,.004,.012,(0,-.0705,.03),WHITE2,.0006)]
    for zz in (.034,-.034):
        for k in range(te):
            xx=-w/2+TE*(k+.5)
            parts.append(cyl(.0028,.0012,(xx,-.0452,zz),DARK,'Y'))
            parts.append(cyl(.0022,.0008,(xx,-.0449,zz),STEEL,'Y'))
    if extra: parts+=extra(w)
    body=join(parts,name)
    ind=box(.005,.0012,.005,(-w/2+TE*.5 if te>1 else 0,-.0712,-.014),IND,0);ind.name=name+'_ind';ind.data.name=name+'_ind'
    lv=box(lever_w,.013,.017,(0,-.0040,.0045),lever_m,.002)
    sel(lv);lv.location=(0,-.071,0);lv.name=name+'_lever';lv.data.name=name+'_lever'
    for o in (body,ind,lv): place(o,x)
    return body
module('LS',1,DARK,.0085,x=0)
module('FI',4,BLUE,.03,extra=lambda w:[cyl(.0034,.003,(w/2-.012,-.0715,-.012),YEL,'Y',bev=.0006)],x=.2)
module('HS',3,RED,.032,x=.4)
module('LS3',3,DARK,.03,x=.6)

# ---------- Schalterprogramm ----------
def frame(name,w,h,holes,x):
    f=box(w,.009,h,(0,-.0045,0),WHITE,.0035,4)
    for hx,shape in holes:
        if shape=='round':
            c=cyl(.0255,.03,(hx,-.005,0),None,'Y',v=64)
        else:
            c=box(.056,.03,.056,(hx,-.005,0),None,0)
        cut(f,c)
    parts=[f]
    for hx,shape in holes:
        if shape=='round':
            parts.append(cyl(.0262,.002,(hx,-.003,0),WHITE2,'Y',v=64))
            for s in (-1,1):
                parts.append(cyl(.0024,.0006,(hx+s*.0095,-.0043,0),DARK,'Y',v=20))
                parts.append(box(.009,.004,.0035,(hx,-.0062,s*.0232),STEEL,.0004))
    o=join(parts,name);place(o,x);return o
frame('Steckdose',.08,.08,[(0,'round')],x=0)
frame('Steckdose2',.151,.08,[(-.0355,'round'),(.0355,'round')],x=.2)
frame('Schalterrahmen',.08,.08,[(0,'sq')],x=.45)
r=box(.0545,.008,.0545,(0,-.006,0),WHITE,.003,4);r.name='Wippe';r.data.name='Wippe';place(r,.6)
# Herdanschlussdose
def herd():
    b=cyl(.042,.018,(0,-.009,0),WHITE,'Y',bev=.003,v=64)
    s=cyl(.006,.002,(0,-.0185,0),STEEL,'Y',v=24)
    o=join([b,s],'Herddose');place(o,.75)
herd()

# ---------- Werkzeuge ----------
def tester():
    p=[box(.032,.024,.15,(0,0,0),YEL,.007,4),
       box(.024,.003,.032,(0,-.012,.03),GLASS,.0015),
       box(.028,.004,.05,(0,-.011,-.045),RUB,.003)]
    for i in range(5): p.append(box(.03,.003,.004,(0,-.0125,-.03-i*.008),DARK,.0008))
    p.append(cyl(.006,.03,(0,0,.09),DARK,'Z',bev=.001))
    p.append(cyl(.0016,.018,(0,0,.112),STEEL,'Z'))
    p.append(cyl(.0028,.0015,(.009,-.0125,.055),IND,'Y'))
    o=join(p,'W_Pruefer');place(o,1.0)
tester()
def driver():
    p=[cyl(.0145,.075,(0,0,0),RED,'Z',bev=.004,v=6),
       cyl(.0148,.025,(0,0,.045),YEL,'Z',bev=.003,v=6),
       cyl(.0095,.012,(0,0,.063),RED,'Z',r2=.006,bev=.001),
       cyl(.0036,.09,(0,0,.115),RED,'Z'),
       cyl(.0028,.016,(0,0,.168),STEEL,'Z')]
    p.append(box(.0055,.0012,.008,(0,0,.178),STEEL,0))
    o=join(p,'W_Schrauber');place(o,1.1)
driver()
def stripper():
    p=[]
    for s in (-1,1):
        p.append(box(.018,.012,.12,(s*.014,0,-.06),RED,.004,4,rot=(0,s*.12,0)))
        p.append(box(.012,.009,.05,(s*.006,0,.025),STEEL,.0015))
    p.append(cyl(.006,.026,(0,0,.0),STEEL,'Y'))
    p.append(box(.004,.004,.012,(0,-.006,.045),DARK,0))
    o=join(p,'W_Zange');place(o,1.2)
stripper()
def meter():
    p=[box(.08,.036,.155,(0,0,0),YEL,.008,4),
       box(.068,.006,.138,(0,-.0175,0),GREY,.004),
       box(.054,.002,.028,(0,-.0208,.043),LCD,.002),
       cyl(.019,.006,(0,-.021,-.006),DARK,'Y',bev=.0015,v=48),
       box(.004,.003,.016,(0,-.0245,.002),YEL,.0005)]
    for i,m in enumerate((RED,DARK,DARK)): p.append(cyl(.0045,.004,(-.022+i*.022,-.0205,-.055),m,'Y'))
    for i in range(4): p.append(box(.01,.002,.005,(-.024+i*.016,-.0205,.017),DARK,.0008))
    o=join(p,'W_Messgeraet');place(o,1.3)
meter()
def drill():
    p=[cyl(.031,.16,(0,-.02,.0),TEAL,'Y',bev=.006),
       cyl(.026,.03,(0,.075,0),DARK,'Y',bev=.004),
       box(.036,.05,.13,(0,.025,-.085),DARK,.01,4,rot=(-.18,0,0)),
       box(.06,.1,.04,(0,.02,-.165),DARK,.006),
       box(.05,.07,.012,(0,.02,-.14),TEAL,.003),
       cyl(.016,.035,(0,-.115,0),STEEL,'Y',bev=.002),
       cyl(.034,.05,(0,-.16,0),STEEL,'Y',bev=.0015,v=48),
       cyl(.003,.07,(0,-.17,0),STEEL,'Y')]
    for i in range(12):
        a=i/12*math.tau
        p.append(box(.004,.006,.004,(math.cos(a)*.033,-.187,math.sin(a)*.033),STEEL,0,rot=(0,-a,0)))
    o=join(p,'W_Bohrer');place(o,1.45)
drill()
def coil():
    cu=bpy.data.curves.new('coil','CURVE');cu.dimensions='3D';cu.bevel_depth=.0045;cu.bevel_resolution=3
    sp=cu.splines.new('POLY');n=220;sp.points.add(n-1)
    for i in range(n):
        t=i/n*6*math.tau;r=.055+.0095*((i/n*6)%2)
        sp.points[i].co=(math.cos(t)*r,(i/n)*.03-.015,math.sin(t)*r,1)
    o=bpy.data.objects.new('W_Kabel',cu);bpy.context.collection.objects.link(o);o.data.materials.append(CABLE)
    sel(o);bpy.ops.object.convert(target='MESH');o=bpy.context.active_object;o.name='W_Kabel'
    for pg in o.data.polygons: pg.use_smooth=True
    place(o,1.6)
coil()

bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',export_apply=True,export_yup=True,export_materials='EXPORT')
print('OK',OUT,os.path.getsize(OUT))
