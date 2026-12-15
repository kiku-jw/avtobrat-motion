"""Real 7 mm directional grooves. Parametric surface in running and lateral coordinates."""
import numpy as np
from pathlib import Path
from math import *
def norm(p):return p/np.maximum(np.linalg.norm(p,axis=-1,keepdims=True),1e-14)
def smoothstep(a,b,x):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
def triangle(t):return abs((t+.25)%1.-.5)*4.-1.
def stamp(out,side,row,lo,hi,segments):
 # Seven cross sections on the flat, a radiused corner and a chamfer to the groove bed.
 n=66
 a=np.array([lo-1.26,lo-.51,lo-.25,lo+.23,*np.linspace(lo+.88,hi-.88,segments),hi-.23,hi+.25,hi+.51,hi+1.26])
 fall=np.array([-7.34,-1.92,-.71,-.19,*([0.]*segments),-.19,-.71,-1.92,-7.34])
 A=a[None,:,None]
 ac=(A-lo)/(hi-lo)
 um=np.linspace(0.,1.,n,endpoint=False)[:,None,None]
 lcount=3 if row==0 else 4
 # Recessed zigzag winter sipes with a narrow bevel on either edge.
 tt=[.024,.039,.056,.079,.109]
 ht=[-7.67,-2.42,-.89,-.22,0.];effect=[0]*len(tt)
 for j in range(1,lcount):
  u=.09+.82*j/lcount
  tt.extend([u-.026,u-.015,u-.008,u+.008,u+.015,u+.026])
  ht.extend([0.,-.14,-2.6,-2.6,-.14,0.]);effect.extend([1]*6)
 tt.extend([.890,.92,.944,.962,.976])
 ht.extend([0.,-.23,-.87,-2.42,-7.67]);effect.extend([0]*5)
 t=np.array(tt)[None,None,:]
 # Across the width of the tyre, segment phase follows a sweeping chevron.
 bend=(.89*A-.00307*A**2)/30. + [.0,.062,.172][row]+(.10+.019*row if side<0 else 0.)
 delta=triangle(1.95*ac+.12)
 zig=.038*delta*np.array(effect)[None,None,:]
 cham=(.065 if row!=2 else .042)*triangle(ac*.96+.04)*(1.-np.array(effect)[None,None,:])
 skew=np.sin(um*(2*pi*13))*.017
 theta=2.*pi*(um+(t-bend+zig+cham+skew)/n)
 down=np.minimum(fall[None,:,None],np.array(ht)[None,None,:])
 dr=smoothstep(54.,99.,A)*1.85+smoothstep(77.,102.,A)*11.+smoothstep(86.,102.,A)*8.25
 r=315.96-.00029*(A**2)-dr+down
 axial=(A+.004*(A-42.)*np.array(effect)[None,None,:]+(0.95*triangle(1.13*t+.14) if row==1 else .38*triangle(t+.3)))*side
 p=np.stack([r*np.sin(theta),np.broadcast_to(-axial,theta.shape),r*np.cos(theta)],axis=-1)*.001
 # Centered tangent derivatives, with unequal spacings balanced at bevels.
 def tangent(p,index):
  t=norm(np.diff(p,axis=index)); k1=list(range(t.shape[index]));a=t.take([0,*k1],axis=index);b=t.take([*k1,k1[-1]],axis=index)
  return norm(a+b)
 nor=norm(np.cross(tangent(p,1),tangent(p,2)))*side
 verts=np.zeros((*p.shape[:-1],8),'f');verts[...,:3]=p;verts[...,4:7]=nor;verts[...,7]=1.;verts[...,3]=34.
 a,b,c,d=verts[:,:-1,:-1],verts[:,1:,:-1],verts[:,1:,1:],verts[:,:-1,1:]
 raster=[a,b,c,a,c,d] if side>0 else [a,c,b,a,d,c]
 np.stack(raster,axis=3).tofile(out)
with open('assets/tread.bin','wb') as f:
 for half in [1,-1]:
  for j,(l,h,count) in enumerate([(.96,27.42,10),(32.2,57.76,10),(62.66,92.0,12)]):
   stamp(f,half,j,l,h,count)
print('tread triangles',Path('assets/tread.bin').stat().st_size//96)
