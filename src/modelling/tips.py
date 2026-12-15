import numpy as np
from math import *
# Turned stainless tips, inset ceramic liner and a dark end stop to the muffler.
body=np.fromfile('assets/bmw.bin','<f4').reshape((-1,3,8))
p=body.mean(1)
tips=(p[:,3]==7)&(p[:,0]>1.91)&(p[:,2]<.408)
out=[body[~tips]]
N=128
for y in [.37525,.4659,-.37525,-.4659]:
 front=2.0925-(.0145 if abs(y)>.4 else 0.)
 def vertex(x,r,a,angle,ao):
  c=cos(a);s=sin(a)
  xx=x-.157*(r*c*copysign(1,y))-.20*r*s
  nx=sin(angle);ny=cos(angle)*c+.157*nx*copysign(1,y);nz=cos(angle)*s+.20*nx
  return (front+xx,y+r*c,.332+r*s,25,nx,ny,nz,ao)
 sections=[(-.219,.0357,0,.29),(-.056,.0357,0,.77),(-.010,.0357,0,.99),(-.0017,.0357,0,1)]
 for j in range(1,13):
  t=pi*j/12
  sections.append((-.0017+.00178*sin(t),.03392+.00178*cos(t),t,1.-.08*j/12))
 sections.extend([(-.006,.03214,pi,.73),(-.023,.03214,pi,.35),(-.059,.03214,pi,.135),(-.125,.03214,pi,.05),(-.19,.03214,pi,.02),(-.193,.0315,.5*pi,.02),(-.193,.000001,.5*pi,.015)])
 surf=np.array([[vertex(x,r,2*pi*k/N,angle,ao) for k in range(N)] for x,r,angle,ao in sections])
 a,b=surf[:-1],surf[1:];c,d=np.roll(a,-1,axis=1),np.roll(b,-1,axis=1)
 out.append(np.stack([a,c,d,a,d,b],axis=2).reshape((-1,3,8)))
np.concatenate(out).astype('<f4').tofile('library/coupe.bin')
