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
CHROME=mat('Chrom',srgb('#dcdfe2'),.12,1)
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
def ground(o):
    bpy.context.scene.cursor.location=(0,0,0);sel(o);bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
def sph(r,loc,m,sc=(1,1,1),seg=16,ring=10):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=seg,ring_count=ring);o=bpy.context.active_object;o.scale=sc;sel(o);bpy.ops.object.transform_apply(scale=True,rotation=False,location=False);return finish(o,m)
def tor(R,r,loc,m,rot=(0,math.pi/2,0),seg=32):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=loc,rotation=rot,major_segments=seg,minor_segments=8);o=bpy.context.active_object;sel(o);bpy.ops.object.transform_apply(rotation=True,scale=True,location=False);return finish(o,m)
def rod(a,b,r,m,v=12):
    import mathutils
    a=mathutils.Vector(a);b=mathutils.Vector(b);d=b-a
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,vertices=v,location=(a+b)/2);o=bpy.context.active_object
    o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');sel(o);bpy.ops.object.transform_apply(rotation=True,scale=True,location=False);return finish(o,m)
def wheel(p,x,y,R,w,rim=STEEL):
    p.append(cyl(R,w,(x,y,R),RUB,'X',bev=R*.18,v=28,seg=2))
    p.append(cyl(R*.62,w+.012,(x,y,R),rim,'X',bev=.01,v=24,seg=1))
    p.append(cyl(R*.2,w+.03,(x,y,R),DARK,'X',v=12))
    for k in range(5):
        a=k/5*math.pi*2;p.append(cyl(R*.05,w+.02,(x,y+math.cos(a)*R*.38,R+math.sin(a)*R*.38),DARK,'X',v=6))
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
                parts.append(cyl(.0015,.0004,(hx+s*.0095,-.0048,0),GREY,'Y',v=12))      # Kinderschutz-Schieber
            parts.append(cyl(.0034,.0012,(hx,-.0047,-.016),STEEL,'Y',v=16))          # Befestigungsschraube
            parts.append(box(.0052,.0007,.0008,(hx,-.0054,-.016),DARK,0))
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
    GRN=mat('LED gruen',srgb('#2fd06a'),.3)
    p=[box(.034,.026,.15,(0,0,0),YEL,.008,4),
       box(.036,.028,.05,(0,0,-.05),RUB,.006,4),                          # Softgrip
       box(.024,.003,.034,(0,-.013,.03),GLASS,.0015)]
    for i in range(6): p.append(box(.03,.003,.003,(0,-.0138,-.035-i*.0065),DARK,.0008))   # Griffrillen
    for i in range(7): p.append(sph(.0022,(-.009+i*.003,-.0135,.055),IND if i>3 else GRN,seg=8,ring=6))   # LED-Skala 12-400 V
    p.append(cyl(.0065,.032,(0,0,.091),DARK,'Z',bev=.001))
    p.append(cyl(.009,.003,(0,0,.077),RED,'Z',v=20))                       # Fingerschutz
    p.append(cyl(.0016,.02,(0,0,.115),STEEL,'Z'))
    p.append(box(.012,.006,.008,(0,.013,.02),DARK,.002))                    # Taste hinten
    p.append(cyl(.004,.02,(0,0,-.085),DARK,'Z'))                            # Kabelausgang
    o=join(p,'W_Pruefer');place(o,1.0)
tester()
def driver():
    p=[cyl(.0145,.08,(0,0,0),RED,'Z',bev=.004,v=24),
       cyl(.0125,.02,(0,0,-.048),RED,'Z',r2=.0145,bev=.002,v=24),
       cyl(.0098,.014,(0,0,.046),RED,'Z',r2=.0065,bev=.001,v=24),
       cyl(.0038,.09,(0,0,.098),RED,'Z',v=16),
       cyl(.0028,.016,(0,0,.151),STEEL,'Z',v=12)]
    for i in range(6):
        a=i/6*math.tau;p.append(box(.006,.004,.07,(math.cos(a)*.0136,math.sin(a)*.0136,0),YEL,.0015,rot=(0,0,a)))   # Softgrip-Einlagen
    p.append(cyl(.0105,.002,(0,0,-.058),YEL,'Z',v=24))
    p.append(box(.0055,.0012,.008,(0,0,.161),STEEL,0))
    o=join(p,'W_Schrauber');place(o,1.1)
driver()
def stripper():
    # Kombizange: Stahlkopf mit Backen, Niete, Schneide, Zweikomponenten-Griffe mit VDE-Fingerschutz
    p=[box(.03,.011,.03,(0,0,0),STEEL,.003),cyl(.0085,.014,(0,0,0),CHROME,'Y',bev=.002,v=20),cyl(.004,.016,(0,0,0),DARK,'Y',v=12)]
    for s in (-1,1):
        p.append(box(.0115,.0095,.052,(s*.006,0,.041),STEEL,.0025,rot=(0,-s*.07,0)))
        for k in range(4): p.append(box(.0015,.0098,.0012,(s*.0012,0,.05+k*.006),DARK,0))
        p.append(box(.012,.0092,.032,(s*.009,0,-.026),STEEL,.002,rot=(0,s*.18,0)))
        r=(0,s*.12,0);cx=s*.019
        p.append(box(.021,.015,.1,(cx,0,-.09),RED,.006,4,rot=r))
        p.append(box(.009,.0165,.066,(cx+s*.0015,0,-.095),YEL,.004,3,rot=r))
        p.append(box(.032,.017,.006,(s*.013,0,-.041),RED,.002))
        p.append(sph(.0108,(s*.031,0,-.139),RED,sc=(1,.7,1)))
    p.append(box(.0025,.0099,.012,(0,0,.019),DARK,0))
    o=join(p,'W_Zange');place(o,1.2)
stripper()
def meter():
    p=[box(.086,.04,.162,(0,.002,0),RUB,.012,4),                         # Gummi-Holster
       box(.078,.036,.152,(0,0,0),YEL,.008,4),
       box(.066,.006,.136,(0,-.0175,0),GREY,.004),
       box(.056,.003,.03,(0,-.0208,.043),LCD,.002),
       cyl(.02,.006,(0,-.021,-.006),DARK,'Y',bev=.0015,v=48),
       box(.004,.003,.017,(0,-.0245,.002),YEL,.0005)]
    for i in range(12):
        a=i/12*math.tau;p.append(box(.0012,.001,.004,(math.cos(a)*.026,-.0208,-.006+math.sin(a)*.026),WHITE,0,rot=(0,-a+math.pi/2,0)))   # Skalenstriche
    for i,m in enumerate((RED,DARK,DARK)):
        p.append(cyl(.0055,.005,(-.022+i*.022,-.0205,-.058),m,'Y',v=20));p.append(cyl(.0022,.006,(-.022+i*.022,-.022,-.058),STEEL,'Y',v=10))
    for i in range(4): p.append(box(.011,.002,.006,(-.024+i*.016,-.0205,.017),DARK,.0008))
    o=join(p,'W_Messgeraet');place(o,1.3)
