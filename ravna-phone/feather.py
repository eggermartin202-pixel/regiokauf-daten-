# Federstruktur der Rueckseite: Farbkarte + Hoehenkarte
import numpy as np, os
from PIL import Image
W,H=1536,3200
y,x=np.mgrid[0:H,0:W]; X=(x/W-.5)*7.1; Y=(.5-y/H)*15.2
rach=1.15*np.sin((Y+7.5)/15*np.pi*.9+2.6)*((4.6-Y)/12.4)      # Kiel, endet im Auge
u=X-rach; s=np.sign(u); a=np.abs(u)
v=Y-1.25*a**.82-(s>0)*.07
pitch=.075; idx=np.floor(v/pitch); fr=v/pitch-idx
rng=np.random.default_rng(4); r=rng.random(4000); rn=r[(idx.astype(int)+2000+(s>0)*777)%4000]
ridge=np.sin(np.pi*fr)**.6
quill=np.clip(1-a/(.035+.05*np.clip((4.6-Y)/12.4,0,1)),0,1)
h=np.clip(.55*ridge+.12*rn+.0,0,1); h=np.maximum(h,quill**.5)
t=(.5+.5*np.sin(v*.55+a*.5+.6*s+.5*rn))[...,None]
c1=np.array([.010,.035,.075]);c2=np.array([.055,.020,.105]);c3=np.array([.006,.105,.105])
w=(.5+.5*np.sin(v*.9-a*.9+1))[...,None]
col=(c1*(1-t)+c2*t)*(1-w)+c3*w
col*=.40*(.55+.75*rn*ridge+.25)[...,None]
col=col*(1-quill[...,None])+np.array([.10,.16,.17])*quill[...,None]
srgb=np.where(col<.0031308,col*12.92,1.055*np.clip(col,0,1)**(1/2.4)-.055)
d=os.path.dirname(os.path.abspath(__file__))+'/tex/'
Image.fromarray((np.clip(srgb,0,1)*255).astype('uint8')).save(d+'feather_col.png')
gy,gx=np.gradient(h); k=2.2
n=np.dstack([-gx*k,gy*k,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
Image.fromarray(((n*.5+.5)*255).astype('uint8')).save(d+'feather_nrm.png')
