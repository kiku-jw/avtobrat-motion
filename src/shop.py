import numpy as np
from math import *
from pathlib import Path

def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-10)
def axes(q,t):
 c,s=cos(t),sin(t)
 if q==0:return np.array([[1.,0.,0.],[0.,c,-s],[0.,s,c]])
 if q==1:return np.array([[c,0.,s],[0.,1.,0.],[-s,0.,c]])
 return np.array([[c,-s,0.],[s,c,0.],[0.,0.,1.]])
class Metal:
 def __init__(self):self.blocks=[]
 def triangles(self,p,m,n=None,oc=1):
  p=np.array(p,dtype='f').reshape((-1,3,3))
  if n is None:n=unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))[:,None,:]
  else:n=np.asarray(n,dtype='f').reshape((-1,3,3))
  a=np.empty((*p.shape[:2],8),'f')
  a[...,:3]=p;a[...,3]=m
  a[...,4:7]=n;a[...,7]=oc
  self.blocks.append(a)
 def quad(self,p1,p2,p3,p4,m):
  self.triangles([[p1,p2,p3],[p1,p3,p4]],m)
 def fan(self,rows,m,smooth=False,pivot=None):
  rows=np.asarray(rows)
  if pivot is None:pivot=np.mean(rows,axis=0)
  self.triangles(np.stack([np.tile(pivot,(len(rows),1)),rows,np.roll(rows,-1,axis=0)],1),m)
 def strip(self,lo,hi,m,wrap=True,smooth=None,ao=1.):
  indices=np.arange(len(lo));i=indices if wrap else indices[:-1];j=(i+1)%len(lo)
  def comb(l,h):
   l,h=np.asarray(l),np.asarray(h)
   return np.stack([l[i],l[j],h[i],h[i],l[j],h[j]],1)
  n=None if smooth is None else comb(*smooth)
  self.triangles(comb(lo,hi),m,n,ao)
 def lathe(self,axis,center,profile,material,count=128,start=0,end=2*pi,fn=None,knurl=0):
  full=abs(end-start-2*pi)<1e-5
  a=np.linspace(start,end,count if full else count+1,endpoint=not full)
  if axis==0:rad=np.array([np.zeros_like(a),-np.cos(a),np.sin(a)]).T
  elif axis==1:rad=np.array([np.sin(a),np.zeros_like(a),np.cos(a)]).T
  else:rad=np.array([np.cos(a),np.sin(a),np.zeros_like(a)]).T
  ax=np.eye(3)[axis];pos=np.asarray(center)
  rings=[]
  for line in profile:
   d,r=line[:2]
   rs=r if fn is None else np.array(fn(r,a)).reshape(-1,1)
   rings.append(pos+d*ax+rad*rs)
  for k,(l,h) in enumerate(zip(rings,rings[1:])):
   d1,r1=profile[k][:2];d2,r2=profile[k+1][:2]
   n=unit(rad*(d2-d1)-ax*(r2-r1))
   m=profile[k][2] if len(profile[k])>2 else material
   if m is not None:self.strip(l,h,m,full,None if knurl else (n,n))
 def box(self,at,size,m,rot=None):
  vv=np.array([[i,j,k] for i in (-.5,.5) for j in (-.5,.5) for k in (-.5,.5)])*size
  if rot is not None:vv=vv@rot.T
  v=vv+at
  for a,b,c,d in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]:self.quad(v[a],v[b],v[c],v[d],m)
 def batch(self):return np.concatenate(self.blocks,axis=0)
 def save(self,name):
  f=Path(name);f.parent.mkdir(parents=True,exist_ok=True)
  a=self.batch();a.tofile(f);print(f,len(a))