meter()
def drill():
    p=[cyl(.031,.15,(0,-.02,.0),TEAL,'Y',bev=.006,v=32),
       cyl(.027,.032,(0,.07,0),DARK,'Y',bev=.004,v=32),
       box(.036,.05,.13,(0,.025,-.085),DARK,.01,4,rot=(-.18,0,0)),
       box(.07,.11,.055,(0,.025,-.175),DARK,.008),                         # Akku 18 V
       box(.072,.112,.012,(0,.025,-.15),TEAL,.003),
       cyl(.016,.035,(0,-.11,0),STEEL,'Y',bev=.002),
       cyl(.034,.05,(0,-.155,0),DARK,'Y',bev=.0015,v=48),
       cyl(.003,.075,(0,-.215,0),STEEL,'Y'),
       box(.012,.01,.016,(0,-.03,-.03),RED,.003)]                          # Abzug
    for i in range(16):
        a=i/16*math.tau;p.append(box(.004,.04,.004,(math.cos(a)*.034,-.155,math.sin(a)*.034),RUB,0,rot=(0,-a,0)))   # Bohrfutter-Rillen
    for i in range(5): p.append(box(.003,.022,.002,(.0315,.045+i*.0,-.012+i*.006),DARK,0))    # Lueftungsschlitze
    for i in range(5): p.append(box(.003,.022,.002,(-.0315,.045,-.012+i*.006),DARK,0))
    for i in range(4): p.append(box(.008,.004,.003,(-.015+i*.01,-.031,-.2),mat('LED Akku',srgb('#3ddc84'),.3),0))   # Ladeanzeige
    p.append(box(.004,.04,.06,(.037,.03,-.1),STEEL,.002))                  # Gürtelclip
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

# ---------- v4: Außenbereich, Wallbox, PV, Leiter, Auto ----------
def emat(name,col,strength):
    m=mat(name,col,.3);b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=strength;return m
ANTH=mat('Anthrazit',srgb('#2c3034'),.35,.3)
LGREY=mat('Lichtgrau',srgb('#a9aeb2'),.45)
ALU=mat('Aluminium',srgb('#c9ccd0'),.32,.9)
ORANGE=mat('Leiter orange',srgb('#e2701d'),.5)
OPAL=mat('Opalglas',srgb('#f4efe4'),.15)
LENS=mat('Fresnellinse',srgb('#f6f3ea'),.12)
PAINT=mat('Autolack',srgb('#2d4f6e'),.18,.55,coat=1.)
CARGL=mat('Autoglas',srgb('#11181d'),.05,.2)
LEDG=emat('LED gruen',srgb('#40ff90'),6.)
LEDW=emat('Scheinwerfer',srgb('#fff6e0'),2.)
TAIL=emat('Rueckleuchte',srgb('#c0100c'),1.5)

def wallbox():
    p=[box(.3,.12,.4,(0,-.06,0),ANTH,.03,6),
       box(.25,.012,.32,(0,-.124,.02),WHITE,.018,5),
       box(.13,.006,.012,(0,-.131,.13),LEDG,.003),
       box(.06,.004,.02,(0,-.131,-.07),DARK,.004),
       cyl(.04,.05,(0,-.12,-.15),DARK,'Y',bev=.006,v=40),
       cyl(.029,.08,(0,-.16,-.15),RUB,'Y',bev=.004,v=32)]
    p.append(box(.03,.03,.05,(.1,-.05,-.215),DARK,.006))
    o=join([x for x in p if x],'Wallbox');place(o,2.0)
wallbox()
def inverter():
    p=[box(.42,.15,.52,(0,-.075,0),WHITE,.02,5),
       box(.38,.006,.06,(0,-.152,.2),ANTH,.004),
       box(.1,.004,.05,(0,-.156,.11),GLASS,.004),
       box(.006,.004,.006,(.07,-.156,.13),LEDG,0)]
    for k in range(7): p.append(box(.36,.02,.012,(0,-.15,-.03-k*.028),WHITE2,.003))
    for i,x in enumerate((-.14,-.1,-.06,-.02,.06,.13)): p.append(cyl(.012 if i<4 else .016,.04,(x,-.07,-.28),DARK,'Z',bev=.002))
    o=join(p,'Wechselrichter');place(o,2.6)
inverter()
def pir():
    # Bewegungsmelder: Wandsockel, Kugelkopf mit facettierter Fresnellinse, Ring, Einstellraedchen
    p=[box(.08,.03,.1,(0,-.015,0),WHITE,.012,5),box(.066,.012,.03,(0,-.034,.032),WHITE2,.006,4),
       cyl(.036,.028,(0,-.04,-.012),WHITE,'Y',bev=.006,v=40)]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.031,location=(0,-.054,-.012),segments=14,ring_count=8);s=bpy.context.active_object;s.scale=(1,.75,1)
    sel(s);bpy.ops.object.transform_apply(scale=True,rotation=False,location=False);finish(s,LENS,smooth=False)
    p.append(tor(.032,.0025,(0,-.054,-.012),WHITE2,rot=(math.pi/2,0,0),seg=40))
    p.append(sph(.0028,(.022,-.043,.032),IND))
    for x in (-.018,0,.018): p.append(cyl(.0055,.008,(x,-.022,-.052),GREY,'Z',v=16));p.append(box(.0012,.009,.002,(x,-.022,-.057),WHITE,0))
    p.append(cyl(.0025,.006,(-.03,-.031,.042),STEEL,'Y',v=10));p.append(cyl(.0025,.006,(.03,-.031,.042),STEEL,'Y',v=10))
    o=join(p+[s],'Bewegungsmelder');place(o,3.0)
pir()
def ext():
    # Feuchtraum-Steckdose IP44: Sockel, gewoelbter Klappdeckel mit Scharnier, Dichtung, Federlasche, Kabelverschraubung
    p=[box(.088,.04,.098,(0,-.02,0),LGREY,.01,5),
       box(.084,.005,.092,(0,-.0425,-.002),RUB,.003),
       box(.08,.016,.086,(0,-.053,-.004),LGREY,.014,6),
       box(.066,.006,.07,(0,-.0625,-.006),LGREY,.012,5),
       cyl(.0065,.074,(0,-.05,.043),LGREY,'X',bev=.001,v=20)]
    for x in (-.03,0,.03): p.append(cyl(.0062,.01,(x,-.05,.043),LGREY,'X',bev=.001,v=16))
    p.append(box(.026,.012,.008,(0,-.064,-.048),LGREY,.003))
    p.append(box(.018,.004,.004,(0,-.071,-.048),GREY,.001))
    p.append(cyl(.010,.014,(0,-.02,-.055),RUB,'Z',v=18));p.append(cyl(.0115,.006,(0,-.02,-.05),GREY,'Z',v=6))
    p.append(cyl(.0055,.03,(0,-.02,-.075),CABLE,'Z',v=12))
    o=join(p,'Aussensteckdose');place(o,3.2)
ext()
def wlamp():
    p=[box(.14,.09,.2,(0,-.045,0),ANTH,.012,4),
       box(.17,.11,.02,(0,-.055,.11),ANTH,.006),
       box(.108,.006,.138,(0,-.088,0),OPAL,.004)]
    for x in (-.06,.06): p.append(box(.01,.008,.17,(x,-.092,0),ANTH,.002))
    o=join(p,'Wandleuchte');place(o,3.45)
