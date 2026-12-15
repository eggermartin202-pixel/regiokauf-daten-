/* Unter Spannung – Elektriker-Simulator
   3D: three.js r128 · Modelle: Blender (assets/props.glb, erzeugt von blender/build_assets.py) */
{
const $=s=>document.querySelector(s);
if(!window.THREE){$('#load').textContent='3D-Bibliothek konnte nicht geladen werden. Internet prüfen und neu laden.';throw new Error('three fehlt')}
const T=THREE,V3=T.Vector3;
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));

/* ================= Prozedurale Texturen ================= */
function rng(a){return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function noise2(seed){const r=rng(seed),p=new Float32Array(65536);for(let i=0;i<65536;i++)p[i]=r();const sm=t=>t*t*(3-2*t);
  const v=(x,y,P)=>{const xi=Math.floor(x),yi=Math.floor(y),u=sm(x-xi),w=sm(y-yi);const g=(a,b)=>p[((((b%P)+P)%P)&255)*256+((((a%P)+P)%P)&255)];
    const A=g(xi,yi),B=g(xi+1,yi),C=g(xi,yi+1),D=g(xi+1,yi+1);return A+(B-A)*u+(C-A)*w+(A-B-C+D)*u*w};
  return(x,y,F=4,O=5)=>{let t=0,a=.5,n=0,f=F;for(let i=0;i<O;i++){t+=v(x*f,y*f,f)*a;n+=a;a*=.5;f*=2}return t/n}}
function texSet(S,fn,{bump=2,rep=1}={}){
  const col=new Uint8ClampedArray(S*S*4),h=new Float32Array(S*S),ro=new Uint8ClampedArray(S*S*4),nm=new Uint8ClampedArray(S*S*4);
  for(let y=0;y<S;y++)for(let x=0;x<S;x++){const i=y*S+x,o=fn(x/S,y/S);col[i*4]=o[0];col[i*4+1]=o[1];col[i*4+2]=o[2];col[i*4+3]=255;h[i]=o[3];ro[i*4]=ro[i*4+1]=ro[i*4+2]=o[4]*255;ro[i*4+3]=255}
  for(let y=0;y<S;y++)for(let x=0;x<S;x++){const i=y*S+x,l=h[y*S+(x-1+S)%S],r=h[y*S+(x+1)%S],u=h[((y-1+S)%S)*S+x],d=h[((y+1)%S)*S+x];
    const nx=(l-r)*bump*S/256,ny=(d-u)*bump*S/256,L=Math.hypot(nx,ny,1);nm[i*4]=(nx/L*.5+.5)*255;nm[i*4+1]=(ny/L*.5+.5)*255;nm[i*4+2]=(1/L*.5+.5)*255;nm[i*4+3]=255}
  const mk=(d,srgb)=>{const c=document.createElement('canvas');c.width=c.height=S;c.getContext('2d').putImageData(new ImageData(d,S,S),0,0);
    const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(rep,rep);t.anisotropy=8;if(srgb)t.encoding=T.sRGBEncoding;return t};
  return{map:mk(col,1),roughnessMap:mk(ro),normalMap:mk(nm)}}
const nA=noise2(7),nB=noise2(19),nC=noise2(33);
const texConcrete=texSet(512,(u,v)=>{const n=nA(u,v,4,6),m=nB(u,v,16,3),s=nC(u,v,2,3),pore=nC(u,v,64,2);let c=118+(n-.5)*46+(m-.5)*18-(s>.62?(s-.62)*120:0);
  const ph=pore<.22?-(.22-pore)*1.2:0;c+=ph*90;return[c,c*.97,c*.92,n*.6+m*.3+ph,clamp(.78+(m-.5)*.25-(s>.62?.2:0))]},{bump:3,rep:.5});
const texPlaster=texSet(512,(u,v)=>{const n=nA(u,v,8,5),f=nB(u,v,48,2),s=nC(u,v,3,3);const c=206+(n-.5)*22+(f-.5)*10-(s>.62?(s-.62)*70:0);
  return[c,c*.975,c*.935,n*.5+f*.6,clamp(.9+(f-.5)*.1)]},{bump:2.2,rep:1/1.5});
const texCeil=texSet(256,(u,v)=>{const n=nA(u,v,6,4);const c=236+(n-.5)*8;return[c,c,c*.98,n*.3,.92]},{bump:1,rep:.5});
const texWood=texSet(256,(u,v)=>{const g=nA(u*.15,v*3,6,4),ring=Math.sin(v*40+g*18)*.5+.5,k=nB(u,v,12,3);return[170+ring*30-k*20,120+ring*22-k*18,72+ring*12-k*10,ring*.4+k*.2,.62+ring*.1]},{bump:1.2});
const texCard=texSet(256,(u,v)=>{const n=nB(u,v,8,4),fl=Math.sin(v*230)*.5+.5;return[178+(n-.5)*25,138+(n-.5)*20,92+(n-.5)*14,fl*.15+n*.2,.9]},{bump:1.5});
const texAsphalt=texSet(256,(u,v)=>{const n=nA(u,v,16,4),g=nB(u,v,64,2);const c=62+(n-.5)*22+(g>.72?16:0);return[c,c,c*1.04,n*.4+g*.3,.9]},{bump:1.5});
const texGrass=texSet(256,(u,v)=>{const n=nA(u,v,8,5),d=nB(u,v,3,3);const dirt=d>.58;return dirt?[110+n*30,92+n*20,70+n*15,n,.95]:[70+n*40,98+n*50,46+n*20,n*.8,.95]},{bump:2,rep:1/3});
function labelTex(lines,w,h,{bg='#f3f1ea',fg='#1a1a1a',size=26,align='center',weight=600}={}){
  const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');x.fillStyle=bg;x.fillRect(0,0,w,h);x.fillStyle=fg;
  x.font=`${weight} ${size}px Barlow, sans-serif`;x.textAlign=align;x.textBaseline='middle';lines.forEach((l,i)=>x.fillText(l,align==='center'?w/2:8,h/(lines.length+1)*(i+1)));
  const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;t.anisotropy=4;return t}

/* ================= Renderer ================= */
const cv=$('#c');
const R=new T.WebGLRenderer({canvas:cv,antialias:true,powerPreference:'high-performance'});
let PR=Math.min(devicePixelRatio||1,1.75);R.setPixelRatio(PR);R.setSize(innerWidth,innerHeight,false);
R.outputEncoding=T.sRGBEncoding;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.05;R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.shadowMap.autoUpdate=false;
const scene=new T.Scene();scene.background=new T.Color(0x9cc4e4);
const cam=new T.PerspectiveCamera(70,innerWidth/innerHeight,.03,120);scene.add(cam);

const M={
  plaster:new T.MeshStandardMaterial({...texPlaster,roughness:1,normalScale:new T.Vector2(.6,.6)}),
  concrete:new T.MeshStandardMaterial({...texConcrete,roughness:1,normalScale:new T.Vector2(.9,.9)}),
  ceil:new T.MeshStandardMaterial({...texCeil,roughness:1,emissive:0x2e2d2a}),
  wood:new T.MeshStandardMaterial({...texWood,roughness:1}),card:new T.MeshStandardMaterial({...texCard,roughness:1}),
  grass:new T.MeshStandardMaterial({...texGrass,roughness:1}),
  white:new T.MeshStandardMaterial({color:0xf2f0ea,roughness:.32}),whiteM:new T.MeshStandardMaterial({color:0xe8e6e0,roughness:.55}),
  grey:new T.MeshStandardMaterial({color:0xc4c6c3,roughness:.45,metalness:.35}),
  steel:new T.MeshStandardMaterial({color:0xd8dadc,roughness:.3,metalness:1}),alu:new T.MeshStandardMaterial({color:0xc9ccd0,roughness:.35,metalness:.9}),
  copper:new T.MeshStandardMaterial({color:0xd98a4e,roughness:.25,metalness:1}),
  cable:new T.MeshStandardMaterial({color:0xa3a5a6,roughness:.55}),
  dark:new T.MeshStandardMaterial({color:0x18191b,roughness:.7}),hole:new T.MeshBasicMaterial({color:0x0b0b0b}),
  box:new T.MeshStandardMaterial({color:0xe2701d,roughness:.55}),red:new T.MeshStandardMaterial({color:0xc42a20,roughness:.4}),
  yellow:new T.MeshStandardMaterial({color:0xf2be00,roughness:.45}),black:new T.MeshStandardMaterial({color:0x151515,roughness:.5}),
  patch:new T.MeshStandardMaterial({color:0xd9d4c9,roughness:1,map:texPlaster.map}),
  pencil:new T.MeshBasicMaterial({color:0x3a3a3a}),
  glass:new T.MeshStandardMaterial({color:0xcfe6ff,roughness:.04,transparent:true,opacity:.12,depthWrite:false}),
  hit:new T.MeshBasicMaterial({transparent:true,opacity:0,depthWrite:false,colorWrite:false}),
};
M.asphalt=new T.MeshStandardMaterial({...texAsphalt,roughness:1});
M.brick=new T.MeshStandardMaterial({...texConcrete,color:0xb46a4c,roughness:1,normalScale:new T.Vector2(.9,.9)});
M.panelW=new T.MeshStandardMaterial({color:0xf3f2ee,roughness:.33});
M.smoke=new T.MeshStandardMaterial({color:0x2a3036,roughness:.05,metalness:.2,transparent:true,opacity:.45,depthWrite:false});
/* Foto-Texturen (CC0, Poly Haven) – ersetzen die prozeduralen Texturen, sobald sie geladen sind */
const TXL=new T.TextureLoader();
function photo(mat,name,rep,{col=null,ns=1,bare=false}={}){const ld=(k,srgb)=>new Promise(res=>TXL.load(`assets/tex/${name}_${k}.jpg`,t=>{t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(rep,rep);t.anisotropy=Math.min(8,R.capabilities.getMaxAnisotropy());if(srgb)t.encoding=T.sRGBEncoding;res(t)},undefined,()=>res(null)));
  Promise.all([ld('c',1),ld('n'),ld('r')]).then(([c,n,r])=>{if(!c)return;mat.map=bare?null:c;if(n){mat.normalMap=n;mat.normalScale.set(ns,ns)}if(r)mat.roughnessMap=r;if(col!=null)mat.color.set(col);mat.needsUpdate=true;R.shadowMap.needsUpdate=true})}
photo(M.plaster,'wall',.5,{col:0xffffff,ns:.8});photo(M.concrete,'floor',.4,{ns:1});
photo(M.asphalt,'road',1,{ns:1});photo(M.wood,'wood',.9,{col:0xffffff,ns:.8});photo(M.grass,'grass',.5,{col:0x8cc46c,ns:1});
M.roofR=new T.MeshStandardMaterial({color:0x8a3a2a,roughness:.8});photo(M.roofR,'roof',.55,{col:0xffffff,ns:1.2});
M.roofG=new T.MeshStandardMaterial({color:0x4b4f56,roughness:.8});photo(M.roofG,'roof',.55,{col:0x5d636b,ns:1.2});
M.ceilC=new T.MeshStandardMaterial({...texCeil,roughness:1,emissive:0x2e2d2a});photo(M.ceilC,'floor',.35,{col:0xd9d6cf,ns:.5,bare:true}); // ohne Farbfoto: die Schalungslinien wirkten an der Decke wie Streifen
M.parq=new T.MeshStandardMaterial({...texWood,roughness:1});photo(M.parq,'parq',.5,{col:0xffffff,ns:.6});
/* Umgebungsverdeckung (AO): weiche Schattenkanten wo Wand auf Boden und Decke trifft – aus einem Verlauf, alles in einem Mesh */
const AOM=(()=>{const c=document.createElement('canvas');c.width=4;c.height=64;const x=c.getContext('2d'),g=x.createLinearGradient(0,0,0,64);g.addColorStop(0,'rgba(0,0,0,.32)');g.addColorStop(.3,'rgba(0,0,0,.11)');g.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g;x.fillRect(0,0,4,64);
  return new T.MeshBasicMaterial({map:new T.CanvasTexture(c),transparent:true,depthWrite:false,side:T.DoubleSide,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2})})();
let AOQ=[];
function buildAO(){if(!AOQ.length)return;const P=[],U=[];const quad=(a,b,c,d)=>{P.push(...a,...b,...c,...a,...c,...d);U.push(0,0,1,0,1,1,0,0,1,1,0,1)};
  for(const q of AOQ){const{horiz,line,s0,s1,n,y0,y1,yb,floor,ceil,H}=q,w=.3,h=.28;
    const P3=(s,o,y)=>horiz?[s,y,line+n*o]:[line+n*o,y,s];
    if(floor){quad(P3(s0,0,yb+.004),P3(s1,0,yb+.004),P3(s1,w,yb+.004),P3(s0,w,yb+.004));quad(P3(s0,.003,yb),P3(s1,.003,yb),P3(s1,.003,yb+h),P3(s0,.003,yb+h))}
    if(ceil){const yc=yb+H;quad(P3(s0,0,yc-.004),P3(s1,0,yc-.004),P3(s1,w,yc-.004),P3(s0,w,yc-.004));quad(P3(s0,.003,yc),P3(s1,.003,yc),P3(s1,.003,yc-h),P3(s0,.003,yc-h))}}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('uv',new T.Float32BufferAttribute(U,2));
  const m=new T.Mesh(g,AOM);m.renderOrder=1;world.add(m);AOQ=[]}photo(M.brick,'brick',.45,{col:0xffffff,ns:1.2});
/* NYM-J Mantel mit Aufdruck (wie auf echten Leitungen, alle 50 cm) */
function nymTex(txt){const c=document.createElement('canvas');c.width=1024;c.height=64;const x=c.getContext('2d');x.fillStyle='#adb0b1';x.fillRect(0,0,1024,64);
  const r=rng(txt.length*13);for(let i=0;i<1400;i++){const v=r()<.5?255:0;x.fillStyle=`rgba(${v},${v},${v},${.03+r()*.04})`;x.fillRect(r()*1024,r()*64,3+r()*14,1)}
  x.fillStyle='rgba(28,28,30,.82)';x.font='600 13px Arial, sans-serif';x.textBaseline='middle';
  [0,512].forEach((o,i)=>x.fillText(`${txt}  ÖVE  300/500 V  ${String(37+i*.5).padStart(5,'0')} m`,o+14,32));
  const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;return t}
M.cable=new T.MeshStandardMaterial({map:nymTex('NYM-J 3×1,5 mm²'),roughness:.46});
M.cable5=new T.MeshStandardMaterial({map:nymTex('NYM-J 5×2,5 mm²'),roughness:.46});
function mergeGeo(list){let n=0;const nl=list.map(g=>{const q=g.index?g.toNonIndexed():g;n+=q.attributes.position.count;return q});const P=new Float32Array(n*3),N=new Float32Array(n*3);let o=0;
  for(const q of nl){P.set(q.attributes.position.array,o*3);N.set(q.attributes.normal.array,o*3);o+=q.attributes.position.count}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('normal',new T.BufferAttribute(N,3));return g}
/* Nagelschelle: Kunststoffbuegel über der Leitung, Fuesse an der Wand (lokal: Leitung entlang Z, Wand bei -Y) */
const CLIPG=(()=>{const r=.0064,y0=-.012,p=[new T.TorusGeometry(r,.0017,6,12,Math.PI)];
  [-1,1].forEach(s=>{p.push(new T.BoxGeometry(.0034,-y0,.009).translate(s*r,y0/2,0));p.push(new T.BoxGeometry(.007,.0024,.009).translate(s*(r+.003),y0+.0012,0))});
  p[0]=p[0].scale(1,1,2.6);const h=new T.CylinderGeometry(.0026,.0026,.0016,10).translate(r+.004,y0+.003,0);p.push(h);return mergeGeo(p)})();
const wireMat={br:new T.MeshStandardMaterial({color:0x6b3b1c,roughness:.4}),bl:new T.MeshStandardMaterial({color:0x2459c9,roughness:.4}),
  gy:new T.MeshStandardMaterial({color:0x3fa34a,roughness:.4}),sw:new T.MeshStandardMaterial({color:0x161616,roughness:.4}),gr:new T.MeshStandardMaterial({color:0x8b8e91,roughness:.4})};wireMat.sw2=wireMat.sw;wireMat.gr2=wireMat.gr;
function mesh(g,m,{cast=true,recv=true}={}){const o=new T.Mesh(g,m);o.castShadow=cast;o.receiveShadow=recv;return o}
function scaleUV(g,sx,sy){const a=g.attributes.uv;for(let i=0;i<a.count;i++)a.setXY(i,a.getX(i)*sx,a.getY(i)*sy);return g}
function boxUV(w,h,d){const g=new T.BoxGeometry(w,h,d),a=g.attributes.uv,dm=[[d,h],[d,h],[w,d],[w,d],[w,h],[w,h]];
  for(let f=0;f<6;f++)for(let k=0;k<4;k++){const i=f*4+k;a.setXY(i,a.getX(i)*dm[f][0],a.getY(i)*dm[f][1])}return g}
function rrShape(w,h,r){const s=new T.Shape(),x=-w/2,y=-h/2;s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.quadraticCurveTo(x+w,y,x+w,y+r);s.lineTo(x+w,y+h-r);s.quadraticCurveTo(x+w,y+h,x+w-r,y+h);s.lineTo(x+r,y+h);s.quadraticCurveTo(x,y+h,x,y+h-r);s.lineTo(x,y+r);s.quadraticCurveTo(x,y,x+r,y);return s}
function plate(w,h,d,r,m){return mesh(new T.ExtrudeGeometry(rrShape(w-.004,h-.004,r),{depth:d,bevelEnabled:true,bevelThickness:.002,bevelSize:.002,bevelSegments:2,curveSegments:6}),m)}

/* Himmel + Umgebung (bleibt über alle Level) */
let skyMat,envTex;
{const c=document.createElement('canvas');c.width=2048;c.height=1024;const x=c.getContext('2d');let skyT=null;
 const paint=img=>{
 if(img){x.drawImage(img,0,0,2048,512)}else{const g=x.createLinearGradient(0,0,0,512);g.addColorStop(0,'#5d93cf');g.addColorStop(.75,'#bcd8ee');g.addColorStop(1,'#e8f0f2');x.fillStyle=g;x.fillRect(0,0,2048,512)}
 x.fillStyle='#6f7a5a';x.fillRect(0,512,2048,512);
 const r=rng(4);x.fillStyle='rgba(255,255,255,.6)';if(!img)for(let i=0;i<30;i++){const cx=r()*2048,cy=120+r()*240;for(let k=0;k<7;k++){x.beginPath();x.ellipse(cx+k*26,cy+Math.sin(k)*7,46+r()*34,15+r()*9,0,0,7);x.fill()}}
 const hz=x.createLinearGradient(0,440,0,512);hz.addColorStop(0,'rgba(200,215,225,0)');hz.addColorStop(1,'rgba(205,215,220,.75)');x.fillStyle=hz;x.fillRect(0,440,2048,72);
 if(img){const hill=(col,base,amp,f,ph)=>{x.fillStyle=col;x.beginPath();x.moveTo(0,512);for(let i=0;i<=2048;i+=8)x.lineTo(i,base-amp*(.5+.5*Math.sin(i/2048*Math.PI*2*f+ph))*(.6+.4*Math.sin(i/2048*Math.PI*2*f*2.7+ph*2)));x.lineTo(2048,512);x.fill()};
   hill('rgba(150,170,190,.55)',496,38,3,1);hill('rgba(118,140,120,.75)',506,22,5,2.3);hill('#7d8f62',512,9,9,.7);if(skyT)skyT.needsUpdate=true;return}
 for(let i=0;i<34;i++){const bx=i*62+r()*20,bw=50+r()*50,bh=30+r()*60;x.fillStyle=`hsl(${20+r()*25},${10+r()*14}%,${58+r()*14}%)`;x.fillRect(bx,512-bh,bw,bh);
   x.fillStyle=r()<.5?'#8a4a3a':'#5b5f66';x.beginPath();x.moveTo(bx-4,512-bh);x.lineTo(bx+bw/2,512-bh-18-r()*14);x.lineTo(bx+bw+4,512-bh);x.fill()}
 for(let i=0;i<40;i++){x.fillStyle=`hsl(${95+r()*35},30%,${26+r()*12}%)`;const tx=r()*2048;x.beginPath();x.ellipse(tx,505,16+r()*18,26+r()*24,0,0,7);x.fill()}
 if(skyT)skyT.needsUpdate=true};paint(null);
 const t=skyT=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;t.anisotropy=4;
 {const im=new Image();im.onload=()=>paint(im);im.src='assets/tex/sky.jpg'}
 skyMat=new T.MeshBasicMaterial({map:t,side:T.BackSide,color:new T.Color(1.15,1.15,1.15),fog:false});const sky=new T.Mesh(new T.SphereGeometry(80,48,24),skyMat);scene.add(sky);
 const gr=mesh(scaleUV(new T.PlaneGeometry(160,160),160,160),M.grass,{cast:false});gr.rotation.x=-Math.PI/2;gr.position.y=-.04;scene.add(gr);}
const hemi=new T.HemisphereLight(0xdfe9ff,0x6b5a48,.36);scene.add(hemi);
const sun=new T.DirectionalLight(0xfff0da,3.0);scene.add(sun,sun.target);sun.castShadow=true;sun.shadow.bias=-.0004;sun.shadow.normalBias=.03;
const head=new T.SpotLight(0xfff2dc,1.4,14,.55,.6,1.6);head.position.set(.08,.06,0);head.target.position.set(0,-.05,-1);cam.add(head,head.target);head.visible=false;
{const es=new T.Scene();const rm=new T.Mesh(new T.BoxGeometry(8,3,8),new T.MeshBasicMaterial({color:0x8a8780,side:T.BackSide}));rm.position.y=1.5;es.add(rm);
 const wl=new T.Mesh(new T.PlaneGeometry(3,1.6),new T.MeshBasicMaterial({color:new T.Color(6,6,6.4)}));wl.position.set(-3.9,1.6,0);wl.rotation.y=Math.PI/2;es.add(wl);
 const pm=new T.PMREMGenerator(R);envTex=scene.environment=pm.fromScene(es,.03).texture;pm.dispose()}
const TIMES={day:{sun:3,sc:0xfff0da,hemi:.36,sky:[1.15,1.15,1.15],bg:0x9cc4e4,exp:1.05,env:1},
  dusk:{sun:1.5,sc:0xff9a55,hemi:.2,sky:[1.05,.62,.48],bg:0xc98a6a,exp:1.08,env:1},
  night:{sun:.06,sc:0x8aa0ff,hemi:.05,sky:[.07,.08,.16],bg:0x0b0e18,exp:1.2,env:0}};
function applyTime(k){const t=TIMES[k]||TIMES.day;sun.intensity=t.sun;sun.color.set(t.sc);hemi.intensity=t.hemi;skyMat.color.setRGB(...t.sky);scene.background.set(t.bg);R.toneMappingExposure=t.exp;
  const want=t.env?envTex:null;if(scene.environment!==want){scene.environment=want;scene.traverse(o=>{if(o.material)[].concat(o.material).forEach(m=>m.needsUpdate=true)})}}

/* ================= Blender-Modelle ================= */
const A={};
const ASSET_NAMES=['LS','LS_lever','LS_ind','FI','FI_lever','FI_ind','HS','HS_lever','HS_ind','LS3','LS3_lever','LS3_ind','Steckdose','Steckdose2','Schalterrahmen','Wippe','Herddose','W_Pruefer','W_Schrauber','W_Zange','W_Messgeraet','W_Bohrer','W_Kabel','W_Sucher','Wallbox','Wechselrichter','Bewegungsmelder','Aussensteckdose','Wandleuchte','Stehleiter','Auto','Transporter','Bierkasten','Kaffeemaschine','Pylon','Arbeiter','Funkgeraet','Oma','Radfahrer','Mistkuebel','Chef','Chef_arm','Hand','Baum','Tanne','Kabeltrommel','Werkzeugkoffer'];
function prepAssets(root){
  for(const n of ASSET_NAMES){const o=root.getObjectByName(n);if(o)A[n]=o}
  for(const m of ['LS','FI','HS','LS3']){const b=A[m];if(!b)continue;const off=b.position.clone();for(const k of [m,m+'_lever',m+'_ind'])if(A[k])A[k].position.sub(off)}
  for(const k of ['Steckdose','Steckdose2','Schalterrahmen','Wippe','Herddose','W_Pruefer','W_Schrauber','W_Zange','W_Messgeraet','W_Bohrer','W_Kabel','W_Sucher','Wallbox','Wechselrichter','Bewegungsmelder','Aussensteckdose','Wandleuchte','Stehleiter','Auto','Transporter','Bierkasten','Kaffeemaschine','Pylon','Arbeiter','Funkgeraet','Oma','Radfahrer','Mistkuebel','Chef','Chef_arm','Hand','Baum','Tanne','Kabeltrommel','Werkzeugkoffer'])if(A[k])A[k].position.set(0,0,0);
  for(const k in A){A[k].parent&&A[k].parent.remove(A[k]);A[k].traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;if(o.material){o.material.envMapIntensity=.8}}})}
}
function inst(name,fallback){const a=A[name];if(a){const c=a.clone(true);return c}return fallback?fallback():new T.Group()}

/* ================= Level-Daten ================= */
const op=(at,w,t)=>t==='door'?{at,w,y0:0,y1:2.05}:t==='winH'?{at,w,y0:1.45,y1:2.15,win:true}:{at,w,y0:.9,y1:2.2,win:true};
const dv=(id,kind,x,y,z,n,src,label,extra={})=>({id,kind,p:[x,y,z],n,src,label,...extra});
const lamp=(id,x,z,src,style='pendel',label='Deckenauslass')=>({id,kind:'lamp',xz:[x,z],src,style,label});
const LEVELS=[
 {name:'Altbau-Zimmer',sub:'1 Raum · Verteiler vorhanden',H:2.7,out:[-3,-2.5,3,2.5],
  ext:{N:[],S:[op(.05,.9,'door')],W:[op(0,2.1,'win')],E:[]},walls:[],
  panel:{p:[-2,1.55,-2.5],n:'+z',rows:2,existing:[{k:'FI',row:0,slot:0},{k:'LS',r:'B16',c:0,row:0,slot:4},{k:'LS',r:'B10',c:1,row:0,slot:5},{k:'LS',r:'B16',c:2,row:0,slot:6},{k:'LS',r:'B16',c:null,row:0,slot:7,lbl:'Bestand'},{k:'LS',r:'B16',c:null,row:0,slot:8,lbl:'Bestand'}]},
  dev:[dv('o1','outlet',-.4,.3,-2.5,'+z','panel','Steckdose'),dv('s1','switch',1.85,1.05,-2.5,'+z','panel','Lichtschalter'),lamp('l1',1,-.7,'s1'),dv('o2','double',3,1.1,-.2,'-x','panel','Doppelsteckdose')],
  jobs:[{n:'Steckdose Wohnzimmer',short:'Steckd.',type:'steck',dev:['o1']},{n:'Licht: Schalter + Deckenleuchte',short:'Licht',type:'licht',dev:['s1','l1'],sw:['s1'],lamps:['l1']},{n:'Doppelsteckdose Küchenzeile',short:'Küche',type:'steck',dev:['o2']}],
  start:[0,1.6,0],sunDir:[-8.5,6.2,2.2],props:'room',par:420},
 {name:'Neubau-Wohnung',sub:'3 Räume · Verteiler selbst bauen · Wechselschaltung',H:2.6,out:[-5,-3,5,3],
  ext:{N:[op(-2,1.6),op(3,1.4)],S:[op(3.5,1,'door')],W:[op(0,2)],E:[op(-1.3,1.2)]},
  walls:[{a:[1,-3],b:[1,3],ops:[op(1.6,.9,'door')]},{a:[1,.4],b:[5,.4],ops:[op(3,.9,'door')]}],
  panel:{p:[4.2,1.5,.46],n:'+z',rows:2},
  dev:[dv('wo1','outlet',-5,.3,1.8,'+x','panel','Steckdose Wohnen'),dv('wo2','double',-2.5,.3,-3,'+z','wo1','Doppelsteckdose Wohnen',{mark:1}),
       dv('wsw','switch',.94,1.05,2.4,'-x','panel','Lichtschalter Wohnen'),lamp('wl',-2,0,'wsw'),
       dv('ws1','wswitch',3.7,1.05,.34,'-z','panel','Wechselschalter Tür'),dv('ws2','wswitch',5,1.05,-2.4,'-x','ws1','Wechselschalter Bett',{mark:1}),lamp('sl',3,-1.3,'ws2'),
       dv('so1','double',1.06,.3,-1.5,'+x','panel','Doppelsteckdose Schlafen',{mark:1,hidden:1})],
  jobs:[{n:'Steckdosen Wohnzimmer',short:'Wohnen St.',type:'steck',dev:['wo1','wo2']},{n:'Licht Wohnzimmer',short:'Wohnen L.',type:'licht',dev:['wsw','wl'],sw:['wsw'],lamps:['wl']},
        {n:'Schlafzimmer: Wechselschaltung',short:'Schlafen L.',type:'wechsel',dev:['ws1','ws2','sl'],sw:['ws1','ws2'],lamps:['sl']},{n:'Steckdosen Schlafzimmer',short:'Schlafen St.',type:'steck',dev:['so1']}],
  start:[3,2.3,0],sunDir:[-7,7,-4],props:'flat',par:600},
 {name:'Einfamilienhaus EG',sub:'6 Räume · 7 Stromkreise · Herdanschluss · 2 FI',H:2.6,out:[-7,-4.5,7,4.5],
  ext:{N:[op(-4,2.2),op(-1,1.4),op(4,1.6)],S:[op(3.5,1,'door'),op(-2,.9,'winH')],W:[op(-2,2),op(2.5,.8,'winH')],E:[op(-2,1.4),op(2.5,1)]},
  walls:[{a:[1,-4.5],b:[1,.5],ops:[]},{a:[-7,.5],b:[7,.5],ops:[op(-5.5,.9,'door'),op(.5,.9,'door'),op(4,.9,'door')]},{a:[-4,.5],b:[-4,4.5],ops:[]},{a:[0,.5],b:[0,4.5],ops:[op(1.4,.9,'door')]}],
  panel:{p:[-4.06,1.5,2.6],n:'-x',rows:3},
  dev:[dv('herd','stove',2.2,.5,-4.5,'+z','panel','Herdanschlussdose'),
       dv('kd1','double',5.6,1.1,-4.5,'+z','panel','Arbeitsplatte links'),dv('kd2','double',7,1.1,-3.5,'-x','kd1','Arbeitsplatte rechts',{mark:1,hidden:1}),
       dv('ks','switch',4.75,1.05,.44,'-z','panel','Lichtschalter Küche'),lamp('kl1',2.6,-2,'ks'),lamp('kl2',5.2,-2,'kl1'),
       dv('wsw','switch',-.35,1.05,.44,'-z','panel','Lichtschalter Wohnen'),lamp('wl1',-5,-2,'wsw'),lamp('wl2',-2,-2,'wl1'),
       dv('wd1','outlet',-7,.3,-.3,'+x','panel','Steckdose Sofa'),dv('wd2','double',-6,.3,-4.5,'+z','wd1','Doppelsteckdose TV',{mark:1}),
       dv('fw1','wswitch',4.4,1.05,4.5,'-z','panel','Wechselschalter Haustür'),dv('fw2','wswitch',.06,1.05,2.6,'+x','fw1','Wechselschalter Flurende',{mark:1}),lamp('fl',3.5,2.5,'fw2'),
       dv('bd1','double',-3.94,1.1,3.4,'+x','panel','Steckdose Waschtisch')],
  jobs:[{n:'Herdanschluss 400 V',short:'Herd',type:'herd',dev:['herd']},{n:'Steckdosen Küche',short:'Küche St.',type:'steck',dev:['kd1','kd2']},
        {n:'Licht Küche (2 Leuchten)',short:'Küche L.',type:'licht',dev:['ks','kl1','kl2'],sw:['ks'],lamps:['kl1','kl2']},
        {n:'Licht Wohnen/Essen',short:'Wohnen L.',type:'licht',dev:['wsw','wl1','wl2'],sw:['wsw'],lamps:['wl1','wl2']},
        {n:'Steckdosen Wohnen',short:'Wohnen St.',type:'steck',dev:['wd1','wd2']},
        {n:'Flur: Wechselschaltung',short:'Flur L.',type:'wechsel',dev:['fw1','fw2','fl'],sw:['fw1','fw2'],lamps:['fl']},
        {n:'Bad: Steckdose Waschtisch',short:'Bad',type:'steck',dev:['bd1']}],
  start:[3.5,3.6,0],sunDir:[6,7,-6],props:'house',par:1100},
 {name:'Büroetage',sub:'8 Räume · 9 Stromkreise · LED-Felder · Teeküche',H:2.8,out:[-10,-6,10,6],
  ext:{N:[op(-8,1.6),op(-4.5,1.6),op(-1,1.6),op(2.5,1.6),op(7,2)],S:[op(-7,1.6),op(-2,1.6),op(7,1.6)],W:[op(1,1.2,'door'),op(-3,2),op(4,1.4)],E:[op(1,1),op(-3,1.4),op(4,1.4)]},
  walls:[{a:[-10,0],b:[10,0],ops:[op(-3,.9,'door'),op(7,.9,'door')]},{a:[4,-6],b:[4,0],ops:[]},{a:[-10,2],b:[10,2],ops:[op(-7,.9,'door'),op(-2,.9,'door'),op(2,.9,'door'),op(7,.9,'door')]},
         {a:[-4,2],b:[-4,6],ops:[]},{a:[0,2],b:[0,6],ops:[]},{a:[4,2],b:[4,6],ops:[]}],
  panel:{p:[2,1.5,6],n:'-z',rows:3},
  dev:[dv('gsw','switch',-1.9,1.05,-.06,'-z','panel','Lichtschalter Großraum'),lamp('g1',-8,-3,'gsw','led','LED-Feld'),lamp('g2',-5,-3,'g1','led','LED-Feld'),lamp('g3',-2,-3,'g2','led','LED-Feld'),lamp('g4',1,-3,'g3','led','LED-Feld'),
       dv('gs1','double',-6.2,.3,-6,'+z','panel','Arbeitsplatz 1'),dv('gs2','double',.8,.3,-6,'+z','gs1','Arbeitsplatz 2',{mark:1,hidden:1}),dv('gs3','double',-10,.3,-.8,'+x','gs1','Drucker',{mark:1}),
       dv('cw1','wswitch',-9.3,1.05,.06,'+z','panel','Wechselschalter Eingang'),dv('cw2','wswitch',10,1.05,.3,'-x','cw1','Wechselschalter Flurende',{mark:1}),lamp('c1',-5,1,'cw2','led','LED-Feld Flur'),lamp('c2',4,1,'c1','led','LED-Feld Flur'),
       dv('bsw','switch',8,1.05,-.06,'-z','panel','Lichtschalter Besprechung'),lamp('bl',7,-3,'bsw'),
       dv('bs1','double',10,.3,-1.2,'-x','panel','Besprechung Medien'),
       dv('th','stove',-2.6,.5,6,'-z','panel','Herd Teeküche'),
       dv('ts1','double',-1,1.1,6,'-z','panel','Teeküche Arbeitsplatte',{mark:1}),
       dv('sv1','double',3.94,.3,4.5,'-x','panel','Serverschrank'),
       dv('b1','double',-10,.3,2.7,'+x','panel','Büro 1 Schreibtisch',{mark:1}),dv('b2','outlet',-4.06,.3,4.5,'-x','b1','Büro 1 Wand')],
  jobs:[{n:'Licht Großraumbüro (4 LED-Felder)',short:'Groß L.',type:'licht',dev:['gsw','g1','g2','g3','g4'],sw:['gsw'],lamps:['g1','g2','g3','g4']},
        {n:'Steckdosen Großraumbüro',short:'Groß St.',type:'steck',dev:['gs1','gs2','gs3']},
        {n:'Flur: Wechselschaltung, 2 Felder',short:'Flur L.',type:'wechsel',dev:['cw1','cw2','c1','c2'],sw:['cw1','cw2'],lamps:['c1','c2']},
        {n:'Licht Besprechungsraum',short:'Bespr. L.',type:'licht',dev:['bsw','bl'],sw:['bsw'],lamps:['bl']},
        {n:'Steckdose Besprechung',short:'Bespr. St.',type:'steck',dev:['bs1']},
        {n:'Herd Teeküche',short:'Herd',type:'herd',dev:['th']},
        {n:'Steckdosen Teeküche',short:'Teek. St.',type:'steck',dev:['ts1']},
        {n:'Serverschrank (eigener Kreis)',short:'Server',type:'steck',dev:['sv1']},
        {n:'Steckdosen Büro 1',short:'Büro 1',type:'steck',dev:['b1','b2']}],
  start:[-9,1,-Math.PI/2],sunDir:[-6,8,7],props:'office',par:1500},
 {name:'Haus mit Garage & PV',sub:'Abenddämmerung · Wallbox · Wechselrichter · Kreuzschaltung · Bewegungsmelder',H:2.6,out:[-7,-4,7,4],time:'dusk',eave:[-7.3,1,4.3,5.4],
  ext:{N:[op(-4,1.4),op(4.5,1.2,'winH')],S:[op(-5,1,'door'),op(-1.5,1.4)],W:[op(2,1.2)],E:[op(0,2.6,'door')]},
  walls:[{a:[1,-4],b:[1,4],ops:[op(2.8,.9,'door')]},{a:[-7,0],b:[1,0],ops:[op(-3,.9,'door')]}],
  panel:{p:[-5,1.5,-.06],n:'-z',rows:3},
  dev:[dv('wb','wallbox',1.06,1.2,-2,'+x','panel','Wallbox Garage'),
       dv('inv','inverter',-2,1.3,-4,'+z','panel','PV-Wechselrichter'),
       dv('k1','wswitch',-3.9,1.05,4,'-z','panel','Wechselschalter Terrassentür'),dv('kx','kswitch',-2.1,1.05,.06,'+z','k1','Kreuzschalter Flurtür',{mark:1,hidden:1}),
       dv('k2','wswitch',.94,1.05,1.5,'-x','kx','Wechselschalter Garagentür',{mark:1}),lamp('kl',-3,2,'k2'),
       dv('pir','pir',-6.3,2.2,4.3,'+z','panel','Bewegungsmelder'),dv('wl','wlamp',-3.9,2.1,4.3,'+z','pir','Außenleuchte Terrasse'),
       dv('ext','ext',-2.7,.5,4.3,'+z','panel','Außensteckdose IP44',{mark:1}),
       dv('gsw','switch',1.06,1.05,3.7,'+x','panel','Lichtschalter Garage'),lamp('g1',4,-1.5,'gsw','led','LED-Feld Garage'),lamp('g2',4,2,'g1','led','LED-Feld Garage'),
       dv('gd','double',7,1.1,-2.6,'-x','panel','Werkbank-Steckdose',{mark:1,hidden:1})],
  jobs:[{n:'Wallbox 11 kW (FI Typ B!)',short:'Wallbox',type:'wallbox',dev:['wb']},
        {n:'PV-Wechselrichter einspeisen',short:'PV',type:'inverter',dev:['inv']},
        {n:'Kreuzschaltung: 3 Schalter, 1 Leuchte',short:'Kreuz',type:'kreuz',dev:['k1','kx','k2','kl'],sw:['k1','kx','k2'],lamps:['kl']},
        {n:'Außenlicht mit Bewegungsmelder',short:'PIR',type:'pir',dev:['pir','wl'],sw:['pir'],lamps:['wl']},
        {n:'Außensteckdose Terrasse',short:'Terrasse',type:'steck',dev:['ext']},
        {n:'Licht Garage (2 LED-Felder)',short:'Garage L.',type:'licht',dev:['gsw','g1','g2'],sw:['gsw'],lamps:['g1','g2']},
        {n:'Werkbank-Steckdose Garage',short:'Werkbank',type:'steck',dev:['gd']}],
  start:[-5,6,0],sunDir:[-9,3.2,5],props:'garage',par:1400},
];
LEVELS.push({name:'Zweifamilienhaus – 2 Etagen',sub:'Erdgeschoß + Obergeschoß · Stiegenhaus-Wechselschaltung · Steigleitung',H:2.6,out:[-6,-4,6,4],stair:{x0:-1,x1:2.4,z0:-4,z1:-3},riser:[-1.3,-3.85],
  floors:[{ext:{N:[op(-4,1.4),op(4.4,1.4)],S:[op(5,1,'door'),op(-3.5,1.4),op(1.5,1.6)],W:[op(0,1.4)],E:[op(-2,1.2)]},
           walls:[{a:[-6,0],b:[6,0],ops:[op(-3,.9,'door'),op(3.5,.9,'door')]},{a:[0,0],b:[0,4],ops:[op(2,.9,'door')]},{a:[-1,-3],b:[2.4,-3],ops:[]},{a:[2.4,-4],b:[2.4,-3],ops:[]}]},
          {ext:{N:[op(-4,1.2),op(4.6,1.2)],S:[op(-4,1.2,'winH'),op(0,1.4),op(4,1.4)],W:[op(1,1.2)],E:[op(-2,1.2)]},
           walls:[{a:[-6,0],b:[6,0],ops:[op(-3,.9,'door'),op(3,.9,'door')]},{a:[-2,0],b:[-2,4],ops:[]}],rails:[[[-1,-3],[2.4,-3]],[[-1,-4],[-1,-3]]]}],
  panel:{p:[-5,1.5,-.06],n:'-z',rows:3},
  dev:[dv('ts1','wswitch',-1.5,1.05,-4,'+z','panel','Wechselschalter Stiege unten'),dv('ts2','wswitch',2.9,1.05,-4,'+z','ts1','Wechselschalter Stiege oben',{fl:1}),
       {...lamp('tl',3.6,-2,'ts2'),fl:1,label:'Deckenauslass Flur OG'},
       dv('e1','double',-6,1.1,2,'+x','panel','Küche Arbeitsplatte'),dv('e2','double',-5.4,1.1,4,'-z','e1','Küche Fensterseite',{mark:1,hidden:1}),
       dv('h','stove',-1.5,.5,4,'-z','panel','Herdanschlussdose'),
       dv('esw','switch',.06,1.05,1,'+x','panel','Lichtschalter Wohnen EG'),lamp('el',3,2,'esw'),
       dv('bd','double',-5,1.1,4,'-z','panel','Bad OG Waschtisch',{fl:1}),
       dv('osw','switch',1,1.05,.06,'+z','panel','Lichtschalter Schlafen OG',{fl:1}),{...lamp('ol',2,2,'osw'),fl:1},
       dv('o1','double',6,.3,2,'-x','panel','Schlafen OG Bett',{fl:1}),dv('o2','double',3.4,.3,4,'-z','o1','Schlafen OG Schreibtisch',{fl:1,mark:1,hidden:1})],
  jobs:[{n:'Stiegenhaus: Wechselschaltung über 2 Etagen',short:'Stiege',type:'wechsel',dev:['ts1','ts2','tl'],sw:['ts1','ts2'],lamps:['tl']},
        {n:'Steckdosen Küche EG',short:'Küche',type:'steck',dev:['e1','e2']},
        {n:'Herdanschluss EG',short:'Herd',type:'herd',dev:['h']},
        {n:'Licht Wohnen EG',short:'Wohnen L.',type:'licht',dev:['esw','el'],sw:['esw'],lamps:['el']},
        {n:'Bad OG Waschtisch',short:'Bad OG',type:'steck',dev:['bd']},
        {n:'Licht Schlafen OG',short:'Schlafen L.',type:'licht',dev:['osw','ol'],sw:['osw'],lamps:['ol']},
        {n:'Steckdosen Schlafen OG',short:'Schlafen St.',type:'steck',dev:['o1','o2']}],
  start:[5,6,0],sunDir:[7,8,6],props:'twofam',par:1600});
{const L2=LEVELS[1];LEVELS.splice(5,0,{...L2,name:'Kundendienst – Nachtschicht',sub:'Fehlersuche · 3 Störungstickets · Taschenlampe',time:'night',service:true,par:900,
  panel:{p:L2.panel.p,n:L2.panel.n,rows:2,existing:[{k:'HS',row:0,slot:0},{k:'FI',row:0,slot:3,off:1},{k:'LS',r:'B16',c:0,row:0,slot:7},{k:'LS',r:'B10',c:1,row:0,slot:8},{k:'LS',r:'B10',c:2,row:0,slot:9},{k:'LS',r:'B16',c:3,row:0,slot:10}]},
  tickets:[{n:'Ticket 1/3: „Der FI fliegt immer raus“',type:'npe',dev:'so1',map:{br:'L',bl:'PE',gy:'N'}},
           {n:'Ticket 2/3: „TV-Steckdose ist tot“',type:'loose',dev:'wo1',rep:'wo2'},
           {n:'Ticket 3/3: „Schlafzimmerlicht geht nicht mehr“',type:'wsbad',dev:'ws2',map:{br:'1',sw:'P',gr:'2'}}]})}
