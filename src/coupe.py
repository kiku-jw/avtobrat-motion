from cam import *
from pathlib import Path
P=900/64
def styleA(b,seq=0,exp=1.,phase=0.,head=1.,key=1.,rim=1.,ground=1.,tail=1.,sweep=-6.,power=0.,warm=.4,seam=0.,travel=0.,halo=1.,snow=0.,turn=-1.,road=0.,dim=0.,height=3.28,toner=0.,flare=.45,glow=.127):
 return [seq,exp,phase,head,key,rim,ground,tail,sweep,power,warm,seam,travel,halo,snow,turn,road,dim,height,toner,b*.46875,glow,flare,0.]
meshes=['library/coupe.bin','assets/running0.bin','assets/running1.bin']+['stage/scan/x%02d.bin'%i for i in range(60)]+['stage/scan/w%d%d.bin'%(k,i) for k in range(2) for i in (0,1)]
def auto(spin=0):
 return [pose(),pose(1,(1.238,0,.34),mat(0,spin,0)),pose(2,(-1.428,0,.34),mat(0,spin,0))]
def fracture(u,drive=0):
 if u>=.999:return auto(drive)
 stack=[]
 for i in range(60):
  t=(i+.5)/60.
  x=-2.344+4.531*t
  z=.79
  c=v(x,0.,z)
  k=1.-ease((u-.50*t)/.499)
  if k<.0028:
   stack.append(pose(78+i))
   continue
  phase=t*2.*pi
  pulse=sin(k*pi)
  offset=np.array([((t-.33)*1.32+.062*abs(sin(phase*3.)))*k,
                   ((.37+.49*t)*sin(phase*1.10+.51))*k+.36*pulse,
                   k*(1.06+.63*cos(phase*1.58+.12))+.26*pulse])
  spin=mat(-7.*sin(phase)*k,7*k,(86+126*cos(phase+.34)+t*121)*k)
  stack.append(pose(3+i,c+offset-spin@c,spin))
 for i,x in enumerate((1.238,-1.428)):
  for k,sign in enumerate((-1,1)):
   a=1.-ease((u-.28+.16*i-.049*k)/.614)
   if a>=.9999:continue
   c=v(0.,.771*sign,0.)
   factor=ease((1.-a)*1.78)
   if factor<.006:continue
   mount=mat(23*a*sign,-194*a+drive,-27.*a*sign,factor)
   p=v(x+.314*a*(1-2*i),(.771+.73*a)*sign,.34+.871*a*a)
   stack.append(pose(63+i*2+k,p-mount@c,mount))
 return stack
def trial(b):
 if b<10:
  u=b/10
  c=cam((.0,0,.75),16+162*u,5+16*u,4.06+1.45*sin(u*pi),46,.5,.543,-3+6*u,4.6)
  return c,styleA(b,phase=-1.61+3*u,warm=.38+.19*u),auto()
 if b<20:
  u=min(1.,(b-10.)/9.5);v1=out(u,2)
  c=cam((.13,0.,.69+.592*(1.-v1)),129-101*v1,21-14*v1,7.22-2.61*v1+.63*sin(u*pi),49,.5,.525,-15+17*v1,4.5)
  return c,styleA(b,1,phase=1.24-2.06*u,head=ramp(u,.27,.57),sweep=-2.4+5.7*u,power=.41,warm=.37+.54*u,seam=1.-ramp(u,.76,.999),halo=.97,height=3.52),fracture(u)
 if b<30:
  u=(b-20)/10
  c=cam((-.18,0.,.614),19+119*u,2+7*u,4.05+1.6*sin(u*pi),32,.5,.517,2-7*u,7.)
  return c,styleA(b,4,road=1.,travel=22*u,head=1.39,warm=.12),auto(-699*u)
 if b==30:return cam((-1.925,-.57,.688),25,17,.392,65,.501,.437,-16,4,.055),styleA(b),auto()
 if b==31:return cam((-2.054,0.,.80),-8,59,.312,75,.62,.39,24,4.5,.0),styleA(b,phase=-.89),auto()
 if b==32:return cam((1.926,-.65,.86),151,7,.625,74,.506,.440,11,4.35,.0),styleA(b,tail=1.4),auto()
 return cam((-1.431,-.83,.34),44,17,.613,68,.391,.461,-17,4.6,.0),styleA(b,phase=-1.4),auto()
if __name__=='__main__':
 d=sys.argv[1];samples=int(os.getenv('S',7))
 beats=list(map(float,sys.argv[2:]))
 q=Queue(f'tests/{d}.txt',int(os.getenv('W',384)),meshes)
 for i,b in enumerate(beats):
  q.send(f'tests/{d}/{i:03d}.png',lambda f:trial(b),0,samples,1,.0)
 q.close()