wlamp()
def finder():
    p=[box(.065,.028,.14,(0,0,0),YEL,.012,5),
       box(.045,.004,.032,(0,-.014,.035),GLASS,.003),
       box(.055,.006,.05,(0,-.012,-.04),RUB,.004),
       cyl(.022,.006,(0,-.014,-.005),DARK,'Y',v=48)]
    for i in range(3): p.append(box(.012,.003,.006,(-.016+i*.016,-.016,.0),RED if i==0 else DARK,.001))
    o=join(p,'W_Sucher');place(o,1.75)
finder()
def ladder():
    BLUE2=mat('Leiter Kappe',srgb('#1f4fa0'),.5)
    p=[]
    for s in (-1,1):
        for x in (-.21,.21):
            p.append(box(.045,.03,.86,(x,s*.1,.42),ALU,.004,rot=(s*.24,0,0)))
            p.append(box(.012,.034,.84,(x+(.018 if x>0 else -.018),s*.1,.42),ALU,.002,rot=(s*.24,0,0)))   # C-Profil-Kante
            p.append(box(.06,.07,.035,(x,s*.205,.018),RUB,.008))                                              # Gummifuss
            p.append(cyl(.012,.06,(x,s*.012,.83),DARK,'X',v=14))                                               # Gelenk
    for x in (-.2,.2): p.append(box(.012,.25,.008,(x,.0,.32),mat('Spreizgurt',srgb('#202020'),.8),.002))   # Spreizsicherung
    for k in range(3):
        z=.2+k*.21;y=-.2+z/.82*.19
        p.append(box(.42,.09,.022,(0,y,z),ALU,.003))
        for r in range(5): p.append(box(.40,.006,.004,(0,y-.034+r*.017,z+.012),ALU,0))                      # Antirutsch-Rillen
        for x in (-.21,.21): p.append(box(.018,.1,.03,(x,y,z),BLUE2,.004))                                   # Stufenkappen
    p.append(box(.46,.3,.045,(0,0,.82),ORANGE,.008))
    for i in range(3):
        for j in range(2): p.append(cyl(.012,.05,(-.1+i*.1,-.05+j*.1,.82),DARK,'Z',v=12))                 # Werkzeugablage-Loecher
    p.append(box(.12,.01,.025,(0,-.15,.80),DARK,.003))
    o=join(p,'Stehleiter');ground(o);place(o,4.0)
ladder()

# ---------- v5: Werkstatt, Transporter, Koop-Kollege ----------
VANW=mat('Transporter weiss',srgb('#eceeee'),.22,.4,coat=.8)
GREEN=mat('Flaschengruen',srgb('#1f5a24'),.45)
BOTTLE=mat('Braunglas',srgb('#4a2a0c'),.12)
CAP=mat('Kronkorken',srgb('#d8c060'),.3,1)
HIVIS=mat('Warnweste',srgb('#ff7a00'),.55)
REFL=mat('Reflexstreifen',srgb('#d8dade'),.2,.6)
WORK=mat('Arbeitshose',srgb('#24406e'),.8)
SKIN=mat('Haut',srgb('#d9a383'),.6)
BOOT=mat('Arbeitsschuh',srgb('#3a2c22'),.7)
def crate():
    LBL=mat('Etikett',srgb('#e9d9a8'),.6);LBL2=mat('Etikett rot',srgb('#b0261c'),.5)
    p=[box(.4,.3,.04,(0,0,.02),GREEN,.006)]
    for s in (-1,1):
        p.append(box(.4,.02,.27,(0,s*.14,.15),GREEN,.006));p.append(box(.02,.3,.27,(s*.19,0,.15),GREEN,.006))
        p.append(box(.13,.025,.035,(0,s*.142,.23),DARK,.01))                                  # Grifföffnung
        for z in (.07,.13,.19): p.append(box(.36,.024,.008,(0,s*.142,z),GREEN,.002))          # Rippen
    for i in range(4):
        for j in range(3):
            x,y=-.135+i*.09,-.09+j*.09
            p.append(cyl(.031,.17,(x,y,.125),BOTTLE,'Z',v=24))
            p.append(cyl(.031,.04,(x,y,.23),BOTTLE,'Z',v=24,r2=.014))                         # Schulter
            p.append(cyl(.0135,.05,(x,y,.275),BOTTLE,'Z',v=16))
            p.append(cyl(.0155,.008,(x,y,.302),CAP,'Z',v=16))
            p.append(cyl(.0318,.06,(x,y,.14),LBL,'Z',v=24))                                    # Etikett
            p.append(cyl(.0145,.018,(x,y,.268),LBL2,'Z',v=16))                                 # Halsschleife
    o=join(p,'Bierkasten');ground(o);place(o,10.0)
crate()
def coffee():
    # Kaffeevollautomat: Korpus mit Front-Nische, Auslauf, Abtropfschale mit Gitter, Tasse, Wassertank, Bohnendeckel, Display, Tasten
    TANK=mat('Wassertank',srgb('#9cc3d4'),.08,.0)
    p=[box(.24,.3,.36,(0,0,.18),DARK,.022,4),box(.25,.24,.012,(0,.02,.355),GREY,.006),
       box(.17,.012,.2,(0,-.146,.15),GREY,.012,4),
       box(.13,.07,.05,(0,-.135,.27),STEEL,.012,4),
       box(.2,.13,.03,(0,-.15,.022),STEEL,.008,3),
       cyl(.06,.012,(-.045,.03,.364),DARK,'Z',bev=.003,v=32),cyl(.012,.01,(-.045,.03,.374),GREY,'Z',v=16),
       box(.03,.2,.27,(.135,.03,.175),TANK,.008,3),box(.034,.2,.012,(.135,.03,.31),DARK,.004),
       box(.09,.006,.035,(0,-.152,.325),LCD,.003)]
    for k in range(7): p.append(box(.18,.11,.002,(0,-.15,.038),DARK,0)) if k==0 else p.append(box(.004,.115,.003,(-.075+k*.025,-.15,.0385),STEEL,0))
    for x in (-.012,.012): p.append(cyl(.0055,.022,(x,-.15,.24),CHROME,'Z',v=12))
    for i in range(6): p.append(cyl(.0075,.006,(-.095+i*.038 if i<3 else .095-(i-3)*.038,-.152,.296),STEEL if i!=2 else IND,'Y',v=16))
    p.append(cyl(.033,.072,(0,-.155,.073),WHITE,'Z',bev=.004,v=28,r2=.03));p.append(tor(.018,.005,(.037,-.155,.076),WHITE,rot=(math.pi/2,0,0),seg=20))
    p.append(cyl(.029,.004,(0,-.155,.108),mat('Kaffee',srgb('#3a2214'),.3),'Z',v=24))
    p.append(rod((.1,-.13,.26),(.12,-.17,.14),.004,CHROME))
    o=join(p,'Kaffeemaschine');ground(o);place(o,10.6)
coffee()
def pylon():
    p=[box(.4,.4,.04,(0,0,.02),RUB,.02),cyl(.16,.52,(0,0,.3),HIVIS,'Z',v=32,r2=.03),cyl(.125,.08,(0,0,.24),REFL,'Z',v=32,r2=.105)]
    o=join(p,'Pylon');ground(o);place(o,11.1)