LEVELS.splice(6,0,LEVELS.splice(5,1)[0]);
[[-.6,2.2],[4.4,2.6],[5,1.2],[-7.6,1.6],[-6,4.8],[5.3,3.3],[4.4,2.6]].forEach((b,i)=>LEVELS[i].beer=b);
const HUB={name:'Werkstatt',hub:true,H:3.2,out:[-5,-4,5,4],time:'day',ext:{N:[],S:[{at:0,w:3.4,y0:0,y1:2.9}],W:[op(0,1.6)],E:[op(-2.6,1,'door')]},
  walls:[],dev:[],jobs:[],start:[0,1.6,0],sunDir:[5,7,9],props:'hub',par:1};
const HUBN={board:'Auftragstafel',shop:'Material & Upgrades',beer:'Feierabendbier',coffee:'Kaffeemaschine',radio:'Koop-Funk',van:'Transporter – losfahren'};
const NRM={'+x':new V3(1,0,0),'-x':new V3(-1,0,0),'+z':new V3(0,0,1),'-z':new V3(0,0,-1)};

const DEV={
  outlet:{w:['br','bl','gy'],t:['L','N','PE'],ok:{br:'L',bl:'N',gy:'PE'},name:'Schutzkontakt-Steckdose',role:{br:'Außenleiter L',bl:'Neutralleiter N',gy:'Schutzleiter PE'}},
  double:{w:['br','bl','gy'],t:['L','N','PE'],ok:{br:'L',bl:'N',gy:'PE'},name:'2-fach-Steckdose',role:{br:'Außenleiter L',bl:'Neutralleiter N',gy:'Schutzleiter PE'}},
  switch:{w:['br','sw'],t:['L','1'],ok:{br:'L',sw:'1'},name:'Ausschalter',role:{br:'Phase vom LS',sw:'Schaltdraht zur Leuchte'}},
  wswitch:{w:['br','sw','gr'],t:['P','1','2'],ok:{br:'P',sw:'1',gr:'2'},name:'Wechselschalter',role:{br:'Phase bzw. Schaltdraht (Wurzel)',sw:'Korrespondierende 1',gr:'Korrespondierende 2'}},
  lamp:{w:['sw','bl','gy'],t:['L','N','PE'],ok:{sw:'L',bl:'N',gy:'PE'},name:'Leuchte (Klemme)',role:{sw:'geschalteter Außenleiter',bl:'Neutralleiter N',gy:'Schutzleiter PE'}},
  stove:{w:['br','sw','gr','bl','gy'],t:['L1','L2','L3','N','PE'],ok:{br:'L1',sw:'L2',gr:'L3',bl:'N',gy:'PE'},name:'Herdanschlussdose 400 V',role:{br:'Außenleiter L1',sw:'Außenleiter L2',gr:'Außenleiter L3',bl:'Neutralleiter N',gy:'Schutzleiter PE'}},
  kswitch:{w:['sw','gr','sw2','gr2'],t:['1','2','3','4'],ok:{sw:'1',gr:'2',sw2:'3',gr2:'4'},name:'Kreuzschalter',role:{sw:'Korrespondierende 1 (kommend)',gr:'Korrespondierende 2 (kommend)',sw2:'Korrespondierende 1 (abgehend)',gr2:'Korrespondierende 2 (abgehend)'}},
  pir:{w:['br','bl','sw'],t:['L','N','↑'],ok:{br:'L',bl:'N',sw:'↑'},name:'Bewegungsmelder 180°',role:{br:'Außenleiter L (Dauerphase)',bl:'Neutralleiter N',sw:'geschalteter Ausgang zur Leuchte'}},
  wlamp:{w:['sw','bl','gy'],t:['L','N','PE'],ok:{sw:'L',bl:'N',gy:'PE'},name:'Außenleuchte IP44',role:{sw:'geschalteter Außenleiter',bl:'Neutralleiter N',gy:'Schutzleiter PE'}},
  ext:{w:['br','bl','gy'],t:['L','N','PE'],ok:{br:'L',bl:'N',gy:'PE'},name:'Außensteckdose IP44',role:{br:'Außenleiter L',bl:'Neutralleiter N',gy:'Schutzleiter PE'}},
  wallbox:{w:['br','sw','gr','bl','gy'],t:['L1','L2','L3','N','PE'],ok:{br:'L1',sw:'L2',gr:'L3',bl:'N',gy:'PE'},name:'Wallbox 11 kW',role:{br:'Außenleiter L1',sw:'Außenleiter L2',gr:'Außenleiter L3',bl:'Neutralleiter N',gy:'Schutzleiter PE'}},
  inverter:{w:['br','sw','gr','bl','gy'],t:['L1','L2','L3','N','PE'],ok:{br:'L1',sw:'L2',gr:'L3',bl:'N',gy:'PE'},name:'PV-Wechselrichter (AC-Seite)',role:{br:'Außenleiter L1',sw:'Außenleiter L2',gr:'Außenleiter L3',bl:'Neutralleiter N',gy:'Schutzleiter PE'}},
};
const FIVE=new Set(['stove','wallbox','inverter']),J3=new Set(['herd','wallbox','inverter']),SWK=new Set(['switch','wswitch','kswitch']),LAMPK=new Set(['lamp','wlamp']);
const WCOL={br:'#7a4422',bl:'#2a62d8',gy:'url(#gy)',sw:'#1a1a1a',gr:'#8b8e91',sw2:'#1a1a1a',gr2:'#8b8e91'};
const WNAME={br:'Braun',bl:'Blau',gy:'Grün-Gelb',sw:'Schwarz',gr:'Grau',sw2:'Schwarz ②',gr2:'Grau ②'};
const PARTS={HS:{te:3,n:'Hauptschalter',d:'3-polig 63 A',cost:49},FI:{te:4,n:'FI 40 A',d:'30 mA, 4-polig',cost:39},
  B10:{te:1,k:'LS',r:'B10',n:'LS B10',d:'1-polig',cost:6},B16:{te:1,k:'LS',r:'B16',n:'LS B16',d:'1-polig',cost:6},B20:{te:1,k:'LS',r:'B20',n:'LS B20',d:'1-polig',cost:6},
  LS3:{te:3,k:'LS3',r:'B16',n:'LS 3-pol. B16',d:'Herd/Wallbox/PV',cost:19},
  FIB:{te:4,k:'FI',n:'FI Typ B',d:'allstromsensitiv, Wallbox',cost:149},
  BG:{te:1,k:'LS',r:'B16',n:'LS B16 gebraucht',d:'vom Flohmarkt 😈',cost:1,pf:1}};
const TE=.0176;

/* ================= Zustand ================= */
let prog={unlocked:0,money:0};try{const s=JSON.parse(localStorage.getItem('us_prog')||'null');if(s&&typeof s.unlocked==='number')prog=s}catch(e){}
prog.stars=prog.stars||{};prog.up=prog.up||{};const UP=k=>!!prog.up[k];const maxLives=()=>UP('aid')?4:3;
const saveProg=()=>{try{localStorage.setItem('us_prog',JSON.stringify(prog))}catch(e){}};
const S={};let LV=null,world=null,obstacles=[],interactables=[],DV={},panelG=null,lampLights=[];
let paused=true,shake=0,MODE='title';
const P={x:0,z:0,yaw:0,pitch:-.05,vx:0,vz:0,bob:0,lift:0,y:0,fl:0};

/* ================= Welt bauen ================= */
function clearWorld(){if(!world)return;scene.remove(world);world.traverse(o=>{if(o.geometry)o.geometry.dispose()});world=null}
const fy=k=>(k||0)*(LV.H+.25);
function wallSeg(a,b,t,off,ops,H,ext,inward,yb=0,fl=null){
  const horiz=a[1]===b[1],start=horiz?a[0]:a[1],L=horiz?b[0]-a[0]:b[1]-a[1];
  const add=(s0,s1,y0,y1,block)=>{if(s1-s0<.005||y1-y0<.005)return;const len=s1-s0,hh=y1-y0,mid=(s0+s1)/2;
    const m=mesh(boxUV(horiz?len:t,hh,horiz?t:len),LV.hub?M.brick:M.plaster);
    if(horiz)m.position.set(a[0]+mid,yb+y0+hh/2,a[1]+off);else m.position.set(a[0]+off,yb+y0+hh/2,a[1]+mid);world.add(m);
    const line=horiz?a[1]+off:a[0]+off,S0=(horiz?a[0]:a[1])+s0,S1=(horiz?a[0]:a[1])+s1;
    for(const sg of (inward?[inward]:[1,-1]))AOQ.push({horiz,line:line+sg*t/2,s0:S0,s1:S1,n:sg,yb,H,floor:y0===0,ceil:y1>=H-.001});
    if(block)obstacles.push(horiz?{x0:a[0]+s0,x1:a[0]+s1,z0:a[1]+off-t/2,z1:a[1]+off+t/2,fl}:{x0:a[0]+off-t/2,x1:a[0]+off+t/2,z0:a[1]+s0,z1:a[1]+s1,fl})};
  let cur=0;
  for(const o of (ops||[]).slice().sort((p,q)=>p.at-q.at)){const s0=o.at-o.w/2-start,s1=o.at+o.w/2-start;
    add(cur,s0,0,H,true);if(o.y0>0)add(s0,s1,0,o.y0,true);add(s0,s1,o.y1,H,false);
    if(o.win)windowAt(horiz,horiz?a[1]+off:a[0]+off,(o.at),o,t,inward,yb);else if(!ext&&LV.service&&o.y0===0)doorFrame(horiz,horiz?a[1]+off:a[0]+off,o,t,yb);cur=s1}
  add(cur,L,0,H,true)}
function doorFrame(horiz,c,o,t,yb){const g=new T.Group();if(horiz)g.position.set(o.at,yb,c);else{g.position.set(c,yb,o.at);g.rotation.y=Math.PI/2}world.add(g);
  const fw=.06,d=t+.03,fm=M.whiteM;[-1,1].forEach(s=>{const j=mesh(new T.BoxGeometry(fw,o.y1,d),fm);j.position.set(s*(o.w/2-fw/2+.005),o.y1/2,0);g.add(j)});
  const hd=mesh(new T.BoxGeometry(o.w+.01,fw,d),fm);hd.position.y=o.y1-fw/2+.005;g.add(hd);
  const leaf=new T.Group();leaf.position.set(-o.w/2+fw,0,t/2+.01);leaf.rotation.y=-1.45;g.add(leaf);
  const lw=o.w-fw*2,dl=mesh(new T.BoxGeometry(lw,o.y1-fw-.01,.04),M.white);dl.position.set(lw/2,(o.y1-fw)/2,0);leaf.add(dl);
  [-1,1].forEach(s=>{const hn=mesh(new T.BoxGeometry(.11,.018,.022),M.steel);hn.position.set(lw-.09,1.05,s*.035);leaf.add(hn)})}
let WINQ=[];
function windowAt(horiz,c,at,o,t,inward,yb=0){if(inward)WINQ.push({horiz,c,at,o,t,inward,yb});const ww=o.w,hh=o.y1-o.y0,yc=(o.y0+o.y1)/2,g=new T.Group();
  if(horiz)g.position.set(at,yb,c);else{g.position.set(c,yb,at);g.rotation.y=Math.PI/2}world.add(g);
  const fr=.06,fm=M.white;
  [[o.y0+fr/2],[o.y1-fr/2]].forEach(([y])=>{const b=mesh(new T.BoxGeometry(ww,fr,.07),fm);b.position.set(0,y,0);g.add(b)});
  [-ww/2+fr/2,ww/2-fr/2].concat(ww>1.1?[0]:[]).forEach(x=>{const b=mesh(new T.BoxGeometry(fr,hh,.07),fm);b.position.set(x,yc,0);g.add(b)});
  const gl=new T.Mesh(new T.PlaneGeometry(ww-fr*2,hh-fr*2),M.glass);gl.position.y=yc;g.add(gl);
  const sill=mesh(new T.BoxGeometry(ww+.06,.025,t*.5+.05),M.whiteM);sill.position.set(0,o.y0-.012,(inward||0)*(t*.25+.02));g.add(sill);
  // Fenstergriff (Dreh-Kipp)
  const iz=(inward||1)*.045;const hx=ww>1.1?-fr:ww/2-fr;
  const hb=mesh(new T.BoxGeometry(.03,.07,.012),M.white,{cast:false});hb.position.set(hx,yc,iz);g.add(hb);
  const hl=mesh(new T.BoxGeometry(.018,.11,.016),M.white,{cast:false});hl.position.set(hx,yc-.05,iz+.012);g.add(hl)}

function holeRects(x0,z0,x1,z1,h){if(!h)return[[x0,z0,x1,z1]];const r=[[x0,z0,x1,h.z0],[x0,h.z1,x1,z1],[x0,h.z0,h.x0,h.z1],[h.x1,h.z0,x1,h.z1]];return r.filter(q=>q[2]-q[0]>.01&&q[3]-q[1]>.01)}
function slabPlanes(y,up,mat,hole,X0,Z0,X1,Z1){for(const[a,b,c,d]of holeRects(X0,Z0,X1,Z1,hole)){const w=c-a,h=d-b,p=mesh(scaleUV(new T.PlaneGeometry(w,h),w,h),mat,{cast:!up});p.rotation.x=up?-Math.PI/2:Math.PI/2;p.position.set((a+c)/2,y,(b+d)/2);world.add(p)}}
function buildLevel(i){
  clearWorld();AOQ=[];WINQ=[];MOTES.length=0;LV=typeof i==='number'?LEVELS[i]:i;world=new T.Group();scene.add(world);obstacles=[];interactables=[];DV={};lampLights=[];
  const [X0,Z0,X1,Z1]=LV.out,H=LV.H,te=.3,ti=.12;
  const W=X1-X0+te*2,D=Z1-Z0+te*2,cx=(X0+X1)/2,cz=(Z0+Z1)/2;
  const FL=LV.floors||[{ext:LV.ext,walls:LV.walls}],nf=FL.length,st=LV.stair;
  FL.forEach((F,k)=>{const yb=fy(k),fl=nf>1?k:null;
    // Boden/Decke (mit Stiegenloch)
    slabPlanes(yb+(k?.001:0),true,LV.service?M.parq:LV.hub?M.concrete:M.concrete,k>0?st:null,X0-te,Z0-te,X1+te,Z1+te);
    slabPlanes(yb+H,false,LV.service||LV.hub?M.ceil:M.ceilC,k<nf-1?st:null,X0-te,Z0-te,X1+te,Z1+te);
    for(const[a,b,c,d]of holeRects(X0-te,Z0-te,X1+te,Z1+te,k<nf-1?st:null)){const sl=mesh(new T.BoxGeometry(c-a,.25,d-b),M.ceil);sl.position.set((a+c)/2,yb+H+.125,(b+d)/2);world.add(sl)}
    wallSeg([X0-te,Z0],[X1+te,Z0],te,-te/2,F.ext.N,H,true,1,yb,fl);
    wallSeg([X0-te,Z1],[X1+te,Z1],te,te/2,F.ext.S,H,true,-1,yb,fl);
    wallSeg([X0,Z0],[X0,Z1],te,-te/2,F.ext.W,H,true,1,yb,fl);
    wallSeg([X1,Z0],[X1,Z1],te,te/2,F.ext.E,H,true,-1,yb,fl);
    for(const w of F.walls)wallSeg(w.a,w.b,ti,0,w.ops,H,false,0,yb,fl);
    for(const[a,b]of F.rails||[]){const horiz=a[1]===b[1],L=horiz?b[0]-a[0]:b[1]-a[1],g=new T.Group();g.position.set(a[0],yb,a[1]);if(!horiz)g.rotation.y=-Math.PI/2;world.add(g);
      const top=mesh(new T.BoxGeometry(L,.05,.06),M.wood);top.position.set(L/2,1,0);g.add(top);for(let x=0;x<=L+.01;x+=.12){const p=mesh(new T.BoxGeometry(.02,1,.02),M.steel);p.position.set(Math.min(x,L),.5,0);g.add(p)}
      obstacles.push(horiz?{x0:a[0],x1:b[0],z0:a[1]-.05,z1:a[1]+.05,fl:k}:{x0:a[0]-.05,x1:a[0]+.05,z0:a[1],z1:b[1],fl:k})}});
  if(st){const n=14,rise=fy(1),run=st.x1-st.x0;for(let k=0;k<n;k++){const h=rise*(k+1)/n,s=mesh(boxUV(run/n+.01,h,st.z1-st.z0),M.concrete);s.position.set(st.x0+run*(k+.5)/n,h/2,(st.z0+st.z1)/2);world.add(s)}}
  // Licht
  const sd=new V3(...LV.sunDir);sun.position.set(cx,0,cz).add(sd);sun.target.position.set(cx,0,cz);
  const ext=Math.max(W,D)/2+3;Object.assign(sun.shadow.camera,{left:-ext,right:ext,top:ext,bottom:-ext,near:.5,far:sd.length()+ext*2+fy(nf)});sun.shadow.camera.updateProjectionMatrix();
  const ms=[512,1024,ext>8?2048:1024][Q];if(sun.shadow.mapSize.x!==ms){sun.shadow.mapSize.set(ms,ms);if(sun.shadow.map){sun.shadow.map.dispose();sun.shadow.map=null}}
  for(let k=0;k<4;k++){const l=new T.PointLight(0xffd7a0,0,10,2);l.visible=false;world.add(l);lampLights.push(l)}
  if(LV.eave){const[a0,a1,b0,b1]=LV.eave,ev=mesh(boxUV(a1-a0,.18,b1-b0),M.ceil);ev.position.set((a0+a1)/2,H+.09,(b0+b1)/2);world.add(ev);
    [[a0+.12,b1-.12],[a1-.12,b1-.12]].forEach(([x,z])=>{const p=mesh(new T.BoxGeometry(.12,H,.12),M.wood);p.position.set(x,H/2,z);world.add(p);obstacles.push({x0:x-.08,x1:x+.08,z0:z-.08,z1:z+.08})});
    const tf=mesh(boxUV(a1-a0,.04,b1-b0-.1),M.wood);tf.position.set((a0+a1)/2,.02,(b0+b1)/2+.05);world.add(tf)}
  applyTime(LV.time);
  props(LV.props,LV);if(LV.beer)placeBeer(LV.beer);
  if(LV.panel)buildPanel();
  S.hidG=new T.Group();S.hidG.visible=S.tool==='finder';world.add(S.hidG);S.ladder=null;
  for(const d of LV.dev)buildDevice(d);
  LV.jobs.forEach((j,ci)=>{j.i=ci;j.dev.forEach(id=>DV[id].c=ci)});
  buildAO();
  // Nachbarschaft & Baustellen-Deko sind statisch: Matrizen einmal berechnen statt jedes Frame
  const freeze=n0=>{for(let i=n0;i<world.children.length;i++)world.children[i].traverse(o=>{o.updateMatrix();o.matrixAutoUpdate=false})};
  let n0=world.children.length;hood();freeze(n0);lightShafts();
  n0=world.children.length;if(!LV.hub&&!LV.service)siteDeco();freeze(n0);
  world.traverse(o=>{if(o.userData.it)interactables.push(o)});
}

/* Baustellen-Leben: Staubflecken, Schuhabdrücke im Staub, Gipssäcke in einer freien Ecke */
const DECO={};
function decoTex(k){if(DECO[k])return DECO[k];const c=document.createElement('canvas'),x=c.getContext('2d'),r=rng(k.length*31);
  if(k==='dust'){c.width=c.height=256;for(let i=0;i<90;i++){const px=128+(r()-.5)*170,py=128+(r()-.5)*170,rr=10+r()*46,g=x.createRadialGradient(px,py,0,px,py,rr);g.addColorStop(0,`rgba(235,230,220,${.05+r()*.08})`);g.addColorStop(1,'rgba(235,230,220,0)');x.fillStyle=g;x.fillRect(0,0,256,256)}}
  else{c.width=64;c.height=160;x.fillStyle='rgba(40,36,32,.5)';const sole=(cy,h,w)=>{x.beginPath();x.ellipse(32,cy,w,h,0,0,7);x.fill()};sole(48,40,22);sole(128,26,18);
    x.globalCompositeOperation='destination-out';x.fillStyle='#000';for(let y=14;y<154;y+=9)x.fillRect(8,y,48,3)}
  const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;return DECO[k]=new T.MeshBasicMaterial({map:t,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2})}
/* Nachbarschaft: echte 3D-Häuser, Straße, Bäume und parkende Autos rund um die Baustelle – für den Blick aus dem Fenster */
function hood(){if(!LV.out)return;const [X0,Z0,X1,Z1]=LV.out,r=rng((LV.name||'w').length*53+11),night=LV.time==='night',cz=(Z0+Z1)/2,cx=(X0+X1)/2;
  const gap=LV.hub?7:9;
  // Straße entlang der Westseite mit Gehsteig und Mittellinie
  const sx=X0-gap+2.5,len=Z1-Z0+70;const road=mesh(scaleUV(new T.PlaneGeometry(7,len),1.75,len/4),M.asphalt,{cast:false});road.rotation.x=-Math.PI/2;road.position.set(sx,.015,cz);world.add(road);
  [-4.2,4.2].forEach(o=>{const sw=mesh(boxUV(1.4,.14,len),M.concrete);sw.position.set(sx+o,.07,cz);world.add(sw)});
  for(let z=cz-len/2+2;z<cz+len/2;z+=6)DRI.put('dash',sx,.02,z,0,1,1,1);
  // Häuserreihen
  for(let z=cz-30;z<cz+30;z+=11+r()*3){house(sx-12-r()*2,z,r,night);if(r()<.7)tree(sx-6.2,z+5,r)}
  for(let z=cz-30;z<cz+30;z+=12+r()*3){if(Math.abs(z-cz)<(Z1-Z0)/2+6)continue;house(X1+gap+4+r()*3,z,r,night)}
  for(let x=X0-2;x<X1+16;x+=12+r()*4){house(x,Z0-gap-5-r()*3,r,night);house(x+4,Z1+gap+5+r()*3,r,night)}
  for(let k=0;k<7;k++){const z=cz+(r()-.5)*40,x=X1+3+r()*(gap-2);if(Math.abs(z-cz)<(Z1-Z0)/2+1.5&&x<X1+gap-1)continue;tree(x,z,r)}
  // geparkte Autos am Straßenrand
  for(let k=0;k<3;k++){if(!A.Auto)break;const car=inst('Auto');car.position.set(sx+2.2,0,cz+(k-1)*9+(r()-.5)*3);car.rotation.y=r()<.5?0:Math.PI;world.add(car)}
  // Gartenzaun um das Grundstück
  const fm=new T.MeshStandardMaterial({color:0x6b5a46,roughness:.9});
  for(let z=Z0-gap+1.5;z<=Z1+gap-1.5;z+=.24)DRI.put('picket',X1+gap-1,.5,z,0,1,1,1);
  DRI.build(night)}
/* Lichtbahnen: sichtbare Sonnenstrahlen durch die Fenster mit schwebendem Staub */
const MOTES=[];
const SHAFTM=(()=>{const c=document.createElement('canvas');c.width=4;c.height=64;const x=c.getContext('2d'),g=x.createLinearGradient(0,0,0,64);g.addColorStop(0,'rgba(255,240,210,.55)');g.addColorStop(.7,'rgba(255,240,210,.25)');g.addColorStop(1,'rgba(255,240,210,0)');x.fillStyle=g;x.fillRect(0,0,4,64);
  return new T.MeshBasicMaterial({map:new T.CanvasTexture(c),transparent:true,opacity:.13,blending:T.AdditiveBlending,depthWrite:false,side:T.DoubleSide})})();
function lightShafts(){if(LV.time==='night'||!LV.sunDir)return;const dir=new V3(...LV.sunDir).normalize().negate();if(dir.y>-.05)return;
  const P=[],U=[],mp=[];
  for(const w of WINQ){const n=w.horiz?new V3(0,0,w.inward):new V3(w.inward,0,0);if(dir.dot(n)<.12)continue;const{o}=w,wt=o.w-.12;
    const at=(s,y)=>w.horiz?new V3(w.at+s,w.yb+y,w.c):new V3(w.c,w.yb+y,w.at+s);
    const top=[at(-wt/2,o.y1-.06),at(wt/2,o.y1-.06),at(wt/2,o.y0+.06),at(-wt/2,o.y0+.06)],bot=top.map(p=>{const t=(p.y-w.yb-.01)/(-dir.y);return p.clone().addScaledVector(dir,Math.min(t,9))});
    for(let i=0;i<4;i++){const a=top[i],b=top[(i+1)%4],c=bot[(i+1)%4],d=bot[i];P.push(...a.toArray(),...b.toArray(),...c.toArray(),...a.toArray(),...c.toArray(),...d.toArray());U.push(0,0,1,0,1,1,0,0,1,1,0,1)}
    for(let k=0;k<26;k++){const u=Math.random(),v=Math.random(),q=Math.random(),pt=top[0].clone().lerp(top[1],u).lerp(top[3].clone().lerp(top[2],u),v);const pb=bot[0].clone().lerp(bot[1],u).lerp(bot[3].clone().lerp(bot[2],u),v);mp.push(pt.lerp(pb,q*.85))}}
  if(!P.length)return;const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('uv',new T.Float32BufferAttribute(U,2));const m=new T.Mesh(g,SHAFTM);m.renderOrder=3;world.add(m);
  const pg=new T.BufferGeometry();pg.setAttribute('position',new T.Float32BufferAttribute(mp.flatMap(p=>p.toArray()),3));const pts=new T.Points(pg,new T.PointsMaterial({color:0xfff2d8,size:.012,transparent:true,opacity:.7,blending:T.AdditiveBlending,depthWrite:false}));world.add(pts);
  MOTES.push({pg,base:Float32Array.from(pg.attributes.position.array),ph:mp.map(()=>Math.random()*6.28)})}
function motesStep(t){for(const m of MOTES){const a=m.pg.attributes.position.array;for(let i=0;i<m.ph.length;i++){const p=m.ph[i];a[i*3]=m.base[i*3]+Math.sin(t*.3+p)*.04;a[i*3+1]=m.base[i*3+1]+Math.sin(t*.2+p*1.7)*.06;a[i*3+2]=m.base[i*3+2]+Math.cos(t*.25+p)*.04}m.pg.attributes.position.needsUpdate=true}}
function siteDeco(){const [X0,Z0,X1,Z1]=LV.out,r=rng(LV.name.length*97+7),nf=(LV.floors||[0]).length,st=LV.stair;
  const inStair=(x,z)=>st&&x>st.x0-.3&&x<st.x1+.3&&z>st.z0-.3&&z<st.z1+.3;
  for(let k=0;k<nf;k++){const y=fy(k)+.004;
    for(let i=0;i<9;i++){const x=X0+.5+r()*(X1-X0-1),z=Z0+.5+r()*(Z1-Z0-1);if(inStair(x,z))continue;const s=.8+r()*1.6,d=new T.Mesh(new T.PlaneGeometry(s,s),decoTex('dust'));d.rotation.set(-Math.PI/2,0,r()*6);d.position.set(x,y,z);d.renderOrder=1;world.add(d)}
    for(let t=0;t<3;t++){let x=X0+.6+r()*(X1-X0-1.2),z=Z0+.6+r()*(Z1-Z0-1.2),a=r()*6.28;for(let s=0;s<8;s++){x+=Math.sin(a)*.34;z+=Math.cos(a)*.34;a+=(r()-.5)*.5;if(x<X0+.2||x>X1-.2||z<Z0+.2||z>Z1-.2||inStair(x,z))break;
        const f=new T.Mesh(new T.PlaneGeometry(.11,.28),decoTex('boot'));f.rotation.set(-Math.PI/2,0,a+Math.PI);const sd=(s%2?1:-1)*.07;f.position.set(x+Math.cos(a)*sd,y+.001,z-Math.sin(a)*sd);f.renderOrder=2;world.add(f)}}}
  const near=(x,z)=>Object.values(DV).some(d=>!d.fl&&Math.hypot(d.g.position.x-x,d.g.position.z-z)<1.1)||(LV.panel&&Math.hypot(LV.panel.p[0]-x,LV.panel.p[2]-z)<1.2)||obstacles.some(o=>!o.fl&&x>o.x0-.5&&x<o.x1+.5&&z>o.z0-.5&&z<o.z1+.5&&(o.x1-o.x0<1&&o.z1-o.z0<1));
  const corners=[[X0+.38,Z0+.42],[X1-.38,Z0+.42],[X0+.38,Z1-.42],[X1-.38,Z1-.42]].filter(([x,z])=>!near(x,z)&&!inStair(x,z));if(!corners.length)return;
  const [cx,cz]=corners[Math.floor(r()*corners.length)];
  const side=new T.MeshStandardMaterial({color:0xd8cdb4,roughness:.92,map:texCard.map}),top=new T.MeshStandardMaterial({map:labelTex(['PUTZGIPS','Maschinenputz · 30 kg'],256,180,{bg:'#d8cdb4',fg:'#7a2a1e',size:30}),roughness:.9});
  const sackG=(()=>{const g=new T.BoxGeometry(.42,.13,.62,8,2,10),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i)/.21,z=p.getZ(i)/.31,f=Math.max(.25,1-.75*Math.pow(Math.max(Math.abs(x),Math.abs(z)),3));p.setY(i,p.getY(i)*f);p.setX(i,p.getX(i)*(1+.04*(1-z*z)));}g.computeVertexNormals();return g})();
  side.color.set(0xe6dcc4);for(let i=0;i<3;i++){const b=mesh(sackG,[side,side,top,side,side,side]);b.position.set(cx+(r()-.5)*.06,.06+i*.12,cz+(r()-.5)*.06);b.rotation.y=(r()-.5)*.3;b.scale.set(1,1-.1*r(),1);world.add(b)}
  const pail=mesh(new T.CylinderGeometry(.15,.13,.3,24,1,true),M.white);pail.position.set(cx+(cx<0?.5:-.5),.15,cz);world.add(pail);
  const mortar=new T.Mesh(new T.CircleGeometry(.14,20),new T.MeshStandardMaterial({color:0xcfc9bc,roughness:1}));mortar.rotation.x=-Math.PI/2;mortar.position.set(pail.position.x,.24,cz);world.add(mortar);
  const fl=nf>1?0:null;obstacles.push({x0:cx-.3,x1:cx+.3,z0:cz-.36,z1:cz+.36,fl},{x0:pail.position.x-.17,x1:pail.position.x+.17,z0:cz-.17,z1:cz+.17,fl})}

