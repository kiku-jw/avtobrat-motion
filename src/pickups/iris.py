from coupe import *
optic=['stage/optic/'+k+'.bin' for k in ['digit','zero','bezel','leaf','filter','dash','gear','shutter','drops']]
rig=meshes+optic
def glass(xyz,transform,angle=0.,open=0.,leaf=True,coating=True):
 p=[pose(69,xyz,transform@mat(0,angle,0))]
 if coating:p.append(pose(71,xyz,transform))
 if leaf:
  for i in range(10):
   m=transform@mat(0,i*36+.39*angle+43*open,0)
   p.append(pose(70,xyz+m@v(-.008*open,.023+.00048*i,-.00081+.053*open),m))
 return p
REST=(-2,2,-3,-10,-20,-30)
GATEPOSE=(.185,-.036,-.023,1.1)
def drum(b):
 p=[pose(72)]
 for i,d in enumerate((1,8,6,4,2,0)):
  xyz=v(-.5+.20*i,0,0)
  f=1.09+.276*i;u=sat((b+.33+.07*i)/(f+.33+.07*i))
  v1=1.-(1.-u)**1.31
  ang=(d-([4,8,13,20,31,38][i])*(1.-v1))*36
  if b<.827:
   # On replay the drum is first seen through the lens, aligned with a stop.
   # Start from rest and rejoin the original travel with the same derivative.
   k=b/.827
   distance=([4,8,13,20,31,38][i])*(f/(f+.33+.07*i))**1.31
   start=d-distance
   omega=1.31*distance/f
   offset=(REST[i]-start)*(1.-smooth(k))-omega*b*(1.-k)**3
   ang+=36.*offset
  if b>f:ang+=2.74*exp(-10.3*(b-f))*sin((b-f)*24.87)
  R=mat(0.,0.,ang)
  p.append(pose(67 if i<5 else 68,xyz,R))
  if i==5 and b<4.34:p.append(pose(74,xyz,R))
  if i==5:p+=glass(xyz+R@v(0,-.318,0),R,angle=-52*ease((b-3.52)/1.16)+43*ease((b-5.08)/.63))
 return p
def opto(b):
 if b<5.52:
  u=out((b+.05)/2.49,2.66);zoom=ease((b-3.12)/1.494);zoom2=into((b-4.22)/1.34,2.15)
  target=(mix(.33*(1.-u),.5,zoom),-.308-.01*zoom,.0)
  az=mix(53+36*u,90,zoom);el=mix(17.-14.*u,.0,zoom)
  span=mix(.431+.989*u+.043*b,.214-.123*zoom2,zoom)
  roll=mix(-17+19*u,0,zoom)
  opening=1.-smooth(b/.657)
  width,shift,deltaY,bank=GATEPOSE
  target=(target[0]+shift*opening,target[1],target[2])
  span+=width*opening
  roll+=bank*opening
  c=cam(target,az,el,span,69,.5,.534-.034*zoom+deltaY*opening,roll,6.2+4.1*u+2.*zoom,.006*zoom+.016*zoom2)
  return c,styleA(b,7,phase=-1.69+.68*b,ground=0.,warm=.38,dim=1.71-zoom*1.51,snow=ease((b-3.41)/.921),head=mix(.93,.366,zoom),glow=.145),drum(b)
 if b<9.:
  ex=smooth((b-5.51)/.51);u=sat((b-5.51)/2.33)
  a=49.-46*u;el=7.-6.*u;span=4.39-1.57*u;L=69.
  c=cam((0.,0.,.704),a,el,span,L,.5,.5,-5+6*u,0)
  f=unit(c[1,:3]);r=unit(c[2,:3]);z=unit(c[3,:3])
  R=np.stack([r,f,z],1)
  k=sat((b-5.52)/.856)
  dist=(.099-.130*(.43*k+.57*k*k))*L/36.
  p=auto()
  if k<1.:p+=glass(c[0,:3]+f*dist,R,-9+71*ease(k),ex,ex<1.,ex<1.)
  return c,styleA(b,7,phase=2.01-2.23*u,head=1.38,glow=.139),p
 c=cam((0.,-.026,.0),81+6*(b-9),21-10*(b-9),.224,57,.5,.51,-21+7*(b-9),5.6)
 return c,styleA(b,phase=-1.1+.38*(b-9),ground=0.,snow=1+round((b-9)*2)),[pose(73)]
if __name__=='__main__':
 name=sys.argv[1];samples=int(os.getenv('S',10))
 q=Queue(f'tests/{name}.txt',int(os.getenv('W',384)),rig)
 for i,b in enumerate(map(float,sys.argv[2:])):
  q.send(f'tests/{name}/{i:03d}.png',lambda f:opto(b),0,samples,1,.0)
 q.close()