pylon()
def radio():
    # Baustellenradio mit Ueberrollkaefig, zwei Lautsprechern, Display, Drehreglern und Teleskopantenne
    CAGE=mat('Kaefig gelb',srgb('#f2b200'),.42,.1)
    p=[box(.3,.15,.21,(0,0,.135),DARK,.02,4),box(.31,.155,.04,(0,0,.035),RUB,.012)]
    for x in (-.085,.085):
        p.append(cyl(.058,.01,(x,-.076,.135),GREY,'Y',bev=.003,v=40));p.append(cyl(.048,.006,(x,-.083,.135),DARK,'Y',v=36))
        p.append(tor(.05,.003,(x,-.082,.135),GREY,rot=(math.pi/2,0,0),seg=36));p.append(cyl(.014,.006,(x,-.086,.135),GREY,'Y',v=20))
    p.append(box(.07,.006,.036,(0,-.077,.19),LCD,.004))
    for z in (.135,.09): p.append(cyl(.012,.014,(0,-.082,z),GREY,'Y',bev=.002,v=24));p.append(box(.002,.004,.008,(0,-.09,z+.006),WHITE,0))
    for i in range(4): p.append(box(.012,.004,.006,(-.018+i*.012,-.077,.232),GREY,.001))
    R=.011
    for x in (-.17,.17):
        for y in (-.09,.09): p.append(rod((x,y,.02),(x,y,.272),R,CAGE));p.append(sph(R*1.25,(x,y,.272),CAGE));p.append(sph(R*1.25,(x,y,.02),CAGE))
        p.append(rod((x,-.09,.02),(x,.09,.02),R,CAGE))
    for y in (-.09,.09): p.append(rod((-.17,y,.272),(.17,y,.272),R,CAGE))
    p.append(rod((-.17,-.09,.272),(-.17,.09,.272),R,CAGE));p.append(rod((.17,-.09,.272),(.17,.09,.272),R,CAGE))
    p.append(box(.18,.03,.026,(0,-.09,.272),RUB,.01))
    p.append(cyl(.008,.02,(.12,.06,.25),GREY,'Z',v=12));p.append(rod((.12,.06,.26),(.15,.1,.58),.0032,CHROME));p.append(sph(.006,(.15,.1,.58),CHROME))
    o=join(p,'Funkgeraet');ground(o);place(o,11.6)
radio()
def drum():
    # Kabeltrommel: zwei Flansche, aufgewickeltes Kabel, Steckdosen-Einsatz, Kurbel und Tragegriff
    OR=mat('Trommel orange',srgb('#e8661c'),.5)
    p=[]
    for x in (-.13,.13): p.append(cyl(.17,.018,(x,0,.2),OR,'X',bev=.006,v=40));p.append(cyl(.06,.022,(x,0,.2),DARK,'X',v=24))
    p.append(cyl(.12,.24,(0,0,.2),CABLE,'X',v=40))
    for k in range(9): p.append(tor(.122,.01,(-.112+k*.028,0,.2),CABLE,rot=(0,math.pi/2,0),seg=36))
    for y in (-1,1): p.append(rod((-.15,y*.12,.02),(-.15,y*.03,.34),.012,DARK));p.append(rod((.15,y*.12,.02),(.15,y*.03,.34),.012,DARK))
    p.append(rod((-.15,0,.36),(.15,0,.36),.016,RUB))
    for y in (-.1,.1): p.append(box(.32,.03,.02,(0,y,.01),DARK,.006))
    p.append(box(.08,.07,.07,(.17,-.07,.2),OR,.012));p.append(cyl(.026,.008,(.214,-.07,.2),WHITE,'X',v=24))
    p.append(rod((-.145,0,.2),(-.2,.07,.2),.008,STEEL));p.append(cyl(.012,.05,(-.2,.07,.2),RUB,'X',v=14))
    o=join(p,'Kabeltrommel');ground(o);place(o,12.2)
drum()
def toolbox():
    # Werkzeugkoffer: Korpus, Deckel mit Griff, Metallschliessen, Eckschutz
    RD=mat('Koffer rot',srgb('#b3261e'),.45)
    p=[box(.46,.22,.18,(0,0,.09),RD,.015,4),box(.47,.23,.06,(0,0,.21),RD,.02,4),box(.47,.232,.008,(0,0,.18),DARK,.002)]
    for x in (-.15,.15): p.append(box(.04,.012,.05,(x,-.118,.18),STEEL,.004));p.append(box(.03,.24,.02,(x*1.0,0,.25),DARK,.006))
    p.append(rod((-.09,0,.25),(-.09,0,.29),.01,DARK));p.append(rod((.09,0,.25),(.09,0,.29),.01,DARK));p.append(rod((-.09,0,.29),(.09,0,.29),.014,RUB))
    for x in (-.225,.225):
        for y in (-.105,.105): p.append(box(.03,.03,.03,(x,y,.015),DARK,.008))
    o=join(p,'Werkzeugkoffer');ground(o);place(o,12.8)
toolbox()

# ---------- v5.2: detailliertere Fahrzeuge und Figuren (Ursprung am Boden) ----------
PLATE=mat('Kennzeichen',srgb('#f4f4f0'),.4)
PLRED=mat('Kennzeichen rot',srgb('#c8102e'),.4)
def plate(p,y,z,face):
    p.append(box(.52,.02,.12,(0,y,z),PLATE,.008))
    for zz in (z+.045,z-.045): p.append(box(.5,.024,.018,(0,y,zz),PLRED,0))