/* Requisiten */
function hitBox(w,h,d,it,y){const m=new T.Mesh(new T.BoxGeometry(w,h,d),M.hit);m.position.y=y;m.userData.it=it;return m}
function signMesh(text,w,col='#ffc400'){return new T.Mesh(new T.PlaneGeometry(w,.26),new T.MeshBasicMaterial({map:labelTex([text],Math.round(w*400),104,{bg:'#1b1e22',fg:col,size:58,weight:700}),toneMapped:false}))}
function vanMesh(){const v=inst('Transporter',()=>{const q=new T.Group();const b=mesh(new T.BoxGeometry(2,2,4.8),M.white);b.position.y=1.15;q.add(b);return q});
  const r=signMesh('ELEKTRO SPANNUNG',1.7);r.position.set(0,1.08,-2.445);r.rotation.y=Math.PI;v.add(r);
  for(const s of[-1,1]){const l=signMesh('ELEKTRO SPANNUNG · NOTDIENST',3);l.position.set(s*1.012,1.5,-.8);l.rotation.y=s*Math.PI/2;l.scale.set(1,1.4,1);v.add(l)}return v}
function crateMesh(){return inst('Bierkasten',()=>{const g=new T.Group();const c=mesh(new T.BoxGeometry(.4,.3,.3),new T.MeshStandardMaterial({color:0x2f6b2a,roughness:.5}));c.position.y=.15;g.add(c);
  const bm=new T.MeshStandardMaterial({color:0x5a3410,roughness:.15});for(let i=0;i<5;i++)for(let j=0;j<4;j++){const b=mesh(new T.CylinderGeometry(.012,.03,.1,10),bm);b.position.set(-.16+i*.08,.33,-.105+j*.07);g.add(b)}return g})}
function placeBeer([x,z]){const g=new T.Group();g.position.set(x,0,z);g.rotation.y=.4;world.add(g);g.add(crateMesh());const c2=crateMesh();c2.position.y=.31;c2.rotation.y=.15;g.add(c2);
  g.add(hitBox(.55,.75,.5,{type:'beer'},.37));obstacles.push({x0:x-.28,x1:x+.28,z0:z-.28,z1:z+.28,fl:LV.floors?0:null})}
function props(kind,L){const [X0,Z0,X1,Z1]=L.out;
  const crate=(w,h,d,x,z,ry,y=0)=>{const b=mesh(boxUV(w,h,d),M.card);b.position.set(x,y+h/2,z);b.rotation.y=ry;world.add(b);return b};
  const bucket=(x,z,label)=>{const bk=mesh(new T.CylinderGeometry(.16,.14,.36,28,1,true),M.white);bk.position.set(x,.18,z);world.add(bk);
    const l=new T.Mesh(new T.CylinderGeometry(.161,.151,.18,28,1,true),new T.MeshStandardMaterial({map:labelTex([label],512,128,{bg:'#e33b2a',fg:'#fff',size:56}),roughness:.6}));l.position.copy(bk.position);world.add(l);obstacles.push({x0:x-.18,x1:x+.18,z0:z-.18,z1:z+.18})};
  const drum=(x,z)=>{const g=new T.Group();g.position.set(x,.2,z);world.add(g);[-.11,.11].forEach(o=>{const d=mesh(new T.CylinderGeometry(.2,.2,.02,36),M.wood);d.rotation.x=Math.PI/2;d.position.z=o;g.add(d)});
    const c=mesh(new T.CylinderGeometry(.15,.15,.2,36),M.cable);c.rotation.x=Math.PI/2;g.add(c);obstacles.push({x0:x-.22,x1:x+.22,z0:z-.15,z1:z+.15})};
  const bench=(x,z,ry)=>{const g=new T.Group();g.position.set(x,0,z);g.rotation.y=ry;world.add(g);const top=mesh(boxUV(1.6,.05,.7),M.wood);top.position.y=.88;g.add(top);
    [[-.74,-.3],[.74,-.3],[-.74,.3],[.74,.3]].forEach(([a,b])=>{const l=mesh(new T.BoxGeometry(.06,.86,.06),M.wood);l.position.set(a,.43,b);g.add(l)});
    const tb=inst('Werkzeugkoffer',()=>{const q=new T.Group();const b=mesh(new T.BoxGeometry(.48,.24,.24),M.red);b.position.y=.12;q.add(b);return q});tb.position.set(-.45,.905,0);tb.rotation.y=.12;g.add(tb);
    if(A.Kabeltrommel){const kt=inst('Kabeltrommel');kt.position.set(.5,0,-.05);kt.rotation.y=-.5;g.add(kt)}
    if(A.W_Messgeraet){const m=inst('W_Messgeraet');m.position.set(.1,.92,.05);m.rotation.set(-Math.PI/2,0,.4);g.add(m)}
    if(A.W_Bohrer){const m=inst('W_Bohrer');m.position.set(.45,.99,0);m.rotation.set(0,1.2,Math.PI/2);g.add(m)}
    const s=Math.abs(Math.sin(ry))>.5;obstacles.push(s?{x0:x-.4,x1:x+.4,z0:z-.85,z1:z+.85}:{x0:x-.85,x1:x+.85,z0:z-.4,z1:z+.4})};
  const ladder=(x,z,ry)=>{const g=new T.Group();g.position.set(x,0,z);g.rotation.y=ry;world.add(g);const l=new T.Group();l.rotation.x=-.18;g.add(l);
    [-.22,.22].forEach(a=>{const r=mesh(new T.BoxGeometry(.05,2.3,.025),M.alu);r.position.set(a,1.15,0);l.add(r)});
    for(let k=0;k<7;k++){const s=mesh(new T.CylinderGeometry(.015,.015,.44,10),M.alu);s.rotation.z=Math.PI/2;s.position.set(0,.28+k*.3,0);l.add(s)}};
  const tripod=(x,z,tx,tz)=>{const g=new T.Group();g.position.set(x,0,z);world.add(g);
    for(let k=0;k<3;k++){const a=k*2.094,l=mesh(new T.CylinderGeometry(.012,.012,1,8),M.black);l.position.set(Math.sin(a)*.22,.45,Math.cos(a)*.22);l.rotation.set(Math.cos(a)*.45,0,-Math.sin(a)*.45);g.add(l)}
    const pole=mesh(new T.CylinderGeometry(.015,.015,.9,8),M.steel);pole.position.y=1.3;g.add(pole);
    const hd=new T.Group();hd.position.y=1.78;g.add(hd);hd.lookAt(new V3(tx,1.2,tz));const hb=mesh(new T.BoxGeometry(.28,.2,.08),M.yellow);hd.add(hb);
    const led=new T.Mesh(new T.PlaneGeometry(.24,.16),new T.MeshBasicMaterial({color:new T.Color(3,2.8,2.4)}));led.position.z=.041;hd.add(led);
    const sp=new T.SpotLight(0xffe6c4,1.5,10,.7,.65,1.6);sp.position.set(x,1.78,z);sp.target.position.set(tx,1,tz);world.add(sp,sp.target);obstacles.push({x0:x-.3,x1:x+.3,z0:z-.3,z1:z+.3})};
  if(kind==='room'){bench(1.85,1.75,Math.PI);ladder(-1.6,Z1-.05,0);crate(.5,.36,.4,2.55,-1.9,.15);crate(.4,.3,.34,2.6,-1.4,-.2);obstacles.push({x0:2.2,x1:3,z0:-2.3,z1:-1.1});bucket(-2.55,1.9,'GIPS');tripod(-1.7,1.2,-.6,-2.5)}
  if(kind==='flat'){bench(-2.5,1.8,0);drum(-1,2.2);crate(.5,.4,.4,4.4,-2.5,.3);obstacles.push({x0:4.1,x1:4.7,z0:-2.8,z1:-2.2});bucket(2,2.5,'GIPS');tripod(-4.2,-2.2,-1,0);ladder(2.2,Z0+.05,Math.PI)}
  if(kind==='house'){bench(-2.5,-1,0);drum(2.5,3.8);crate(.6,.5,.5,6.2,3.8,.2);crate(.5,.4,.4,6.3,3.2,-.3);obstacles.push({x0:5.8,x1:6.7,z0:2.8,z1:4.2});bucket(-5.8,3.6,'FLIESENKLEBER');tripod(3,-3.5,5,-4.5);tripod(-6,-3.6,-4,-4.5)}
  if(kind==='garage'){bench(5.8,-3.3,0);drum(-6.2,-1);crate(.5,.4,.4,-6.4,-3.4,.3);bucket(-1,-3.5,'GIPS');tripod(-1.2,-1.2,-2,-3.8);tripod(2.2,-3.3,1.2,-2);
    const car=inst('Auto',()=>{const g=new T.Group(),pm=new T.MeshStandardMaterial({color:0x2d4f6e,roughness:.25,metalness:.6});
      const b=mesh(new T.BoxGeometry(1.8,.6,4.2),pm);b.position.y=.55;g.add(b);const c=mesh(new T.BoxGeometry(1.6,.5,2.2),new T.MeshStandardMaterial({color:0x1d2a33,roughness:.1,metalness:.3}));c.position.set(0,1.05,-.2);g.add(c);
      [[-.85,-1.35],[.85,-1.35],[-.85,1.35],[.85,1.35]].forEach(([x,z])=>{const w=mesh(new T.CylinderGeometry(.33,.33,.24,24),M.black);w.rotation.z=Math.PI/2;w.position.set(x,.33,z);g.add(w)});return g});
    car.position.set(4.3,0,.45);car.rotation.y=Math.PI/2;world.add(car);obstacles.push({x0:2.15,x1:6.45,z0:-.5,z1:1.4})}
  if(kind==='hub'){S.hubBoard=null;
    const st=(a,x,z,ry,label,build,hw=1.4,hh=2,hd=1)=>{const g=new T.Group();g.position.set(x,0,z);g.rotation.y=ry;world.add(g);build(g);const h=hitBox(hw,hh,hd,{type:'hub',a},hh/2);h.position.z=hd/2-.1;g.add(h);
      if(label){const sg=signMesh(label,Math.max(1.2,label.length*.09));sg.position.set(0,2.25,0);g.add(sg)}return g};
    S.hubBoard=st('board',0,-3.97,0,'AUFTRAGSTAFEL',g=>{const fr=mesh(new T.BoxGeometry(2.7,1.5,.05),M.wood);fr.position.set(0,1.55,.02);g.add(fr);
      const b=new T.Mesh(new T.PlaneGeometry(2.56,1.36),new T.MeshStandardMaterial({roughness:.3}));b.position.set(0,1.55,.05);g.add(b);S.boardMesh=b},2.6,1.8,.8);
    st('shop',-4.1,-.6,Math.PI/2,'MATERIAL & UPGRADES',g=>{const c=mesh(boxUV(2.2,1,.6),M.wood);c.position.set(0,.5,.5);g.add(c);const kas=mesh(new T.BoxGeometry(.35,.22,.3),M.dark);kas.position.set(.6,1.11,.5);g.add(kas);
      for(let k=0;k<3;k++){const sh=mesh(new T.BoxGeometry(2.2,.04,.4),M.wood);sh.position.set(0,.6+k*.55,-.1);g.add(sh);for(let j=0;j<5;j++){const bx=mesh(new T.BoxGeometry(.3,.25,.3),[M.box,M.card,M.red][(j+k)%3]);bx.position.set(-.85+j*.42,.75+k*.55,-.1);g.add(bx)}}},2.4,2,1.4);
    obstacles.push({x0:-5,x1:-3.2,z0:-1.8,z1:.6});
    st('beer',4.2,-3.2,-.3,'FEIERABENDBIER',g=>{g.add(crateMesh());const c2=crateMesh();c2.position.set(.05,.31,0);c2.rotation.y=.1;g.add(c2);const c3=crateMesh();c3.position.set(-.45,0,.05);g.add(c3)},1.1,1.2,.9);
    obstacles.push({x0:3.6,x1:4.8,z0:-3.7,z1:-2.8});
    st('coffee',4.45,-.6,-Math.PI/2,'KAFFEE',g=>{const t=mesh(boxUV(.8,.9,.55),M.wood);t.position.set(0,.45,.05);g.add(t);const k=inst('Kaffeemaschine',()=>{const q=new T.Group();const b=mesh(new T.BoxGeometry(.25,.36,.3),M.dark);b.position.y=.18;q.add(b);return q});k.position.set(0,.9,.05);g.add(k)},1,1.6,.9);
    st('radio',4.45,2,-Math.PI/2,'KOOP-FUNK',g=>{const t=mesh(boxUV(.8,.9,.55),M.wood);t.position.set(0,.45,.05);g.add(t);const r=inst('Funkgeraet',()=>{const q=new T.Group();const b=mesh(new T.BoxGeometry(.3,.18,.14),M.dark);b.position.y=.09;q.add(b);const an=mesh(new T.CylinderGeometry(.006,.006,.45,6),M.black);an.position.set(.12,.4,0);q.add(an);return q});r.position.set(0,.9,.05);g.add(r)},1,1.6,.9);
    obstacles.push({x0:4.1,x1:5,z0:-1.1,z1:-.1},{x0:4.1,x1:5,z0:1.5,z1:2.5});
    const van=vanMesh();van.position.set(0,0,7.6);world.add(van);
    const vh=hitBox(2.3,2.6,5.3,{type:'hub',a:'van'},1.3);vh.position.set(0,0,7.6);vh.position.y=1.3;world.add(vh);obstacles.push({x0:-1.05,x1:1.05,z0:5.1,z1:10.1});
    const ds=signMesh('→ TRANSPORTER',1.5);ds.position.set(0,3.02,3.95);ds.rotation.y=Math.PI;world.add(ds);
    const pos=new T.Mesh(new T.PlaneGeometry(.7,.95),new T.MeshStandardMaterial({map:labelTex(['MITARBEITER','DES MONATS','','DU','(fast)'],256,350,{size:30,bg:'#fff8e0'}),roughness:.6}));pos.position.set(-4.97,1.7,2.4);pos.rotation.y=Math.PI/2;world.add(pos);
    bench(-1.9,2.6,Math.PI);drum(1.9,2.9);ladder(-4.8,3.4,Math.PI/2);hubDetail(drum);
    [[-2.2,0],[2.2,0],[0,-2.4]].forEach(([x,z])=>{const l=new T.PointLight(0xfff1dc,1.1,9,2);l.position.set(x,2.9,z);world.add(l);const pn=new T.Mesh(new T.PlaneGeometry(1.2,.3),new T.MeshBasicMaterial({color:new T.Color(2.2,2.2,2.1)}));pn.rotation.x=Math.PI/2;pn.position.set(x,3.19,z);world.add(pn)})}
  if(kind==='twofam'){bench(-3,-2,0);drum(4.5,-1.5);crate(.5,.4,.4,5.4,-3.4,.3);bucket(-4.5,2.5,'GIPS');tripod(-5,-3.4,-5,-.5);tripod(3.5,3,0,1)}
  if(kind==='office'){bench(-6,-1.4,0);drum(-8.5,1.5);crate(.6,.5,.5,8.8,-5.2,.2);crate(.6,.5,.5,8.2,-5.3,-.1);obstacles.push({x0:7.8,x1:9.3,z0:-5.8,z1:-4.8});bucket(1.5,5.2,'GIPS');tripod(-3,-5,-1,-3);tripod(6,-4.8,7,-3);ladder(2.5,Z0+.05,Math.PI)}
}

/* Verteiler */
function panelDims(){const rows=LV.panel.rows;return{w:.32,h:rows*.125+.12,rows,rowY:r=>(rows*.125)/2-.0625-r*.125}}
function buildPanel(){const pd=LV.panel,g=new T.Group(),n=NRM[pd.n];g.position.set(...pd.p);g.quaternion.setFromUnitVectors(new V3(0,0,1),n);world.add(g);panelG=g;
  const {w,h,rows,rowY}=panelDims();
  g.add(plate(w,h,.115,.014,M.panelW));
  const inner=mesh(new T.PlaneGeometry(w-.03,h-.03),M.whiteM);inner.position.z=.111;g.add(inner);
  // Abdeckung mit Ausschnitten je Hutschiene (45 mm), Beschriftungsstreifen darüber
  const cs=rrShape(w-.026,h-.026,.006);for(let r=0;r<rows;r++){const y=rowY(r),hw=12*TE/2+.002,hh=.0235,hp=new T.Path();hp.moveTo(-hw,y-hh);hp.lineTo(hw,y-hh);hp.lineTo(hw,y+hh);hp.lineTo(-hw,y+hh);hp.lineTo(-hw,y-hh);cs.holes.push(hp)}
  const cov=mesh(new T.ExtrudeGeometry(cs,{depth:.003,bevelEnabled:false,curveSegments:4}),M.panelW);cov.position.z=.159;g.add(cov);
  for(let r=0;r<rows;r++){const st=mesh(new T.BoxGeometry(12*TE+.004,.014,.0015),M.smoke);st.position.set(0,rowY(r)+.035,.1625);g.add(st)}
  [-1,1].forEach(sx=>[-1,1].forEach(sy=>{const sc=mesh(new T.CylinderGeometry(.0045,.0045,.002,12),M.grey);sc.rotation.x=Math.PI/2;sc.position.set(sx*(w/2-.03),sy*(h/2-.03),.163);g.add(sc)}));
  // Tür: Rahmen weiß, Rauchglas-Sichtfenster, Griff, Planfach
  const door=new T.Group();door.position.set(-w/2,0,.118);door.rotation.y=-1.95;g.add(door);
  const fs=rrShape(w,h,.014),wp=new T.Path(),ww=w/2-.03,wh=h/2-.035;wp.moveTo(-ww,-wh);wp.lineTo(ww,-wh);wp.lineTo(ww,wh);wp.lineTo(-ww,wh);wp.lineTo(-ww,-wh);fs.holes.push(wp);
  const dp=mesh(new T.ExtrudeGeometry(fs,{depth:.014,bevelEnabled:true,bevelThickness:.002,bevelSize:.002,bevelSegments:2,curveSegments:6}),M.panelW);dp.position.x=w/2;door.add(dp);
  const win=new T.Mesh(new T.PlaneGeometry(ww*2,wh*2),M.smoke);win.position.set(w/2,0,.008);door.add(win);
  const hd=mesh(new T.BoxGeometry(.014,.05,.012),M.grey);hd.position.set(w-.016,0,.02);door.add(hd);
  const plan=new T.Mesh(new T.PlaneGeometry(w*.6,h*.45),new T.MeshStandardMaterial({map:labelTex(['Stromlaufplan','Prüfbefund E 8101','───────────','F1  Licht   B10','F2  Steckd. B16'],256,200,{size:19,align:'left',weight:500,bg:'#fbfaf4'}),roughness:.85}));
  plan.position.set(w/2,0,-.001);plan.rotation.y=Math.PI;door.add(plan);
  const sticker=new T.Mesh(new T.PlaneGeometry(.05,.044),new T.MeshStandardMaterial({map:hazTex(),roughness:.5}));sticker.position.set(w/2,h/2-.06,.0165);door.add(sticker);
  for(let r=0;r<rows;r++){const y=rowY(r);const rail=mesh(new T.BoxGeometry(w-.04,.035,.008),M.steel);rail.position.set(0,y,.115);g.add(rail)}
  // N- und PE-Klemmen
  const nb=mesh(new T.BoxGeometry(.16,.014,.016),M.blue||new T.MeshStandardMaterial({color:0x2459c9,roughness:.4}));nb.position.set(-.06,-h/2+.03,.125);g.add(nb);
  const pb=mesh(new T.BoxGeometry(.16,.014,.016),wireMat.gy);pb.position.set(.07,-h/2+.03,.125);g.add(pb);
  for(let k=0;k<3;k++){const x=-.08+k*.05;g.add(Object.assign(mesh(new T.TubeGeometry(new T.LineCurve3(new V3(x,h/2-.01,.03),new V3(x,LV.H-pd.p[1],.03)),4,.008,8),M.cable),{}))}
  const hit=new T.Mesh(new T.BoxGeometry(w,h,.03),M.hit);hit.position.z=.1;hit.userData.it={type:'panel'};g.add(hit);
  S.modsG=new T.Group();g.add(S.modsG);
}
const PRINT={};function modPrint(m){const key=m.k+(m.r||'')+(m.p==='FIB'?'B':'');if(PRINT[key])return PRINT[key];const c=document.createElement('canvas');c.width=256;c.height=64;const x=c.getContext('2d');
  x.fillStyle='#f1efe9';x.fillRect(0,0,256,64);x.fillStyle='#222';x.textBaseline='middle';const big=m.k==='HS'?'0 – I  63A':m.k==='FI'?(m.p==='FIB'?'Typ B 40/0,03':'40A 30mA'):(m.r||'B16');
  x.font='700 30px Arial, sans-serif';x.textAlign='center';x.fillText(big,128,22);x.font='500 15px Arial, sans-serif';x.fillText(m.k==='FI'?'IΔn 0,03A  T = Test':m.k==='HS'?'400V~  3-pol.':'230/400V~   6000   3',128,50);
  x.fillStyle='#c8231b';x.fillRect(6,42,22,16);x.fillStyle='#fff';x.font='700 11px Arial';x.fillText('US',17,50);
  return PRINT[key]=new T.MeshStandardMaterial({map:cTex(c),roughness:.55,polygonOffset:true,polygonOffsetFactor:-1})}
function hazTex(){const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,128,128);x.fillStyle='#f2c200';x.strokeStyle='#111';x.lineWidth=8;
  x.beginPath();x.moveTo(64,10);x.lineTo(120,110);x.lineTo(8,110);x.closePath();x.fill();x.stroke();x.fillStyle='#111';x.beginPath();x.moveTo(72,32);x.lineTo(50,72);x.lineTo(66,72);x.lineTo(56,100);x.lineTo(82,60);x.lineTo(66,60);x.lineTo(76,32);x.fill();return cTex(c)}
function modX(slot,te){return-.1056+slot*TE+te*TE/2}
function buildMods(){const g=S.modsG;while(g.children.length)g.remove(g.children[0]);const {rowY}=panelDims();
  S.mods.forEach((m,i)=>{const te=PARTS[m.p].te,name=m.k==='LS3'?'LS3':m.k==='LS'?'LS':m.k;
    const mg=new T.Group();mg.position.set(modX(m.slot,te),rowY(m.row),.115);g.add(mg);
    mg.add(inst(name,()=>mesh(new T.BoxGeometry(te*TE-.001,.09,.07).translate(0,0,.035),M.white)));
    const lv=inst(name+'_lever',()=>mesh(new T.BoxGeometry(.008,.016,.012),M.black));const base=lv.position.clone();mg.add(lv);
    const ind=inst(name+'_ind',()=>mesh(new T.BoxGeometry(.005,.005,.001),M.red));ind.traverse(o=>{if(o.isMesh)o.material=o.material.clone()});mg.add(ind);
    const lbl=m.k==='HS'?'Haupt':m.k==='FI'?(m.p==='FIB'?'FI Typ B':'FI 30mA'):`${m.r}`+(m.c!=null?` F${m.c+1}`:'');
    const lt=new T.Mesh(new T.PlaneGeometry(te*TE-.001,.011),new T.MeshStandardMaterial({map:labelTex([lbl],128,40,{size:lbl.length>6?17:22}),roughness:.7}));lt.position.set(0,.035,.049);mg.add(lt);
    const pr=new T.Mesh(new T.PlaneGeometry(te*TE-.002,.013),modPrint(m));pr.position.set(0,-.016,.0716);mg.add(pr);
    const h=new T.Mesh(new T.BoxGeometry(Math.max(te*TE,.03),.11,.09),M.hit);h.position.z=.045;h.userData.it={type:'mod',i};mg.add(h);
    if(m.k==='FI'){const tb=new T.Mesh(new T.BoxGeometry(.022,.022,.012),M.hit);tb.position.set(te*TE/2-.012,-.012,.0925);tb.userData.it={type:'fitest',i};mg.add(tb)}
    m.o={g:mg,lv,ind,base};setLever(m)});
  for(let r=0;r<LV.panel.rows;r++){const used=new Array(12).fill(0);S.mods.filter(m=>m.row===r).forEach(m=>{for(let k=0;k<PARTS[m.p].te;k++)used[m.slot+k]=1});
    for(let a=0;a<12;a++){if(used[a])continue;let b=a;while(b+1<12&&!used[b+1])b++;const n=b-a+1,bl=mesh(new T.BoxGeometry(n*TE-.0008,.046,.004),M.panelW,{cast:false});bl.position.set(-.1056+(a+n/2)*TE,rowY(r),.1615);g.add(bl);a=b}}
  interactables=[];world.traverse(o=>{if(o.userData.it)interactables.push(o)})}
function setLever(m){if(!m.o)return;const{lv,ind,base}=m.o;lv.position.copy(base);lv.position.y+=m.on?.006:-.006;lv.rotation.x=m.on?-.28:.28;
  ind.traverse(o=>{if(o.isMesh)o.material.color.set(m.on?0xd02020:0x20a040)})}

/* Dosen / Geräte */
function buildDevice(spec){const d={...spec,stage:LV.service?3:spec.mark?-1:0,map:null,fault:false,verified:false,tested:false,on:false};DV[d.id]=d;if(LV.service)d.map={...DEV[d.kind].ok};
  const g=new T.Group();d.g=g;world.add(g);
  d.fl=d.fl||0;if(d.kind==='lamp'){d.n=new V3(0,-1,0);g.position.set(d.xz[0],fy(d.fl)+LV.H-.001,d.xz[1]);if(!LV.service)d.stage=0}
  else{d.n=NRM[d.n].clone();g.position.set(d.p[0],d.p[1]+fy(d.fl),d.p[2])}
  g.quaternion.setFromUnitVectors(new V3(0,0,1),d.n);
  const big=d.kind==='double'||FIVE.has(d.kind),huge=d.kind==='wallbox'||d.kind==='inverter';
  d.base=new T.Group();g.add(d.base);d.vis=new T.Group();g.add(d.vis);
  if(d.hidden){const tan=new V3(0,1,0).cross(d.n);const st=new T.Mesh(new T.PlaneGeometry(.035,LV.H),new T.MeshBasicMaterial({color:0xff3a20,transparent:true,opacity:.55,depthWrite:false}));
    st.position.copy(g.position).addScaledVector(d.n,.006);st.position.y=fy(d.fl)+LV.H/2;st.quaternion.copy(g.quaternion);S.hidG.add(st);
    const c=new V3((LV.out[0]+LV.out[2])/2,0,(LV.out[1]+LV.out[3])/2).sub(g.position);d.tan=tan.multiplyScalar(tan.dot(c)>=0?1:-1)}
  const hit=new T.Mesh(huge?new T.BoxGeometry(.4,.5,.16):new T.BoxGeometry(big?.24:.17,.17,.1),M.hit);hit.userData.it={type:'dev',id:d.id};hit.userData.fl=d.fl;g.add(hit);
  rebuildBase(d);rebuild(d)}
function rebuildBase(d){const b=d.base;while(b.children.length)b.remove(b.children[0]);
  const offs=d.kind==='double'?[-.0355,.0355]:[0],rad=FIVE.has(d.kind)?.042:.0345;
  if(d.stage===-1){// Bleistift-Markierung
    offs.forEach(x=>{const ring=new T.Mesh(new T.RingGeometry(rad-.0012,rad+.0004,40),M.pencil);ring.position.set(x,0,.001);b.add(ring);
      [0,Math.PI/2].forEach(a=>{const l=new T.Mesh(new T.PlaneGeometry(.06,.0012),M.pencil);l.rotation.z=a;l.position.set(x,0,.001);b.add(l)})});return}
  const pt=new T.Mesh(new T.CircleGeometry(d.kind==='double'?.11:.075,40),M.patch);pt.position.z=.0008;pt.receiveShadow=true;if(d.kind==='double')pt.scale.set(1.25,.75,1);b.add(pt);
  offs.forEach(x=>{const ring=mesh(new T.TorusGeometry(rad,.0035,8,36),M.box);ring.position.set(x,0,.0015);b.add(ring);const h=new T.Mesh(new T.CircleGeometry(rad-.002,32),M.hole);h.position.set(x,0,.0012);b.add(h)})}
function stub(d,stripped){let v=d.vis;if(d.kind==='lamp'){const g=new T.Group();g.scale.setScalar(2.6);d.vis.add(g);v=g}const thick=FIVE.has(d.kind)?.0062:.0048;const pts=[new V3(0,.01,-.01),new V3(0,0,.025),new V3(.01,-.035,.05)];
  v.add(mesh(new T.TubeGeometry(new T.CatmullRomCurve3(stripped?[pts[0],new V3(0,.007,.006),new V3(0,.004,.012)]:pts),12,thick,8),M.cable));
  if(stripped){const ws=DEV[d.kind].w;ws.forEach((w,i)=>{const a=(i-(ws.length-1)/2)*.5;const e=new V3(Math.sin(a)*.045,-.03-Math.cos(a)*.02,.06+i*.004);
    const c=new T.CatmullRomCurve3([new V3(0,.004,.012),new V3(Math.sin(a)*.012,-.004,.035),e]);v.add(mesh(new T.TubeGeometry(c,12,.0017,6),wireMat[w]));
    const tg=c.getTangent(1),tip=mesh(new T.CylinderGeometry(.0011,.0011,.01,6),M.copper);tip.position.copy(e).addScaledVector(tg,.005);tip.quaternion.setFromUnitVectors(new V3(0,1,0),tg);v.add(tip)})}}
function device3D(d){const v=d.vis;
  if(d.kind==='outlet')v.add(inst('Steckdose',()=>plate(.08,.08,.008,.012,M.white)));
  else if(d.kind==='double')v.add(inst('Steckdose2',()=>plate(.151,.08,.008,.012,M.white)));
  else if(d.kind==='stove')v.add(inst('Herddose',()=>mesh(new T.CylinderGeometry(.042,.042,.018,32).rotateX(Math.PI/2).translate(0,0,.009),M.white)));
  else if(d.kind==='wallbox')v.add(inst('Wallbox',()=>{const g=new T.Group();const b=plate(.3,.4,.12,.03,new T.MeshStandardMaterial({color:0x2c3034,roughness:.35,metalness:.3}));g.add(b);
      const f=plate(.24,.3,.01,.02,new T.MeshStandardMaterial({color:0xe9ecee,roughness:.2}));f.position.set(0,.02,.12);g.add(f);
      const led=new T.Mesh(new T.PlaneGeometry(.12,.012),new T.MeshBasicMaterial({color:new T.Color(.2,2.2,.8)}));led.position.set(0,.12,.132);g.add(led);
      const h=mesh(new T.CylinderGeometry(.035,.035,.06,20),M.black);h.rotation.x=Math.PI/2;h.position.set(0,-.12,.15);g.add(h);return g}));
  else if(d.kind==='inverter')v.add(inst('Wechselrichter',()=>{const g=new T.Group();g.add(plate(.42,.52,.15,.02,M.whiteM));
      const s=new T.Mesh(new T.PlaneGeometry(.1,.06),new T.MeshBasicMaterial({color:new T.Color(.3,.9,1.4)}));s.position.set(0,.12,.152);g.add(s);
      for(let k=0;k<6;k++){const r=mesh(new T.BoxGeometry(.36,.012,.02),M.grey);r.position.set(0,-.05-k*.03,.15);g.add(r)}return g}));
  else if(d.kind==='ext')v.add(inst('Aussensteckdose',()=>{const g=new T.Group();g.add(plate(.09,.1,.04,.012,new T.MeshStandardMaterial({color:0x8d9296,roughness:.5})));
      const l=plate(.075,.075,.01,.01,new T.MeshStandardMaterial({color:0xa4a9ad,roughness:.4}));l.position.z=.042;g.add(l);return g}));
  else if(d.kind==='pir'){v.add(inst('Bewegungsmelder',()=>{const g=new T.Group();g.add(plate(.08,.1,.035,.015,M.white));
      const dm=mesh(new T.SphereGeometry(.03,24,12,0,Math.PI*2,0,Math.PI/2),new T.MeshStandardMaterial({color:0xf6f3ea,roughness:.15}));dm.rotation.x=Math.PI/2;dm.position.set(0,-.01,.035);g.add(dm);return g}));
    d.bulb=new T.Mesh(new T.CircleGeometry(.004,10),new T.MeshStandardMaterial({color:0x300,emissive:0xff2010,emissiveIntensity:0}));d.bulb.position.set(.025,.035,.0365);v.add(d.bulb)}
  else if(d.kind==='wlamp'){v.add(inst('Wandleuchte',()=>{const g=new T.Group();const hs=mesh(new T.BoxGeometry(.14,.2,.09),new T.MeshStandardMaterial({color:0x2a2c2e,roughness:.4,metalness:.5}));hs.position.z=.045;g.add(hs);return g}));
    d.bulb=new T.Mesh(new T.PlaneGeometry(.1,.13),new T.MeshStandardMaterial({color:0xfaf2e0,roughness:.3,emissive:0xffcf8a,emissiveIntensity:0}));d.bulb.position.z=.0915;v.add(d.bulb)}
  else if(SWK.has(d.kind)){v.add(inst('Schalterrahmen',()=>plate(.08,.08,.008,.012,M.white)));
    const r=inst('Wippe',()=>mesh(new T.BoxGeometry(.054,.054,.008),M.white));r.position.z=.0;const rg=new T.Group();rg.position.z=.006;rg.add(r);v.add(rg);d.rocker=rg;
    if(d.kind!=='switch'){const ar=new T.Mesh(new T.PlaneGeometry(.012,.006),new T.MeshBasicMaterial({color:0x9a9a9a}));ar.position.set(0,.015,.0105);rg.add(ar);if(d.kind==='kswitch'){const a2=ar.clone();a2.position.y=-.015;rg.add(a2)}}
    updRocker(d)}
  else if(d.kind==='lamp'){
    if(d.style==='led'){const fr=mesh(new T.BoxGeometry(.62,.62,.03),M.white);fr.position.z=.015;v.add(fr);
      d.bulb=new T.Mesh(new T.PlaneGeometry(.58,.58),new T.MeshStandardMaterial({color:0xf4f6f8,roughness:.4,emissive:0xf2f6ff,emissiveIntensity:0}));d.bulb.position.z=.031;v.add(d.bulb)}
    else{const can=mesh(new T.CylinderGeometry(.07,.062,.035,40),M.white);can.rotation.x=Math.PI/2;can.position.z=.0175;v.add(can);
      const cord=mesh(new T.CylinderGeometry(.0035,.0035,.5,8),new T.MeshStandardMaterial({color:0x2b2b2b,roughness:.9}));cord.rotation.x=Math.PI/2;cord.position.z=.28;v.add(cord);
      const sock=mesh(new T.CylinderGeometry(.02,.022,.06,20),new T.MeshStandardMaterial({color:0xb08a4a,roughness:.3,metalness:.8}));sock.rotation.x=Math.PI/2;sock.position.z=.55;v.add(sock);
      const prof=[];for(let k=0;k<=18;k++){const t=k/18;prof.push(new T.Vector2(.026+Math.pow(t,1.8)*.17+(t>.92?(t-.92)*.25:0),-t*.15))}
      const lg=new T.LatheGeometry(prof,48),out=mesh(lg,new T.MeshStandardMaterial({color:0x2f5a55,roughness:.3,metalness:.15}));out.rotation.x=-Math.PI/2;out.position.z=.55;v.add(out);
      const inn=mesh(lg,new T.MeshStandardMaterial({color:0xf4f1ea,roughness:.5,side:T.BackSide}));inn.rotation.x=-Math.PI/2;inn.position.z=.55;inn.scale.setScalar(.985);v.add(inn);
      const rim=mesh(new T.TorusGeometry(.198,.004,8,48),new T.MeshStandardMaterial({color:0xb08a4a,roughness:.3,metalness:.8}));rim.position.z=.70;v.add(rim);
      d.bulb=new T.Mesh(new T.SphereGeometry(.04,24,16),new T.MeshStandardMaterial({color:0xfff7e8,roughness:.2,emissive:0xffc985,emissiveIntensity:0}));d.bulb.scale.set(1,1,1.25);d.bulb.position.z=.64;v.add(d.bulb)}}
}
function updRocker(d){if(d.rocker)d.rocker.rotation.x=d.on?-.07:.07}
function rebuild(d){while(d.vis.children.length)d.vis.remove(d.vis.children[0]);d.bulb=null;d.rocker=null;
  if(d.kind==='lamp'&&d.stage<3){const r=mesh(new T.CylinderGeometry(.075,.075,.006,32),M.white);r.rotation.x=Math.PI/2;r.position.z=.003;d.vis.add(r);
    const h=new T.Mesh(new T.CircleGeometry(.045,28),new T.MeshStandardMaterial({color:0x2a2a2a,roughness:1}));h.position.z=.0065;d.vis.add(h)}
  if(d.stage===1)stub(d,false);else if(d.stage===2)stub(d,true);else if(d.stage===3)device3D(d)}

