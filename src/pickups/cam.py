import numpy as np, math as m
from math import *
from pathlib import Path
import os,sys
def sat(x):return min(max(x,0),1)
def mix(a,b,t):return a+(b-a)*t
def smooth(t):t=sat(t);return t*t*(3-2*t)
def ease(t):t=sat(t);return t*t*t*(t*(t*6-15)+10)
def ramp(t,a,c):return smooth((t-a)/(c-a))
def out(t,n=3):return 1-(1-sat(t))**n
def into(t,n=3):return sat(t)**n
def v(*x):return np.array(x,dtype=float)
def unit(v):return v/np.linalg.norm(v)
def mat(az=0.,el=0.,tilt=0.,scale=1.):
 a,e,r=map(radians,[az,el,tilt]);sa,ca,se,ce,sr,cr=sin(a),cos(a),sin(e),cos(e),sin(r),cos(r)
 return scale*np.array([[ca,-sa,0],[sa,ca,0],[0,0,1.]])@np.array([[ce,0,se],[0,1.,0],[-se,0,ce]])@np.array([[1.,0,0],[0,cr,-sr],[0,sr,cr]])
def cam(tgt=(0.,0.,.69),az=0,el=0,span=4.6,lens=53,x=.5,y=.5,roll=0,dof=0,foff=0):
 a,e,r=map(radians,[az,el,roll]);tgt=np.array(tgt,dtype=float)
 d=span*lens/36.;fw=v(cos(a)*cos(e),sin(a)*cos(e),-sin(e));eye=tgt-fw*d
 right=v(sin(a),-cos(a),0.);up=np.cross(right,fw);rx=right*cos(r)+up*sin(r);ry=up*cos(r)-right*sin(r)
 wf=span/d
 origin=fw+rx*(.5-x)*wf+ry*(y-.5)*wf*1.25
 aperture=lens*.0005/dof if dof else 0.
 return np.array([[*eye,d+foff],[*origin,aperture],[*(rx*wf),0.],[*(ry*wf),0.]])
def pose(mesh=0,xyz=(0,0,0),rot=np.eye(3)):return [mesh,*rot.T.flatten(),*xyz]
def style(mode=0,ex=1.,sweep=0.,head=1,key=1,edge=1,ground=1,tail=1,extra=()):
 values=[mode,ex,sweep,head,key,edge,ground,tail,*extra];return values+[0.]*(24-len(values))
def line(f,vs):print(' '.join(str(x) if isinstance(x,int) else ('%.8g'%x if abs(x)>1.e-18 else '0') for x in vs),file=f)
class Queue:
 def __init__(self,file,w,meshes):
  self.f=open(file,'w');print(w,int(w*1.25),len(meshes),*meshes,file=self.f)
 def send(self,path,state,frame=0,samples=6,steps=1,shutter=.36):
  Path(path).parent.mkdir(parents=True,exist_ok=True)
  print(path,samples,steps,file=self.f)
  for i in range(steps):
   t=frame+shutter*((i+.5)/steps-.5)
   half=shutter/(steps*2)
   camera,lighting,poses=state(t)
   # Keep very close foreground optics fixed to the camera between shutter substeps.
   if (lighting[23]==0 and ((lighting[0]==2 and len(poses)>3) or (lighting[0]==4 and len(poses)>3) or (lighting[0]==7 and poses[0][0]==69))) or not half:
    c0=c1=camera
   else:
    c0=state(t-half)[0];c1=state(t+half)[0]
   assert len(lighting)==24
   line(self.f,[len(poses),*c0.flatten(),*c1.flatten(),*lighting])
   for p in poses:line(self.f,p)
 def close(self):self.f.close()
if __name__=='__main__':
 q=Queue('tests/hero.txt',int(os.getenv('W',540)),['assets/auto.bin.ao'])
 for i,params in enumerate([((0,0,.71),39,9,4.87,52,.5,.525),((0,0,.70),0,3,3.56,53),((0,0,.73),90,3.8,5.02,54),((0,0,.76),144,6,4.87,49),((-1.83,-.510,.68),29,14,1.23,60,.5,.5,-12,3.1),((-1.42,-.81,.34),72,9,1.36,48,.5,.5,7,3.1),((0.,0,.7),-32,13,4.45,56,.5,.536),((0,0,.75),122,32,4.52,58,.5,.5,-16)]):
  q.send(f'tests/h{i}.png',lambda t:(cam(*params),style(),[pose()]),samples=int(os.getenv('S',6)))
 q.close()
class LightQueue(Queue):
 def __init__(self,file,w,meshes):
  self.f=open(file,'wb')
  self.f.write((' '.join(map(str,[-w,int(w*1.25),len(meshes),*meshes]))+'\n').encode())
 def send(self,path,state,frame=0,samples=6,steps=1,shutter=.36):
  Path(path).parent.mkdir(parents=True,exist_ok=True)
  self.f.write(f"{path} {samples} {steps}\n".encode())
  for i in range(steps):
   t=frame+shutter*((i+.5)/steps-.5)
   half=shutter/(steps*2)
   camera,lighting,poses=state(t)
   c0=c1=camera
   if half and steps<8:
    c0=state(t-half)[0];c1=state(t+half)[0]
   if isinstance(poses,tuple):
    px=np.concatenate([np.asarray(x,'f').reshape((-1,13)) for x in poses if len(x)],axis=0)
   else:px=np.ascontiguousarray(poses,dtype='f').reshape((-1,13))
   assert len(lighting)==24 and 0<len(px)<=8192
   assert np.isfinite(px).all()
   self.f.write(f'{len(px)} '.encode())
   self.f.write(np.asarray([*c0.flatten(),*c1.flatten(),*lighting],dtype='f').tobytes())
   self.f.write(px.tobytes())
   self.f.write(b'\n')