def transporter():
    p=[]
    # Laderaum mit leicht gewoelbtem Dach
    p.append(box(2.0,3.25,1.72,(0,.78,1.3),VANW,.16,6))
    p.append(box(1.9,3.2,.16,(0,.8,2.2),VANW,.08,6))
    # Fahrerhaus, Motorhaube, Windschutzscheibe
    p.append(box(2.0,1.25,.95,(0,-1.5,.9),VANW,.18,6))
    p.append(box(1.96,.72,.5,(0,-1.85,1.12),VANW,.2,6,rot=(-.2,0,0)))
    p.append(box(1.92,1.0,.75,(0,-1.1,1.72),VANW,.2,6,rot=(-.62,0,0)))
    p.append(box(1.74,.05,.72,(0,-1.52,1.68),CARGL,.03,rot=(-.62,0,0)))
    for x in (-1.0,1.0):
        p.append(box(.03,.95,.6,(x,-.72,1.62),CARGL,.03))
        p.append(box(.04,.02,1.7,(x,-.22,1.05),ANTH,0))          # Tuerfuge Fahrer
        p.append(box(.04,.02,1.7,(x,.95,1.2),ANTH,0))            # Schiebetuer
        p.append(box(.04,1.2,.02,(x,.4,.45),ANTH,0))
        p.append(box(.05,2.0,.035,(x*1.005,1.0,1.95),ALU,.01))    # Schiene
        p.append(box(.04,.26,.05,(x*1.01,-.5,1.05),ANTH,.015))   # Griff
        # Spiegel
        p.append(rod((x*.98,-1.3,1.55),(x*1.2,-1.38,1.6),.02,ANTH))
        p.append(box(.07,.12,.22,(x*1.22,-1.38,1.62),ANTH,.03))
        # Radlaeufe
        for y in (-1.55,1.55):
            p.append(cyl(.44,.06,(x*.985,y,.44),ANTH,'X',v=28))
        # Gelber Zierstreifen
        p.append(box(.02,4.2,.12,(x*1.003,.25,.95),YEL,0))
        p.append(box(.02,4.2,.05,(x*1.003,.25,.82),DARK,0))
    for x in (-.9,.9):
        for y in (-1.55,1.55): wheel(p,x,y,.38,.27)
    # Front: Stossfaenger, Kuehlergrill, Scheinwerfer, Blinker, Nebel
    p.append(box(2.02,.18,.32,(0,-2.13,.5),ANTH,.06,4))
    p.append(box(1.2,.05,.34,(0,-2.11,.88),DARK,.04))
    for k in range(4): p.append(box(1.1,.06,.025,(0,-2.13,.76+k*.08),CHROME,0))
    for x in (-.75,.75):
        p.append(box(.38,.06,.16,(x,-2.1,.92),LEDW,.04))
        p.append(box(.12,.06,.06,(x*1.18,-2.1,.82),mat('Blinker',srgb('#ff9a1a'),.3),.02))
        p.append(cyl(.05,.04,(x*.9,-2.21,.46),LEDW,'Y',v=16))
    plate(p,-2.2,.5,-1)
    # Heck: Fluegeltueren, Fenster, Leuchten, Stossfaenger, Trittstufe
    p.append(box(1.96,.18,.3,(0,2.43,.47),ANTH,.06,4))
    p.append(box(.7,.25,.05,(0,2.5,.38),ALU,.01))
    p.append(box(.02,.04,1.72,(0,2.41,1.33),ANTH,0))
    for x in (-.48,.48):
        p.append(box(.66,.04,.42,(x,2.41,1.78),CARGL,.03))
        p.append(box(.04,.05,.2,(x*.2,2.43,1.3),ALU,.01))
    for x in (-.92,.92):
        p.append(box(.13,.05,.55,(x,2.41,1.0),TAIL,.03))
        p.append(box(.13,.05,.12,(x,2.41,.68),mat('Blinker',srgb('#ff9a1a'),.3),.02))
    p.append(box(.3,.03,.05,(0,2.42,2.1),TAIL,.01))
    plate(p,2.43,.63,1)
    # Dachtraeger mit Alu-Leiter und Rundumleuchte
    for y in (-.6,.4,1.4,2.2):
        p.append(box(1.75,.05,.04,(0,y,2.34),ALU,.01))
        for x in (-.85,.85): p.append(box(.05,.05,.08,(x,y,2.3),ANTH,.01))
    for x in (-.25,.25): p.append(box(.05,2.7,.05,(x,.8,2.4),ALU,.01))
    for k in range(9): p.append(cyl(.015,.5,(0,-.45+k*.32,2.4),ALU,'X',v=8))
    p.append(cyl(.08,.1,(.6,-.95,2.32),mat('Rundumleuchte',srgb('#ff8a00'),.2),'Z',v=20))
    o=join(p,'Transporter');ground(o);place(o,8.0)