/* Kabelwege: Wand hoch → Decke (L-förmig) → Wand runter */
function anchor(d){if(d.kind==='lamp')return new V3(d.xz[0],fy(d.fl)+LV.H-.012,d.xz[1]);return d.g.position.clone().addScaledVector(d.n,.012).add(new V3(0,.04,0))}
function route(d,k,pf){const o=.012,lat=(k%5)*.018;let s,pts=[],sFl,sn;
  if(d.src==='panel'){const pd=LV.panel,n=NRM[pd.n],{h}=panelDims();s=new V3(...pd.p).addScaledVector(n,.03);s.y+=h/2+.01;sFl=0;sn=n;
    const side=new V3(1,0,0).applyQuaternion(panelG.quaternion);s.addScaledVector(side,.06+lat)}
  else{const q=DV[d.src];s=anchor(q);sFl=q.fl;sn=q.kind==='lamp'?new V3():q.n}
  const Hs=fy(sFl)+LV.H-o,He=fy(d.fl)+LV.H-o;
  pts.push(s.clone());if(s.y<Hs-.01)pts.push(new V3(s.x,Hs,s.z));
  const e=anchor(d),top=new V3(e.x,He,e.z);
  const cs=new V3(s.x,Hs,s.z).addScaledVector(sn,.06);pts.push(cs);let q=cs;
  if(sFl!==d.fl){const r=LV.riser;pts.push(new V3(r[0],Hs,cs.z));pts.push(new V3(r[0],Hs,r[1]));pts.push(new V3(r[0],He,r[1]));q=new V3(r[0],He,r[1])}
  const ce=top.clone();if(d.kind!=='lamp')ce.addScaledVector(d.n,.06);
  if(!pf)pts.push(new V3(ce.x,He,q.z));pts.push(ce);
  if(d.kind!=='lamp'){pts.push(top);pts.push(e)}
  const out=[pts[0]];for(const p of pts.slice(1))if(p.distanceTo(out[out.length-1])>.004)out.push(p);return out}
function rounded(pts,r=.05){const cp=new T.CurvePath();let prev=pts[0];
  for(let i=1;i<pts.length;i++){const p=pts[i];if(i<pts.length-1){const a=p.clone().sub(prev),c=pts[i+1].clone().sub(p);const rr=Math.min(r,a.length()/2,c.length()/2);
      const p1=p.clone().sub(a.normalize().multiplyScalar(rr)),p2=p.clone().add(c.normalize().multiplyScalar(rr));
      if(p1.distanceTo(prev)>1e-4)cp.add(new T.LineCurve3(prev.clone(),p1));cp.add(new T.QuadraticBezierCurve3(p1,p.clone(),p2));prev=p2}
    else cp.add(new T.LineCurve3(prev.clone(),p.clone()))}return cp}
const anims=[];let cableCount=0;
const PRICE=d=>FIVE.has(d.kind)?2.2:d.kind==='kswitch'?1.4:.9;
function layCable(d,instant){const k=cableCount++,pf=instant?instant==='pf':!!S.pf,path=rounded(route(d,k,pf));const len=path.getLength(),seg=Math.ceil(len*40),thick=FIVE.has(d.kind)?.0062:.0048;
  const geo=scaleUV(new T.TubeGeometry(path,seg,thick,10,false),len/.5,1);const m=mesh(geo,FIVE.has(d.kind)?M.cable5:M.cable);world.add(m);const total=geo.index.count;geo.setDrawRange(0,0);
  const sp=path.getPointAt(0),ep=path.getPointAt(1),sN=d.src==='panel'?NRM[LV.panel.n]:(DV[d.src]&&DV[d.src].kind!=='lamp'?DV[d.src].n:null);
  const clips=[];for(let s=.15;s<len-.1;s+=.3){const u=s/len,p=path.getPointAt(u),tg=path.getTangentAt(u).normalize();let up;
    if(Math.abs(tg.y)<.7)up=new V3(0,-1,0);else{const de=Math.hypot(p.x-ep.x,p.z-ep.z),ds=Math.hypot(p.x-sp.x,p.z-sp.z);up=((ds<de&&sN)?sN:(d.n&&d.kind!=='lamp'?d.n:sN||new V3(1,0,0))).clone()}
    const X=new V3().crossVectors(up,tg).normalize(),Y=new V3().crossVectors(tg,X).normalize();const c=mesh(CLIPG,M.white,{cast:false});
    c.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(X,Y,tg));c.position.copy(p);c.visible=false;world.add(c);clips.push([u,c])}
  d.cab={m,clips};const type=FIVE.has(d.kind)?'5×2,5':d.kind==='kswitch'?'5×1,5':'3×1,5';
  if(instant){geo.setDrawRange(0,total);clips.forEach(([,c])=>c.visible=true);return}
  const cost=Math.round(len*PRICE(d));let save=0;if(pf){save=Math.max(1,Math.round((rounded(route(d,k,false)).getLength()-len)*PRICE(d))+4);d.pfC=1;S.pfusch.push({k:'cable',save,l:`${d.label}: Kabel quer über die Decke`})}
  S.money-=cost;S.parts+=cost;S.busy=true;sfx.cable();
  anims.push({t:0,dur:clamp(len*.22,.8,3)*(UP('reel')?.5:1)*(pf?.6:1),f(k){geo.setDrawRange(0,Math.floor(total*k/48)*48);clips.forEach(([u,c])=>c.visible=u<k);
    if(k>=1){d.stage=1;rebuild(d);S.busy=false;sfx.ok();burst('dust',d.g.getWorldPosition(new V3()),{n:14,dir:d.n,spd:.5,col:0xcfc9bd,life:1,grav:-2,r:.05});S.cableM+=len;toast(pf?`😈 Quer über die Decke gepfuscht: ${fmt(len)} m, −${cost} € (gespart ~${save} €). Hoffentlich schaut der Prüfer nicht nach oben.`:`Kabel verlegt: ${fmt(len)} m NYM-J ${type} · Material −${cost} €`,pf?'':'good');refresh()}}})}
function drillBox(d){S.busy=true;sfx.drill(UP('drill')?.7:1.4);buzz([60,30,60,30,60]);shake=.5;
  const wp=d.g.getWorldPosition(new V3()).addScaledVector(d.n,.02);
  anims.push({t:0,dur:UP('drill')?.7:1.4,f(k,dt){if(k<1){burst('dust',wp,{n:4,dir:d.n,spd:1.3,spread:.9,col:0xd9d3c6,vary:.12,life:1.1,grav:-6,drag:2});if(Math.random()<.25)burst('dust',wp,{n:2,dir:d.n,spd:.25,col:0xe8e4dc,life:2.2,grav:.15,drag:1.5,r:.05})}
    if(k>=1){burst('dust',wp,{n:30,dir:d.n,spd:.5,col:0xe6e1d6,vary:.08,life:1.8,grav:-.4,drag:2.5,r:.06});d.stage=0;rebuildBase(d);S.busy=false;toast('Dose gesetzt und eingegipst ✓','good');refresh()}}})}

/* ================= Werkzeuge in der Hand ================= */
const VM={};
function buildVM(){for(const k in VM)cam.remove(VM[k]);
  const HP={cable:[[.03,-.07,0],[0,0,0]],strip:[[0,-.05,0],[0,0,0]],driver:[[0,-.04,0],[0,0,0]],tester:[[0,-.05,0],[0,0,0]],meter:[[.03,-.06,.01],[0,0,0]],drill:[[0,-.06,0],[0,0,0]],finder:[[0,-.05,0],[0,0,0]]};
  const mk=(id,name,pos,rot,fb)=>{const g=new T.Group();g.position.set(...pos);g.rotation.set(...rot);const m=inst(name,fb);m.traverse(o=>{if(o.isMesh)o.castShadow=false});g.add(m);
    if(A.Hand&&HP[id]){const h=inst('Hand');h.position.set(...HP[id][0]);h.rotation.set(...HP[id][1]);h.traverse(o=>{if(o.isMesh)o.castShadow=false});g.add(h);g.userData.hand=h}g.visible=false;g.userData.base=new V3(...pos);cam.add(g);VM[id]=g;return m};
  mk('cable','W_Kabel',[.2,-.165,-.42],[.3,.6,0],()=>mesh(new T.TorusGeometry(.06,.02,10,24),M.cable));
  mk('strip','W_Zange',[.2,-.19,-.42],[.5,-.3,.4],()=>mesh(new T.BoxGeometry(.03,.15,.02),M.red));
  mk('driver','W_Schrauber',[.2,-.2,-.4],[-1.1,0,.35],()=>mesh(new T.CylinderGeometry(.015,.015,.15),M.yellow));
  const t=mk('tester','W_Pruefer',[.19,-.19,-.4],[-.8,-.2,.25],()=>mesh(new T.BoxGeometry(.035,.15,.024),M.yellow));
  const scr=new T.Mesh(new T.PlaneGeometry(.022,.03),new T.MeshBasicMaterial({color:0x1a2a20}));scr.position.set(0,.03,.0135);t.parent.add(scr);VM.tester.screen=scr;
  mk('meter','W_Messgeraet',[.2,-.2,-.42],[-.6,-.25,.15],()=>mesh(new T.BoxGeometry(.08,.155,.035),M.yellow));
  mk('drill','W_Bohrer',[.22,-.195,-.38],[0,Math.PI+.15,0],()=>mesh(new T.BoxGeometry(.06,.06,.2),M.yellow));
  const lcd=(txt,w,h,fg='#1b2420',bg='#a9bfa8',size=34)=>{const c=document.createElement('canvas');c.width=256;c.height=Math.round(256*h/w);const x=c.getContext('2d');x.fillStyle=bg;x.fillRect(0,0,c.width,c.height);x.fillStyle=fg;x.font=`700 ${size}px "Courier New",monospace`;x.textAlign='center';x.textBaseline='middle';
    txt.split('|').forEach((l,i,a)=>x.fillText(l,c.width/2,c.height*(i+1)/(a.length+1)));return new T.MeshBasicMaterial({map:cTex(c),toneMapped:false})};
  if(A.W_Messgeraet&&VM.meter){const d=new T.Mesh(new T.PlaneGeometry(.052,.026),lcd('0,27 Ω|RCD 30mA  ✓',52,26,'#1b2420','#a9bfa8',40));d.position.set(0,.043,.0228);VM.meter.children[0].add(d)}
  if(A.W_Bohrer&&VM.drill){const l=new T.Mesh(new T.PlaneGeometry(.085,.018),lcd('VOLTA  SDS 18V',85,18,'#f2f0ea','#0e5f67',44));l.position.set(.0322,0,.02);l.rotation.y=Math.PI/2;VM.drill.children[0].add(l)}
  if(VM.cable)VM.cable.traverse(o=>{if(o.isMesh)o.material=M.cable});
  const f=mk('finder','W_Sucher',[.19,-.19,-.4],[-.75,-.2,.2],()=>{const g=new T.Group();g.add(plate(.065,.14,.028,.015,M.yellow));const s=new T.Mesh(new T.PlaneGeometry(.04,.03),new T.MeshBasicMaterial({color:0x1a2a20}));s.position.set(0,.03,.03);g.add(s);return g})}

/* ================= Audio ================= */
let AC;const ac=()=>{if(!AC){try{AC=new(window.AudioContext||window.webkitAudioContext)()}catch(e){}}if(AC&&AC.state==='suspended')AC.resume().catch(()=>{});return AC};
let MG=null,WET=null,AMB=null;
/* Raumhall: leere Rohbau-Räume hallen – Impulsantwort aus abklingendem Rauschen mit frühen Reflexionen */
function dest(a){if(!MG){MG=a.createGain();MG.gain.value=prog.mute?0:1;const out=a.createGain();MG.connect(out);out.connect(a.destination);
    try{const n=Math.floor(a.sampleRate*1.3),ir=a.createBuffer(2,n,a.sampleRate);for(let ch=0;ch<2;ch++){const d=ir.getChannelData(ch);for(let i=0;i<n;i++){const t=i/a.sampleRate;d[i]=(Math.random()*2-1)*Math.pow(1-i/n,3.2)*(t<.004?0:1)}
        [.011,.017,.023,.031].forEach((t,k)=>{const j=Math.floor((t+ch*.003)*a.sampleRate);d[j]+=.6/(k+1)})}
      const cv=a.createConvolver();cv.buffer=ir;const lp=a.createBiquadFilter();lp.type='lowpass';lp.frequency.value=4200;WET=a.createGain();WET.gain.value=.22;MG.connect(lp);lp.connect(cv);cv.connect(WET);WET.connect(out)}catch(e){}
    // Raumton: ganz leises, tiefes Rauschen (Lüftung, Straße in der Ferne)
    try{const n=a.sampleRate*4,b=a.createBuffer(1,n,a.sampleRate),d=b.getChannelData(0);let l=0;for(let i=0;i<n;i++){l=(l+.02*(Math.random()*2-1))/1.02;d[i]=l*3.2}
      const src=a.createBufferSource();src.buffer=b;src.loop=true;const f=a.createBiquadFilter();f.type='lowpass';f.frequency.value=260;AMB=a.createGain();AMB.gain.value=.05;src.connect(f);f.connect(AMB);AMB.connect(MG);src.start()}catch(e){}}
  return MG}
function room(wet,amb){if(!WET||!AC)return;WET.gain.setTargetAtTime(wet,AC.currentTime,.3);AMB&&AMB.gain.setTargetAtTime(amb,AC.currentTime,.5)}
/* gefiltertes Rauschen mit Hüllkurve – Grundbaustein für realistischere Geräusche */
function nzE(d,v,type,f,q=1,att=.002,delay=0){const a=ac();if(!a)return;const n=Math.max(1,Math.floor(a.sampleRate*d)),buf=a.createBuffer(1,n,a.sampleRate),c=buf.getChannelData(0);for(let i=0;i<n;i++)c[i]=Math.random()*2-1;
  const t=a.currentTime+delay,s=a.createBufferSource();s.buffer=buf;const fl=a.createBiquadFilter();fl.type=type;fl.frequency.value=f;fl.Q.value=q;const g=a.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+att);g.gain.exponentialRampToValueAtTime(.0005,t+d);
  s.connect(fl);fl.connect(g);g.connect(dest(a));s.start(t);return{s,g}}
function tone(f,d,type='sine',v=.12,delay=0){const a=ac();if(!a)return;const t=a.currentTime+delay,o=a.createOscillator(),g=a.createGain();o.type=type;o.frequency.setValueAtTime(f,t);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.0008,t+d);o.connect(g);g.connect(dest(a));o.start(t);o.stop(t+d+.02)}
function nz(d,v=.3,f=2500,q=1){const a=ac();if(!a)return;const n=Math.floor(a.sampleRate*d),buf=a.createBuffer(1,n,a.sampleRate),c=buf.getChannelData(0);for(let i=0;i<n;i++)c[i]=(Math.random()*2-1)*(1-i/n);
  const s=a.createBufferSource();s.buffer=buf;const bp=a.createBiquadFilter();bp.type='bandpass';bp.frequency.value=f;bp.Q.value=q;const g=a.createGain();g.gain.value=v;s.connect(bp);bp.connect(g);g.connect(dest(a));s.start()}
let ENG=null;function engine(v){const a=AC;if(!a)return;if(!v){if(ENG){ENG.g.gain.setTargetAtTime(0,a.currentTime,.15);const e=ENG;setTimeout(()=>{try{e.o.stop();e.o2.stop()}catch(_){}},600);ENG=null}return}
  if(!ENG){const o=a.createOscillator(),o2=a.createOscillator(),f=a.createBiquadFilter(),g=a.createGain();o.type='sawtooth';o2.type='square';f.type='lowpass';f.frequency.value=380;g.gain.value=0;o.connect(f);o2.connect(f);f.connect(g);g.connect(dest(a));o.start();o2.start();ENG={o,o2,g}}
  const t=a.currentTime,f0=38+v*3.2;ENG.o.frequency.setTargetAtTime(f0,t,.1);ENG.o2.frequency.setTargetAtTime(f0*.5+1.3,t,.1);ENG.g.gain.setTargetAtTime(.035,t,.2)}
const sfx={whoosh(){nz(.35,.25,1800,.8)},crash(){nz(.5,.8,700,.5);tone(60,.4,'square',.2)},beer(){nz(.25,.5,6000,1.5);for(let i=0;i<4;i++)tone(300+i*30,.08,'sine',.08,.3+i*.15)},munch(){for(let i=0;i<4;i++)setTimeout(()=>nz(.08,.4,1400,2),i*140)},horn(){tone(400,.35,'square',.08);tone(500,.35,'square',.06)},
  click(){nzE(.012,.7,'highpass',4500,.7);nzE(.03,.35,'bandpass',2100,6,.001,.004);tone(140,.05,'sine',.12,.002);nzE(.018,.4,'highpass',3800,.7,.001,.045)},step(){const k=Math.random();nzE(.09,.32+k*.1,'lowpass',520+k*260,.8,.004);nzE(.03,.08,'highpass',3000,.5,.001,.01)},cable(){for(let i=0;i<9;i++)nzE(.07+Math.random()*.05,.09+Math.random()*.06,'bandpass',900+Math.random()*1400,1.2,.01,i*.1);tone(95,.12,'sine',.05,.85)},cut(){nz(.06,.5,5000,3)},screw(){for(let i=0;i<4;i++)tone(900+i*40,.03,'square',.03,i*.07)},
  ok(){tone(660,.12,'sine',.1);tone(990,.18,'sine',.1,.1)},bad(){tone(180,.25,'sawtooth',.08)},zap(){nzE(.04,1,'highpass',1500,.5);tone(50,.55,'sawtooth',.22);tone(100,.45,'square',.09);for(let i=0;i<16;i++)nzE(.012+Math.random()*.02,.4+Math.random()*.5,'bandpass',2000+Math.random()*4000,2,.001,.03+Math.random()*.5)},
  win(){[523,659,784,1046].forEach((f,i)=>tone(f,.25,'triangle',.1,i*.11))},beep(){tone(2200,.06,'square',.05)},
  drill(dur=1.4){const a=ac();if(!a)return;const t=a.currentTime,o=a.createOscillator(),o2=a.createOscillator(),lp=a.createBiquadFilter(),g=a.createGain(),am=a.createGain(),lfo=a.createOscillator(),lg=a.createGain();
    o.type='sawtooth';o2.type='square';o.frequency.setValueAtTime(90,t);o.frequency.exponentialRampToValueAtTime(210,t+.25);o.frequency.setValueAtTime(210,t+dur-.15);o.frequency.exponentialRampToValueAtTime(70,t+dur);o2.frequency.value=420;
    lp.type='lowpass';lp.frequency.value=1600;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.06,t+.12);g.gain.setValueAtTime(.06,t+dur-.15);g.gain.linearRampToValueAtTime(0,t+dur);
    lfo.frequency.value=46;lg.gain.value=.5;am.gain.value=.55;lfo.connect(lg);lg.connect(am.gain);o.connect(lp);o2.connect(lp);lp.connect(am);am.connect(g);g.connect(dest(a));
    const n=Math.floor(a.sampleRate*dur),b=a.createBuffer(1,n,a.sampleRate),c=b.getChannelData(0);for(let i=0;i<n;i++)c[i]=(Math.random()*2-1)*(.55+.45*Math.sin(i/a.sampleRate*46*6.283))*Math.min(1,i/(a.sampleRate*.15),(n-i)/(a.sampleRate*.12));
    const ns=a.createBufferSource();ns.buffer=b;const bp=a.createBiquadFilter();bp.type='bandpass';bp.frequency.value=1700;bp.Q.value=.7;const ng=a.createGain();ng.gain.value=.5;ns.connect(bp);bp.connect(ng);ng.connect(dest(a));
    [o,o2,lfo].forEach(x=>{x.start(t);x.stop(t+dur+.05)});ns.start(t);for(let k=0;k<6;k++)nzE(.05,.15,'lowpass',400,1,.002,dur*.3+Math.random()*dur*.6)}};
const buzz=ms=>{try{navigator.vibrate&&navigator.vibrate(ms)}catch(e){}};

/* ================= UI ================= */
const TOOLS=[
 {id:'hand',n:'Hand',i:'<path d="M8 13V6a1.5 1.5 0 013 0v5M11 11V4.5a1.5 1.5 0 013 0V11M14 11V5.5a1.5 1.5 0 013 0V12M17 12V8.5a1.5 1.5 0 013 0V15a7 7 0 01-7 7h-1a6 6 0 01-5-2.7L4 15a1.5 1.5 0 012.5-1.7L8 15"/>'},
 {id:'ladder',n:'Leiter',i:'<path d="M7 22L10.5 2M17 22L13.5 2M8.4 14h7.2M9.4 8h5.2M7.6 19h8.8"/>'},
 {id:'finder',n:'Sucher',i:'<rect x="6" y="2" width="12" height="20" rx="3"/><rect x="8.5" y="5" width="7" height="4.5"/><path d="M9 16.5a3 3 0 016 0M7.6 14a6 6 0 018.8 0"/>'},
 {id:'drill',n:'Bohrer',i:'<path d="M3 8h12v6H9l-1 7H5l1-7H3zM15 10h3M18 9v3M18 10.5h4"/>'},
 {id:'cable',n:'Kabel',i:'<circle cx="11" cy="12" r="8"/><circle cx="11" cy="12" r="3"/><path d="M19 12h4"/>'},
 {id:'strip',n:'Zange',i:'<path d="M9 2l3 9 3-9M12 11l-5 11M12 11l5 11"/>'},
 {id:'driver',n:'Schrauber',i:'<path d="M15 3l6 6-4 4-6-6zM11 7l-7 7 3 3 7-7M5 16l-3 3"/>'},
 {id:'tester',n:'Prüfer',i:'<rect x="7" y="2" width="10" height="15" rx="2"/><path d="M12 17v5M9.5 6h5M13 9l-2 3h3l-2 3"/>'},
 {id:'meter',n:'Messgerät',i:'<rect x="5" y="2" width="14" height="20" rx="2"/><rect x="8" y="5" width="8" height="4"/><circle cx="12" cy="15" r="3"/><path d="M12 15l2-2"/>'},
];
$('#tools').innerHTML=TOOLS.map(t=>`<button data-t="${t.id}" aria-label="${t.n}"><svg viewBox="0 0 24 24">${t.i}</svg><small>${t.n}</small></button>`).join('');
$('#job').addEventListener('click',()=>$('#job').classList.toggle('open'));
$('#tools').addEventListener('click',e=>{const b=e.target.closest('button');if(b)setTool(b.dataset.t)});
function setTool(id){S.tool=id;document.querySelectorAll('#tools button').forEach(b=>b.classList.toggle('on',b.dataset.t===id));for(const k in VM)VM[k].visible=k===id;if(S.hidG)S.hidG.visible=id==='finder';sfx.beep();const t=TOOLS.find(t=>t.id===id),tn=$('#toolName');if(t&&tn){tn.textContent=t.n;tn.classList.add('show');clearTimeout(setTool.tm);setTool.tm=setTimeout(()=>tn.classList.remove('show'),1400)}}
let toastT;function toast(msg,cls=''){const t=$('#toast');t.textContent=msg;t.className='show '+cls;clearTimeout(toastT);toastT=setTimeout(()=>t.className=cls,3200)}
const money=()=>{const v=Math.round(S.money);if(shownMoney!==null&&v!==shownMoney&&MODE!=='title'&&Math.abs(v-shownMoney)<100000)moneyPop(v-shownMoney);shownMoney=v;$('#money').textContent=`${v} €`};
const cTex=c=>{const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;return t};
/* ================= Juice: Partikel, Geld-Popups, Rang ================= */
const FXP=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d');const g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.4,'rgba(255,255,255,.75)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,64,64);return new T.CanvasTexture(c)})();
function mkPool(n,size,add){const pos=new Float32Array(n*3).fill(-999),col=new Float32Array(n*3),g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(pos,3));g.setAttribute('color',new T.BufferAttribute(col,3));
  const m=new T.PointsMaterial({size,map:FXP,vertexColors:true,transparent:true,depthWrite:false,blending:add?T.AdditiveBlending:T.NormalBlending,toneMapped:!add});
  const pts=new T.Points(g,m);pts.frustumCulled=false;pts.renderOrder=5;scene.add(pts);return{n,pos,col,g,pts,v:new Float32Array(n*3),life:new Float32Array(n),max:new Float32Array(n),grav:new Float32Array(n),drag:new Float32Array(n),floor:new Float32Array(n),base:new Float32Array(n*3),i:0}}
const PFX={dust:mkPool(500,.05,false),spark:mkPool(400,.045,true),conf:mkPool(300,.085,false)};
function burst(pool,p,o={}){const P_=PFX[pool],n=o.n||20,c=new T.Color();for(let k=0;k<n;k++){const i=P_.i=(P_.i+1)%P_.n,s=(o.spd||1)*(.4+Math.random()*.8);
    const d=o.dir?o.dir.clone().multiplyScalar(s).add(new V3((Math.random()-.5),(Math.random()-.5),(Math.random()-.5)).multiplyScalar((o.spread??.8)*s)):new V3(Math.random()-.5,Math.random()*.8+(o.up||0),Math.random()-.5).normalize().multiplyScalar(s);
    P_.pos.set([p.x+(Math.random()-.5)*(o.r||0),p.y+(Math.random()-.5)*(o.r||0),p.z+(Math.random()-.5)*(o.r||0)],i*3);P_.v.set([d.x,d.y,d.z],i*3);
    c.set(Array.isArray(o.col)?o.col[Math.floor(Math.random()*o.col.length)]:(o.col??0xffffff));if(o.vary)c.offsetHSL(0,0,(Math.random()-.5)*o.vary);P_.base.set([c.r,c.g,c.b],i*3);P_.col.set([c.r,c.g,c.b],i*3);
    P_.max[i]=P_.life[i]=(o.life||1)*(.6+Math.random()*.6);P_.grav[i]=o.grav??-9.8;P_.drag[i]=o.drag??1.5;P_.floor[i]=o.floor??(MODE==='level'&&LV&&LV.floors&&p.y>LV.H?fy(1):0)+.01}}
function fxStep(dt){for(const k in PFX){const q=PFX[k];let any=false;for(let i=0;i<q.n;i++){if(q.life[i]<=0)continue;any=true;q.life[i]-=dt;const j=i*3;
      if(q.life[i]<=0){q.pos[j+1]=-999;continue}const dr=Math.max(0,1-q.drag[i]*dt);q.v[j]*=dr;q.v[j+2]*=dr;q.v[j+1]=q.v[j+1]*dr+q.grav[i]*dt;
      q.pos[j]+=q.v[j]*dt;q.pos[j+1]+=q.v[j+1]*dt;q.pos[j+2]+=q.v[j+2]*dt;if(k!=='spark'&&q.pos[j+1]<q.floor[i]&&q.pos[j+1]>q.floor[i]-1){q.pos[j+1]=q.floor[i];q.v[j+1]*=-.25;q.v[j]*=.6;q.v[j+2]*=.6}
      if(k==='conf'){q.v[j]+=Math.sin(clock*7+i)*dt*2;q.v[j+2]+=Math.cos(clock*6+i)*dt*2}
      const f=k==='spark'?Math.min(1,q.life[i]/q.max[i]*1.6):Math.min(1,q.life[i]/q.max[i]*3);q.col[j]=q.base[j]*f;q.col[j+1]=q.base[j+1]*f;q.col[j+2]=q.base[j+2]*f}
    if(any||q.dirty){q.g.attributes.position.needsUpdate=true;q.g.attributes.color.needsUpdate=true;q.dirty=any}}}
const camFwd=(d=.6)=>cam.getWorldPosition(new V3()).add(cam.getWorldDirection(new V3()).multiplyScalar(d));
function confetti(n=140){const p=camFwd(.9);p.y+=.35;burst('conf',p,{n,col:[0xffc400,0xff4b3e,0x2f8cff,0x3ecf5a,0xffffff,0xff7ad9],spd:2.2,up:.5,grav:-1.6,drag:2.4,life:3,r:.9})}
/* Geld-Popups: jede Kontoänderung fliegt sichtbar */
let shownMoney=null;
function moneyPop(d){const el=document.createElement('div');el.className='mpop '+(d>0?'plus':'minus');el.textContent=(d>0?'+':'−')+Math.abs(d)+' €';
  const r=$('#money').getBoundingClientRect();el.style.left=(r.left+r.width/2)+'px';el.style.top=(r.bottom+4)+'px';document.body.appendChild(el);setTimeout(()=>el.remove(),1400);
  const m=$('#money');m.classList.remove('bump','dip');void m.offsetWidth;m.classList.add(d>0?'bump':'dip')}
/* Rang: Sterne ergeben eine Karriere */
const RANKS=[[0,'Lehrling',1],[3,'Geselle',1.05],[8,'Partieführer',1.1],[13,'Meister',1.15],[18,'Chef vom Ganzen',1.2]];
const starSum=()=>Object.values(prog.stars||{}).reduce((a,b)=>a+b,0);
const rank=(s=starSum())=>{let r=RANKS[0];for(const q of RANKS)if(s>=q[0])r=q;return r};

const fmt=(n,d=1)=>n.toFixed(d).replace('.',',');
const fmtT=t=>`${Math.floor(t/60)}:${String(Math.floor(t%60)).padStart(2,'0')}`;
const starStr=n=>'★'.repeat(n)+'☆'.repeat(3-n);

/* ================= Logik ================= */
const job=()=>LV.service?null:LV.jobs[S.job];
const tk=()=>LV.service?LV.tickets[S.tk]:null;
function hsMod(){return S.mods.find(m=>m.k==='HS')}
function ordered(){return S.mods.slice().sort((a,b)=>a.row-b.row||a.slot-b.slot)}
function fiOf(m){let fi=null;for(const x of ordered()){if(x===m)return fi;if(x.k==='FI')fi=x}return null}
function lsOf(c){return S.mods.find(m=>(m.k==='LS'||m.k==='LS3')&&m.c===c)}
function circLive(c){const ls=lsOf(c);if(!ls||!ls.on)return false;const hs=hsMod();if(hs&&!hs.on)return false;const fi=fiOf(ls);return!!(fi&&fi.on)}
function chainCabled(d){let x=d;while(x){if(x.stage<1)return false;if(x.src==='panel')return true;x=DV[x.src]}return false}
function chainMounted(d){let x=d;while(x){if(x.stage<3||x.fault)return false;if(x.src==='panel')return true;x=DV[x.src]}return false}
function fed(d){let x=DV[d.src];while(x){if(x.loose)return false;x=DV[x.src]}return true}
function devLive(d){return S.built&&circLive(d.c)&&chainCabled(d)&&fed(d)}
function evalDev(d){const D=DEV[d.kind],m=d.map||{};if(D.t.includes('PE')&&m.gy!=='PE')return'fault';
  if(FIVE.has(d.kind))return m.bl!=='N'?'fault':'ok';if(d.kind==='wswitch')return m.br==='P'?'ok':'bad';if(d.kind==='switch')return'ok';
  if(d.kind==='kswitch')return[m.sw,m.gr].sort().join()==='1,2'&&[m.sw2,m.gr2].sort().join()==='3,4'?'ok':'bad';
  if(d.kind==='pir')return m.br==='L'&&m.bl==='N'&&m.sw==='↑'?'ok':'bad';
  return D.w.every(w=>m[w]===D.ok[w])?'ok':'swap'}
function badMsg(b){return b.kind==='kswitch'?`Licht reagiert nicht: ${b.label} – kommende Korrespondierende auf 1/2, abgehende auf 3/4.`:b.kind==='pir'?`${b.label} schaltet nicht: Braun auf L, Blau auf N, Schwarz auf ↑ (Ausgang zur Leuchte).`:`Licht reagiert nicht: ${b.label} – Braun gehört auf P (Wurzel).`}
function faultMsg(d){if(FIVE.has(d.kind)&&d.map.bl!=='N')return`${d.label} falsch angeklemmt: Neutralleiter auf einer Phase – 400 V am Gehäuse. Du hast es berührt.`;
  return`${d.label} falsch angeklemmt: Der Schutzleiter liegt nicht auf PE. Beim Einschalten stand das Gehäuse unter Spannung – du hattest die Hand dran.`}
function lampsOn(j){if(!circLive(j.i))return false;const sws=j.sw.map(id=>DV[id]);if(sws.some(s=>s.stage<3||s.fault||evalDev(s)==='bad'||!chainMounted(s)||!fed(s)))return false;
  if(j.type==='wechsel')return sws[0].on!==sws[1].on;if(j.type==='kreuz')return sws.filter(s=>s.on).length%2===1;if(j.type==='pir')return!!S.pirNear;return sws[0].on}
function updLamps(){let li=0;for(const j of LV.jobs){if(!j.lamps)continue;const on=lampsOn(j);
  if(j.type==='pir'){const p=DV[j.sw[0]];if(p.bulb)p.bulb.material.emissiveIntensity=on?3:0}
  for(const id of j.lamps){const d=DV[id];const lit=on&&chainMounted(d)&&fed(d)&&evalDev(d)!=='fault';d.lit=lit;const led=d.style==='led',wl=d.kind==='wlamp';
    if(d.bulb)d.bulb.material.emissiveIntensity=lit?(led?1.6:wl?2:2.4):0;
    if(li<lampLights.length){const l=lampLights[li++];l.position.copy(d.g.position);if(wl){l.position.addScaledVector(d.n,.4);l.position.y-=.15}else l.position.y-=led?.15:.75;
      l.intensity=lit?(led?1.1:wl?1.4:1.5):0;l.visible=lit;l.color.set(led?0xeaf0ff:0xffd7a0)}}}}
function modName(m){return m.k==='HS'?'Hauptschalter':m.k==='FI'?(m.p==='FIB'?'FI Typ B':'FI-Schutzschalter'):`LS F${m.c!=null?m.c+1:'?'} (${m.r})`}
/* Leiter */
const high=d=>d.kind==='lamp'||(!!d.p&&d.p[1]>1.8);
function footOf(d){return d.kind==='lamp'?new V3(d.xz[0],fy(d.fl),d.xz[1]):d.g.position.clone().addScaledVector(d.n,.45).setY(fy(d.fl))}
const onLadder=()=>!!S.ladder&&S.ladder.fl===P.fl&&Math.hypot(P.x-S.ladder.x,P.z-S.ladder.z)<.6;
const ladderAt=d=>{if(!S.ladder)return false;const f=footOf(d);return Math.hypot(S.ladder.x-f.x,S.ladder.z-f.z)<.8};
const reachOk=d=>!high(d)||LV.service||(ladderAt(d)&&onLadder());
function placeLadder(d){const f=footOf(d);putLadder(f.x,f.z,d.fl,1)}
function putLadder(x,z,fl,fx){if(S.ladder)world.remove(S.ladder.g);
  const g=inst('Stehleiter',()=>{const g=new T.Group(),fr=new T.Group(),bk=new T.Group();fr.position.z=.2;fr.rotation.x=-.24;bk.position.z=-.2;bk.rotation.x=.24;g.add(fr,bk);
    [-.21,.21].forEach(x=>{const a=mesh(new T.BoxGeometry(.045,.82,.03),M.alu);a.position.set(x,.41,0);fr.add(a);const b=a.clone();bk.add(b)});
    for(let k=0;k<3;k++){const s=mesh(new T.BoxGeometry(.42,.025,.09),M.alu);s.position.set(0,.2+k*.21,0);fr.add(s)}
    const top=mesh(new T.BoxGeometry(.46,.04,.3),new T.MeshStandardMaterial({color:0xe2701d,roughness:.5}));top.position.y=.8;g.add(top);return g});
  g.position.set(x,fy(fl),z);g.rotation.y=P.yaw;world.add(g);S.ladder={x,z,fl,g};if(!fx)return;sfx.click();buzz(20);toast('Stehleiter steht ✓ – hinlaufen, um hochzusteigen.','good');refresh()}
const PH=['Freischalten','Dosen','Kabel','Abisolieren','Anklemmen','Prüfen'];
function ensureOn(c,title){const ls=lsOf(c),hs=hsMod(),fi=fiOf(ls);if(hs&&!hs.on)return{p:5,t:'Hauptschalter einschalten',tg:hs.o.g,title};
  if(fi&&!fi.on)return{p:5,t:`${modName(fi)} einschalten`,tg:fi.o.g,title};if(!ls.on)return{p:5,t:`LS F${c+1} einschalten`,tg:ls.o.g,title};return null}
