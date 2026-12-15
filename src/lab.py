# Camera paths in beats. Derivatives agree within a take and stop at every edit.
from cam import *
from scipy.interpolate import PchipInterpolator as Curve
from functools import lru_cache
@lru_cache(256)
def curve(keys):
 a=np.array(keys,float)
 return Curve(a[:,0],a[:,1:],axis=0)
def keys(t,*knots):
 return curve(knots)(max(knots[0][0],min(knots[-1][0],t)))
def key(t,*knots):return keys(t,*knots)[0]
def take(f,beat,marks):
 frame=int(round(f))
 cut=min(len(marks)-2,max(i for i,t in enumerate(marks) if frame>=round(t*beat)))
 a=marks[cut];e=marks[cut+1]
 x=max(a,min(e-1.e-6,f/beat))
 return cut,x,(x-a)/(e-a)
def caps(cx,cy,cz,u):
 return v(cx,cy,cz)*u
def octa(name,mid,aspect=(1,1,1)):
 from shop import Metal
 m=Metal()
 A=np.eye(3)*aspect
 ring=np.array([A[0],A[1],-A[0],-A[1]])
 m.fan(ring,mid,pivot=A[2]);m.fan(ring,mid,pivot=-A[2]);m.save(name)
def oriented(c):
 return np.stack([unit(c[2,:3]),unit(np.cross(c[3,:3],c[2,:3])),unit(c[3,:3])],1)
def attach(c,f):
 R=oriented(c)
 return c[0,:3]+R[:,1]*f,R
