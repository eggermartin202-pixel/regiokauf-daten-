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
    p=[box(.08,.035,.1,(0,-.0175,0),WHITE,.012,5),box(.07,.01,.02,(0,-.036,.035),WHITE2,.004)]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.032,location=(0,-.035,-.012),segments=40,ring_count=20);s=bpy.context.active_object;s.scale=(1,.85,1);finish(s,LENS)
    sel(s);bpy.ops.object.transform_apply(scale=True,rotation=False,location=False)
    for k in range(6): p.append(box(.062,.002,.0015,(0,-.064+abs(k-2.5)*.002,-.03+k*.0075),LENS,0))
    o=join(p+[s],'Bewegungsmelder');place(o,3.0)
pir()
def ext():
    p=[box(.09,.045,.1,(0,-.0225,0),LGREY,.01,5),
       box(.08,.012,.084,(0,-.051,-.004),LGREY,.012,5),
       cyl(.005,.07,(0,-.05,.04),LGREY,'X',bev=.001),
       box(.04,.004,.012,(0,-.058,.0),WHITE2,.003)]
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
    p=[]
    for s in (-1,1):
        for x in (-.21,.21): p.append(box(.045,.03,.86,(x,s*.1,.42),ALU,.004,rot=(s*.24,0,0)))
        for x in (-.21,.21): p.append(box(.05,.05,.03,(x,s*.2,.015),RUB,.006))
    for k in range(3):
        z=.2+k*.21;p.append(box(.42,.09,.022,(0,-.2+z/.82*.19,z),ALU,.003))
    p.append(box(.46,.3,.04,(0,0,.82),ORANGE,.008))
    p.append(box(.36,.01,.004,(0,.12,.5),ALU,0))
    o=join(p,'Stehleiter');place(o,4.0)
ladder()
def car():
    p=[box(1.8,4.3,.56,(0,0,.52),PAINT,.14,6),
       box(1.56,2.2,.52,(0,.25,1.02),CARGL,.16,6),
       box(1.6,1.2,.05,(0,.4,1.27),PAINT,.04,4)]
    for x in (-.82,.82):
        for y in (-1.38,1.4):
            p.append(cyl(.34,.24,(x,y,.34),RUB,'X',bev=.05,v=48))
            p.append(cyl(.21,.25,(x,y,.34),STEEL,'X',bev=.01,v=40))
    for x in (-.62,.62):
        p.append(box(.34,.04,.1,(x,-2.15,.66),LEDW,.02))
        p.append(box(.36,.04,.08,(x,2.15,.7),TAIL,.02))
    p.append(box(1.0,.04,.16,(0,2.16,.45),DARK,.01))
    p.append(box(.9,.05,.18,(0,-2.16,.48),DARK,.02))
    o=join(p,'Auto');place(o,6.0)
car()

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
def transporter():
    p=[box(2.0,3.4,2.0,(0,.75,1.25),VANW,.14,6),
       box(1.96,1.5,1.0,(0,-1.65,.85),VANW,.16,6),
       box(1.86,.9,.7,(0,-1.35,1.55),VANW,.2,6,rot=(-.55,0,0)),
       box(1.7,.06,.62,(0,-1.73,1.5),CARGL,.03,rot=(-.55,0,0))]
    for x in (-1.0,1.0):
        p.append(box(.04,.9,.5,(x,-1.15,1.55),CARGL,.02))
        p.append(box(.06,3.3,.06,(x,.8,.62),ANTH,.01))
    p.append(box(1.9,.06,.22,(0,-2.41,.55),ANTH,.03))
    p.append(box(1.1,.04,.18,(0,-2.42,.85),DARK,.02))
    for x in (-.72,.72):
        p.append(box(.34,.05,.14,(x,-2.4,.95),LEDW,.03))
        p.append(box(.14,.06,.5,(x*1.28,2.47,1.0),TAIL,.02))
        p.append(box(.62,.04,.42,(x*.5,2.465,1.78),CARGL,.02))
        p.append(box(.04,.05,.18,(x*.1,2.47,1.3),ALU,.01))
    p.append(box(.02,.06,1.95,(0,2.465,1.25),ANTH,0))
    p.append(box(1.9,.06,.12,(0,2.465,2.21),ANTH,.02))
    p.append(box(1.9,.06,.2,(0,2.46,.4),ANTH,.03))
    p.append(box(.02,1.3,.24,(1.01,.9,1.45),YEL,0))
    p.append(box(.02,1.3,.24,(-1.01,.9,1.45),YEL,0))
    for y in (-1.2,1.0,1.75):
        p.append(box(.05,.05,.03,(-.75,y,2.27),ALU,.01))
        p.append(box(.05,.05,.03,(.75,y,2.27),ALU,.01))
    p.append(box(1.6,.05,.03,(-0,1.0,2.3),ALU,.01));p.append(box(1.6,.05,.03,(0,-1.2,2.3),ALU,.01))
    for k in range(-1,2): p.append(box(.03,2.3,.03,(k*.55,-.1,2.31),ALU,.005))
    for x in (-.9,.9):
        for y in (-1.6,1.55):
            p.append(cyl(.36,.26,(x,y,.36),RUB,'X',bev=.05,v=48))
            p.append(cyl(.22,.27,(x,y,.36),STEEL,'X',bev=.01,v=40))
    o=join(p,'Transporter');place(o,8.0)