function ladderHint(d){const p=d.stage===1?3:4;if(!ladderAt(d))return{p,t:`${d.label} ist zu hoch: „Leiter“ wählen und ${d.label} antippen`,tg:d.g};return{p,t:'Auf die Stehleiter steigen (hinlaufen)',tg:S.ladder.g}}
function svcNext(){const t=tk();if(!t)return null;const d=DV[t.dev],c=d.c,ls=lsOf(c),fi=fiOf(ls),title=t.n,LSn=`LS F${c+1}`;
  if(t.type==='npe'){
    if(d.fault){
      if(S.svcFound){if(ls.on&&circLive(c))return{p:0,t:`${LSn} ausschalten, dann neu anklemmen`,tg:ls.o.g,title};return{p:4,t:`${d.label}: N und PE richtig anklemmen („Schrauber“)`,tg:d.g,title}}
      if(S.svcCirc!=null){const dd=LV.jobs[S.svcCirc].dev.map(id=>DV[id]).find(x=>x.fault)||d;if(circLive(S.svcCirc))return{p:0,t:`LS F${S.svcCirc+1} ausschalten – der Fehler liegt in diesem Kreis`,tg:lsOf(S.svcCirc).o.g,title};
        return{p:3,t:`Isolationsmessung (spannungsfrei) an ${dd.label}: „Messgerät“`,tg:dd.g,title}}
      const onL=ordered().filter(m=>m.c!=null&&m.on);
      if(!fi.on&&onL.length)return{p:0,t:'FI ist ausgelöst. Erst alle LS ausschalten, dann FI ein und LS einzeln zuschalten',tg:onL[0].o.g,title};
      if(!fi.on)return{p:0,t:'FI-Schutzschalter wieder einschalten',tg:fi.o.g,title};
      const off=ordered().find(m=>m.c!=null&&!m.on);return{p:1,t:`LS einzeln zuschalten – bei welchem fliegt der FI? ${modName(off)}`,tg:off.o.g,title}}
    const off=ordered().find(m=>(m.k==='HS'||m.k==='FI'||m.c!=null)&&!m.on);if(off)return{p:5,t:`${modName(off)} wieder einschalten`,tg:off.o.g,title};return{p:5,t:'Alles wieder in Betrieb nehmen',tg:panelG,title}}
  if(t.type==='loose'){const r=DV[t.rep];
    if(d.loose){if(!S.svcSeen){const e=ensureOn(r.c,title);if(e)return e;return{p:5,t:`Mit „Prüfer“ an ${r.label} messen`,tg:r.g,title}}
      if(circLive(c))return{p:0,t:`${r.label} hängt an ${d.label}. Erst ${LSn} ausschalten`,tg:ls.o.g,title};return{p:4,t:`Klemmen in ${d.label} prüfen: „Schrauber“`,tg:d.g,title}}
    const e=ensureOn(r.c,title);if(e)return e;return{p:5,t:`${r.label} mit „Prüfer“ nachmessen`,tg:r.g,title}}
  const j=LV.jobs[c];
  if(d.fault){if(circLive(c))return{p:0,t:`${LSn} ausschalten`,tg:ls.o.g,title};return{p:4,t:`${d.label} neu anklemmen („Schrauber“)`,tg:d.g,title}}
  const e=ensureOn(c,title);if(e)return e;
  const nx=j.sw.find(id=>!(S.onBy||new Set()).has(id))||j.sw[0];return{p:5,t:S.svcTried?`Licht von beiden Schaltern schalten: ${DV[nx].label}`:`Ausprobieren: ${DV[nx].label} betätigen („Hand“)`,tg:DV[nx].g,title}}
function next(){
  if(LV.hub)return{p:-1,t:S.fb?'Feierabend! Bierkisterl rechts – oder nächster Auftrag an der Tafel':COOP.on&&!COOP.host?'Warte auf den Chef – er wählt den Auftrag an der Tafel':'Zur Auftragstafel gehen und einen Auftrag wählen',tg:S.hubBoard,title:COOP.on?'Werkstatt · Koop':'Werkstatt'};
  if(LV.service)return svcNext();
  if(!S.built)return{p:-1,t:'Leeren Verteiler mit „Hand“ antippen und bestücken',tg:panelG,title:'Verteiler bestücken'};
  const j=job();
  if(!j){if(S.phase==='iso'){const hs=hsMod();const live=LV.jobs.some(x=>circLive(x.i));
      if(live)return{p:-2,t:hs?'Prüfbefund: Hauptschalter AUS schalten':'Prüfbefund: FI-Schutzschalter AUS schalten',tg:(hs||S.mods.find(m=>m.k==='FI')).o.g,title:'Prüfbefund (ÖVE/ÖNORM E 8101)'};
      return{p:-2,t:'Isolationsmessung: „Messgerät“ am Verteiler ansetzen'+(S.pf?' (😈 Pfusch: Werte einfach ausdenken)':''),tg:panelG,title:'Prüfbefund (ÖVE/ÖNORM E 8101)'}}
    if(S.phase==='zs'){for(const m of ordered()){if((m.k==='HS'||m.k==='FI'||m.c!=null)&&!m.on)return{p:-2,t:`${modName(m)} einschalten`,tg:m.o.g,title:'Prüfbefund (ÖVE/ÖNORM E 8101)'}}
      return{p:-2,t:'Schleifenimpedanz & FI-Test: „Messgerät“ am Verteiler',tg:panelG,title:'Prüfbefund (ÖVE/ÖNORM E 8101)'}}
    return null}
  const ds=j.dev.map(id=>DV[id]),ls=lsOf(j.i),lsN=`LS F${j.i+1}`;
  const f=ds.find(d=>d.fault);
  if(f){if(circLive(j.i))return{p:0,t:`Fehler an ${f.label}! Erst ${lsN} ausschalten.`,tg:ls.o.g};if(!reachOk(f))return ladderHint(f);return{p:4,t:`${f.label} mit „Schrauber“ neu anklemmen`,tg:f.g}}
  if(!ds.every(d=>d.stage===3)){
    if(circLive(j.i))return{p:0,t:`Am Verteiler ${lsN} ausschalten`,tg:ls.o.g};
    for(const d of ds)if(d.stage===-1)return d.scanned?{p:1,t:`Dose für ${d.label} bohren: „Bohrer“`,tg:d.g}:{p:1,t:`Erst Wand an „${d.label}“ mit „Sucher“ auf Leitungen prüfen`,tg:d.g};
    for(const d of ds)if(d.stage===0){const s=d.src!=='panel'?DV[d.src]:null;if(s&&s.stage<1)continue;return{p:2,t:`Kabel zu ${d.label} verlegen: „Kabel“`,tg:d.g}}
    for(const d of ds)if(d.stage===1){if(!reachOk(d))return ladderHint(d);return{p:3,t:`${d.label} abisolieren: „Zange“`+(!d.verified?' · Tipp: vorher mit „Prüfer“ Spannungsfreiheit feststellen (+10 €)':''),tg:d.g}}
    for(const d of ds)if(d.stage===2){if(!reachOk(d))return ladderHint(d);return{p:4,t:`${d.label} anklemmen: „Schrauber“`,tg:d.g}}}
  const e=ensureOn(j.i);if(e)return e;
  if(j.type==='licht')return{p:5,t:`${DV[j.sw[0]].label} mit „Hand“ betätigen`,tg:DV[j.sw[0]].g};
  if(j.type==='wechsel'||j.type==='kreuz'){const nx=j.sw.find(id=>!(S.onBy||new Set()).has(id))||j.sw[0];return{p:5,t:`Licht von ${j.sw.length>2?'allen drei':'beiden'} Schaltern einschalten: ${DV[nx].label} („Hand“)`,tg:DV[nx].g}}
  if(j.type==='pir')return{p:5,t:'Draußen vor dem Bewegungsmelder vorbeilaufen',tg:DV[j.sw[0]].g};
  const un=ds.find(d=>!d.tested)||ds[0];return{p:5,t:`${un.label} mit „Prüfer“ messen`,tg:un.g}}
function refresh(){money();const n=next();$('#lvlT').textContent=LV.hub?`Werkstatt · ${rank()[1]} · ${starSum()} ★`:`Level ${S.lv+1} · ${LV.name}`+(LV.service?'':job()?` · Stromkreis ${S.job+1}/${LV.jobs.length}`:'');
  if(!n){$('#jobT').textContent='Fertig';$('#jobNow').textContent='';$('#jobP').innerHTML='';S.target=null;return}
  const td=n.tg&&Object.values(DV).find(x=>x.g===n.tg),tfl=td?td.fl:S.ladder&&n.tg===S.ladder.g?S.ladder.fl:0;
  $('#jobT').textContent=n.title||job().n;$('#jobNow').textContent=n.t+(LV.floors&&tfl!==P.fl?(tfl>P.fl?' · ⬆ im Obergeschoß – Stiege rauf':' · ⬇ im Erdgeschoß – Stiege runter'):'');
  coopDirty();$('#jobP').innerHTML=n.p<0||LV.service?'':PH.map((p,i)=>`<li class="${i<n.p?'d':i===n.p?'c':''}">${p}</li>`).join('');S.target=n.tg}
function shock(){die('Du hast an einer Dose unter Spannung gearbeitet. 230 V gingen quer durch deinen Körper.','Regel 1: Freischalten. Regel 3: Spannungsfreiheit feststellen – erst dann arbeiten.')}
const heartRow=()=>[...Array(maxLives()).keys()].map(i=>`<i class="${i<S.lives?'':'x'}"></i>`).join('');
function hearts(){$('#lives').innerHTML=heartRow()}
function die(why,tip){if(S.dying)return;$('#toast').className='';addStress(30);if(S.drunk>0)tip+=' Und: Mit Bier im Kopf greift man schneller daneben.';S.lives--;S.deaths++;hearts();{const p=camFwd(.45);burst('spark',p,{n:90,col:[0x4aa8ff,0x9fd4ff,0xffffff,0xfff3a0],spd:4.5,grav:-6,drag:1,life:.7,r:.05});burst('dust',p,{n:25,col:0x2a2a2a,spd:.6,grav:.6,drag:2,life:1.6,r:.1})}S.pen+=50;S.money-=50;money();sfx.zap();setTimeout(()=>{tone(70,1.2,'sawtooth',.18);nz(1,.4,900,.4)},120);buzz([300,80,500,80,700]);
  const f=$('#flash');f.style.transition='none';f.style.opacity=.9;requestAnimationFrame(()=>{f.style.transition='opacity 1.6s';f.style.opacity=.35});
  shake=1.2;S.dying={t:0};paused=true;joy=null;look=null;$('#joy').style.display='none';
  setTimeout(()=>{const over=S.lives<=0;$('#deadT').textContent=over?'GEGRILLT – Schicht vorbei':'GEGRILLT!';
    $('#deadP').textContent=why;$('#deadTip').textContent=tip;$('#deadL').innerHTML=heartRow()+`<span>${over?'Keine Leben mehr':S.lives===1?'Noch 1 Leben':'Noch '+S.lives+' Leben'} · −50 € Spital</span>`;
    $('#deadB').textContent=over?'Level neu starten':'Wieder aufstehen';ov('#dead',true)},1700)}
$('#deadB').onclick=()=>{$('#flash').style.opacity=0;ov('#dead',false);if(S.lives<=0){S.dying=null;paused=false;return fireScene('dead')}
  S.dying={t:1,up:0};paused=true;setTimeout(()=>{S.dying=null;paused=document.querySelector('.ov.show')!==null},900)};
/* FI-Prüftaste „T“: löst den FI mechanisch aus – so wie man es zweimal im Jahr machen soll */
function fiTest(i){const m=S.mods[i];if(!m)return;if(!m.on)return toast('Der FI ist schon aus. Erst einschalten, dann die Prüftaste T drücken.');
  m.on=false;setLever(m);sfx.click();tone(70,.12,'sine',.12,.03);buzz([30,20,30]);shake=.12;updLamps();
  if(!S.fiTested){S.fiTested=true;S.bonus+=10;S.money+=10;money();toast('Prüftaste T gedrückt – der FI hat sofort ausgelöst ✓ Mechanik in Ordnung. +10 € (Dem Kunden sagen: 2× im Jahr drücken!)','good')}
  else toast('FI per Prüftaste ausgelöst. Wieder einschalten nicht vergessen.');refresh();svcCheck()}
function toggleMod(i){const m=S.mods[i];m.on=!m.on;setLever(m);sfx.click();buzz(15);
  if(m.on)checkFaults(m);updLamps();if(!m.on&&m.k!=='FI')toast(`${modName(m)} aus – gegen Wiedereinschalten sichern ✓`);refresh();svcCheck()}
function checkFaults(trig){for(const j of LV.jobs){if(!circLive(j.i))continue;for(const id of j.dev){const d=DV[id];if(d.stage===3&&chainCabled(d)&&evalDev(d)==='fault'){
  d.fault=true;const fi=fiOf(lsOf(j.i));if(fi){fi.on=false;setLever(fi)}updLamps();
  if(LV.service){S.trips=(S.trips||0)+1;sfx.bad();shake=.25;buzz([80,40,80]);const on=S.mods.filter(x=>x.c!=null&&x.on&&fiOf(x)===fi);
    const c=trig&&trig.c!=null?trig.c:on.length===1?on[0].c:null;
    if(c!=null){S.svcCirc=c;toast(`Klack! Der FI fällt beim Zuschalten von LS F${c+1} → Fehler im Kreis „${LV.jobs[c].n}“.`,'bad')}
    else toast('Klack! Der FI löst sofort wieder aus. Alle LS aus, FI ein, dann LS einzeln zuschalten.','bad');refresh();return}
  refresh();setTimeout(()=>die(faultMsg(d),'Grün-Gelb gehört immer auf PE (⏚), Blau auf N. Der FI hat danach ausgelöst – aber zu spät für dich. Sicherung aus, neu anklemmen.'),250);return}}}}
function svcCheck(){const t=tk();if(!t||t.type!=='npe')return;const d=DV[t.dev];if(!d.fault&&circLive(d.c)&&S.mods.every(m=>!(m.k==='HS'||m.k==='FI'||m.c!=null)||m.on))completeTicket('FI hält ✓ – alle Stromkreise wieder in Betrieb.')}
let USEK=0;
function interact(obj){USEK=1;if(MODE==='level'&&S.wait)return toast('👷 Moment – der Baustellenstand vom Chef wird noch übertragen.');if(S.busy)return;const it=obj.userData.it;
  if(it.type==='hub')return hubAction(it.a);if(it.type==='beer')return drinkBeer();
  if(it.type==='fitest')return fiTest(it.i);
  if(it.type==='mod'){if(S.tool==='meter'&&measurable())return meter();return toggleMod(it.i)}
  if(it.type==='panel'){if(!S.built){if(S.tool!=='hand')return toast('Mit „Hand“ den Verteiler öffnen.');return openFB()}if(S.tool==='meter')return meter();return toast('Hebel direkt antippen zum Schalten.')}
  if(it.type==='dev')return devAction(DV[it.id])}
function scan(d){if(d.stage!==-1)return toast(d.stage>=1?'Leitungssucher: Leitung zur Dose erkannt – das ist deine eigene.':'Hier ist schon gebohrt.');if(d.scanned)return toast('Schon geprüft – frei zum Bohren.');
  d.scanned=true;S.bonus+=5;S.money+=5;money();
  if(d.hidden){[0,.13,.26].forEach(t=>tone(1900,.08,'square',.06,t));buzz([40,40,40,40,40]);d.g.position.addScaledVector(d.tan,.28);d.moved=true;
    toast('Piep-piep-piep! Verdeckte Leitung genau hinter der Markierung. Markierung 28 cm versetzt ✓ +5 €','good')}
  else{sfx.beep();toast('Leitungssucher: keine Leitung, kein Metall – frei zum Bohren ✓ +5 €','good')}refresh()}
function devAction(d){const t=S.tool,mine=d.c===S.job;
  if(t==='tester')return test(d);
  if(t==='finder')return scan(d);
  if(t==='ladder'){if(!high(d))return toast('Die Leiter brauchst du nur für hohe Stellen – Decke, Außenleuchte, Melder.');if(LV.service)return toast('Hier kommst du auch so ran.');return placeLadder(d)}
  if(t==='meter'){if(LV.service&&d.stage===3){if(devLive(d))return toast('Isolationsmessung nur spannungsfrei! Erst den LS ausschalten.','bad');
      const tt=tk();if(tt&&tt.type==='npe'&&d.id===tt.dev&&d.fault){S.svcFound=true;sfx.bad();toast('Isolation N–PE: 0,00 MΩ! N und PE sind vertauscht – Strom fließt über PE zurück, deshalb löst der FI aus.','bad');return refresh()}
      return toast('Isolationsmessung 500 V: > 500 MΩ ✓ – hier ist alles in Ordnung.')}
    return toast(d.stage===3&&devLive(d)?`Messgerät: ${FIVE.has(d.kind)?'400':'230'} V AC · Für den Prüfbefund am Verteiler messen.`:'Messgerät: 0,0 V')}
  if(t==='hand'){if(SWK.has(d.kind)&&d.stage===3)return pressSwitch(d);if(d.kind==='pir')return toast('Der Bewegungsmelder schaltet von selbst – davor vorbeilaufen.');return toast('Wähle unten ein Werkzeug.')}
  if(!mine&&d.stage<3)return toast(d.c>S.job?'Das kommt in einem späteren Stromkreis dran.':'Schon erledigt.');
  if(t==='drill'){if(d.stage>-1)return toast(d.kind==='lamp'?'Deckenauslass ist vorhanden.':'Hier sitzt schon eine Dose.');
    if(d.hidden&&!d.scanned)return die(`Beim Bohren an „${d.label}“ eine verdeckte Leitung angebohrt. Der Bohrer stand voll unter Spannung.`,'Vor jedem Bohren mit dem Leitungssucher prüfen – Leitungen laufen senkrecht und waagerecht in den Installationszonen über und neben Dosen.');
    return drillBox(d)}
  if(t==='cable'){if(d.stage===-1)return toast(d.scanned?'Erst die Dose bohren und setzen („Bohrer“).':'Erst mit dem Leitungssucher prüfen, dann bohren.');if(d.stage>0)return toast('Hier liegt schon ein Kabel.');
    if(!S.built)return toast('Erst den Verteiler bestücken.');
    if(d.src!=='panel'&&DV[d.src].stage<1)return toast(`Zuerst Kabel zu ${DV[d.src].label} verlegen.`);return layCable(d)}
  if(t==='strip'){if(d.stage<1)return toast('Erst ein Kabel verlegen.');if(d.stage>=2&&!d.fault)return toast('Schon abisoliert.');
    if(!reachOk(d))return toast(ladderAt(d)?'Erst auf die Leiter steigen.':'Zu hoch – mit „Leiter“ eine Stehleiter darunter stellen.');if(devLive(d))return shock();if(d.stage===1)return openStrip(d);return}
  if(t==='driver'){if(d.stage<2)return toast(d.stage<1?'Erst ein Kabel verlegen.':'Erst abisolieren.');
    if(!reachOk(d))return toast(ladderAt(d)?'Erst auf die Leiter steigen.':'Zu hoch – mit „Leiter“ eine Stehleiter darunter stellen.');if(devLive(d))return shock();
    if(d.loose){d.loose=false;sfx.screw();buzz(20);toast('Durchgangsklemme war locker – Ader nachgezogen ✓','good');return refresh()}
    return openWire(d)}}
function pressSwitch(d){d.on=!d.on;{const ls=lsOf(d.c);if(d.on&&ls&&ls.on&&ls.p==='BG'&&!ls.tripped&&Math.random()<.6){ls.tripped=1;ls.on=false;setLever(ls);setTimeout(()=>{sfx.click();tone(90,.15,'square',.08)},120);S.stress=Math.min(100,(S.stress||0)+8);
    setTimeout(()=>toast(`Klack! Der Flohmarkt-LS F${d.c+1} fliegt schon bei normaler Last – Bimetall ausgeleiert. Wieder einschalten und hoffen …`,'bad'),300)}}updRocker(d);sfx.click();const j=LV.jobs[d.c];const was=j.lamps.some(id=>DV[id].lit);updLamps();const on=j.lamps.every(id=>DV[id].lit);
  if(!circLive(j.i))return toast('Kein Strom: Hauptschalter, FI und LS prüfen.');
  const b=j.sw.map(id=>DV[id]).find(x=>x.stage===3&&evalDev(x)==='bad');if(b){b.fault=true;addStress(8);S.svcTried=true;refresh();return toast(badMsg(b),'bad')}
  if(j.lamps.some(id=>{const x=DV[id];return x.stage===3&&evalDev(x)==='fault'}))return toast('Leuchte bleibt dunkel – Klemmung prüfen.','bad');
  const cur=LV.service?!!(tk()&&tk().type==='wsbad'&&DV[tk().dev].c===j.i):j.i===S.job;if(!cur)return;
  if(j.type==='licht'&&on){const sw=j.lamps.some(id=>evalDev(DV[id])==='swap');if(sw){S.pen+=30;S.notes.push(`${j.n}: L/N an Leuchte vertauscht`)}return complete(sw?'Licht geht – aber die Phase liegt am Lampengewinde! −30 €':'Es werde Licht!')}
  if(j.type==='wechsel'||j.type==='kreuz'){S.onBy=S.onBy||new Set();if(on&&!was){S.onBy.add(d.id);if(S.onBy.size>=j.sw.length){const sw=j.lamps.some(id=>evalDev(DV[id])==='swap');if(sw){S.pen+=30;S.notes.push(`${j.n}: L/N vertauscht`)}
        return complete(j.type==='kreuz'?'Kreuzschaltung funktioniert von allen drei Schaltern!':'Wechselschaltung funktioniert von beiden Seiten!')}
      toast(`Licht an ✓ – jetzt von ${j.sw.length-S.onBy.size>1?'den anderen Schaltern':'dem anderen Schalter'} aus schalten.`,'good');refresh()}else if(!on)toast('Licht aus.');refresh()}}
function test(d){sfx.beep();const scr=VM.tester&&VM.tester.screen&&VM.tester.screen.material.color;const set=c=>scr&&scr.set(c);
  if(d.stage<1){set(0x1a2a20);return toast(d.stage===-1?'Nur eine Bleistiftmarkierung.':'Leere Dose – keine Leitung.')}
  const lv=devLive(d),V=FIVE.has(d.kind)?'400':'230';
  if(LV.service){set(lv?0xff3020:0x30ff80);const t=tk();
    if(t&&t.type==='loose'){if(d.id===t.rep){if(!lv){S.svcSeen=true;toast(`0 V an ${d.label}. Die Leitung kommt von ${DV[t.dev].label} – dort hat es Spannung?`,'bad');return refresh()}if(!DV[t.dev].loose)return complete('230 V an der TV-Steckdose ✓ – Kunde zufrieden')}
      if(d.id===t.dev&&lv)return toast(`230 V an ${d.label} – hier kommt Strom an. Aber geht er auch weiter?`)}
    return toast(lv?`⚡ ${V} V gemessen – unter Spannung.`:'0 V – spannungsfrei.')}
  if(d.stage<3||SWK.has(d.kind)||LAMPK.has(d.kind)||d.kind==='pir'){
    if(lv){set(0xff3020);return toast(`⚡ ${V} V gemessen – LEBENSGEFAHR!`,'bad')}
    set(0x30ff80);if(!d.verified&&d.stage<3){d.verified=true;S.bonus+=10;S.money+=10;money();return toast('0 V – Spannungsfreiheit festgestellt ✓ +10 €','good')}return toast('0 V – spannungsfrei.')}
  if(!lv){set(0x30ff80);return toast('0 V – keine Spannung. Hauptschalter/FI/LS an?')}
  set(0xff3020);const e=evalDev(d);
  if(FIVE.has(d.kind)){if(d.c===S.job)return complete({stove:'400 V zwischen L1-L2-L3 · 230 V gegen N · PE ok ✓',wallbox:'Wallbox: Selbsttest ok, Drehfeld rechts – bereit zum Laden mit 11 kW ✓',inverter:'Wechselrichter synchronisiert: 400 V, 50,0 Hz – die PV-Anlage speist ein ✓'}[d.kind]);return toast('400 V · Drehfeld rechts ✓')}
  if(d.c!==S.job)return toast('230 V · PE in Ordnung.');
  if(!d.tested){d.tested=true;if(e==='swap'){S.pen+=20;S.notes.push(`${d.label}: L/N vertauscht`);toast('230 V – aber L und N vertauscht. −20 €','bad')}else toast('230 V zwischen L und N · PE in Ordnung ✓','good')}
  const j=job();if(j.dev.every(id=>DV[id].tested))complete(`${j.n}: alle Steckdosen geprüft ✓`);else refresh()}
function payFor(j){return{herd:260,wallbox:380,inverter:340,pir:240,kreuz:300}[j.type]||(j.type==='wechsel'?200+60*j.lamps.length:j.type==='licht'?90+50*j.lamps.length:70+50*j.dev.length)}
function plaster(j){j.dev.forEach(id=>{const c=DV[id].cab;if(!c)return;const wm=M.patch.clone(),wet=new T.Color(0x8f8a82),dry=M.patch.color.clone();wm.color.copy(wet);wm.roughness=.55;c.m.material=wm;c.m.scale.set(1,1,1);c.clips.forEach(([,k])=>k.visible=false);
  anims.push({t:0,dur:18,f(k){wm.color.copy(wet).lerp(dry,k*k*(3-2*k));wm.roughness=.55+.45*k}})})}
function complete(msg){if(LV.service)return completeTicket(msg);const j=job(),pay=Math.round(payFor(j)*rank()[2]*(COOP.on?TEAM:1));confetti(60);S.money+=pay;S.earned+=pay;sfx.win();buzz(60);const pl=j.dev.some(id=>DV[id].cab);
  // Akkord: Stromkreise kurz hintereinander und ohne Stromschlag dazwischen → steigender Bonus
  S.streak=(S.t-S.lastC<90&&S.sdC===S.deaths)?S.streak+1:1;S.lastC=S.t;S.sdC=S.deaths;const ak=S.streak>1?Math.min(40,10*(S.streak-1)):0;
  if(ak){S.money+=ak;S.earned+=ak;tone(660,.08,'square',.06,.25);tone(990,.12,'square',.06,.35)}
  toast(`${msg}  ·  +${pay} €`+(ak?` · 🔥 Akkord ×${S.streak} +${ak} €`:'')+(pl?' · Schlitze verputzt':''),'good');setTimeout(()=>plaster(j),900);S.job++;S.onBy=null;
  if(!job()){S.phase='iso';setTimeout(()=>toast('Alle Stromkreise fertig – jetzt der Prüfbefund.'),3200)}refresh()}
function setupTicket(t){const d=DV[t.dev];if(t.map){d.map={...t.map};d.fault=t.type==='npe'}if(t.type==='loose')d.loose=true;updLamps()}
function completeTicket(msg){const pay=Math.round(140*rank()[2]*(COOP.on?TEAM:1));confetti(60);S.money+=pay;S.earned+=pay;sfx.win();buzz(60);toast(`${msg}  ·  +${pay} €`,'good');
  Object.assign(S,{tk:S.tk+1,onBy:null,svcFound:false,svcCirc:null,svcSeen:false,svcTried:false});
  const t=tk();if(t){setupTicket(t);setTimeout(()=>toast(`Nächster Anruf: ${t.n.replace(/^Ticket \d\/\d: /,'')}`),3300)}refresh();if(!t){S.phase='done';setTimeout(finishLevel,2400)}}

/* ================= Minispiel: Abisolieren ================= */
const ST={};function openStrip(d){Object.assign(ST,{d,step:0,t:0,sp:1,miss:0});newZone();ov('#strip',true);stripLabel()}
function newZone(){const w=Math.min(.5,((ST.step===0?.3:.24)+(UP('strip')?.1:0)+(ST.miss||0)*.06)*(S.drunk>0?.7:1));ST.z0=.15+Math.random()*(.7-w);ST.z1=ST.z0+w;$('#zone').style.left=ST.z0*100+'%';$('#zone').style.width=w*100+'%';ST.sp=(.85+ST.step*.2)*Math.pow(.85,ST.miss||0)*(S.stress>70?1.12:1)*(S.drunk>0?1.25:1)}
function stripLabel(){$('#stT').textContent=UP('strip')?'Automatik-Abisolierzange: Mantel + Adern in einem Zug':ST.step===0?`Abmanteln (${FIVE.has(ST.d.kind)?'NYM 5×2,5':'NYM 3×1,5'})`:'Adern abisolieren (10 mm)';$('#stP').textContent='Tippe „Schneiden“, wenn die Markierung im grünen Bereich ist. Zu tief beschädigt die Ader.'}
const doCut=()=>{if(!$('#strip').classList.contains('show'))return;const x=ST.x,g=.03;sfx.cut();buzz(20);
  if(x>=ST.z0-g&&x<=ST.z1+g){ST.step++;ST.miss=0;if(ST.step>=2||UP('strip')){ST.d.stage=2;rebuild(ST.d);ov('#strip',false);sfx.ok();toast('Sauber abisoliert ✓','good');refresh()}else{newZone();stripLabel()}}
  else{ST.miss=(ST.miss||0)+1;S.money-=2;S.pen+=2;money();sfx.bad();addStress(3);toast(ST.miss>1?'Daneben – keine Eile, der grüne Bereich wird breiter. −2 €':'Daneben – nochmal, ruhig tippen. −2 €','bad');newZone()}};
$('#cut').addEventListener('pointerdown',e=>{e.preventDefault();doCut()});$('#cut').onclick=e=>{if(e.detail===0)doCut()};
$('#stX').onclick=()=>ov('#strip',false);
function ov(id,on){$(id).classList.toggle('show',on);paused=on||document.querySelector('.ov.show')!==null}

/* ================= Minispiel: Anklemmen ================= */
const WS={};const svg=$('#wsvg');
function openWire(d){const D=DEV[d.kind];Object.assign(WS,{d,D,map:Object.assign({},d.map||{}),drag:null,pt:null,clamp:LAMPK.has(d.kind)?(S.pf&&!UP('wago')?'lust':'wago'):null});
  $('#wClamp').classList.toggle('show',!!WS.clamp);setClamp(WS.clamp);
  $('#wT').textContent=D.name+' anklemmen';
  $('#wLeg').innerHTML=D.w.map(w=>`<div><i style="background:${w==='gy'?'repeating-linear-gradient(90deg,#2fa84f 0 6px,#f0d020 6px 12px)':WCOL[w]}"></i>${WNAME[w]} – ${D.role[w]}</div>`).join('');
  ov('#wire',true);drawWire()}
const tsp=n=>Math.min(78,300/n);
const term=(i,n)=>({x:170+(i-(n-1)/2)*tsp(n),y:92});
const anc=(i,n)=>({x:170+(i-(n-1)/2)*Math.min(44,200/n),y:340});
function wireTip(w,i){const D=WS.D;if(WS.drag===w&&WS.pt)return WS.pt;const t=WS.map[w];if(t){const p=term(D.t.indexOf(t),D.t.length);return{x:p.x,y:p.y+24}}const a=anc(i,D.w.length);return{x:a.x+(i-(D.w.length-1)/2)*24,y:250}}
function drawWire(){const D=WS.D,n=D.t.length,bw=Math.min(52,tsp(n)-10);let s=`<defs><pattern id="gy" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><rect width="12" height="12" fill="#2fa84f"/><rect width="6" height="12" fill="#f0d020"/></pattern>
  <linearGradient id="pl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4f2ec"/><stop offset="1" stop-color="#d9d6cf"/></linearGradient></defs>
  <rect x="14" y="20" width="312" height="150" rx="16" fill="url(#pl)"/><text x="170" y="160" text-anchor="middle" font-size="12" fill="#7a766e" font-family="Barlow">${FIVE.has(WS.d.kind)?'400 V 3~ 32 A':'250 V~ 16 A'}</text>`;
  D.t.forEach((t,i)=>{const p=term(i,n);if(WS.clamp==='wago'){s+=`<rect x="${p.x-bw/2}" y="${p.y-26}" width="${bw}" height="58" rx="6" fill="#cfd6d8" fill-opacity=".75" stroke="#8a9295"/><rect x="${p.x-bw/2+4}" y="${p.y-34}" width="${bw-8}" height="18" rx="4" fill="#f08a1c"/><rect x="${p.x-6}" y="${p.y-4}" width="12" height="26" rx="3" fill="#b9883b" fill-opacity=".8"/>
    <text x="${p.x}" y="${p.y+62}" text-anchor="middle" font-size="${n>3?17:22}" font-weight="700" fill="#2a2622" font-family="Barlow Condensed">${t==='PE'?'⏚ PE':t}</text>`;return}s+=`<rect x="${p.x-bw/2}" y="${p.y-26}" width="${bw}" height="58" rx="6" fill="#d9a83a"/><rect x="${p.x-bw/4}" y="${p.y+12}" width="${bw/2}" height="16" rx="3" fill="#5a4410"/>
    <circle cx="${p.x}" cy="${p.y-8}" r="${Math.min(11,bw/4)}" fill="#cfcfcf" stroke="#888"/><path d="M${p.x-6} ${p.y-8}h12" stroke="#666" stroke-width="3"/>
    <text x="${p.x}" y="${p.y+62}" text-anchor="middle" font-size="${n>3?17:22}" font-weight="700" fill="#2a2622" font-family="Barlow Condensed">${t==='PE'?'⏚ PE':t}</text>`});
  s+=`<rect x="${170-D.w.length*Math.min(44,200/D.w.length)/2-14}" y="318" width="${D.w.length*Math.min(44,200/D.w.length)+28}" height="30" rx="12" fill="#a3a5a6"/>`;
  D.w.forEach((w,i)=>{const a=anc(i,D.w.length),p=wireTip(w,i),c=WCOL[w];const path=`M${a.x} ${a.y-14} C${a.x} ${a.y-70},${p.x} ${p.y+90},${p.x} ${p.y+14}`;
    s+=`<path d="${path}" fill="none" stroke="#000" stroke-opacity=".35" stroke-width="${n>3?13:15}" stroke-linecap="round"/><path d="${path}" fill="none" stroke="${c}" stroke-width="${n>3?10:12}" stroke-linecap="round"/>
      <path d="M${p.x} ${p.y+14}V${p.y-2}" stroke="#d98a4e" stroke-width="6" stroke-linecap="round"/>${WS.map[w]?'':`<circle cx="${p.x}" cy="${p.y+6}" r="15" fill="none" stroke="#ffc400" stroke-width="2" stroke-dasharray="4 4"/>`}`});
  svg.innerHTML=s;$('#wOk').disabled=!D.w.every(w=>WS.map[w])}
function svgPt(e,el){const r=el.getBoundingClientRect(),vb=el.viewBox.baseVal,sc=Math.min(r.width/vb.width,r.height/vb.height),ox=(r.width-vb.width*sc)/2,oy=(r.height-vb.height*sc)/2;return{x:(e.clientX-r.left-ox)/sc,y:(e.clientY-r.top-oy)/sc}}
svg.addEventListener('pointerdown',e=>{const p=svgPt(e,svg);let best=null,bd=40;WS.D.w.forEach((w,i)=>{const t=wireTip(w,i),dd=Math.hypot(t.x-p.x,t.y+6-p.y);if(dd<bd){bd=dd;best=w}});
  if(best){WS.drag=best;WS.pt={x:p.x,y:p.y-6};delete WS.map[best];svg.setPointerCapture(e.pointerId);drawWire()}});
svg.addEventListener('pointermove',e=>{if(!WS.drag)return;const p=svgPt(e,svg);WS.pt={x:p.x,y:p.y-6};drawWire()});
const drop=()=>{if(!WS.drag)return;const p=WS.pt,D=WS.D;let k=-1,bd=Math.max(30,tsp(D.t.length)*.6);D.t.forEach((t,i)=>{const q=term(i,D.t.length),dd=Math.hypot(q.x-p.x,q.y+24-p.y);if(dd<bd){bd=dd;k=i}});
  if(k>=0){const t=D.t[k];for(const w in WS.map)if(WS.map[w]===t)delete WS.map[w];WS.map[WS.drag]=t;sfx.screw();buzz(10)}WS.drag=null;WS.pt=null;drawWire()};
svg.addEventListener('pointerup',drop);svg.addEventListener('pointercancel',drop);
$('#wOk').onclick=()=>{const d=WS.d;d.map=Object.assign({},WS.map);d.fault=false;d.stage=3;rebuild(d);ov('#wire',false);let ex='';
  if(WS.clamp==='wago'){const c=UP('wago')?0:3;S.money-=c;S.parts+=c;tone(1500,.04,'square',.05);tone(1500,.04,'square',.05,.12);tone(1500,.04,'square',.05,.24);ex=` · Wago 221: klick-klick-klick${c?' (−3 €)':''}`}
  else{sfx.screw();if(WS.clamp==='lust'&&!d.lust){d.lust=1;S.pfusch.push({k:'lust',save:3,l:`${d.label}: Lüsterklemme aus der Restekiste`});ex=' · 😈 Lüsterklemme aus der Restekiste'}}
  toast(`${DEV[d.kind].name} montiert ✓${ex}`,'good');updLamps();refresh();svcCheck()};