transporter()
def prof(pts,w,m,bev=.06,seg=4):
    # Seitenprofil (y,z) als Polygon, in X-Richtung auf Breite w extrudiert
    bm=bmesh.new();a=[bm.verts.new((-w/2,y,z)) for y,z in pts];b=[bm.verts.new((w/2,y,z)) for y,z in pts]
    bm.faces.new(a);bm.faces.new(list(reversed(b)))
    n=len(pts)
    for i in range(n): j=(i+1)%n;bm.faces.new((a[i],a[j],b[j],b[i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new('prof');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('prof',me);bpy.context.collection.objects.link(o)
    return finish(o,m,bev,seg)
def car():
    # Kompaktwagen aus Seitenprofilen: Karosserie mit Radlaeufen, Glashaus, Dach, Saeulen, Scheinwerfer, Stossfaenger
    body=prof([(-2.16,.27),(2.14,.27),(2.18,.5),(2.12,.84),(1.85,.92),(-.95,.92),(-1.95,.83),(-2.17,.66),(-2.21,.42)],1.78,PAINT,.12,5)
    for y in (-1.38,1.4): c=cyl(.42,2.2,(0,y,.36),None,'X',v=40);cut(body,c)
    p=[body,prof([(-.95,.9),(1.88,.9),(1.5,1.37),(-.15,1.4)],1.56,CARGL,.05,3),
       prof([(-.12,1.37),(1.46,1.35),(1.42,1.45),(-.04,1.47)],1.5,PAINT,.04,3)]
    for x in (-.77,.77):
        p.append(rod((x,-.95,.92),(x*.97,-.13,1.42),.045,PAINT));p.append(rod((x,1.88,.92),(x*.97,1.45,1.39),.06,PAINT))
        p.append(rod((x*.985,.6,.92),(x*.97,.62,1.38),.05,PAINT))
        for y in (-1.38,1.4): p.append(cyl(.41,.36,(x*.94,y,.36),ANTH,'X',v=32))
        p.append(box(.03,1.6,.1,(x*1.15,.0,.3),ANTH,.03))
        for y in (-.15,.98): p.append(box(.012,.16,.035,(x*1.165,y,.78),CHROME,.008))
        for y in (-.42,.6): p.append(box(.004,.01,.52,(x*1.158,y,.6),DARK,0))
        p.append(box(.06,.2,.12,(x*1.2,-.82,.98),PAINT,.04));p.append(box(.012,.16,.09,(x*1.255,-.82,.98),CARGL,.02))
    for x in (-.8,.8):
        for y in (-1.38,1.4): wheel(p,x,y,.33,.23)
    p.append(box(1.84,.2,.24,(0,-2.14,.4),ANTH,.08,4));p.append(box(1.84,.2,.24,(0,2.12,.42),ANTH,.08,4))
    p.append(box(.9,.05,.16,(0,-2.2,.66),DARK,.04))
    for i in range(3): p.append(box(.84,.06,.012,(0,-2.205,.61+i*.045),GREY,0))
    for x in (-.62,.62):
        p.append(box(.38,.08,.13,(x,-2.13,.72),CHROME,.04));p.append(box(.32,.09,.09,(x,-2.14,.72),LEDW,.03))
        p.append(box(.4,.06,.14,(x,2.14,.76),TAIL,.03));p.append(box(.16,.07,.06,(x*1.1,-2.22,.36),LEDW,.02))
    plate(p,-2.26,.42,-1);plate(p,2.24,.6,1)
    o=join(p,'Auto');ground(o);place(o,6.0)
car()
# ---------- Organische Figuren aus Metaballs ----------
K_MB=.574  # Oberflaechenradius = K_MB * Einflussradius
class Blob:
    def __init__(s,name,m,res=.016):
        s.mb=bpy.data.metaballs.new(name);s.mb.resolution=res;s.mb.threshold=.6
        s.o=bpy.data.objects.new(name,s.mb);bpy.context.collection.objects.link(s.o);s.m=m
    def ball(s,p,r,sc=None):
        e=s.mb.elements.new();e.co=p;e.radius=r/K_MB
        if sc: e.type='ELLIPSOID';e.size_x,e.size_y,e.size_z=sc
        return e
    def cap(s,a,b,r):
        import mathutils
        a=mathutils.Vector(a);b=mathutils.Vector(b);d=b-a
        e=s.mb.elements.new();e.type='CAPSULE';e.co=(a+b)/2;e.radius=r/K_MB;e.size_x=d.length/2
        e.rotation=mathutils.Vector((1,0,0)).rotation_difference(d.normalized());return e
    def mesh(s,dec=.28):
        sel(s.o);bpy.ops.object.convert(target='MESH');o=bpy.context.active_object
        if dec<1:
            md=o.modifiers.new('dec','DECIMATE');md.ratio=dec;bpy.ops.object.modifier_apply(modifier='dec')
        o.data.materials.clear();return finish(o,s.m)
def fingers(B,palm,base_a,end_a,zs,R,r,side=1):
    """Gekruemmte Finger um eine senkrechte Griffachse (Ursprung) - fuer Faeuste."""
    for k,z in enumerate(zs):
        pts=[]
        for t in (0,.35,.7,1):
            a=math.radians(base_a+(end_a-base_a)*t);rr=R*(1-.12*t)
            pts.append((math.cos(a)*rr*side,math.sin(a)*rr,z))
        for i in range(3): B.cap(pts[i],pts[i+1],r*(1-.12*i))
def hemi(r,loc,m,sc=(1,1,1)):
    o=sph(r,(0,0,0),m,sc,seg=28,ring=14);bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-1e-4],context='VERTS');bm.to_mesh(o.data);bm.free();o.location=loc;sel(o);bpy.ops.object.transform_apply(location=True);return o
def squash(o,sc):
    o.scale=sc;sel(o);bpy.ops.object.transform_apply(scale=True);return o
def worker():
    SHIRT=mat('Arbeitsjacke',srgb('#d4651c'),.78);PANTS=mat('Latzhose anthrazit',srgb('#2d333b'),.82)
    KNEE=mat('Knieschutz',srgb('#151618'),.6);HELM=mat('Helm weiss',srgb('#f2f1ec'),.3,coat=.6)
    BROW=mat('Augenbraue',srgb('#4a3426'),.9);EYE=mat('Auge',srgb('#1a1410'),.2)
    p=[]
    H=Blob('W_Hose',PANTS)
    for x in (-.1,.1):
        H.cap((x,0,.93),(x*1.02,-.015,.5),.088);H.cap((x*1.02,-.015,.5),(x,.005,.13),.066)
    H.ball((0,0,.96),.17,(1.15,.8,.72))
    H.ball((0,-.07,1.18),.13,(1.05,.32,1.05))           # Latz
    for x in (-.075,.075): H.cap((x,-.1,1.27),(x*1.3,.0,1.47),.018)  # Traeger
    p.append(H.mesh())
    J=Blob('W_Jacke',SHIRT)
    J.ball((0,.005,1.24),.19,(1.0,.72,1.2));J.ball((0,0,1.39),.18,(1.12,.76,.7))
    for x in (-1,1):
        J.ball((x*.19,0,1.43),.068)
        J.cap((x*.215,0,1.42),(x*.255,-.02,1.16),.058);J.cap((x*.255,-.02,1.16),(x*.27,-.085,.97),.047)
    p.append(J.mesh())
    S=Blob('W_Haut',SKIN,.011)
    S.cap((0,0,1.49),(0,-.005,1.58),.052)
    S.ball((0,-.005,1.68),.112,(.86,1.0,1.12));S.ball((0,-.03,1.62),.08,(1,.95,.85))
    S.cap((0,-.105,1.69),(0,-.118,1.662),.013)               # Nase
    for x in (-1,1):
        S.ball((x*.098,0,1.675),.026,(.45,1,1.35))                # Ohren
        S.ball((x*.275,-.1,.92),.042,(.65,1,1.15))             # Hand
        S.cap((x*.255,-.125,.94),(x*.245,-.14,.905),.013)      # Daumen
        for k in range(4): S.cap((x*(.26+.012*k),-.13+.008*k,.89),(x*(.262+.012*k),-.12+.008*k,.85),.011)
    p.append(S.mesh(.33))
    for x in (-.038,.038):
        p.append(sph(.015,(x,-.097,1.70),WHITE,(1,.5,.8),seg=12,ring=8));p.append(sph(.0085,(x,-.104,1.70),EYE,(1,.5,1),seg=10,ring=6))
        p.append(box(.034,.01,.009,(x,-.104,1.727),BROW,.003,rot=(0,-x*3,0)))
    p.append(box(.046,.008,.007,(0,-.098,1.628),mat('Mund',srgb('#8a4a3a'),.6),.003))
    p.append(squash(sph(.06,(0,-.04,1.6),mat('Bart',srgb('#5a4332'),.95),seg=14,ring=8),(1.25,.9,.55)))
    # Helm mit Schirm und Ratsche
    p.append(hemi(.125,(0,.005,1.745),HELM,(1,1.12,.95)))
    p.append(box(.19,.085,.01,(0,-.15,1.75),HELM,.004,rot=(-.18,0,0)))
    p.append(box(.03,.25,.016,(0,.005,1.86),HELM,.006))
    p.append(squash(cyl(.124,.014,(0,.005,1.752),DARK,'Z',v=28),(1,1.12,1)))
    # Knieschutz, Reflexstreifen, Schuhe
    for x in (-.1,.1):
        p.append(sph(.06,(x*1.02,-.085,.5),KNEE,(1.1,.55,1.3),seg=14,ring=8))
        p.append(tor(.07,.008,(x,.0,.3),REFL,rot=(0,0,0),seg=20))
        p.append(box(.12,.27,.1,(x,-.045,.055),BOOT,.035))
        p.append(box(.125,.285,.025,(x,-.045,.012),DARK,.01))
        p.append(sph(.055,(x,-.15,.06),BOOT,(1.05,1,.85),seg=12,ring=8))
    p.append(squash(tor(.188,.011,(0,.005,1.13),REFL,rot=(0,0,0),seg=28),(1,.74,1)))
    # Werkzeuggurt, Tasche, Pruefer, Zollstock
    p.append(squash(tor(.19,.018,(0,0,.99),mat('Guertel',srgb('#1a1a1a'),.6),rot=(0,0,0),seg=28),(1.02,.74,1)))
    p.append(box(.11,.07,.13,(.17,-.11,.95),mat('Leder',srgb('#6b4426'),.6),.02))
    p.append(cyl(.012,.16,(.2,-.13,1.06),RED,'Z',v=8));p.append(cyl(.01,.12,(.15,-.13,1.04),YEL,'Z',v=8))
    p.append(box(.025,.015,.11,(-.15,-.08,.62),YEL,.003))
    p.append(box(.11,.012,.08,(0,-.115,1.2),mat('Brusttasche',srgb('#252a31'),.8),.004))
    p.append(cyl(.004,.07,(.03,-.122,1.25),mat('Bleistift',srgb('#e0b020'),.5),'Z',v=6))
    o=join(p,'Arbeiter');ground(o);place(o,12.2)
worker()
def hand():
    """Rechte Hand mit Montagehandschuh, Faust um senkrechten Griff (Ursprung, r~16 mm), Arm Richtung Kamera."""
    GL=mat('Handschuh grau',srgb('#7c8086'),.85);PALM=mat('Handschuh Nitril',srgb('#1c1d20'),.5)
    SL=bpy.data.materials['Arbeitsjacke']
    G=Blob('H_Glove',GL,.006)
    G.ball((.04,.006,0),.032,(.75,1,1.25))                         # Handruecken/Ballen
    fingers(G,None,-30,-205,(.03,.011,-.009,-.028),.03,.0105)
    G.cap((.04,-.02,.035),(.012,-.034,.045),.012);G.cap((.012,-.034,.045),(-.012,-.03,.04),.011)  # Daumen ueber dem Griff
    G.cap((.05,.02,-.03),(.075,-.02,-.085),.028)                   # Handgelenk
    p=[G.mesh(.5)]
    A=Blob('H_Arm',SL,.01)
    A.cap((.075,-.02,-.085),(.13,-.2,-.3),.04);A.ball((.075,-.02,-.085),.04)
    p.append(A.mesh(.5))
    p.append(tor(.042,.007,(.082,-.035,-.105),mat('Buendchen',srgb('#24272b'),.8),rot=(math.radians(55),0,math.radians(-15)),seg=20))
    o=join(p,'Hand');bpy.context.scene.cursor.location=(0,0,0);sel(o);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');place(o,18.0)
hand()
def trees():
    import random;rnd=random.Random(7)
    BARK=mat('Rinde',srgb('#5a4635'),.95);LEAF=mat('Laub',srgb('#4d7a35'),.9);LEAF2=mat('Laub hell',srgb('#6f9a44'),.9);NEED=mat('Nadeln',srgb('#2f5230'),.9)
    # Laubbaum: Stamm mit Ästen, Krone aus verschmolzenen Blattballen
    p=[rod((0,0,0),(0,0,2.2),.16,BARK,v=10),rod((0,0,2.0),(.7,.2,3.1),.07,BARK,v=8),rod((0,0,2.1),(-.6,-.3,3.0),.07,BARK,v=8),rod((0,0,2.2),(0,0,3.5),.1,BARK,v=8)]
    p.append(squash(sph(.28,(0,0,.08),BARK,seg=12,ring=6),(1,1,.35)))
    C=Blob('Krone',LEAF,.09);C2=Blob('Krone2',LEAF2,.09)
    for i in range(9): C.ball(((rnd.random()-.5)*1.2,(rnd.random()-.5)*1.2,3.3+rnd.random()*1.2),.62)        # Kern
    for i in range(30):
        a=rnd.random()*math.tau;e=(rnd.random()-.3)*1.3;r=1.25
        (C if i%3 else C2).ball((math.cos(a)*math.cos(e)*r,math.sin(a)*math.cos(e)*r,3.7+math.sin(e)*1.05),.32+rnd.random()*.2)
    p.append(C.mesh(.2));p.append(C2.mesh(.2))
    o=join(p,'Baum');ground(o);place(o,20.0)
    # Nadelbaum: Stamm und gestufte Kegel
    p=[cyl(.12,1.2,(0,0,.6),BARK,'Z',v=10)]
    for k in range(5):
        z=1.0+k*.75;r=1.5-k*.27
        p.append(cyl(r,1.25,(0,0,z+.55),NEED,'Z',v=14,r2=.05))
    o=join(p,'Tanne');ground(o);place(o,22.0)
trees()
def face(p,c,r,skin_blob,eye_y,hair=None):
    """Augen mit Weiss, Brauen, Nase, Mund vor einem Kopf mit Mittelpunkt c und Radius r (Blender: vorne = -Y)."""
    x0,y0,z0=c
    skin_blob.cap((x0,y0-r*.95,z0+r*.05),(x0,y0-r*1.08,z0-r*.22),r*.13)
    for sx in (-1,1):
        p.append(sph(r*.14,(x0+sx*r*.36,y0-r*.86,z0+r*.18),WHITE,(1,.5,.8),seg=12,ring=8))
        p.append(sph(r*.08,(x0+sx*r*.36,y0-r*.93,z0+r*.18),DARK,(1,.5,1),seg=10,ring=6))
        if hair: p.append(box(r*.3,r*.08,r*.07,(x0+sx*r*.36,y0-r*.9,z0+r*.38),hair,.002))
    p.append(box(r*.36,r*.06,r*.05,(x0,y0-r*.9,z0-r*.45),mat('Mund',srgb('#8a4a3a'),.6),.002))
def oma():
    COAT=mat('Mantel lila',srgb('#7a3c8f'),.85);HAIR=mat('Haar grau',srgb('#e8e8e6'),.9);BAG=mat('Handtasche',srgb('#5a2c18'),.5)
    SCARF=mat('Schal',srgb('#c94f4f'),.9);LEG=mat('Strumpf',srgb('#c9a58a'),.7)
    p=[]
    C=Blob('O_Mantel',COAT)
    C.ball((0,.05,.5),.2,(1.05,.95,1.5));C.ball((0,.03,.85),.19,(1.1,1,1));C.ball((0,.06,1.0),.15,(1.2,1,.8))   # Mantel, leicht gebeugt
    for x in (-1,1): C.cap((x*.15,.02,1.02),(x*.2,-.16,.9),.045);C.cap((x*.2,-.16,.9),(x*.21,-.33,.86),.04)
    p.append(C.mesh())
    S=Blob('O_Haut',SKIN,.01)
    S.cap((0,.0,1.06),(0,-.02,1.12),.04);S.ball((0,-.03,1.18),.095,(.9,1,1.08))
    for x in (-1,1): S.ball((x*.21,-.35,.86),.035,(.8,1,1));S.ball((x*.08,.05,.1),.04,(1,1,2.2))
    face(p,(0,-.03,1.18),.095,S,0,HAIR)
    p.append(S.mesh(.33))
    for x in (-.035,.035): p.append(tor(.02,.003,(x,-.122,1.2),DARK,rot=(math.pi/2,0,0),seg=16))   # Brille
    H=Blob('O_Haar',HAIR,.01);H.ball((0,0,1.22),.1,(.98,1,.85));H.ball((0,.07,1.27),.06);H.ball((0,.04,1.2),.09,(1,.9,1));p.append(H.mesh(.5))
    p.append(squash(tor(.07,.025,(0,-.01,1.07),SCARF,rot=(0,0,0),seg=20),(1.1,1,1)))
    for x in (-.08,.08): p.append(box(.09,.16,.06,(x,.02,.03),DARK,.025))
    p.append(box(.18,.08,.14,(-.24,-.05,.78),BAG,.03))
    # Rollator
    for x in (-.22,.22):
        p.append(rod((x,-.35,.85),(x,-.5,.12),.014,ALU));p.append(rod((x,-.35,.85),(x,-.05,.12),.014,ALU))
        p.append(tor(.07,.018,(x,-.5,.07),RUB,seg=20));p.append(tor(.07,.018,(x,-.05,.07),RUB,seg=20))
        p.append(cyl(.02,.12,(x,-.35,.86),RUB,'Y',v=10))
    p.append(rod((-.22,-.35,.85),(.22,-.35,.85),.014,ALU))
    p.append(box(.4,.22,.14,(0,-.3,.45),mat('Korb',srgb('#2c4a7a'),.6),.02))
    o=join(p,'Oma');ground(o);place(o,13.2)
oma()
def biker():
    FR=mat('Rahmen rot',srgb('#c8231b'),.3,.4);JER=mat('Trikot',srgb('#f2e600'),.6);HEL=mat('Radhelm',srgb('#2a7de1'),.3);SH=mat('Radhose',srgb('#18191c'),.6)
    p=[]
    for y in (-.52,.52):
        p.append(tor(.33,.022,(0,y,.35),RUB,seg=28));p.append(tor(.31,.008,(0,y,.35),ALU,seg=28))
        p.append(cyl(.03,.08,(0,y,.35),ALU,'X',v=12))
        for k in range(12):
            a=k/12*math.pi*2;p.append(rod((0,y,.35),(0,y+math.cos(a)*.3,.35+math.sin(a)*.3),.002,ALU,v=4))
    bb=(0,.02,.33);seat=(0,.22,.85);head=(0,-.38,.9)
    for a,b in [(bb,seat),(bb,head),(seat,head),(bb,(0,.52,.35)),(seat,(0,.52,.35)),(head,(0,-.52,.35))]: p.append(rod(a,b,.022,FR))
    p.append(box(.1,.22,.04,(0,.24,.88),DARK,.02))
    p.append(rod((-.22,-.4,1.0),(.22,-.4,1.0),.015,DARK));p.append(rod(head,(0,-.4,1.0),.018,DARK))
    p.append(cyl(.09,.02,(0,.02,.33),ALU,'X',v=20))
    L=Blob('R_Hose',SH)
    for x in (-1,1): L.cap((x*.1,.2,.92),(x*.12,-.02,.64),.06);L.cap((x*.12,-.02,.64),(x*.1,.02,.32),.045)
    L.ball((0,.2,.93),.13,(1.1,1,.7));p.append(L.mesh())
    J=Blob('R_Trikot',JER)
    J.cap((0,.18,.98),(0,-.1,1.36),.14)
    for x in (-1,1): J.cap((x*.14,-.08,1.36),(x*.19,-.25,1.18),.04);J.cap((x*.19,-.25,1.18),(x*.2,-.38,1.02),.035)
    p.append(J.mesh())
    S=Blob('R_Haut',SKIN,.01)
    S.cap((0,-.14,1.4),(0,-.2,1.46),.045);S.ball((0,-.24,1.52),.095,(.9,1,1.08))
    for x in (-1,1): S.ball((x*.2,-.4,1.0),.03)
    face(p,(0,-.24,1.52),.095,S,0,mat('Haar braun',srgb('#4a3426'),.9))
    p.append(S.mesh(.33))
    p.append(hemi(.12,(0,-.22,1.56),HEL,(1,1.3,.85)))
    for k in (-1,0,1): p.append(box(.02,.2,.012,(k*.05,-.22,1.66),DARK,.004))
    p.append(box(.16,.03,.035,(0,-.34,1.53),mat('Brille',srgb('#202428'),.1,.5),.01))
    o=join(p,'Radfahrer');ground(o);place(o,14.2)
biker()
def bin():
    BG=mat('Mistkuebel gruen',srgb('#2b6e35'),.55);BL=mat('Mistkuebel grau',srgb('#55595e'),.55)
    p=[box(.58,.62,.95,(0,0,.53),BG,.05,4),box(.62,.68,.06,(0,0,1.03),BG,.03),box(.64,.08,.08,(0,.32,1.0),BL,.02)]
    p.append(rod((-.24,.38,.95),(.24,.38,.95),.018,BL))
    for x in (-.24,.24): p.append(cyl(.07,.05,(x,.27,.07),RUB,'X',v=20))
    for k in range(3): p.append(box(.6,.62,.01,(0,0,.3+k*.25),BL,0))
    o=join(p,'Mistkuebel');ground(o);place(o,15.0)
bin()

# ---------- v5.3: Chef (dick, wuetend) mit separatem Schlagarm ----------
def chef():
    OV=mat('Latzhose blau',srgb('#1f3f73'),.75);SH=mat('Hemd kariert',srgb('#c8d2dc'),.7);RF=mat('Haut rot',srgb('#e08a72'),.55);HR=mat('Haar Chef',srgb('#4a3a30'),.85)
    p=[]
    O=Blob('C_Hose',OV,.02)
    for x in (-1,1): O.cap((x*.15,0,.95),(x*.16,-.02,.5),.13);O.cap((x*.16,-.02,.5),(x*.15,0,.14),.11)
    O.ball((0,-.08,1.02),.42,(1,1.05,1.0))                                  # Bauch
    O.ball((0,-.36,1.16),.16,(1.2,.25,1.0))                                 # Latz
    p.append(O.mesh())
    H=Blob('C_Hemd',SH,.02)
    H.ball((0,.02,1.42),.34,(1.15,.95,.85))
    H.ball((-.4,0,1.56),.11);H.cap((-.42,0,1.55),(-.5,-.1,1.25),.085);H.cap((-.5,-.1,1.25),(-.38,-.3,1.1),.075)
    p.append(H.mesh())
    S=Blob('C_Haut',RF,.012)
    S.cap((0,0,1.64),(0,-.01,1.74),.1);S.ball((0,-.02,1.88),.2,(1,1,1.05));S.ball((0,-.06,1.77),.15,(1.05,.95,.7))   # Kopf, Doppelkinn
    for x in (-1,1): S.ball((x*.2,0,1.88),.05,(.5,1,1.3))
    S.ball((0,-.21,1.86),.055,(1,1,.9))                                        # Knollennase
    S.ball((-.36,-.33,1.08),.075)                                             # Faust in der Hueft
    p.append(S.mesh(.33))
    p.append(box(.12,.02,.08,(0,-.47,1.18),mat('Logo',srgb('#f2c200'),.4),.01))
    for x in (-.12,.12): p.append(rod((x,-.43,1.28),(x*1.6,-.27,1.6),.022,OV));p.append(cyl(.022,.016,(x,-.445,1.27),STEEL,'Y',v=12))
    p.append(squash(hemi(.2,(0,.02,1.9),HR),(1.03,1.02,.6)))
    p.append(squash(sph(.07,(-.06,-.2,1.79),HR),(1.3,.5,.45)));p.append(squash(sph(.07,(.06,-.2,1.79),HR),(1.3,.5,.45)))
    for x in (-.075,.075):
        p.append(sph(.028,(x,-.18,1.92),WHITE));p.append(sph(.014,(x,-.205,1.92),DARK))
        p.append(box(.09,.02,.022,(x,-.19,1.98),HR,.006,rot=(0,x*4,0)))
    p.append(box(.09,.012,.02,(0,-.2,1.735),mat('Mund',srgb('#8a4a3a'),.6),0))
    for x in (-1,1): p.append(box(.18,.32,.12,(x*.15,-.05,.06),BOOT,.04))
    o=join(p,'Chef');ground(o);place(o,16.2)
    A=Blob('C_Arm',SH,.015);A.ball((0,0,0),.1);A.cap((0,0,0),(0,-.05,-.32),.085);A.cap((0,-.05,-.32),(0,-.12,-.6),.075)
    a=[A.mesh(),sph(.08,(0,-.13,-.66),RF)]
    a.append(box(.03,.24,.32,(0,-.18,-.8),mat('Klemmbrett',srgb('#8a6a3a'),.6),.01))
    a.append(box(.035,.2,.26,(0,-.18,-.82),WHITE,.003))
    a.append(box(.04,.08,.03,(0,-.18,-.64),STEEL,.005))
    o=join(a,'Chef_arm');bpy.context.scene.cursor.location=(0,0,0);sel(o);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');place(o,17.0)
chef()

bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',export_apply=True,export_yup=True,export_materials='EXPORT')
print('OK',OUT,os.path.getsize(OUT))
# Draco: npx @gltf-transform/cli draco assets/props.glb assets/props.draco.glb
