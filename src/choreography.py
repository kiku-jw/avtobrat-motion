from physical import *
import physical
from splatter import crust,crumbs
# The crystal follows six evenly spaced arcs. The sixth arm rotates into the outer barrel,
# five converge on the fork axes before the last slivers turn away.
def irisIce(O,R,u):
 if u<.0001:return flake(R,O)
 j,arm,src,pos,slope,k,seed,rot=flower
 a0=arm*pi/3.
 d=np.arctan2(pos[:,0]*np.cos(a0)-pos[:,2]*np.sin(a0),pos[:,0]*np.sin(a0)+pos[:,2]*np.cos(a0))
 w=smoother((u-.075*seed-.108*k)/.82)
 fold=sigmoid((w-.46)/.54)
 a=a0+np.where(arm==5,.479,(arm-2)*pi/15.)*sigmoid(u*2.2)+d*(1.-.7*w)+(.21+.083*seed)*np.sin(w*pi)+.46*fold
 r=np.linalg.norm(pos,axis=1)
 rad=r+(.209-r)*w+.048*np.sin(w*pi)*(.73+.28*seed)
 dep=-(.029+.089*seed)*np.sin(w*pi)+.037*w*rot[:,1]
 loc=np.c_[np.sin(a)*rad,dep,np.cos(a)*rad]
 scale=1.-sigmoid((w-.34-.22*k)/.438)
 fall=spinmat(np.sin(w*pi)*rot[:,0],a-a0+.45*w,np.sin(w*pi)*rot[:,1]*1.82,scale)
 M=R@fall@src
 C=O+loc@R.T-multi(M,stems[j,:3])
 sel=scale>.0031
 z=arraydraw(mesh.main+j[sel],M[sel],C[sel])
 power=1.-sigmoid((u-.28)/.47)
 if power>.001:z=np.r_[z,np.array([pose(mesh.seed,O,R*power)])]
 return z
def ribboncast(O,R,a):
 if a>=.99988:return [pose(0,O,R)],EMPTY
 if a<0:return [],EMPTY
 row,ang,M,base,theta,seed=blocks
 # A travelling wedge closes the mould in two opposed, progressively tightening chevrons.
 t=(theta/(2*pi)+.583)%1.
 edge=np.mod(2.*t,1.)
 cross=np.abs(row-2.5)
 d=.358*edge+.052*cross+.019*seed[:,1]+.057
 spawn=sigmoid((a+.012-.681*d)/.177)
 k=1.-smoother((a-d)/.349)
 rr=np.linalg.norm(base[:,[0,2]],axis=1)
 rad=rr+.111*k+.045*np.sin(k*pi)
 loc=theta+k*(.732+.057*seed[:,1]+.054*cross)
 y=base[:,1]+np.sign(row-2.5)*(.034+.022*cross)*k+.068*k*np.cos(2.*theta+.067*cross)
 xyz=np.c_[np.sin(loc)*rad,y,np.cos(loc)*rad]
 twist=spinmat(.27*seed[:,2]*k,loc,k*np.sign(row-2.5)*.621,spawn)
 T=R@twist@spinmat(0.,-theta,.0)@M
 Q=xyz@R.T+O-multi(T,centers[row])
 sel=spawn>.008
 blocks1=arraydraw(mesh.tread0+row[sel],T[sel],Q[sel])
 kg=ease((a+.004)/.423)
 L=np.diag([.698+.302*kg,.625+.375*kg,.698+.302*kg])
 obj=[pose(mesh.side,O,R@L)] if kg>.0001 else []
 return obj,blocks1
def bounceZ(t,i):
 if t<0.:
  seconds=1.395*3./7.
  return .5*9.81*(seconds*seconds-(max(0.,1.395+t)*3./7.)**2)+min(2.9,1.91*max(.0,-t-1.395))
 u=(t-.034)*3./7.
 T=[.155,.126,.172,.105][i]
 compression=[.011,.0099,.0127,.0146][i]
 if u<0.:return -compression*ease(t/.034)
 if u<T:
  return 4.905*u*(T-u)-compression*exp(-sqf(u/.023))
 if u<T*1.387:
  u-=T
  return 4.905*u*(.387*T-u)-.00241*exp(-sqf(u/.012))
 return .0
def sqf(x):return x*x
def centers4(i,b):
 t=b-pulse[i]
 u=1.-ramp(t,-.828,.844)
 x0=(1.5-i)*.035
 wiggle=sin(13.2*t)*exp(-max(t,0.)*3.92)*ramp(t,-.411,.0)
 ang=[-3.,28.,-79.,12.][i]+u*(56.-24*i)+wiggle*1.38
 ang+=ramp(b,53.9,60.6)*[7.,-3.,4.5,-5.][i]
 y=(i-1.5)*.27
 x=x0+(-.076 if i%2 else .067)*u
 z=.3131+bounceZ(t,i)
 tilt=(-1 if i%2 else 1)*(6.84*(1.-ramp(t,-.83,.0))+2.58*wiggle+.32*gaus((t-.051)*7.))
 return v(x,y,z),ang,tilt
def gathering(b):
 objs=[]
 for i in range(4):
  c,roll,tilt=centers4(i,b)
  group=wheel(c,roll=roll,tilt=tilt)
  compression=max(.0,1.-c[2]/.31596)
  if compression>0:
   group[0]=pose(0,c,np.diag([1.+compression*.26,1.+compression*.611,1.-compression*.904])@mat(0,roll,tilt))
  objs+=group
 return objs
def rising(c,i,b):
 t=(b-pulse[i])*3./7
 if t<-.021 or t>.82:return EMPTY
 p,L,rad,rt=powder[i]
 center=centers4(i,pulse[i])[0]
 age=t-.071*p[:,2]+.0096
 u=np.maximum(0.,age)
 # Soft diagonal sprays move further on the ice than in the shoulder snow.
 speed=(.14+2.74*p[:,3]**1.8)*[1.,.83,1.1,1.24][i]
 phase=[-.41,.38,-.11,.27][i]
 fan=.42+.62*np.abs(L[:,0])**3
 d=(.05*rad+speed*u/(1.+2.19*u))*fan
 X=L[:,0]*d
 Y=L[:,1]*d+.12*(p[:,5]-.49)
 x=center[0]+X*np.cos(phase)-Y*np.sin(phase)-.22*u
 y=center[1]+Y*np.cos(phase)+X*np.sin(phase)
 h=(.39+2.21*p[:,4]**2.5)*[.96,.83,1.,1.08][i]
 z=.0023+h*u-4.905*u*u
 z=np.maximum(z,.0011)
 stay=np.exp(-3.73*np.maximum(.0,u-h/4.905))
 life=.759-.234*p[:,6]
 k=sigmoid((life-u)/.27)*sigmoid(u/.019)*stay
 s=(.00047+.00468*p[:,5]**3.43)*k*(.64+.36*fan)
 xyz=np.c_[x,y,z]
 test=(s>.00038)&inview(c,.11,xyz,.04)
 return dust(mesh.snow0+(p[test,6]*3).astype(int),xyz[test],s[test])