$('#wX').onclick=()=>ov('#wire',false);
function setClamp(c){WS.clamp=c;document.querySelectorAll('#wClamp button').forEach(b=>b.classList.toggle('on',b.dataset.c===c));
  $('#wClamp button[data-c=wago]').textContent=`Wago 221 · Hebel zu · ${UP('wago')?'gratis':'3 €'}`;$('#wOk').textContent=c==='wago'?'Hebel zu':'Festschrauben';if(WS.D)drawWire()}
$('#wClamp').addEventListener('click',e=>{const b=e.target.closest('button');if(b){setClamp(b.dataset.c);sfx.click()}});

/* ================= Verteiler-Baukasten ================= */
const FB={sel:'HS',mode:'put',mods:[]};const fsvg=$('#fsvg');
function openFB(){FB.mods=FB.mods||[];FB.rows=LV.panel.rows;fsvg.setAttribute('viewBox',`0 0 400 ${FB.rows*96+30}`);
  $('#fParts').innerHTML=Object.entries(PARTS).map(([k,p])=>`<button data-p="${k}"><b>${p.n}</b>${p.te} TE · ${p.d} · ${p.cost} €</button>`).join('');
  setFBsel(FB.sel);$('#fErr').innerHTML='';ov('#fbox',true);drawFB()}
function setFBsel(k){FB.sel=k;document.querySelectorAll('#fParts button').forEach(b=>b.classList.toggle('on',b.dataset.p===k&&FB.mode==='put'))}
$('#fParts').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;FB.mode='put';document.querySelectorAll('#fModes button').forEach(x=>x.classList.toggle('on',x.dataset.m==='put'));setFBsel(b.dataset.p);sfx.beep()});
$('#fModes').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;FB.mode=b.dataset.m;document.querySelectorAll('#fModes button').forEach(x=>x.classList.toggle('on',x===b));setFBsel(FB.sel)});
const FX=38,FW=27;
function drawFB(){const rows=FB.rows;let s=`<rect x="8" y="8" width="384" height="${rows*96+14}" rx="10" fill="#bfc2bf" stroke="#9a9d9a"/>`;
  for(let r=0;r<rows;r++){const y=22+r*96;s+=`<rect x="${FX-6}" y="${y+30}" width="${12*FW+12}" height="12" fill="#9fa4a8"/>`;
    for(let k=0;k<12;k++)s+=`<rect x="${FX+k*FW+1}" y="${y+4}" width="${FW-2}" height="64" rx="3" fill="none" stroke="#9a9d9a" stroke-dasharray="3 3"/>`}
  for(const m of FB.mods){const p=PARTS[m.p],x=FX+m.slot*FW,y=22+m.row*96,w=p.te*FW-2;
    const lev=m.k==='HS'?'#c8231b':m.k==='FI'?'#2453b5':'#1c1d20';
    s+=`<rect x="${x+1}" y="${y+4}" width="${w}" height="64" rx="4" fill="#f4f2ec" stroke="#888"/><rect x="${x+w/2-Math.min(10,w/3)+1}" y="${y+18}" width="${Math.min(20,w*.66)}" height="16" rx="3" fill="${lev}"/>
      <text x="${x+w/2+1}" y="${y+52}" text-anchor="middle" font-size="${p.te>1?11:9}" font-family="Barlow" font-weight="700" fill="#333">${m.k==='HS'?'HS':m.k==='FI'?(m.p==='FIB'?'FI Typ B':'FI 30mA'):m.r}</text>
      <rect x="${x+1}" y="${y+72}" width="${w}" height="16" rx="2" fill="${m.c!=null?'#ffe9a0':'#e9e6df'}"/><text x="${x+w/2+1}" y="${y+84}" text-anchor="middle" font-size="9" font-family="Barlow" fill="#222">${m.c!=null?'F'+(m.c+1):m.k==='LS'||m.k==='LS3'?'?':''}</text>`}
  fsvg.innerHTML=s;
  $('#fCirc').innerHTML=LV.jobs.map((j,i)=>{const ls=FB.mods.filter(m=>m.c===i);return`<li class="${ls.length===1?'ok':''}">F${i+1} ${j.n} · NYM-J ${J3.has(j.type)?'5×2,5':j.type==='kreuz'?'3×1,5 + 5×1,5':'3×1,5'} ${ls.length?'→ '+ls.map(m=>PARTS[m.p].n).join(', '):''}</li>`}).join('');
  const cost=FB.mods.reduce((a,m)=>a+PARTS[m.p].cost,0);$('#fOk').textContent=`Fertig (${cost} €)`}
fsvg.addEventListener('pointerdown',e=>{const p=svgPt(e,fsvg);const row=Math.floor((p.y-22)/96),slot=Math.floor((p.x-FX)/FW);if(row<0||row>=FB.rows||slot<0||slot>11)return;
  const hit=FB.mods.find(m=>m.row===row&&slot>=m.slot&&slot<m.slot+PARTS[m.p].te);
  if(FB.mode==='del'){if(hit){FB.mods.splice(FB.mods.indexOf(hit),1);sfx.click()}return drawFB()}
  if(FB.mode==='lab'){if(hit&&(hit.k==='LS'||hit.k==='LS3')){const n=LV.jobs.length;hit.c=hit.c==null?0:hit.c+1>=n?null:hit.c+1;sfx.beep()}else toast('Nur Leitungsschutzschalter werden Stromkreisen zugeordnet.');return drawFB()}
  if(hit)return toast('Platz belegt – „Entfernen“ wählen, um zu tauschen.');
  const pp=PARTS[FB.sel];if(slot+pp.te>12)return toast('Passt nicht mehr in die Reihe.');
  if(FB.mods.some(m=>m.row===row&&m.slot<slot+pp.te&&slot<m.slot+PARTS[m.p].te))return toast('Nicht genug Platz.');
  FB.mods.push({p:FB.sel,k:pp.k||FB.sel,r:pp.r,row,slot,c:null});sfx.click();buzz(10);drawFB()});
function validate(mods){const e=[],o=mods.slice().sort((a,b)=>a.row-b.row||a.slot-b.slot);
  if(!o.length)return['Der Verteiler ist leer.'];
  const hs=o.filter(m=>m.k==='HS');if(hs.length!==1)e.push('Genau ein Hauptschalter wird gebraucht.');else if(o[0].k!=='HS')e.push('Der Hauptschalter muss ganz vorne sitzen (oben links) – er schaltet alles frei.');
  let fi=null,cnt=new Map();const fis=o.filter(m=>m.k==='FI');if(!fis.length)e.push('Kein FI-Schutzschalter: ohne 30-mA-FI ist das nicht zulässig.');
  for(const m of o){if(m.k==='FI'){fi=m;cnt.set(m,0)}if(m.k==='LS'||m.k==='LS3'){if(!fi){e.push(`${PARTS[m.p].n} sitzt vor dem FI – nicht fehlerstromgeschützt.`);continue}if(m.c!=null)cnt.set(fi,cnt.get(fi)+1)}}
  for(const [,n] of cnt)if(n>6)e.push(`${n} Stromkreise hinter einem FI – höchstens 6, sonst legt ein Fehler das halbe Haus lahm. Zweiten FI setzen.`);
  LV.jobs.forEach((j,i)=>{const ls=o.filter(m=>m.c===i);if(ls.length!==1){e.push(`F${i+1} ${j.n}: ${ls.length?'mehrere LS zugeordnet':'kein LS zugeordnet'}.`);return}const m=ls[0];
    if(J3.has(j.type)){if(m.k!=='LS3')e.push(`F${i+1} ${j.short}: braucht einen 3-poligen LS (400 V).`);
      if(j.type==='wallbox'){let f=null;for(const x of o){if(x===m)break;if(x.k==='FI')f=x}if(f&&f.p!=='FIB')e.push(`F${i+1} Wallbox: E-Autos können glatte Gleichfehlerströme erzeugen – davor gehört ein FI Typ B (allstromsensitiv).`)}}
    else{if(m.k==='LS3')e.push(`F${i+1}: 3-poliger LS für einen 230-V-Kreis ist falsch.`);else if(m.r==='B20')e.push(`F${i+1}: B20 schützt 1,5 mm² nicht – Leitungsbrand möglich.`);
      else if(j.type==='steck'&&m.r!=='B16')e.push(`F${i+1}: Steckdosenkreis mit B10 löst schon beim Wasserkocher aus – B16 nehmen.`)}});
  return e}
$('#fOk').onclick=()=>{const er=validate(FB.mods);if(er.length){sfx.bad();$('#fErr').innerHTML=er.map(x=>`<li>${x.replace(/</g,'&lt;')}</li>`).join('');return}
  const cost=FB.mods.reduce((a,m)=>a+PARTS[m.p].cost,0);S.money-=cost;S.parts+=cost;FB.mods.filter(m=>PARTS[m.p].pf).forEach(m=>S.pfusch.push({k:'ls',save:5,l:'Gebrauchter LS vom Flohmarkt im Verteiler'}));
  S.mods=FB.mods.map(m=>({...m,on:m.k==='FI'}));S.built=true;buildMods();ov('#fbox',false);sfx.win();toast(`Verteiler bestückt ✓ Phasenschiene, N- und PE-Klemmen verdrahtet. Material: −${cost} €`,'good');refresh()};
$('#fX').onclick=()=>ov('#fbox',false);

/* ================= Prüfbefund ================= */
function measurable(){const live=LV.jobs.some(x=>circLive(x.i));if(S.phase==='iso')return!live;if(S.phase==='zs')return S.mods.every(m=>!(m.k==='HS'||m.k==='FI'||m.c!=null)||m.on);return false}
function meter(){if(S.phase!=='iso'&&S.phase!=='zs')return toast('Messgerät: Prüfbefund erst, wenn alle Stromkreise fertig sind.');
  if(S.pf&&S.phase==='iso'){S.pfusch.push({k:'proto',save:40,l:'Prüfbefund mit ausgedachten Werten'});toast('😈 Messen? Ach was. Du schreibst „alles ≥ 999 MΩ“ ins Protokoll und unterschreibst schwungvoll.','bad');S.phase='done';return setTimeout(finishLevel,1600)}
  const live=LV.jobs.some(x=>circLive(x.i));
  if(S.phase==='iso'){if(live)return toast('Isolationsmessung nur spannungsfrei! Erst ausschalten.','bad');return runMess('iso')}
  for(const m of S.mods)if((m.k==='HS'||m.k==='FI'||m.c!=null)&&!m.on)return toast(`Für Zs/FI-Test muss alles eingeschaltet sein: ${modName(m)}.`,'bad');
  runMess('zs')}
function runMess(kind){const r=rng(S.lv*100+(kind==='iso'?1:2));
  const rows=LV.jobs.map((j,i)=>{const ls=lsOf(i);if(kind==='iso')return[`F${i+1} ${j.n}`,`${Math.round(180+r()*400)} MΩ`,'≥ 1 MΩ','ok'];
    const zs=.35+r()*.9,lim=ls.r==='B10'?4.37:2.73;return[`F${i+1} ${j.n}`,`Zs ${fmt(zs,2)} Ω`,`≤ ${fmt(lim,2)} Ω (${ls.r})`,'ok']});
  if(kind==='zs')S.mods.filter(m=>m.k==='FI').forEach((f,k)=>rows.push([`FI ${k+1} (30 mA)`,`${Math.round(16+r()*14)} ms bei ${Math.round(19+r()*6)} mA`,'≤ 300 ms','ok']));
  $('#mT').textContent=kind==='iso'?'Isolationsmessung (500 V DC)':'Schleifenimpedanz & FI-Prüfung';
  $('#mP').textContent=kind==='iso'?'Gemessen zwischen L–PE und N–PE, alle Stromkreise.':'Schleifenimpedanz am entferntesten Punkt, FI mit Prüfstrom ausgelöst.';
  const tb=$('#mTbl');tb.innerHTML='<tr><th>Stromkreis</th><th>Messwert</th><th>Grenzwert</th><th></th></tr>';$('#mOk').disabled=true;ov('#mess',true);
  let k=0;const step=()=>{if(k>=rows.length){$('#mOk').disabled=false;$('#mOk').onclick=()=>{ov('#mess',false);if(kind==='iso'){S.phase='zs';toast('Isolation in Ordnung ✓ – jetzt alles einschalten für Zs und FI-Test.','good');refresh()}else finishLevel(rows)};return}
    const tr=document.createElement('tr');rows[k].forEach((c,i)=>{const td=document.createElement('td');td.textContent=i===3?'✓':c;if(i===3)td.className='ok';tr.appendChild(td)});tb.appendChild(tr);sfx.beep();k++;setTimeout(step,260)};step();
  if(kind==='zs'){S.mods.filter(m=>m.k==='FI').forEach(f=>{f.on=false;setLever(f)});setTimeout(()=>{sfx.click();updLamps()},300)}}
function inspect(){const PC={cable:.2,lust:.15,ls:.2,proto:.35},ab=[];let fine=0,kept=0;S.caught=0;
  for(const p of S.pfusch){if(Math.random()<PC[p.k]){const f=Math.max(30,p.save*3);fine+=f;S.caught++;ab.push(`❌ ${p.l} – erwischt! −${f} €`)}else{kept+=p.save;ab.push(`✅ ${p.l} – nicht aufgefallen (gespart: ${p.save} €)`)}}
  if(S.beers){if(Math.random()<.6){fine+=20;ab.push('🍺 Prüfer schnüffelt: „Riecht’s hier nach Bier?“ – Vermerk im Protokoll, −20 €')}else ab.push('🍺 Die Bierfahne hat der Prüfer zum Glück nicht bemerkt.')}
  if(!ab.length)ab.push(LV.service?'Der Kunde ist zufrieden und bietet dir einen Kaffee an.':'Prüfer Pingelig findet nichts. Er ist sichtlich enttäuscht.');
  else ab.unshift(`Abnahme durch Prüfer Pingelig${fine?` – Bußgeld gesamt −${fine} €`:''}:`);
  S.money-=fine;S.pen+=fine;return ab}
function finishLevel(){if(S.done)return;S.done=true;S.phase='done';const rk0=rank()[1];setTimeout(()=>{const rk=rank()[1];if(rk!==rk0){sfx.win();toast(`🎖 BEFÖRDERT: Du bist jetzt ${rk}! Mehr Lohn pro Auftrag (×${rank()[2].toFixed(2).replace('.',',')}).`,'good')}},1500);const ab=inspect();$('#abn').innerHTML=ab.map(x=>`<li>${x.replace(/</g,'&lt;')}</li>`).join('');if(S.caught&&!LV.service){S.done=false;return fireScene('pfusch')}sfx.win();confetti(220);const bonus=S.pen===0?150:0;S.money+=bonus;S.fb=true;
  const st=1+(S.deaths===0&&S.pen<=50?1:0)+(S.t<=LV.par?1:0);prog.stars[S.lv]=Math.max(prog.stars[S.lv]||0,st);
  prog.unlocked=Math.max(prog.unlocked,Math.min(LEVELS.length-1,S.lv+1));prog.money=S.money;saveProg();
  $('#endT').textContent=S.lv>=LEVELS.length-1?'Alle Level geschafft – Meisterbrief!':'Level geschafft!';
  $('#endP').innerHTML=`<span class="stars">${starStr(st)}</span><br><small>★ geschafft · ★ ohne Stromschlag, max. 50 € Abzug · ★ Zeit ${fmtT(S.t)} (Ziel ${fmtT(LV.par)})</small><br><b>${LV.name}</b> ${LV.service?'– alle Tickets erledigt':'abgenommen'}.<br>Lohn: ${S.earned} € · Material: −${S.parts} € · Sicherheitsbonus: ${S.bonus} €${bonus?' · Fehlerfrei-Bonus: '+bonus+' €':''} · Abzüge: −${S.pen} €<br>${LV.service?'':`Kabel verlegt: ${fmt(S.cableM)} m<br>`}Kontostand: <b>${S.money} €</b>`+(S.notes.length?`<br>Mängel: ${S.notes.map(x=>x.replace(/</g,'&lt;')).join(', ')}`:'');
  $('#nextL').style.display=S.lv>=LEVELS.length-1?'none':'';ov('#end',true);refresh()}
$('#nextL').onclick=()=>{ov('#end',false);if(COOP.on&&!COOP.host)return enterHub();goLevel(S.lv+1)};
$('#endMenu').onclick=()=>{ov('#end',false);enterHub()};

/* ================= Level starten ================= */
function headOn(on){head.visible=!!on;head.intensity=on?(UP('lamp')?2.6:1.4):0;head.distance=UP('lamp')?22:14;head.angle=UP('lamp')?.62:.55;$('#lampBtn').classList.toggle('on',on)}
function startLevel(i,o={}){const keepMoney=prog.money||0;endCut();MODE='level';clearDrive();room(.24,.05);
  Object.assign(S,{fiTested:false,firing:false,caught:0,fireWarn:0,lv:i,job:0,tk:0,phase:'jobs',money:keepMoney,pen:0,bonus:0,earned:0,lives:maxLives(),deaths:0,t:0,dying:null,parts:0,notes:[],busy:false,cableM:0,onBy:null,target:null,tool:S.tool||'hand',
    pirNear:false,svcFound:false,svcCirc:null,svcSeen:false,svcTried:false,trips:0,done:false,
    stress:clamp((o.stress!=null?o.stress:10)-(S.coffee?20:0),0,100),coffee:0,evT:70+Math.random()*40,streak:0,lastC:-1e9,sdC:0,snacks:UP('box')?4:2,pf:false,pfusch:[],beers:0,drunk:Math.min(S.drunk||0,30),melt:false,fb:false});S.t=o.t||0;
  cableCount=0;anims.length=0;buildLevel(i);
  const pd=LV.panel;if(pd.existing){S.built=true;S.mods=pd.existing.map(m=>({...m,p:m.k==='LS'?m.r:m.k,on:!m.off}));buildMods()}
  else{S.built=false;S.mods=[];FB.mods=[];FB.sel='HS'}
  P.x=LV.start[0];P.z=LV.start[1];P.yaw=LV.start[2];P.pitch=-.05;P.vx=P.vz=0;P.fl=0;P.y=0;
  headOn(i>0);if(LV.service)setupTicket(LV.tickets[0]);
  if(i===0&&DV.l1&&!S.wait){const f=footOf(DV.l1);putLadder(f.x+.25,f.z,DV.l1.fl,0)}
  setTool('hand');updLamps();refresh();hearts();
  $('#pfusch').classList.remove('on');updStress();S.wait=COOP.on&&!COOP.host;if(COOP.on){coopSend({t:'need',lv:i});if(COOP.host){COOP.last='';COOP.dirty=true}}if(S.wait)setTimeout(()=>{if(S.wait&&MODE==='level')toast('👷 Warte auf den Chef – sein Baustellenstand wird übernommen, sobald er da ist.')},3500);
  document.body.classList.remove('menu','hub','drive');['#start','#shop','#board','#coop','#end'].forEach(x=>ov(x,false));paused=false;
  toast(i===0?'Altbau: Verteiler hängt links an der Wand. Erst freischalten! Die Stehleiter steht schon unter der Deckenleuchte.':LV.service?'Nachtschicht, 23:40 Uhr. Kunde: „Der FI fliegt immer raus, alles dunkel!“ Verteiler im Flur.':`${LV.name}: Zuerst den leeren Verteiler bestücken.`)}
function openBoard(){$('#lvls').innerHTML=LEVELS.map((l,i)=>`<button data-l="${i}" ${i>prog.unlocked?'disabled':''} class="${i===prog.unlocked?'cur':''}"><b>${i+1}. ${l.name}</b><span>${l.sub}</span><span>${i>prog.unlocked?'gesperrt':l.service?l.tickets.length+' Störungen · Ziel '+fmtT(l.par):'Fläche '+((l.out[2]-l.out[0])*(l.out[3]-l.out[1]))+' m² · '+l.jobs.length+' Stromkreise · Ziel '+fmtT(l.par)}</span><span class="stars">${i>prog.unlocked?'':starStr(prog.stars[i]||0)}</span></button>`).join('');
  ov('#board',true)}
$('#boardX').onclick=()=>ov('#board',false);
$('#lvls').addEventListener('click',e=>{const b=e.target.closest('button');if(!b||b.disabled||!ready)return;ac();sfx.ok();ov('#board',false);goLevel(+b.dataset.l)});
/* Werkstatt-Shop */
const SHOP=[{k:'strip',n:'Automatik-Abisolierzange',d:'Ein Schnitt statt zwei, größerer Treffbereich',c:180},{k:'drill',n:'Profi-Bohrhammer',d:'Dosen in halber Zeit gebohrt',c:140},
  {k:'reel',n:'Kabelabroller',d:'Kabel doppelt so schnell gezogen',c:90},{k:'wago',n:'Wago-Großpackung',d:'Wago-Klemmen gratis – nie wieder Lüsterklemmen',c:120},
  {k:'box',n:'Jausenbox XXL',d:'4 statt 2 Jausen pro Auftrag',c:80},{k:'radio',n:'Baustellenradio',d:'Stress steigt 40 % langsamer',c:110},{k:'tuning',n:'Transporter-Tuning',d:'Schneller und lenkt besser',c:160},{k:'aid',n:'Erste-Hilfe-Kasten',d:'4 statt 3 Leben pro Einsatz',c:250},{k:'lamp',n:'LED-Stirnlampe Pro',d:'Heller und weiter – für Nachtschichten',c:70}];
function drawShop(){$('#shopM').textContent=`Kontostand: ${prog.money||0} €`;
  $('#shopL').innerHTML=SHOP.map(u=>`<button data-u="${u.k}" ${UP(u.k)||(prog.money||0)<u.c?'disabled':''} class="${UP(u.k)?'on':''}"><b>${u.n}</b>${u.d}<br><em>${UP(u.k)?'✓ gekauft':u.c+' €'}</em></button>`).join('')}
$('#shopL').addEventListener('click',e=>{const b=e.target.closest('button');if(!b||b.disabled)return;const u=SHOP.find(x=>x.k===b.dataset.u);prog.money-=u.c;prog.up[u.k]=1;saveProg();S.money=prog.money;sfx.win();drawShop();refresh()});
$('#shopX').onclick=()=>ov('#shop',false);

/* ================= Werkstatt (Lobby) ================= */
const COOP={on:false,host:false,conn:null,peer:null,dirty:false,applying:false,last:''};
function coopDirty(){if(COOP.on&&!COOP.applying&&!S.wait)COOP.dirty=true}
function updHubBoard(){if(!S.boardMesh)return;const c=document.createElement('canvas');c.width=1024;c.height=544;const x=c.getContext('2d');x.fillStyle='#f6f6f2';x.fillRect(0,0,1024,544);
  x.fillStyle='#1d4fa8';x.font='700 44px Barlow, sans-serif';x.fillText('AUFTRÄGE',36,62);{const rk=rank(),nx=RANKS.find(q=>q[0]>starSum());x.font='600 26px Barlow, sans-serif';x.fillStyle='#555';x.textAlign='right';x.fillText(`Rang: ${rk[1]}`+(nx?` · nächster: ${nx[1]} ab ${nx[0]} ★`:' · Maximum!'),990,58);x.textAlign='left'}x.font='500 30px Barlow, sans-serif';
  LEVELS.forEach((l,i)=>{const y=112+i*58,lock=i>prog.unlocked;x.fillStyle=lock?'#9a9a9a':'#222';x.fillText(`${i+1}. ${l.name}`,40,y);x.fillStyle='#c48a00';x.fillText(lock?'🔒':starStr(prog.stars[i]||0),780,y);
    if(!lock&&!prog.stars[i]){x.strokeStyle='#d02020';x.lineWidth=4;x.beginPath();x.ellipse(400,y-10,380,26,0,0,7);x.stroke()}});
  x.fillStyle='#555';x.font='italic 26px Barlow, sans-serif';x.fillText('Kundin Huber: „Bitte NICHT wieder die Katze erschrecken!“',36,530);
  const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;S.boardMesh.material.map=t;S.boardMesh.material.needsUpdate=true}
function enterHub(){endCut();MODE='hub';clearDrive();room(.12,.035);cableCount=0;anims.length=0;buildLevel(HUB);
  Object.assign(S,{lv:-1,phase:'hub',mods:[],built:true,dying:null,busy:false,job:0,money:prog.money||0,stress:0,target:null,lives:maxLives()});
  P.x=0;P.z=2.2;P.yaw=0;P.pitch=.02;P.fl=0;P.y=0;P.vx=P.vz=0;headOn(false);setTool('hand');$('#flash').style.opacity=0;
  document.body.classList.remove('menu','drive');document.body.classList.add('hub');['#start','#board','#end','#shop','#dead','#menu'].forEach(x=>ov(x,false));paused=false;
  updHubBoard();refresh();if(COOP.on&&COOP.host)coopSend({t:'hub'});
  toast(S.fb?'Feierabend in der Werkstatt. Das Bierkisterl steht rechts hinten.':'Werkstatt. Auftragstafel vorne, Material links, Kaffee und Koop-Funk rechts, Transporter draußen.')}
function goLevel(i){if(COOP.on&&COOP.host)coopSend({t:'start',lv:i});
  if(S.drunk>5){prog.money=(prog.money||0)-30;saveProg();toast('Du hast eine Fahne – der Lehrling fährt den Transporter. Taxi-Rückfahrt für dich: −30 €. Dafür steigst du gestresst aus.','bad');return setTimeout(()=>startLevel(i,{stress:30}),1800)}
  startDrive(i)}
function hubAction(a){sfx.click();
  if(a==='board'||a==='van'){if(COOP.on&&!COOP.host)return toast('Der Chef (Gastgeber) wählt den Auftrag. Warte auf ihn.');return openBoard()}
  if(a==='shop'){drawShop();return ov('#shop',true)}
  if(a==='beer'){S.drunk=(S.drunk||0)+30;prog.beers=(prog.beers||0)+1;saveProg();sfx.beer();const n=prog.beers;
    return toast(n===1?'Zisch! Das erste Feierabendbier. Du hast es dir verdient. 🍺':n%5===0?`Bier Nr. ${n}. Der Chef hängt einen Zettel ans Kisterl: „Wer trinkt, zahlt ein!“`:['Prost! Die Kollegen erzählen zum fünften Mal die Geschichte vom Stromschlag am Weidezaun.','Zisch. Ab jetzt fährt der Azubi.','Noch eins? Der Kasten wird erstaunlich schnell leer.'][n%3])}
  if(a==='coffee'){S.coffee=1;tone(200,.6,'sawtooth',.03);nz(1,.15,800,.6);return toast('Kaffee aus der Maschine, die seit 1998 nicht entkalkt wurde ☕ Nächster Auftrag: −20 Stress.','good')}
  if(a==='radio')return openCoop()}
/* ================= Stress, Jause, Bier ================= */
function updStress(){$('#stressB').style.width=(S.stress||0)+'%';$('#stressW').classList.toggle('hi',S.stress>70);$('#snack small').textContent=S.snacks;
  $('#promille').textContent=S.drunk>0?`${fmt(Math.min(1.8,.3+S.drunk/80),1)} ‰`:''}
function addStress(v){if(MODE!=='level')return;S.stress=clamp((S.stress||0)+v*(v>0&&UP('radio')?.6:1)*(v>0&&S.drunk>0?.5:1),0,100);updStress();if(S.stress>=100&&!S.melt)meltdown()}
function meltdown(){S.melt=true;{const p=camFwd(.5);p.y+=.12;for(let i=0;i<6;i++)setTimeout(()=>burst('dust',p,{n:12,col:0xf0f0f0,spd:.7,up:2,grav:1.2,drag:1.2,life:2,r:.3}),i*350)}S.busy=true;sfx.bad();buzz([200,100,200]);shake=1;const f=$('#flash');f.style.background='#ff8a00';f.style.transition='none';f.style.opacity=.5;requestAnimationFrame(()=>{f.style.transition='opacity 2s';f.style.opacity=0});
  toast('😤 NERVENZUSAMMENBRUCH! Du wirfst den Schraubendreher quer durch den Raum und brüllst die Wand an. 30 s Zwangspause.','bad');
  setTimeout(()=>{S.busy=false;S.melt=false;S.stress=55;S.t+=30;f.style.background='';updStress();toast('Durchatmen. Weiter geht’s.')},4000)}
$('#snack').onclick=()=>{if(MODE!=='level'||paused||S.busy)return;if(S.snacks<=0)return toast('Jausenbox leer. Mehr gibt’s im Werkstatt-Shop (Jausenbox XXL).');
  S.snacks--;S.stress=Math.max(0,S.stress-45);S.t+=20;sfx.munch();updStress();
  toast(['Leberkässemmel mit Gurkerl. Die Welt ist wieder in Ordnung. (−45 Stress, +20 s)','Extrawurstsemmel und ein Schluck aus der Thermoskanne. Durchatmen. (−45 Stress, +20 s)','Mamas Schnitzelbrot. Der Kollege ist neidisch. (−45 Stress, +20 s)'][S.snacks%3],'good')};
$('#pfusch').onclick=()=>{if(MODE!=='level')return;S.pf=!S.pf;$('#pfusch').classList.toggle('on',S.pf);sfx.click();
  toast(S.pf?'😈 Pfusch-Modus AN: Kabel quer über die Decke, Lüsterklemmen aus der Restekiste, Protokoll ausdenken. Billiger und schneller – solange Prüfer Pingelig nichts merkt.':'Pfusch-Modus aus. Wieder nach VDE.',S.pf?'bad':'');refresh()};
function drinkBeer(){if(MODE!=='level')return;S.beers++;{const p=camFwd(.5);p.y-=.18;burst('dust',p,{n:30,col:0xfff8e8,spd:.5,up:1.5,grav:-.8,drag:2,life:1.2,r:.08})}S.drunk=Math.min(170,(S.drunk||0)+60);S.stress=Math.max(0,S.stress-50);sfx.beer();updStress();
  toast(['Pssst – zisch! „Bedient euch“, hat der Kunde gesagt. Gilt doch auch für Bier, oder? (−50 Stress)','Zweites Bier. Die Adern sehen jetzt alle irgendwie braun aus.','Drittes Bier. Du duzt jetzt den Sicherungskasten.','Viertes Bier. Der Kollege nimmt dir den Akkuschrauber weg.'][Math.min(3,S.beers-1)]);
  if(Math.random()<.4)setTimeout(()=>{S.money-=30;S.pen+=30;S.notes.push('Beim Bier erwischt');money();toast('Kundin: „Trinken Sie etwa bei der Arbeit?!“ – Trinkgeld gestrichen, −30 €','bad')},2800)}
/* ================= Transporter-Fahrt ================= */
const DR={};
const OBT=[{k:'car',w:1.9,l:4.3,cost:40,st:12,msg:['Rums! Parkendes Auto gestreift. Zettel an die Scheibe: −40 €','Außenspiegel ab. Der gehörte natürlich einem Anwalt. −40 €']},
  {k:'cones',w:2.6,l:.7,cost:10,st:8,msg:['Baustellenhütchen umgenietet. Die Kollegen vom Tiefbau winken – mit dem Mittelfinger. −10 €']},
  {k:'bin',w:.8,l:.8,cost:15,st:8,msg:['Mistkübel erwischt. Der Biomüll klebt jetzt an der Windschutzscheibe. −15 €']},
  {k:'granny',w:1,l:1,cost:0,st:20,msg:['Vollbremsung! Pensionistin mit Rollator: „Ihr Handwerker immer!“ – und haut mit der Handtasche aufs Blech.']},
  {k:'bike',w:.8,l:1.8,cost:10,st:12,msg:['Radfahrer klopft aufs Dach und hält dir einen Vortrag über 1,5 m Abstand. −10 €']}];
const ONC={k:'onc',w:1.9,l:4.3,cost:60,st:18,msg:['FRONTAL! Gegenverkehr. Der andere Fahrer zeigt dir einen Vogel, die Versicherung zeigt dir die Rechnung. −60 €','Spiegel an Spiegel – klack. Der SUV-Fahrer brüllt was von „Handwerkern“. −60 €']};
function streetProps(len,r,night){const pm=new T.MeshStandardMaterial({color:0x3c4146,roughness:.5,metalness:.6}),lm=new T.MeshStandardMaterial({color:0xfff1c8,emissive:0xffe2a0,emissiveIntensity:night?2.2:.15});
  for(let z=20;z<len+30;z+=34){const sd=(Math.floor(z/34)%2)?1:-1,x=sd*4.3,g=new T.Group();g.position.set(x,0,-z);world.add(g);
    const p=mesh(new T.CylinderGeometry(.06,.09,5.4,10),pm);p.position.y=2.7;g.add(p);const arm=mesh(new T.BoxGeometry(1.2,.07,.07),pm);arm.position.set(-sd*.55,5.35,0);g.add(arm);
    const h=mesh(new T.BoxGeometry(.55,.12,.25),pm);h.position.set(-sd*1.1,5.3,0);g.add(h);const b=new T.Mesh(new T.PlaneGeometry(.45,.18),lm);b.rotation.x=Math.PI/2;b.position.set(-sd*1.1,5.23,0);g.add(b)}
  const zm=new T.MeshStandardMaterial({color:0xf0f0ea,roughness:.7});
  for(const z of[110,250,370]){for(let x=-3.4;x<=3.4;x+=.85){const st=new T.Mesh(new T.PlaneGeometry(.45,2.6),zm);st.rotation.x=-Math.PI/2;st.position.set(x,.021,-z);world.add(st)}
    const sg=signTri(night);sg.position.set(4.3,0,-z+3);world.add(sg)}
  for(const[z,t]of[[40,'30'],[200,'30'],[320,'ZONE']]){const g=new T.Group();g.position.set(-4.3,0,-z);world.add(g);const p=mesh(new T.CylinderGeometry(.035,.035,2.4,8),M.steel);p.position.y=1.2;g.add(p);
    const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');x.fillStyle='#fff';x.beginPath();x.arc(64,64,62,0,7);x.fill();x.fillStyle='#d01c1c';x.beginPath();x.arc(64,64,62,0,7);x.arc(64,64,48,0,7,true);x.fill();
    x.fillStyle='#111';x.font=t.length>2?'bold 30px sans-serif':'bold 58px sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText(t,64,67);
    const d=new T.Mesh(new T.CircleGeometry(.34,28),new T.MeshStandardMaterial({map:cTex(c),roughness:.5}));d.position.y=2.35;d.position.z=.03;g.add(d)}}
function signTri(night){const g=new T.Group();const p=mesh(new T.CylinderGeometry(.035,.035,2.4,8),M.steel);p.position.y=1.2;g.add(p);
  const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');x.fillStyle='#2a64c8';x.fillRect(0,0,128,128);x.fillStyle='#fff';x.beginPath();x.moveTo(64,10);x.lineTo(118,112);x.lineTo(10,112);x.fill();
  x.fillStyle='#111';x.beginPath();x.arc(64,52,8,0,7);x.fill();x.fillRect(58,62,12,24);x.fillRect(46,92,36,6);
  const d=new T.Mesh(new T.PlaneGeometry(.6,.6),new T.MeshStandardMaterial({map:cTex(c),roughness:.5,emissive:night?0x223355:0}));d.position.set(0,2.3,.03);g.add(d);return g}