transporter()
def crate():
    p=[box(.4,.3,.04,(0,0,.02),GREEN,.006)]
    for s in (-1,1):
        p.append(box(.4,.02,.27,(0,s*.14,.15),GREEN,.006));p.append(box(.02,.3,.27,(s*.19,0,.15),GREEN,.006))
    p.append(box(.12,.03,.04,(0,-.15,.24),DARK,.01))
    for i in range(4):
        for j in range(3):
            x,y=-.135+i*.09,-.09+j*.09
            p.append(cyl(.03,.2,(x,y,.14),BOTTLE,'Z',v=20));p.append(cyl(.014,.06,(x,y,.26),BOTTLE,'Z',v=14,r2=.012));p.append(cyl(.015,.01,(x,y,.295),CAP,'Z',v=14))
    o=join(p,'Bierkasten');place(o,10.0)
crate()
def coffee():
    p=[box(.26,.3,.38,(0,0,.19),DARK,.02),box(.2,.12,.05,(0,-.12,.33),STEEL,.01),box(.22,.2,.02,(0,-.08,.01),STEEL,.005),
       cyl(.04,.06,(0,-.1,.27),STEEL,'Z',v=20),cyl(.04,.09,(0,-.1,.065),WHITE,'Z',v=24),box(.08,.005,.04,(.06,-.15,.32),LCD,.002)]
    o=join(p,'Kaffeemaschine');place(o,10.6)
coffee()
def pylon():
    p=[box(.4,.4,.04,(0,0,.02),RUB,.02),cyl(.16,.52,(0,0,.3),HIVIS,'Z',v=32,r2=.03),cyl(.125,.08,(0,0,.24),REFL,'Z',v=32,r2=.105)]
    o=join(p,'Pylon');place(o,11.1)
pylon()
def radio():
    p=[box(.3,.13,.17,(0,0,.085),DARK,.012),box(.12,.01,.07,(-.06,-.066,.1),LCD,.003),cyl(.04,.02,(.08,-.066,.1),GREY,'Y',v=24),
       cyl(.007,.42,(.11,.02,.38),DARK,'Z',v=8),box(.24,.03,.02,(0,0,.19),GREY,.005)]
    o=join(p,'Funkgeraet');place(o,11.6)
radio()
def worker():
    p=[]
    for x in (-.1,.1):
        p.append(box(.15,.17,.82,(x,0,.47),WORK,.04));p.append(box(.14,.27,.1,(x,-.04,.05),BOOT,.03))
    p.append(box(.42,.24,.58,(0,0,1.15),HIVIS,.07,4))
    p.append(box(.43,.25,.05,(0,0,1.05),REFL,.01));p.append(box(.43,.25,.05,(0,0,1.25),REFL,.01))
    for x in (-.27,.27):
        p.append(box(.11,.12,.56,(x,-.02,1.12),WORK,.04));p.append(cyl(.055,.1,(x,-.03,.8),SKIN,'Z',v=16))
    p.append(cyl(.06,.08,(0,0,1.48),SKIN,'Z',v=16))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.12,location=(0,0,1.62),segments=24,ring_count=16);h=finish(bpy.context.active_object,SKIN);h.scale=(1,1.05,1.12);p.append(h)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.14,location=(0,0,1.68),segments=24,ring_count=12);hm=finish(bpy.context.active_object,YEL);hm.scale=(1,1.08,.8);p.append(hm)
    p.append(box(.22,.12,.015,(0,-.12,1.66),YEL,.006))
    for x in (-.045,.045): p.append(cyl(.012,.01,(x,-.115,1.64),DARK,'Y',v=10))
    o=join(p,'Arbeiter');place(o,12.2)
worker()

bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',export_apply=True,export_yup=True,export_materials='EXPORT')
print('OK',OUT,os.path.getsize(OUT))