function hubDetail(drum){
  // Werkbank mit Lochwand und Werkzeug-Silhouetten (hinten links)
  const wb=new T.Group();wb.position.set(-2.9,0,-3.62);world.add(wb);const top=mesh(boxUV(2,.06,.66),M.wood);top.position.y=.9;wb.add(top);
  [[-.95,-.28],[.95,-.28],[-.95,.28],[.95,.28]].forEach(([a,b])=>{const l=mesh(new T.BoxGeometry(.07,.88,.07),M.steel);l.position.set(a,.44,b);wb.add(l)});
  const sh=mesh(boxUV(1.9,.03,.55),M.wood);sh.position.y=.25;wb.add(sh);
  for(let i=0;i<4;i++){const b=mesh(new T.BoxGeometry(.38,.2,.3),[M.red,M.box,M.card,M.dark][i]);b.position.set(-.7+i*.46,.37,0);wb.add(b)}
  const vise=new T.Group();vise.position.set(.75,.93,.15);wb.add(vise);[[0,0,.18,.09,.12],[0,.08,.2,.04,.14]].forEach(([x,y,w,h,d])=>{const v=mesh(new T.BoxGeometry(w,h,d),M.blue||M.dark);v.position.set(x,y+h/2,0);vise.add(v)});
  const pc=document.createElement('canvas');pc.width=512;pc.height=256;const x=pc.getContext('2d');x.fillStyle='#c9a46a';x.fillRect(0,0,512,256);x.fillStyle='#8a6a3a';for(let i=12;i<512;i+=22)for(let j=12;j<256;j+=22){x.beginPath();x.arc(i,j,3,0,7);x.fill()}
  x.strokeStyle='#2a2a2a';x.lineWidth=5;x.lineJoin='round';const out=(f)=>{x.beginPath();f();x.stroke()};
  out(()=>{x.rect(40,40,18,110);x.moveTo(49,150);x.lineTo(49,215)});out(()=>{x.moveTo(100,40);x.lineTo(130,200);x.moveTo(150,40);x.lineTo(120,200)});out(()=>{x.rect(190,60,60,40);x.rect(205,100,30,90)});
  out(()=>{x.arc(330,110,55,0,7);x.moveTo(330,55);x.lineTo(330,165)});out(()=>{x.rect(420,40,50,170)});x.fillStyle='#2a2a2a';x.font='bold 22px sans-serif';x.fillText('Wer hat den Seitenschneider?!',150,245);
  const pb=new T.Mesh(new T.PlaneGeometry(2,1),new T.MeshStandardMaterial({map:cTex(pc),roughness:.8}));pb.position.set(0,1.6,-.3);wb.add(pb);
  const tools=[['W_Bohrer',[-.45,.94,.05],[0,.6,0]],['W_Messgeraet',[.2,.94,-.05],[-.5,0,0]],['W_Pruefer',[-.05,.94,.15],[Math.PI/2,0,1.1]]];
  for(const[n,p,r]of tools){const t=inst(n,()=>new T.Group());t.position.set(...p);t.rotation.set(...r);wb.add(t)}
  obstacles.push({x0:-3.95,x1:-1.85,z0:-4,z1:-3.25});
  // Wanduhr (echte Uhrzeit) und Urkunden-Wand (hinten rechts)
  const cc=document.createElement('canvas');cc.width=cc.height=256;const ct=cTex(cc);const drawClock=()=>{const x=cc.getContext('2d'),d=new Date();x.fillStyle='#fff';x.beginPath();x.arc(128,128,124,0,7);x.fill();x.lineWidth=10;x.strokeStyle='#1b1e22';x.stroke();
    for(let i=0;i<12;i++){const a=i/12*Math.PI*2;x.lineWidth=i%3?4:9;x.beginPath();x.moveTo(128+Math.sin(a)*96,128-Math.cos(a)*96);x.lineTo(128+Math.sin(a)*112,128-Math.cos(a)*112);x.stroke()}
    const hand=(a,l,w,c)=>{x.strokeStyle=c;x.lineWidth=w;x.lineCap='round';x.beginPath();x.moveTo(128,128);x.lineTo(128+Math.sin(a)*l,128-Math.cos(a)*l);x.stroke()};
    hand((d.getHours()%12+d.getMinutes()/60)/12*Math.PI*2,60,10,'#1b1e22');hand(d.getMinutes()/60*Math.PI*2,90,7,'#1b1e22');x.fillStyle='#c8231b';x.beginPath();x.arc(128,128,8,0,7);x.fill();ct.needsUpdate=true};
  drawClock();clearInterval(hubDetail.iv);hubDetail.iv=setInterval(drawClock,20000);
  const ck=new T.Mesh(new T.CircleGeometry(.24,40),new T.MeshStandardMaterial({map:ct,roughness:.4}));ck.position.set(2.5,2.45,-3.97);world.add(ck);
  const cs=document.createElement('canvas');cs.width=512;cs.height=256;const y=cs.getContext('2d');y.fillStyle='#f4efe0';y.fillRect(0,0,512,256);y.strokeStyle='#b08a3a';y.lineWidth=8;y.strokeRect(6,6,500,244);
  y.fillStyle='#1b1e22';y.textAlign='center';y.font='bold 30px serif';y.fillText('URKUNDE',256,52);y.font='20px serif';y.fillText('Hiermit wird bestätigt, dass',256,90);y.font='bold 34px sans-serif';y.fillText(rank()[1].toUpperCase(),256,136);
  y.font='20px serif';y.fillText(`${starSum()} von ${LEVELS.length*3} Sternen · Abnahmen bestanden`,256,176);y.fillStyle='#c48a00';y.font='28px sans-serif';y.fillText('★'.repeat(Math.min(10,starSum()))||'—',256,222);
  const ur=new T.Mesh(new T.PlaneGeometry(1.2,.6),new T.MeshStandardMaterial({map:cTex(cs),roughness:.6}));ur.position.set(2.5,1.75,-3.97);world.add(ur);
  const fr=mesh(new T.BoxGeometry(1.28,.68,.03),M.dark);fr.position.set(2.5,1.75,-3.99);world.add(fr);
  // Kabeltrommel-Stapel, Bodenmarkierung, Warnschild
  drum(-4.4,1.4);const d2=new T.Group();
  const ym=new T.MeshStandardMaterial({color:0xf2c200,roughness:.6});for(const[x0,z0,w,d]of[[-1.75,3.95,.12,3],[1.75,3.95,.12,3]]){const l=new T.Mesh(new T.PlaneGeometry(w,d),ym);l.rotation.x=-Math.PI/2;l.position.set(x0,.012,z0-d/2);world.add(l)}
  for(let i=0;i<8;i++){const st=new T.Mesh(new T.PlaneGeometry(.18,.5),new T.MeshStandardMaterial({color:i%2?0x1b1e22:0xf2c200,roughness:.6}));st.rotation.x=-Math.PI/2;st.rotation.z=.6;st.position.set(-1.5+i*.43,.013,3.7);world.add(st)}
  const ws=new T.Mesh(new T.PlaneGeometry(.5,.5),new T.MeshStandardMaterial({map:labelTex(['⚡','HOCHSPANNUNG','(Kaffeemaschine)'],256,256,{bg:'#f2c200',size:30,weight:700}),roughness:.6}));ws.position.set(4.97,1.7,-.6);ws.rotation.y=-Math.PI/2;world.add(ws)}
function obMesh(k,r){const g=new T.Group();
  if(k==='car'||k==='onc'){const c=inst('Auto',()=>{const q=new T.Group();const b=mesh(new T.BoxGeometry(1.8,1.1,4.2),M.grey);b.position.y=.6;q.add(b);return q});const col=new T.Color().setHSL(r(),.5,.35+r()*.2);
    c.traverse(o=>{if(o.isMesh&&o.material&&/Autolack/.test(o.material.name||'')){o.material=o.material.clone();o.material.color=col}});g.add(c)}
  else if(k==='cones'){for(let i=0;i<4;i++){const c=inst('Pylon',()=>{const q=new T.Group();const p=mesh(new T.ConeGeometry(.16,.55,20),new T.MeshStandardMaterial({color:0xff5a0a,roughness:.5}));p.position.y=.28;q.add(p);return q});c.position.x=-1.05+i*.7;g.add(c)}
    const bar=mesh(new T.BoxGeometry(2.4,.12,.04),new T.MeshStandardMaterial({color:0xd8261c,roughness:.5}));bar.position.y=.75;g.add(bar)}
  else if((k==='bin'||k==='granny'||k==='bike')&&A[{bin:'Mistkuebel',granny:'Oma',bike:'Radfahrer'}[k]]){const c=inst({bin:'Mistkuebel',granny:'Oma',bike:'Radfahrer'}[k]);if(k==='bike')c.rotation.y=Math.PI;if(k==='bin')c.rotation.y=r()*6.3;g.add(c)}
  else if(k==='bin'){const b=mesh(new T.CylinderGeometry(.34,.3,1.05,20),new T.MeshStandardMaterial({color:r()<.5?0x2b6e35:0x5a5d61,roughness:.6}));b.position.y=.52;g.add(b);const l=mesh(new T.BoxGeometry(.75,.06,.75),M.dark);l.position.y=1.07;g.add(l)}
  else if(k==='granny'){const coat=new T.MeshStandardMaterial({color:0x7a3c8f,roughness:.8});const b=mesh(new T.CylinderGeometry(.2,.28,1.1,14),coat);b.position.y=.6;g.add(b);
    const h=mesh(new T.SphereGeometry(.13,16,12),new T.MeshStandardMaterial({color:0xe9b99a,roughness:.7}));h.position.y=1.3;g.add(h);const hair=mesh(new T.SphereGeometry(.14,16,10,0,7,0,1.4),new T.MeshStandardMaterial({color:0xeeeeee,roughness:.9}));hair.position.y=1.33;g.add(hair);
    const ro=new T.Group();ro.position.set(0,0,-.45);g.add(ro);[[-.25],[.25]].forEach(([x])=>{const s=mesh(new T.CylinderGeometry(.015,.015,.85,6),M.alu);s.position.set(x,.43,0);ro.add(s);const w=mesh(new T.TorusGeometry(.07,.02,8,16),M.black);w.rotation.y=Math.PI/2;w.position.set(x,.07,0);ro.add(w)});
    const hb=mesh(new T.BoxGeometry(.55,.03,.03),M.alu);hb.position.y=.85;ro.add(hb)}
  else if(k==='bike'){[-.55,.55].forEach(z=>{const w=mesh(new T.TorusGeometry(.33,.03,8,24),M.black);w.rotation.y=Math.PI/2;w.position.set(0,.34,z);g.add(w)});const fr=mesh(new T.BoxGeometry(.05,.05,1.1),M.red);fr.position.y=.6;g.add(fr);
    const rider=mesh(new T.CylinderGeometry(.18,.2,.8,12),new T.MeshStandardMaterial({color:0xf2e600,roughness:.6}));rider.position.set(0,1.15,.1);rider.rotation.x=-.4;g.add(rider);const hd=mesh(new T.SphereGeometry(.15,14,10),new T.MeshStandardMaterial({color:0x2a7de1,roughness:.4}));hd.position.set(0,1.6,-.1);g.add(hd)}
  else if(k==='coffee'){const c=mesh(new T.CylinderGeometry(.18,.13,.45,16),new T.MeshStandardMaterial({color:0xf3efe6,roughness:.5}));c.position.y=1;g.add(c);const lid=mesh(new T.CylinderGeometry(.19,.19,.06,16),M.dark);lid.position.y=1.25;g.add(lid);g.userData.spin=1}
  else if(k==='brez'){const q=new T.Group();q.position.y=1;g.add(q);const kg=new T.SphereGeometry(.1,18,12);kg.scale(1,.8,2.6);const t=mesh(kg,new T.MeshStandardMaterial({color:0x7a4518,roughness:.55}));q.add(t);
    const sm=new T.MeshStandardMaterial({color:0xe8dcc0,roughness:.8});for(let i=0;i<26;i++){const sd=mesh(new T.SphereGeometry(.012,6,4),sm);const a=Math.random()*Math.PI,z=(Math.random()-.5)*.44;const rr=Math.sqrt(Math.max(0,1-(z/.26)**2));sd.position.set(Math.cos(a)*.1*rr,Math.sin(a)*.08*rr,z);q.add(sd)}
    for(let i=0;i<3;i++){const c=mesh(new T.BoxGeometry(.16,.012,.02),new T.MeshStandardMaterial({color:0xc89a5a,roughness:.7}));c.position.set(0,.078,-.12+i*.12);c.rotation.y=.5;q.add(c)}g.userData.spin=1}
  return g}
function house(x,z,r,night){const w=6+r()*3,d=7+r()*2,h=3+r()*3.5,g=new T.Group();g.position.set(x,0,z);world.add(g);
  const m=new T.MeshStandardMaterial({map:M.plaster.map,normalMap:M.plaster.normalMap||null,roughnessMap:M.plaster.roughnessMap||null,color:new T.Color().setHSL(.05+r()*.12,.25+r()*.3,.72+r()*.15),roughness:1});
  const b=mesh(boxUV(w,h,d),m);b.position.y=h/2;g.add(b);
  const sh=new T.Shape();sh.moveTo(-w/2-.35,0);sh.lineTo(w/2+.35,0);sh.lineTo(0,2+r()*1.5);sh.lineTo(-w/2-.35,0);
  const roof=mesh(new T.ExtrudeGeometry(sh,{depth:d+.6,bevelEnabled:false}),(r()<.6?M.roofR:M.roofG));roof.position.set(0,h,-d/2-.3);g.add(roof);
  const side=x<0?1:-1,fx=x+side*(w/2),ry=side*Math.PI/2,lit=night&&r()<.6;
  for(let fz=-d/2+1.2;fz<d/2-.8;fz+=1.9)for(let fy=1.1;fy<h-.6;fy+=2.2){const wy=fy+.5,wz=z+fz;
    DRI.put(lit?'winL':'win',fx+side*.03,wy,wz,ry,1,1,1);DRI.put('frame',fx,wy,wz,ry,1,1,1);DRI.put('sill',fx+side*.07,wy-.66,wz,ry,1,1,1);
    if(r()<.35)DRI.put('shut',fx+side*.03,wy,wz-.72,ry,1,1,1),DRI.put('shut',fx+side*.03,wy,wz+.72,ry,1,1,1)}
  DRI.put('door',fx+side*.04,1.05,z+(r()-.5)*(d-3),ry,1,1,1);DRI.put('plinth',x,.25,z,0,w+.06,.5,d+.06);
  if(r()<.7)DRI.put('chim',x+(r()-.5)*w*.4,h+1.2+r()*.5,z+(r()-.5)*d*.5,0,1,1,1);
  if(r()<.6)DRI.put('hedge',fx+side*1.1,.45,z,0,.6,.9,d*.85)}
const DRI={m:{},put(k,x,y,z,ry,sx,sy,sz){(this.m[k]=this.m[k]||[]).push(new T.Matrix4().compose(new V3(x,y,z),new T.Quaternion().setFromAxisAngle(new V3(0,1,0),ry),new V3(sx,sy,sz)))},
  build(night){const G0={};const G={win:[new T.PlaneGeometry(1,1.2),new T.MeshStandardMaterial({color:0x26384a,roughness:.08,metalness:.3})],winL:[new T.PlaneGeometry(1,1.2),new T.MeshStandardMaterial({color:0x26384a,emissive:0xffb860,emissiveIntensity:1.3,roughness:.2})],
    frame:[new T.BoxGeometry(1.16,1.36,.04),new T.MeshStandardMaterial({color:0xf2f0ea,roughness:.5})],sill:[new T.BoxGeometry(1.3,.06,.16),new T.MeshStandardMaterial({color:0xb9b4aa,roughness:.6})],
    shut:[new T.BoxGeometry(.42,1.3,.04),new T.MeshStandardMaterial({color:0x3f6b45,roughness:.7})],door:[new T.BoxGeometry(1.05,2.1,.08),new T.MeshStandardMaterial({color:0x6b4426,roughness:.6})],
    plinth:[new T.BoxGeometry(1,1,1),new T.MeshStandardMaterial({color:0x8d8a84,roughness:.9})],chim:[new T.BoxGeometry(.5,1.4,.5),new T.MeshStandardMaterial({color:0x8a3a2a,roughness:.8})],
    hedge:[new T.BoxGeometry(1,1,1),new T.MeshStandardMaterial({color:0x2f5d2a,roughness:1})],picket:[new T.BoxGeometry(.07,1,.03),new T.MeshStandardMaterial({color:0x7a6248,roughness:.9})],
    dash:G0.dash||[new T.PlaneGeometry(.15,2.6).rotateX(-Math.PI/2),new T.MeshBasicMaterial({color:0xf2f2ee})]};
    for(const k in this.m){const L=this.m[k];if(!L.length||!G[k])continue;const im=new T.InstancedMesh(G[k][0],G[k][1],L.length);L.forEach((m,i)=>im.setMatrixAt(i,m));im.castShadow=k!=='win'&&k!=='winL';im.receiveShadow=true;world.add(im)}this.m={}}};
function tree(x,z,r){if(A.Baum&&A.Tanne){const k=r(),sc=.75+r()*.5,ry=r()*6.28,t=r();const o=inst(k<.68?'Baum':'Tanne');o.position.set(x,0,z);o.rotation.y=ry;o.scale.set(sc*(.9+t*.2),sc,sc*(.9+t*.2));world.add(o);return}
  const t=mesh(new T.CylinderGeometry(.15,.2,2,8),M.wood);t.position.set(x,1,z);world.add(t);const c=mesh(new T.SphereGeometry(1.3+r()*.8,14,10),new T.MeshStandardMaterial({color:new T.Color().setHSL(.27+r()*.06,.45,.25+r()*.1),roughness:.9}));c.position.set(x,2.8+r(),z);world.add(c)}
function clearDrive(){document.body.classList.remove('drive');DR.on=false;scene.fog=null;engine(0);if(cam.fov!==70){cam.fov=70;cam.updateProjectionMatrix()}if(DR.lights){DR.lights.forEach(l=>cam.remove(l))}}
function startDrive(i){const L=LEVELS[i];MODE='drive';clearWorld();room(.03,0);world=new T.Group();scene.add(world);obstacles=[];interactables=[];DV={};lampLights=[];LV=null;
  applyTime(L.time);const night=L.time==='night',len=460,r=rng(i*131+7);
  Object.assign(DR,{near:0,on:true,i,len,z:0,x:1.75,tx:1.75,v:0,t:0,crash:0,obs:[],done:false,st:0,steer:0,said:{},name:L.name});
  S.money=prog.money||0;
  const road=mesh(scaleUV(new T.PlaneGeometry(8,len+90),2,(len+90)/4),M.asphalt,{cast:false});road.rotation.x=-Math.PI/2;road.position.set(0,.01,-(len)/2);world.add(road);
  {const n=Math.ceil((len+40)/7),im=new T.InstancedMesh(new T.PlaneGeometry(.14,3).rotateX(-Math.PI/2),new T.MeshStandardMaterial({color:0xe0e0d6,roughness:.6}),n),m=new T.Matrix4();for(let i=0;i<n;i++){m.makeTranslation(0,.02,-i*7);im.setMatrixAt(i,m)}im.receiveShadow=true;world.add(im)}
  [-4.6,4.6].forEach(x=>{const sw=mesh(boxUV(1.2,.15,len+90),M.concrete);sw.position.set(x,.075,-len/2);world.add(sw)});
  DRI.m={};
  for(let z=6;z<len+40;z+=10+r()*6)for(const sd of[-1,1]){if(r()<.3)tree(sd*(6.2+r()),-z,r);else house(sd*(9.5+r()*2),-z-3,r,night)}
  const goal=signMesh(`ZIEL: ${L.name.toUpperCase()}`,3.2,'#1b1e22');goal.material.map=labelTex([`ZIEL: ${L.name}`],1280,104,{bg:'#ffc400',fg:'#1b1e22',size:54,weight:700});goal.position.set(3.4,3,-len);world.add(goal);
  const post=mesh(new T.CylinderGeometry(.06,.06,3,8),M.steel);post.position.set(3.4,1.5,-len-.05);world.add(post);
  for(let z=45;z<len-25;z+=17+r()*13){const o=OBT[Math.floor(r()*OBT.length)],lane=r()<.5?-1.75:1.75,x=o.k==='cones'?lane:lane+(r()-.5)*.8,g=obMesh(o.k,r);g.position.set(x,0,-z);if(o.k==='bike')g.userData.vz=-4;if(o.k==='granny')g.userData.vx=(lane<0?1:-1)*.6;world.add(g);DR.obs.push({...o,g,x,z:-z,hit:false})}
  for(let z=70;z<len-30;z+=60+r()*40){const k=r()<.6?'coffee':'brez',g=obMesh(k,r),x=r()<.5?-1.75:1.75;g.position.set(x,0,-z);world.add(g);DR.obs.push({k,pick:1,w:1,l:1,g,x,z:-z,hit:false})}
  for(let z=90;z<len+120;z+=48+r()*40){const g=obMesh('onc',r),x=-1.75+(r()-.5)*.4;g.position.set(x,0,-z);g.userData.vz=7+r()*3;world.add(g);DR.obs.push({...ONC,g,x,z:-z,hit:false})}
  streetProps(len,r,night);DRI.build(night);scene.fog=new T.Fog(scene.background.clone(),70,230);
  DR.van=vanMesh();DR.van.rotation.y=Math.PI;world.add(DR.van);
  if(night||L.time==='dusk'){[-.7,.7].forEach(x=>{const l=new T.SpotLight(0xfff2d0,night?3:1.5,40,.5,.5,1.2);l.position.set(x,.8,-2.4);l.target.position.set(x*2,0,-20);DR.van.add(l,l.target)})}
  document.body.classList.remove('hub','menu');document.body.classList.add('drive');['#board','#end','#start','#shop'].forEach(x=>ov(x,false));paused=false;money();
  $('#dT').textContent=`Fahrt zu: ${L.name}`;toast('Lenken: Daumen links/rechts ziehen oder ◀ ▶. Nicht zu viel verbeulen – der Chef zählt mit!');sfx.horn()}
const RADIO=[[70,'📻 Chef: „Wo bleibst du? Der Kunde steht schon am Fenster!“'],[180,'📻 Radio: „…auf der B12 steht ein Transporter mit Warnblinker. Kollege, bist das du?“'],[290,'📻 Kollege: „Hast du die Wago-Klemmen eingepackt? … Hast du?“'],[390,'📻 Navi: „Sie haben Ihr Ziel fast erreicht. Vermutlich.“']];
function driveStep(dt){if(!DR.on)return;const D=DR;
  if(!paused&&!D.done){let s=0;if(keys.KeyA||keys.ArrowLeft||D.btn===-1)s-=1;if(keys.KeyD||keys.ArrowRight||D.btn===1)s+=1;if(s)D.tx=clamp(D.tx+s*dt*7,-3,3);
    const vt=UP('tuning')?19:15;D.v+=(vt-D.v)*Math.min(1,dt*.7);D.z+=D.v*dt;D.t+=dt;const px=D.x;D.x+=(D.tx-D.x)*Math.min(1,dt*(UP('tuning')?5:3.2));D.steer=(D.x-px)/Math.max(dt,1e-3);
    for(const[d,m]of RADIO)if(D.z>d&&!D.said[d]){D.said[d]=1;toast(m)}
    const vz=-D.z;
    for(const o of D.obs){const u=o.g.userData;if(u.vz&&!o.hit){o.z+=u.vz*dt;o.g.position.z=o.z}if(u.vx&&!o.hit){o.x+=u.vx*dt;if(Math.abs(o.x)>3.2)u.vx*=-1;o.g.position.x=o.x;if(o.k==='granny'&&o.g.children[0])o.g.children[0].rotation.y=u.vx>0?Math.PI/2:-Math.PI/2}if(u.spin)o.g.rotation.y+=dt*2;
      if(o.hit){if(u.fly){u.fly+=dt;o.g.position.y=Math.max(0,o.g.position.y+u.vy*dt);u.vy-=9.8*dt;o.g.rotation.x+=dt*4;o.g.position.x+=u.vx2*dt}continue}
      if(!o.pick&&!o.passed&&o.z>vz+o.l/2+2.3){o.passed=true;const gap=Math.abs(o.x-D.x)-(o.w/2+.95);if(gap<.6){D.near++;D.st-=4;sfx.whoosh();toast(['Knapp! 😎 (−4 Stress)','Das waren zwei Zentimeter. Profi.','Der Lack hat gezittert, das Blech nicht.','Wie im Film! 🎬'][D.near%4],'good')}}
      if(Math.abs(o.z-vz)<o.l/2+2.3&&Math.abs(o.x-D.x)<o.w/2+.95){o.hit=true;
        const op=new V3(o.x,.8,o.z);if(o.pick){burst('spark',op,{n:40,col:[0xffd84a,0xffffff],spd:2.5,grav:-1,life:.8,r:.3});o.g.visible=false;sfx.ok();if(o.k==='coffee'){D.st-=15;toast('Einen Verlängerten vom Bäcker geschnappt ☕ (−15 Stress)','good')}else{D.snack=(D.snack||0)+1;toast('Kornspitz vom Bäcker eingesammelt 🥖 (+1 Jause)','good')}continue}
        D.crash++;D.v*=.3;shake=.9;sfx.crash();burst('dust',op,{n:40,col:{car:0x555555,onc:0x555555,cones:0xff6a1a,bin:0x3c6b3a,granny:0xbba0c8,bike:0xf2e600}[o.k],vary:.2,spd:4,up:.8,life:1.4,r:.5});burst('spark',op,{n:30,col:[0xfff0b0,0xffffff],spd:5,life:.4});buzz([120,50,120]);D.st+=o.st;if(o.cost){S.money-=o.cost;prog.money=S.money;saveProg();money()}toast(o.msg[D.crash%o.msg.length],'bad');
        if(o.k==='onc'){u.vz=0}else if(o.k!=='car'){u.fly=.01;u.vy=4;u.vx2=(o.x-D.x>=0?1:-1)*3}}}
    $('#dBar').style.width=clamp(D.z/D.len)*100+'%';$('#dInfo').textContent=`${D.crash} ${D.crash===1?'Delle':'Dellen'} · ${D.near} knapp`;engine(D.v);$('#dTime').textContent=fmtT(D.t);
    if(D.z>=D.len){D.done=true;sfx.win();engine(0);const bon=D.crash?0:15+D.near*5;if(bon){S.money+=bon;prog.money=S.money;saveProg();money()}toast(D.crash?`Angekommen! ${fmtT(D.t)} · ${D.crash} ${D.crash===1?'Delle':'Dellen'} im Transporter. Der Chef wird sich freuen.`:`Angekommen in ${fmtT(D.t)} – ohne Kratzer! Chef legt ${bon} € Pünktlichkeitsbonus drauf.`,'good');
      setTimeout(()=>{const sn=D.snack||0;startLevel(D.i,{stress:clamp(10+D.st,0,90)});S.snacks+=sn;updStress()},1800)}}
  const vz=-D.z;D.van.position.set(D.x,0,vz);D.van.rotation.y=Math.PI-clamp(D.steer*.05,-.25,.25);D.van.rotation.z=clamp(D.steer*.01,-.05,.05);
  const sh=shake>0?(Math.random()-.5)*shake*.3:0;shake=Math.max(0,shake-dt);
  const fv=70+clamp(D.v/19)*9;if(Math.abs(cam.fov-fv)>.05){cam.fov=fv;cam.updateProjectionMatrix()}
  cam.position.set(D.x*.55+sh,3.2-clamp(D.v/19)*.25,vz+7.8-clamp(D.v/19)*.6);cam.lookAt(D.x*.75,1.1,vz-9);
  const sd=new V3(...LEVELS[D.i].sunDir);sun.position.set(D.x+sd.x,sd.y,vz+sd.z);sun.target.position.set(D.x,0,vz-8);Object.assign(sun.shadow.camera,{left:-25,right:25,top:25,bottom:-25,near:.5,far:60});sun.shadow.camera.updateProjectionMatrix()}
$('#dSkip').onclick=()=>{if(!DR.on||DR.done)return;DR.done=true;toast('Abkürzung über den Feldweg … du kommst gehetzt an.');setTimeout(()=>startLevel(DR.i,{stress:30}),900)};
for(const[id,v]of[['#steerL',-1],['#steerR',1]]){const b=$(id);b.addEventListener('pointerdown',e=>{e.preventDefault();DR.btn=v;ac()});['pointerup','pointercancel','pointerleave'].forEach(ev=>b.addEventListener(ev,()=>{if(DR.btn===v)DR.btn=0}))}

/* ================= Koop (WebRTC über PeerJS) ================= */
const CODEC='ABCDEFGHJKMNPQRSTUVWXYZ23456789';
function loadPeer(){return window.Peer?Promise.resolve():new Promise((ok,no)=>{const sc=document.createElement('script');sc.src='https://cdn.jsdelivr.net/npm/peerjs@1.5.4/dist/peerjs.min.js';sc.onload=ok;sc.onerror=()=>no(new Error('PeerJS'));document.head.appendChild(sc)})}
function coopStatus(t){$('#coopSt').textContent=t;document.body.classList.toggle('coop',COOP.on);$('#mate').classList.toggle('on',COOP.on);$('#mate').textContent=COOP.on?(COOP.host?'👷 Koop · du bist der Chef':'👷 Koop · beim Chef'):''}
function openCoop(){ov('#coop',true);coopStatus(COOP.on?(COOP.host?'Verbunden – du bist der Chef.':'Verbunden mit dem Chef.'):COOP.peer?'Warte auf Kollegen …':'Nicht verbunden.')}
$('#coopX').onclick=()=>ov('#coop',false);
$('#coopHost').onclick=async()=>{coopOff();coopStatus('Funkgerät wird eingeschaltet …');try{await loadPeer()}catch(e){return coopStatus('Funk-Bibliothek konnte nicht geladen werden. Internet prüfen.')}
  let code='';for(let i=0;i<5;i++)code+=CODEC[Math.floor(Math.random()*CODEC.length)];
  const peer=new Peer('unterspannung-'+code);COOP.peer=peer;COOP.host=true;
  peer.on('open',()=>{$('#coopCode').textContent=code;coopStatus('Raum offen. Sag deinem Kollegen den Code.')});
  peer.on('connection',c=>{if(COOP.conn){c.close();return}coopWire(c)});
  peer.on('error',e=>coopStatus('Funkfehler: '+(e.type||e.message)))};
$('#coopJoin').onclick=async()=>{const code=$('#coopIn').value.trim().toUpperCase();if(code.length!==5)return coopStatus('Der Code hat 5 Zeichen.');coopOff();coopStatus('Verbinde …');
  try{await loadPeer()}catch(e){return coopStatus('Funk-Bibliothek konnte nicht geladen werden. Internet prüfen.')}
  const peer=new Peer();COOP.peer=peer;COOP.host=false;
  peer.on('open',()=>coopWire(peer.connect('unterspannung-'+code,{reliable:true})));
  peer.on('error',e=>coopStatus(e.type==='peer-unavailable'?'Kein offener Raum mit diesem Code.':'Funkfehler: '+(e.type||e.message)))};
$('#coopOff').onclick=()=>{coopOff();coopStatus('Getrennt.')};
function coopOff(){try{COOP.conn&&COOP.conn.close()}catch(e){}try{COOP.peer&&COOP.peer.destroy()}catch(e){}Object.assign(COOP,{on:false,conn:null,peer:null,host:false,last:''});$('#coopCode').textContent='';removeMate();coopStatus('Nicht verbunden.')}
function coopWire(c){COOP.conn=c;
  c.on('open',()=>{COOP.on=true;sfx.ok();coopStatus(COOP.host?'Kollege ist da! Du bist der Chef: wähle an der Tafel den Auftrag.':'Verbunden! Der Chef wählt den Auftrag.');toast('👷 Koop verbunden!','good');if(LV)refresh();
    if(COOP.host&&MODE==='level')coopSend({t:'start',lv:S.lv,direct:1})});
  c.on('data',coopRecv);
  c.on('close',()=>{const was=COOP.on;COOP.on=false;COOP.conn=null;removeMate();if(was)toast('Koop-Verbindung getrennt.','bad');coopStatus('Getrennt.')});
  c.on('error',e=>coopStatus('Verbindungsfehler: '+e))}
function coopSend(m){if(COOP.on&&COOP.conn&&COOP.conn.open)try{COOP.conn.send(m)}catch(e){}}
function coopRecv(m){if(!m||!m.t)return;
  if(m.t==='start'){ov('#coop',false);ov('#board',false);ov('#end',false);if(m.direct)startLevel(m.lv);else startDrive(m.lv);toast('📻 Chef: „Neuer Auftrag – ab ins Auto!“');return}
  if(m.t==='fired'){if(MODE==='level'&&!S.firing&&!LV.hub)setTimeout(()=>fireScene('mate'),1200);else toast('📻 Dein Kollege wurde gerade vom Chef gefeuert.','bad');return}
  if(m.t==='hub'){if(MODE!=='hub')enterHub();return}
  if(m.t==='pos')return mateTo(m);
  if(m.t==='emo')return recvEmo(m);
  if(m.t==='need'){if(MODE==='level'&&S.lv===m.lv&&(COOP.host||!S.wait)){COOP.last='';COOP.dirty=true}return}
  if(m.t==='st'){if(MODE==='level'&&m.lv===S.lv)applyState(m.s);return}}
function snap(){const dev={};for(const id in DV){const d=DV[id];dev[id]={st:d.stage,m:d.map,f:d.fault?1:0,sc:d.scanned?1:0,mv:d.moved?1:0,on:d.on?1:0,te:d.tested?1:0,ve:d.verified?1:0,lo:d.loose?1:0,pc:d.pfC?1:0}}
  return{job:S.job,tk:S.tk,phase:S.phase,built:S.built,mods:S.mods.map(m=>({p:m.p,k:m.k,r:m.r,row:m.row,slot:m.slot,c:m.c,on:m.on})),dev,
    ladder:S.ladder?{x:S.ladder.x,z:S.ladder.z,fl:S.ladder.fl}:null,onBy:S.onBy?[...S.onBy]:null,svc:[S.svcFound,S.svcCirc,S.svcSeen,S.svcTried]}}
function applyState(s){COOP.applying=true;S.wait=false;
  try{const ch=s.built!==S.built||s.mods.length!==S.mods.length||s.mods.some((m,i)=>{const q=S.mods[i];return!q||q.p!==m.p||q.slot!==m.slot||q.row!==m.row||q.c!==m.c});
    S.built=s.built;if(ch){S.mods=s.mods.map(m=>({...m}));if(S.mods.length)buildMods()}else s.mods.forEach((m,i)=>{if(S.mods[i].on!==m.on){S.mods[i].on=m.on;setLever(S.mods[i])}});
    for(const id in s.dev){const d=DV[id],r=s.dev[id];if(!d)continue;
      if(r.mv&&!d.moved&&d.tan){d.g.position.addScaledVector(d.tan,.28);d.moved=true}
      d.scanned=!!r.sc;const o=d.stage,om=JSON.stringify(d.map);
      if(r.st>=1&&!d.cab&&!LV.service)layCable(d,r.pc?'pf':true);
      Object.assign(d,{stage:r.st,map:r.m,fault:!!r.f,on:!!r.on,tested:!!r.te,verified:!!r.ve,loose:!!r.lo,pfC:!!r.pc});
      if((o<0)!==(d.stage<0))rebuildBase(d);if(o!==d.stage||om!==JSON.stringify(d.map))rebuild(d);updRocker(d)}
    if(s.job>S.job){teamPay(S.job,s.job);for(let k=S.job;k<s.job&&k<LV.jobs.length;k++)plaster(LV.jobs[k])}if(LV.service&&s.tk>S.tk)teamPay(S.tk,s.tk);
    Object.assign(S,{job:s.job,tk:s.tk,phase:s.phase==='done'?S.phase:s.phase,onBy:s.onBy?new Set(s.onBy):null});[S.svcFound,S.svcCirc,S.svcSeen,S.svcTried]=s.svc;
    const L=s.ladder;if(!L&&S.ladder){world.remove(S.ladder.g);S.ladder=null}else if(L&&(!S.ladder||S.ladder.x!==L.x||S.ladder.z!==L.z))putLadder(L.x,L.z,L.fl,0);
    updLamps();refresh();if(s.phase==='done'&&!S.done)setTimeout(finishLevel,600)}
  finally{COOP.applying=false;try{COOP.last=JSON.stringify(snap())}catch(e){}}}
let mateG=null;
function removeMate(){if(mateG&&mateG.parent)mateG.parent.remove(mateG);mateG=null}
function mateTo(m){if(MODE==='drive'||m.mode!==MODE||(MODE==='level'&&m.lv!==S.lv)||!world){if(mateG)mateG.visible=false;return}
  if(!mateG||mateG.parent!==world){mateG=inst('Arbeiter',()=>{const g=new T.Group();const b=mesh(new T.CylinderGeometry(.2,.22,1.1,14),new T.MeshStandardMaterial({color:0x24406e,roughness:.8}));b.position.y=.95;g.add(b);
      const v=mesh(new T.CylinderGeometry(.215,.225,.45,14),new T.MeshStandardMaterial({color:0xff7a00,roughness:.6}));v.position.y=1.25;g.add(v);
      const h=mesh(new T.SphereGeometry(.12,16,12),new T.MeshStandardMaterial({color:0xe2b08f,roughness:.7}));h.position.y=1.65;g.add(h);
      const hm=mesh(new T.SphereGeometry(.14,16,10,0,7,0,1.5),new T.MeshStandardMaterial({color:0xf2c200,roughness:.4}));hm.position.y=1.7;g.add(hm);return g});
    const tag=signMesh('KOLLEGE',.9);tag.position.y=2.1;mateG.add(tag);mateG.userData.tag=tag;mateG.position.set(m.x,m.y,m.z);world.add(mateG)}
  mateG.visible=true;mateG.userData.to=m;if(m.tool&&mateG.userData.tl!==m.tool&&MODE==='level'){mateG.userData.tl=m.tool;const tn=(TOOLS.find(t=>t.id===m.tool)||{}).n||m.tool;const tg=mateG.userData.tag;tg.material.map.dispose();tg.material.map=labelTex([`KOLLEGE · ${tn.toUpperCase()}`],Math.round(1.6*400),104,{bg:'#1b1e22',fg:'#ffc400',size:54,weight:700});tg.scale.x=1.6/.9}}
let coopN=0;setInterval(()=>{if(!COOP.on)return;coopN++;
  if(coopN%3===0)coopSend({t:'pos',x:P.x,y:P.y,z:P.z,yaw:P.yaw,fl:P.fl,mode:MODE,lv:S.lv,tool:S.tool});
  if(MODE==='level'&&!S.wait&&(COOP.dirty||coopN%25===0)){COOP.dirty=false;const st=snap(),js=JSON.stringify(st);if(js!==COOP.last){COOP.last=js;coopSend({t:'st',lv:S.lv,s:st})}}},60);
function coopTick(dt){if(!COOP.on)return;
  if(mateG&&mateG.visible&&mateG.userData.to){const t=mateG.userData.to,k=Math.min(1,dt*8);mateG.position.x+=(t.x-mateG.position.x)*k;mateG.position.z+=(t.z-mateG.position.z)*k;mateG.position.y+=(t.y-mateG.position.y)*k;
    mateG.rotation.y=t.yaw+Math.PI;mateG.userData.tag.lookAt(cam.getWorldPosition(new V3()))}}

/* ================= Der Chef kommt: Rauswurf-Zwischensequenz ================= */
let CUT=null;
const FIRE_TXT={
  pfusch:{why:'Prüfer Pingelig hat deinen Pfusch gefunden und sofort den Chef angerufen.',say:['WO IS ER?!','PFUSCH?! IN MEINER FIRMA?!','DU BIST GEFEUERT!']},
  time:{why:'Viel zu lange gebraucht. Der Kunde hat beim Chef angerufen – dreimal.',say:['WAS DAUERT DENN DA SO LANG?!','DER KUNDE WARTET SEIT STUNDEN!','DU BIST GEFEUERT!']},
  mate:{why:'Dein Kollege hat Mist gebaut – und der Chef feuert gleich beide. Mitgehangen, mitgefangen.',say:['UND WO IS DER ANDERE?!','IHR STECKTS DOCH UNTER EINER DECKE!','IHR SEIDS BEIDE GEFEUERT!']},
  dead:{why:'Dreimal gegrillt an einem Tag. Die Versicherung hat beim Chef angerufen.',say:['DREIMAL GEGRILLT?!','WEISST DU, WAS DIE VERSICHERUNG KOSTET?!','DU BIST GEFEUERT!']}};
function bossMesh(){const g=new T.Group();
  const body=inst('Chef',()=>{const q=new T.Group();const ov=new T.MeshStandardMaterial({color:0x1f3f73,roughness:.75});const b=mesh(new T.SphereGeometry(.45,20,14),ov);b.scale.set(1,1.1,1);b.position.y=1.05;q.add(b);
    const h=mesh(new T.SphereGeometry(.2,18,12),new T.MeshStandardMaterial({color:0xe08a72,roughness:.6}));h.position.y=1.88;q.add(h);[-.15,.15].forEach(x=>{const l=mesh(new T.CylinderGeometry(.11,.12,.6,12),ov);l.position.set(x,.3,0);q.add(l)});return q});
  g.add(body);const arm=inst('Chef_arm',()=>{const q=new T.Group();const a=mesh(new T.CylinderGeometry(.08,.08,.65,10),new T.MeshStandardMaterial({color:0xc8d2dc}));a.position.y=-.33;q.add(a);const c=mesh(new T.BoxGeometry(.03,.32,.24),M.wood);c.position.set(0,-.8,.18);q.add(c);return q});
  arm.position.set(.4,1.58,0);g.add(arm);g.userData.arm=arm;return g}
function segHit(ax,az,bx,bz,o){let t0=0,t1=1;const dx=bx-ax,dz=bz-az;for(const[p,d,lo,hi]of[[ax,dx,o.x0,o.x1],[az,dz,o.z0,o.z1]]){if(Math.abs(d)<1e-9){if(p<=lo||p>=hi)return false;continue}let u=(lo-p)/d,v=(hi-p)/d;if(u>v)[u,v]=[v,u];t0=Math.max(t0,u);t1=Math.min(t1,v);if(t0>=t1)return false}return true}
function losClear(a,b){return!obstacles.some(o=>(o.fl==null||o.fl===0)&&segHit(a.x,a.z,b.x,b.z,{x0:o.x0+.02,x1:o.x1-.02,z0:o.z0+.02,z1:o.z1-.02}))}
function camSpot(d){const inw=new V3().subVectors(d.q,d.p).normalize(),lat=new V3(-inw.z,0,inw.x);
  for(const k of[2.3,1.9,2.8,1.5,1.1])for(const o of[.6,-.6,.3,-.3,0]){const c=d.q.clone().addScaledVector(inw,k).addScaledVector(lat,o);if(losClear(c,d.p)&&losClear(c,d.q.clone().addScaledVector(lat,.4))&&losClear(c,d.q.clone().addScaledVector(lat,-.4)))return new V3(c.x,1.55,c.z)}
  const c=d.p.clone().addScaledVector(inw,-2.6).addScaledVector(lat,.8);return new V3(c.x,1.7,c.z)}
function doorOf(){const [X0,Z0,X1,Z1]=LV.out,F=LV.floors?LV.floors[0].ext:LV.ext;
  for(const[side,ops]of Object.entries(F||{}))for(const o of ops||[]){if(o.win||o.y0>0)continue;
    if(side==='S')return{p:new V3(o.at,0,Z1+1.4),q:new V3(o.at,0,Z1-.9),c:new V3(o.at+.6,1.55,Z1-3.0)};
    if(side==='N')return{p:new V3(o.at,0,Z0-1.4),q:new V3(o.at,0,Z0+.9),c:new V3(o.at+.6,1.55,Z0+3.0)};
    if(side==='W')return{p:new V3(X0-1.4,0,o.at),q:new V3(X0+.9,0,o.at),c:new V3(X0+3.0,1.55,o.at+.6)};
    if(side==='E')return{p:new V3(X1+1.4,0,o.at),q:new V3(X1-.9,0,o.at),c:new V3(X1-3.0,1.55,o.at+.6)}}
  const f=new V3(-Math.sin(P.yaw),0,-Math.cos(P.yaw));return{p:new V3(P.x,0,P.z).addScaledVector(f,-6),q:new V3(P.x,0,P.z).addScaledVector(f,-3),c:new V3(P.x,1.55,P.z)}}
function bossSay(t){const el=$('#bossSay');el.textContent=t;el.classList.remove('on');void el.offsetWidth;el.classList.add('on');tone(95,.5,'sawtooth',.12);tone(70,.6,'square',.06,.08)}
function fireScene(kind){if(CUT||S.firing)return;S.firing=true;S.busy=true;S.done=true;S.phase='done';paused=false;joy=null;look=null;$('#joy').style.display='none';
  ['#end','#dead','#wire','#strip','#fb','#meter','#menu','#shop'].forEach(x=>{const e=$(x);if(e)ov(x,false)});document.body.classList.add('cut');
  const d=doorOf();d.c=camSpot(d);const boss=bossMesh();boss.position.copy(d.p);boss.rotation.set(0,Math.atan2(d.q.x-d.p.x,d.q.z-d.p.z),0);world.add(boss);
  CUT={t:0,kind,d,boss,said:0,hit:false,eye:new V3(P.x,fy(P.fl||0)+1.64,P.z),yaw:P.yaw,fl:fy(P.fl||0)};
  nz(.25,.9,300,.6);setTimeout(()=>nz(.3,.7,180,.5),90);shake=.6;buzz([80,40,80]);if(kind!=='mate')coopSend({t:'fired',kind})}
function cutStep(dt){const c=CUT;c.t+=dt;const t=c.t,b=c.boss,arm=b.userData.arm,tx=FIRE_TXT[c.kind];
  if(t<3.4){// Kamera am Eingang, Chef stapft herein
    const k=clamp((t-.5)/1.9),pos=new V3().lerpVectors(c.d.p,c.d.q,k);b.position.set(pos.x,Math.abs(Math.sin(t*7))*.05*(k>0&&k<1?1:0),pos.z);b.rotation.z=Math.sin(t*7)*.06*(k<1?1:0);
    if(k>0&&k<1&&Math.floor(t*3.5)!==c.step){c.step=Math.floor(t*3.5);nz(.12,.6,120,.5);shake=.25;buzz(30)}
    cam.position.copy(c.d.c);cam.lookAt(b.position.x,1.6,b.position.z);
    if(t>.7&&c.said<1){c.said=1;bossSay(tx.say[0])}if(t>2.5&&c.said<2){c.said=2;bossSay(tx.say[1]);arm.rotation.x=-1.4}}
  else{// Schnitt: Chef steht direkt vor dir
    if(!c.cut){c.cut=true;const f=new V3(-Math.sin(c.yaw),0,-Math.cos(c.yaw));b.position.set(c.eye.x+f.x*1.15,c.fl,c.eye.z+f.z*1.15);b.rotation.set(0,Math.atan2(c.eye.x-b.position.x,c.eye.z-b.position.z),0);arm.rotation.x=0;bossSay(tx.say[2]);shake=.3}
    const u=t-3.4;
    if(u<1.1)arm.rotation.x=-2.9*clamp(u/1);else if(u<1.3)arm.rotation.x=-2.9+2.5*clamp((u-1.1)/.15);
    if(u>=1.25&&!c.hit){c.hit=true;nz(.2,1,900,.8);tone(180,.25,'square',.2);tone(60,.5,'sine',.25);shake=1.4;buzz([250]);const f=$('#flash');f.style.background='#fff';f.style.transition='none';f.style.opacity=.85;requestAnimationFrame(()=>{f.style.transition='opacity 1.2s';f.style.opacity=0});
      for(let i=0;i<3;i++)setTimeout(()=>tone(1400+i*300,.12,'sine',.05),400+i*160)}
    const fall=clamp((u-1.3)/.9),e=1-Math.pow(1-fall,3);const sh=shake>0?(Math.random()-.5)*shake*.06:0;shake=Math.max(0,shake-dt);
    cam.position.set(c.eye.x+sh,c.eye.y-(c.eye.y-c.fl-.25)*e,c.eye.z);const hx=b.position.x,hz=b.position.z;cam.lookAt(hx,c.fl+1.8+e*.3,hz);cam.rotateZ(e*1.25);
    if(c.hit&&u<3.2&&frame%8===0){const p=camFwd(.5);p.y+=.15;burst('spark',p,{n:4,col:[0xffe14a,0xffffff],spd:.8,grav:0,drag:.5,life:.9,r:.25})}
    $('#cutDark').style.opacity=clamp((u-2.2)/1.2)*.85;
    if(u>3.6&&!c.done){c.done=true;showFired()}}}
function showFired(){const c=CUT,tx=FIRE_TXT[c.kind],lost=S.earned,dmg=c.kind==='pfusch'||c.kind==='mate'?0:100;S.money-=lost+dmg;prog.money=S.money;prog.fired=(prog.fired||0)+1;saveProg();money();
  $('#firedP').textContent=tx.why;
  $('#firedD').innerHTML=`Lohn für diesen Auftrag einbehalten: −${lost} €`+(dmg?`<br>Schaden & Ärger: −${dmg} €`:'')+(c.kind==='pfusch'?`<br>Bußgeld vom Prüfer: siehe unten`:'')+`<br>Kontostand: <b>${S.money} €</b><br><small>Rauswürfe bisher: ${prog.fired}</small>`;
  $('#firedA').innerHTML=c.kind==='pfusch'?$('#abn').innerHTML:'';ov('#fired',true)}
$('#firedB').onclick=()=>{ov('#fired',false);endCut();enterHub();setTimeout(()=>toast(['Der Chef hat sich beruhigt. „Morgen um 7 bist du da. Auf Bewährung.“','Die Sekretärin flüstert: „Er feuert jeden einmal im Monat. Morgen hat er’s vergessen.“','Der Chef knallt dir eine Leberkässemmel hin: „Iss was. Und dann arbeitest du ORDENTLICH.“'][(prog.fired||1)%3]),900)};
function endCut(){if(!CUT)return;if(CUT.boss.parent)CUT.boss.parent.remove(CUT.boss);CUT=null;S.firing=false;S.busy=false;document.body.classList.remove('cut');$('#cutDark').style.opacity=0;$('#bossSay').classList.remove('on')}
/* ================= Koop-Spaß ohne Sprachchat: Schnellchat, Ping, High Five, Teamwork ================= */
const QC=[['servus','👋','Servus!'],['passt','👍','Passt!'],['her','📍','Komm her!'],['hilfe','🆘','Hilfe!'],['prost','🍺','Prost!'],['lol','😂','Hahaha!'],['pfusch','😈','Pfuschen wir?'],['chef','😱','Der Chef kommt!'],['five','✋','High Five!']];
const TEAM=1.15;
$('#chatB').onclick=e=>{e.stopPropagation();if(!COOP.on)return openCoop();$('#chat').classList.toggle('show')};
$('#chat').innerHTML=QC.map(([k,i,t])=>`<button data-k="${k}"><b>${i}</b><span>${t}</span></button>`).join('');
$('#chat').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;$('#chat').classList.remove('show');sendEmo(b.dataset.k)});
function chatTex(txt){const c=document.createElement('canvas');c.width=512;c.height=160;const x=c.getContext('2d');x.fillStyle='rgba(255,255,255,.96)';x.strokeStyle='#1b1e22';x.lineWidth=8;
  x.beginPath();x.roundRect?x.roundRect(8,8,496,118,30):x.rect(8,8,496,118);x.fill();x.stroke();x.beginPath();x.moveTo(230,124);x.lineTo(256,156);x.lineTo(282,124);x.fill();
  x.fillStyle='#1b1e22';x.font='bold 58px sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText(txt,256,68);const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;return t}
function bubble(parent,txt,y=2.62){if(!parent)return;const old=parent.userData.bub;if(old)parent.remove(old);const s=new T.Sprite(new T.SpriteMaterial({map:chatTex(txt),depthTest:false,transparent:true}));
  s.scale.set(1.3,.4,1);s.position.y=y;s.renderOrder=20;parent.add(s);parent.userData.bub=s;const t0=clock;
  anims.push({t:0,dur:3.2,f(k){s.position.y=y+k*.25;s.material.opacity=k<.8?1:1-(k-.8)/.2;if(k>=1&&s.parent){s.parent.remove(s);if(parent.userData.bub===s)parent.userData.bub=null}}})}
function pingAt(p,own){if(!world)return;const g=new T.Group();g.position.copy(p);const mm=new T.MeshBasicMaterial({color:own?0x2f8cff:0xffc400,depthTest:false,transparent:true});
  const cone=new T.Mesh(new T.ConeGeometry(.16,.4,16),mm);cone.rotation.x=Math.PI;cone.renderOrder=21;g.add(cone);const ring=new T.Mesh(new T.RingGeometry(.25,.33,32),mm);ring.rotation.x=-Math.PI/2;ring.renderOrder=21;g.add(ring);world.add(g);
  anims.push({t:0,dur:6,f(k){cone.position.y=.9+Math.abs(Math.sin(k*30))*.3;ring.scale.setScalar(1+(k*12%1)*1.4);mm.opacity=k<.85?1:1-(k-.85)/.15;if(k>=1&&g.parent)g.parent.remove(g)}});tone(1320,.12,'sine',.07);tone(1760,.12,'sine',.06,.12)}
function aimPoint(){const ray=new T.Raycaster();ray.setFromCamera(new T.Vector2(0,0),cam);const h=ray.intersectObjects(world?world.children:[],true).find(i=>i.distance<25&&i.object.visible&&i.object.material!==M.hit&&!(i.object.material&&(i.object.material.visible===false||i.object.material.depthTest===false)));
  return h?h.point.clone():new V3(P.x,fy(P.fl||0),P.z)}
function sendEmo(k){const q=QC.find(x=>x[0]===k);if(!q)return;const m={t:'emo',k};
  if(k==='her'&&MODE!=='drive'){const p=aimPoint();m.p=[p.x,p.y,p.z];pingAt(p,true)}
  if(k==='five')COOP.five=clock;
  coopSend(m);toast(`Du: ${q[1]} ${q[2]}`);tone(880,.08,'sine',.06);if(k==='five')checkFive(true)}
function recvEmo(m){const q=QC.find(x=>x[0]===m.k);if(!q)return;tone(660,.1,'sine',.08);tone(990,.12,'sine',.07,.1);buzz(40);
  toast(`👷 Kollege: ${q[1]} ${q[2]}`);if(mateG&&mateG.visible)bubble(mateG,`${q[1]} ${q[2]}`);
  if(m.k==='her'&&m.p)pingAt(new V3(...m.p),false);
  if(m.k==='five'){COOP.mfive=clock;checkFive(false)}
  if(m.k==='prost'&&MODE==='level')addStress(-3)}
function checkFive(){if(!COOP.five||!COOP.mfive||Math.abs(COOP.five-COOP.mfive)>3)return;COOP.five=COOP.mfive=0;
  const near=!mateG||!mateG.visible||Math.hypot(mateG.position.x-P.x,mateG.position.z-P.z)<3;
  if(!near)return toast('✋ … ins Leere. Ihr steht zu weit auseinander!');
  nz(.12,.9,3000,1.2);setTimeout(()=>nz(.08,.5,2500,1),60);confetti(90);toast('✋✋ HIGH FIVE! Teamgeist +100 · −15 Stress','good');if(MODE==='level')addStress(-15)}
function teamPay(from,to){if(!COOP.on||from>=to)return;let sum=0;
  for(let k=from;k<to&&k<(LV.service?LV.tickets.length:LV.jobs.length);k++){const p=Math.round((LV.service?140:payFor(LV.jobs[k]))*rank()[2]*TEAM);sum+=p}
  if(sum){S.money+=sum;S.earned+=sum;money();confetti(40);toast(`🤝 Teamwork! Dein Kollege hat einen Stromkreis fertig – Lohn für euch beide: +${sum} €`,'good')}}
/* ================= Eingabe ================= */
const keys={};addEventListener('keydown',e=>{keys[e.code]=true;if(e.code==='KeyE'||e.code==='Space')useCenter();const n=+e.key;if(n>=1&&n<=TOOLS.length)setTool(TOOLS[n-1].id);if(e.code==='Escape')openMenu()});
addEventListener('keyup',e=>keys[e.code]=false);
let joy=null,look=null;const joyEl=$('#joy'),joyI=$('#joy i');
cv.addEventListener('pointerdown',e=>{if(paused)return;ac();if(MODE==='drive'){DR.drag={id:e.pointerId,x:e.clientX,tx:DR.tx};return}const left=e.pointerType!=='mouse'&&e.clientX<innerWidth*.42;
  if(left&&!joy){joy={id:e.pointerId,x:e.clientX,y:e.clientY,dx:0,dy:0};joyEl.style.display='block';joyEl.style.left=e.clientX+'px';joyEl.style.top=e.clientY+'px';joyI.style.transform='';$('#joyGhost').style.opacity=0}
  else if(!look)look={id:e.pointerId,x:e.clientX,y:e.clientY,t:performance.now(),m:0};try{cv.setPointerCapture(e.pointerId)}catch(_){}});
cv.addEventListener('pointermove',e=>{if(MODE==='drive'){if(DR.drag&&e.pointerId===DR.drag.id)DR.tx=clamp(DR.drag.tx+(e.clientX-DR.drag.x)/60,-3,3);return}
  if(joy&&e.pointerId===joy.id){let dx=e.clientX-joy.x,dy=e.clientY-joy.y;const l=Math.hypot(dx,dy),mx=52;if(l>mx){dx*=mx/l;dy*=mx/l}joy.dx=dx/mx;joy.dy=dy/mx;joyI.style.transform=`translate(${dx}px,${dy}px)`}
  else if(look&&e.pointerId===look.id){const dx=e.clientX-look.x,dy=e.clientY-look.y;look.x=e.clientX;look.y=e.clientY;look.m+=Math.abs(dx)+Math.abs(dy);
    const s=e.pointerType==='mouse'?.0042:.0058;P.yaw-=dx*s;P.pitch=clamp(P.pitch-dy*s,-1.45,1.45)}});
const up=e=>{if(DR.drag&&e.pointerId===DR.drag.id){DR.drag=null;return}if(joy&&e.pointerId===joy.id){joy=null;joyEl.style.display='none';$('#joyGhost').style.opacity=1}
  else if(look&&e.pointerId===look.id){if(look.m<12&&performance.now()-look.t<400)tapAt(e.clientX,e.clientY);look=null}};
cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);
const ray=new T.Raycaster();ray.far=2.6;
function pick(nx,ny){ray.setFromCamera({x:nx,y:ny},cam);const h=ray.intersectObjects(interactables,false).find(h=>(h.object.userData.fl||0)===P.fl);return h?h.object:null}
function tapAt(x,y){const o=pick(x/innerWidth*2-1,-(y/innerHeight)*2+1);if(o)interact(o)}
function useCenter(){if(paused||MODE==='drive')return;ac();const o=pick(0,0);if(o)interact(o)}
$('#use').addEventListener('click',useCenter);
function describe(o){const it=o.userData.it;if(it.type==='hub')return HUBN[it.a];if(it.type==='beer')return'Bierkisterl vom Kunden';if(it.type==='fitest')return'FI-Prüftaste T';if(it.type==='mod'){const m=S.mods[it.i];return`${modName(m)} · ${m.on?'EIN':'AUS'}`}
  if(it.type==='panel')return S.built?'Verteiler':'Verteiler (leer)';const d=DV[it.id];return`${d.label} · ${LV.service?'in Betrieb':d.stage===-1&&d.scanned?'geprüft':['markiert','leer','Kabel','abisoliert','montiert'][d.stage+1]}`}
function openMenu(){if($('#start').classList.contains('show')||document.querySelector('.ov.show'))return;ov('#menu',true)}
$('#pause').onclick=openMenu;$('#resume').onclick=()=>ov('#menu',false);$('#toMenu').onclick=()=>{ov('#menu',false);enterHub()};
$('#lampBtn').onclick=()=>{headOn(head.intensity===0);sfx.click()};
function goFull(){const d=document.documentElement;try{const p=d.requestFullscreen?d.requestFullscreen({navigationUI:'hide'}):null;p&&p.then(()=>screen.orientation&&screen.orientation.lock&&screen.orientation.lock('landscape').catch(()=>{})).catch(()=>{})}catch(e){}}
$('#fs').onclick=goFull;
$('#snd').textContent='Ton: '+(prog.mute?'Aus':'An');$('#snd').onclick=()=>{prog.mute=!prog.mute;saveProg();if(MG)MG.gain.value=prog.mute?0:1;$('#snd').textContent='Ton: '+(prog.mute?'Aus':'An')};
let Q=typeof prog.q==='number'?prog.q:(matchMedia('(pointer:coarse)').matches?1:2);const QN=['Schnell','Mittel','Hoch'];
function applyQ(){PR=Math.min(devicePixelRatio||1,[1,1.3,1.75][Q]);R.setPixelRatio(PR);const st=Q===2?T.PCFSoftShadowMap:T.PCFShadowMap;
  if(R.shadowMap.type!==st){R.shadowMap.type=st;scene.traverse(o=>{if(o.material)[].concat(o.material).forEach(m=>m.needsUpdate=true)})}
  const ms=[512,1024,2048][Q];if(sun.shadow.mapSize.x!==ms){sun.shadow.mapSize.set(ms,ms);if(sun.shadow.map){sun.shadow.map.dispose();sun.shadow.map=null}}
  $('#q').textContent='Grafik: '+QN[Q];resize();R.shadowMap.needsUpdate=true}
$('#q').onclick=()=>{Q=(Q+2)%3;prog.q=Q;saveProg();applyQ()};applyQ();
let FPSN=0,FPST=0;$('#fpsB').textContent='FPS: '+(prog.fps?'an':'aus');$('#fpsB').onclick=()=>{prog.fps=!prog.fps;saveProg();$('#fpsB').textContent='FPS: '+(prog.fps?'an':'aus');$('#fps').style.display=prog.fps?'block':'none'};$('#fps').style.display=prog.fps?'block':'none';

/* Ziel-Markierung */
const marker=new T.Mesh(new T.ConeGeometry(.035,.09,16),new T.MeshBasicMaterial({color:0xffc400}));scene.add(marker);

/* ================= Schleife ================= */
function resize(){R.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;cam.fov=cam.aspect<1?82:70;cam.updateProjectionMatrix()}
addEventListener('resize',resize);resize();
function collide(){if(!LV)return;const[X0,Z0,X1,Z1]=LV.out;
  for(const o of obstacles){if(o.fl!=null&&o.fl!==P.fl)continue;const r=.24,cx=clamp(P.x,o.x0,o.x1),cz=clamp(P.z,o.z0,o.z1),dx=P.x-cx,dz=P.z-cz,d=Math.hypot(dx,dz);
    if(d<r){if(d<1e-5){P.z+=r}else{P.x=cx+dx/d*r;P.z=cz+dz/d*r}}}
  P.x=clamp(P.x,X0-4,X1+4);P.z=clamp(P.z,Z0-4,Z1+4);
  const st=LV.stair;if(st&&P.x>st.x0&&P.x<st.x1&&P.z>st.z0&&P.z<st.z1){const t=clamp((P.x-st.x0)/(st.x1-st.x0));P.y=t*fy(1);P.fl=t>.5?1:0}else P.y=fy(P.fl)}
let last=performance.now(),frame=0,slow=0,clock=0;
// Baustellen-Ereignisse: kleine Überraschungen alle ~1,5–2 min, nie während Zwischensequenzen
function siteEvent(){const E=[
  ()=>{addStress(-20);tone(520,.1,'sine',.05);toast('☕ Die Kundin bringt dir einen Kaffee. „Sie schauen so gestresst aus.“ −20 Stress','good')},
  ()=>{addStress(8);sfx.drill(1.6);shake=.25;toast('🔨 Der Nachbar stemmt seine Fliesen runter. Ausgerechnet jetzt. +8 Stress','bad')},
  ()=>{S.snacks++;updStress();tone(700,.08,'sine',.05);toast('🥐 Die Oma von nebenan bringt Kipferl vorbei. +1 Brotzeit','good')},
  ()=>{S.money+=12;S.earned+=12;money();tone(880,.06,'square',.05);toast('🪙 Kupferreste vom Abbruch zum Schrotthändler – +12 €','good')},
  ()=>{for(let i=0;i<4;i++)tone([523,659,784,1047][i],.14,'triangle',.04,i*.15);addStress(-10);toast('📻 Im Baustellenradio läuft dein Lieblingslied. −10 Stress','good')},
  ()=>{if(S.streak>1){S.money+=15;S.earned+=15;money();toast('📞 Chef: „Hab gehört, du bist im Akkord unterwegs. Passt! +15 €“','good')}else{addStress(6);toast('📞 Chef: „Und? Läuft’s? Ich zahl dich nicht fürs Schauen!“ +6 Stress','bad')}}];
  E[Math.floor(Math.random()*E.length)]()}
function loop(now){requestAnimationFrame(loop);const dt=Math.min(.05,(now-last)/1000);last=now;clock+=dt;frame++;
  coopTick(dt);fxStep(dt);if(MOTES.length)motesStep(clock);
  R.shadowMap.needsUpdate=MODE==='drive'||!!CUT||frame%6===0;
  if(prog.fps){FPSN++;FPST+=dt;if(FPST>.5){$('#fps').textContent=`${Math.round(FPSN/FPST)} FPS · ${QN[Q]} · ${PR.toFixed(2)}x · ${R.info.render.calls} DC`;FPSN=0;FPST=0}}
  if(CUT&&MODE==='level'){cutStep(dt);R.render(scene,cam);return}
  if(MODE==='drive'){driveStep(dt);for(let i=anims.length-1;i>=0;i--){const a=anims[i];a.t+=dt;const k=Math.min(1,a.t/a.dur);a.f(k,dt);if(k>=1)anims.splice(i,1)}R.render(scene,cam);return}
  if(MODE==='level'&&!paused&&!S.dying&&S.phase!=='done'){S.stress=clamp(S.stress+dt*.3*(UP('radio')?.6:1)*(S.drunk>0?.5:1),0,100);if(frame%30===0)updStress();if(S.stress>=100&&!S.melt)meltdown()}
  let dk=0;if(S.drunk>0){if(!paused)S.drunk-=dt;dk=clamp(S.drunk/40);if(!paused)P.yaw+=Math.sin(clock*.7)*dt*.22*dk}
  if(frame%10===0){const on=S.drunk>0;document.body.classList.toggle('drunk',on);if(on)document.body.style.setProperty('--blur',(dk*1.8).toFixed(2)+'px');if(MODE==='level'&&frame%30===0)$('#promille').textContent=on?`${fmt(Math.min(1.8,.3+S.drunk/80),1)} ‰`:''}
  if(!paused&&LV){let f=0,s=0;if(joy){f=-joy.dy;s=joy.dx}if(keys.KeyW||keys.ArrowUp)f+=1;if(keys.KeyS||keys.ArrowDown)f-=1;if(keys.KeyD)s+=1;if(keys.KeyA)s-=1;
    if(keys.ArrowLeft)P.yaw+=1.8*dt;if(keys.ArrowRight)P.yaw-=1.8*dt;const l=Math.hypot(f,s);if(l>1){f/=l;s/=l}
    const sp=LV.out[2]-LV.out[0]>12?2.4:1.8,sy=Math.sin(P.yaw),cy=Math.cos(P.yaw),tx=(-sy*f+cy*s)*sp,tz=(-cy*f-sy*s)*sp;
    P.vx+=(tx-P.vx)*Math.min(1,dt*10);P.vz+=(tz-P.vz)*Math.min(1,dt*10);P.x+=P.vx*dt;P.z+=P.vz*dt;collide();const ob=P.bob;P.bob+=Math.hypot(P.vx,P.vz)*dt*5.5;if(Math.floor(ob/Math.PI)!==Math.floor(P.bob/Math.PI)&&Math.hypot(P.vx,P.vz)>.6)sfx.step()}
  const spd=Math.min(1,Math.hypot(P.vx,P.vz)),bob=Math.sin(P.bob*2)*.018*spd;shake=Math.max(0,shake-dt);const sh=(shake>0?(Math.random()-.5)*shake*.05:0)+(MODE==='level'&&S.stress>70?(Math.random()-.5)*.004*(S.stress-70)/30:0);
  let fall=0;if(S.dying){S.dying.t+=dt*(S.dying.up!=null?-1.2:1.3);S.dying.t=clamp(S.dying.t,0,1);const k=S.dying.t;fall=k<1?1-Math.pow(1-k,3):1;if(S.dying.up!=null&&k<=0)fall=0}
  P.lift+=((LV&&onLadder()?1:0)-P.lift)*Math.min(1,dt*5);
  cam.position.set(P.x+sh,P.y+1.64+P.lift*.72+bob-fall*1.32,P.z+sh);cam.rotation.set(P.pitch+sh+fall*.5+Math.sin(clock*1.7)*.02*dk,P.yaw,Math.sin(P.bob)*.004+fall*1.35+Math.sin(clock*1.1)*.06*dk,'YXZ');
  for(const k in VM){const v=VM[k];if(v.visible){const b=v.userData.base;const u=Math.sin(Math.min(1,USEK)*Math.PI);v.position.set(b.x+Math.sin(P.bob)*.006-u*.012,b.y+bob*.6+Math.sin(clock*1.6)*.003+u*.018,b.z-u*.06)}}USEK=Math.max(0,USEK-dt*4.5);
  for(let i=anims.length-1;i>=0;i--){const a=anims[i];a.t+=dt;const k=Math.min(1,a.t/a.dur);a.f(k,dt);if(k>=1)anims.splice(i,1)}
  if(S.target&&S.ladder&&S.target===S.ladder.g&&!paused){marker.visible=true;marker.position.set(S.ladder.x,fy(S.ladder.fl)+1.2+Math.sin(clock*4)*.03,S.ladder.z);marker.rotation.set(Math.PI,clock*2,0)}
  else if(S.target&&!paused&&LV){marker.visible=true;const tp=new V3().setFromMatrixPosition(S.target.matrixWorld);const d=Object.values(DV).find(x=>x.g===S.target);
    const n=d?d.n:new V3(0,0,1).applyQuaternion(S.target.getWorldQuaternion(new T.Quaternion()));const ceil=n.y<-.5;
    marker.position.copy(tp).addScaledVector(n,ceil?0:.12).add(new V3(0,ceil?-.25:.16,0)).add(new V3(0,Math.sin(clock*4)*.02,0));marker.rotation.set(ceil?0:Math.PI,clock*2,0)}else marker.visible=false;
  if(!paused&&frame%3===0){const o=pick(0,0);$('#cross').classList.toggle('on',!!o);const tip=$('#tip');if(o){tip.style.display='block';tip.textContent=describe(o)}else tip.style.display='none';$('#use').setAttribute('aria-disabled',o?'false':'true')}
  if(MODE==='level'&&!paused&&!S.dying&&S.phase!=='done'){S.t+=dt;if(!LV.hub&&!S.fireWarn&&S.t>LV.par){S.fireWarn=1;tone(880,.15,'sine',.08);tone(880,.15,'sine',.08,.3);toast('📞 Chef am Telefon: „Bist du immer noch nicht fertig?! Wenn ich vorbeikommen muss, dann gnade dir Gott!“','bad')}if(!LV.hub&&S.fireWarn===1&&S.t>LV.par*1.3){S.fireWarn=2;toast('📞 Chef: „Ich sitz schon im Auto!“ – noch ein paar Minuten …','bad')}if(!LV.hub&&S.t>LV.par*1.5&&!S.firing)fireScene('time');if(!LV.hub&&!CUT&&!S.busy&&!S.firing&&(S.evT-=dt)<=0){S.evT=80+Math.random()*50;siteEvent()}if(frame%20===0){const c=$('#clock');c.textContent=fmtT(S.t);c.classList.toggle('over',S.t>LV.par)}}
  if(LV&&!paused&&frame%15===0){const j=LV.jobs.find(x=>x.type==='pir');if(j){const p=DV[j.sw[0]];const near=Math.hypot(P.x-p.g.position.x,P.z-p.g.position.z)<6.5&&P.z>LV.out[3]+.3;
    if(near!==!!S.pirNear){S.pirNear=near;updLamps()}
    if(near&&p.stage===3&&circLive(j.i)&&chainMounted(p)&&evalDev(p)==='bad'&&!p.fault){p.fault=true;toast(badMsg(p),'bad');refresh()}
    if(near&&j.i===S.job&&j.lamps.every(id=>DV[id].lit))complete('Bewegungsmelder erkennt dich – Außenlicht geht an ✓')}}
  if(ST.d&&$('#strip').classList.contains('show')){ST.t+=dt*ST.sp;ST.x=(Math.sin(ST.t*2.2)+1)/2;$('#mark').style.left=ST.x*100+'%'}
  if(!LV){cam.position.set(Math.sin(clock*.1)*2,1.6,Math.cos(clock*.1)*2)}
  R.render(scene,cam);
  if(!paused){if(dt>1/38)slow+=dt;else slow=Math.max(0,slow-dt*.5);if(slow>2.5&&PR>1){PR=Math.max(1,PR-.25);R.setPixelRatio(PR);resize();slow=0}}}

let ready=false;
function boot(){buildVM();buildLevel(HUB);Object.assign(S,{mods:[],built:true,lv:-1,phase:'hub',money:prog.money||0});P.x=0;P.z=2.2;P.yaw=0;P.pitch=.02;
  ready=true;$('#load').textContent='Querformat empfohlen · Ton an für Geräusche · Fortschritt wird auf diesem Gerät gespeichert';$('#bank').textContent=`Kontostand: ${prog.money||0} €`;document.body.classList.add('menu');requestAnimationFrame(loop)}
$('#enter').onclick=()=>{if(!ready)return;ac();sfx.ok();goFull();enterHub()};
const loader=T.GLTFLoader?new T.GLTFLoader():null;
// Laden: Draco (~0,75 MB) → GLB (4,4 MB) → eingebettetes Base64 (file://). Jede Stufe fällt bei Fehler/Timeout auf die nächste zurück.
let booted=false;const done=g=>{if(booted)return;booted=true;if(g)prepAssets(g.scene);else $('#load').textContent='Modelle nicht geladen – einfache Ersatzgrafik.';boot()};
const prog_=ev=>{if(ev&&ev.total&&!booted)$('#load').textContent=`Modelle werden geladen … ${Math.round(ev.loaded/ev.total*100)} %`};
const tryB64=()=>{const go=()=>{try{const bin=atob(window.PROPS_GLB_B64),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);loader.parse(u.buffer,'',done,e=>{console.warn('GLB',e);done(null)})}catch(e){console.warn('GLB',e);done(null)}};
  if(window.PROPS_GLB_B64)return go();const sc=document.createElement('script');sc.src='assets/props.glb.js';sc.onload=go;sc.onerror=()=>done(null);document.head.appendChild(sc)};
const tryPlain=()=>{if(booted)return;const l=new T.GLTFLoader();l.load('assets/props.glb',done,prog_,e=>{console.warn('GLB',e);tryB64()})};
if(loader&&T.DRACOLoader&&location.protocol!=='file:'){let alive=true;const to=setTimeout(()=>{alive=false;tryPlain()},20000);
  try{const dl=new T.DRACOLoader();dl.setDecoderPath('https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/libs/draco/gltf/');loader.setDRACOLoader(dl);
    const ok=g=>{clearTimeout(to);if(alive){done(g);dl.dispose()}},fail=e=>{console.warn('Draco',e);clearTimeout(to);if(alive){alive=false;tryPlain()}};
    // Hosts, die keine .glb ausliefern: dieselbe Draco-Datei als Base64-Skript (~1 MB)
    const viaJs=()=>{const sc=document.createElement('script');sc.src='assets/props.draco.glb.js';sc.onerror=fail;sc.onload=()=>{try{const bin=atob(window.PROPS_DRC_B64),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);window.PROPS_DRC_B64=null;loader.parse(u.buffer,'',ok,fail)}catch(e){fail(e)}};document.head.appendChild(sc)};
    loader.load('assets/props.draco.glb',ok,prog_,e=>{console.warn('Draco-GLB',e);if(alive)viaJs()})}catch(e){clearTimeout(to);console.warn('Draco',e);tryPlain()}}
else if(loader)(location.protocol==='file:'?tryB64:tryPlain)();
else boot();

}
