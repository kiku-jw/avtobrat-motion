from mountain import *
def gaus(x):return exp(-x*x)
def sigmoid(t):
 k=np.clip(t,0,1);return k*k*(3-2*k)
def smoother(t):
 k=np.clip(t,0,1);return k*k*k*(k*(k*6-15)+10)
EMPTY=np.empty((0,13),'f')
def arraydraw(ids,T,X):
 n=len(T)
 z=np.empty((n,13),'f')
 z[:,0]=ids;z[:,1:10]=T.transpose(0,2,1).reshape((-1,9));z[:,10:]=X
 return z
def dust(ids,center,dist):
 if not len(center):return EMPTY
 p=np.zeros((len(center),13),'f');p[:,1]=dist;p[:,5]=dist;p[:,9]=dist
 p[:,0]=ids;p[:,10:13]=center
 return p
def spinmat(a,b,c,s=1.):
 a,b,c=np.broadcast_arrays(a,b,c)
 sa,ca,sb,cb,sc,cc=np.sin(a),np.cos(a),np.sin(b),np.cos(b),np.sin(c),np.cos(c)
 # Rz * Ry * Rx
 M=np.stack([ca*cb,ca*sb*sc-sa*cc,ca*sb*cc+sa*sc,sa*cb,sa*sb*sc+ca*cc,sa*sb*cc-ca*sc,-sb,cb*sc,cb*cc],axis=1).reshape(-1,3,3)
 return M*np.asarray(s).reshape(-1,1,1)
def multi(R,v):return np.einsum('ijk,ik->ij',R,v)
def inview(c,pad,p,near=.001):
 E=c[0,:3];q=p-E
 ax=c[2,:3];up=c[3,:3];d=1./np.linalg.norm(ax)
 fw=unit(np.cross(up,ax))
 z=q@fw
 reach=q-z[:,None]*c[1,:3]
 return (z>near)&(abs(reach@ax)*d*d<(.54+pad)*z)&(abs(reach@up)*d*d<(.69+pad)*z)
def flakes(seed=801,n=6135):
 rng=np.random.default_rng(seed)
 pos=rng.uniform([-1.81,-1.41,-1.62],[1.81,1.94,1.68],(n,3))
 flow=rng.uniform([-.034,-.02,-.113],[.11,.04,-.016],(n,3))
 wobble=rng.uniform(0.,2*pi,(n,2))
 r=rng.uniform(0.,1.,n)
 radius=.000287+.00106*r*r+.0029*r**18
 choice=rng.choice([mesh.snow0,mesh.snow1,mesh.snow2],n,p=[.14,.34,.52])
 return pos,flow,wobble,radius,choice
seeds=flakes()
def snow(c,b,mult=1.,density=.89,offset=.0,wind=.0):
 if mult<.001 or density<.001:return EMPTY
 p,flow,wobble,r,which=seeds
 n=min(int(len(p)*density),len(p))
 u=b*(3/7)
 t=flow[:n]*u
 t[:,0]+=.023*np.sin(u*1.136+wobble[:n,0])+wind
 t[:,2]+=.021*np.cos(u*1.41+wobble[:n,1])+offset
 point=p[:n]+t
 point[:,2]=(point[:,2]+1.61)%3.3-1.61
 point[:,0]=(point[:,0]+1.81)%3.62-1.81
 vis=inview(c,.084,point,.066)
 dist=np.linalg.norm(point-c[0,:3],axis=1)
 scale=mult*r[:n]*sigmoid((dist-.061)/.264)*(.8+.2*np.cos(1.62*u+wobble[:n,1]))
 vis&=(scale>.000169)
 return dust(which[:n][vis],point[vis],scale[vis])
rng=np.random.default_rng(96341)
def modelspokes():
 arm=np.repeat(np.arange(6),len(stems))
 j=np.tile(np.arange(len(stems)),6)
 q=np.tile(stems,(6,1))
 a=arm*pi/3.
 src=spinmat(0.,a,0.)
 pos=multi(src,q[:,:3]);slope=np.arctan2(pos[:,0],pos[:,2])
 return j,arm,src,pos,slope,q[:,3],rng.uniform(0.,1.,len(j)),rng.uniform(-1.,1.,(len(j),3))
flower=modelspokes()
def disband(O,R,u):
 if u<.0001:return flake(R,O)
 j,arm,src,pos,slope,k,seed,rot=flower
 join=sigmoid((u-.26)/.61)
 factor=smoother((u-.177*(1.-k)-.153*seed)/.693)
 a=slope+factor*(1.847+.697*seed)
 radius=np.linalg.norm(pos,axis=1)
 newR=.212+.014*rot[:,2]
 rad=radius+(newR-radius)*factor+(.116+seed*.141)*np.sin(pi*factor)
 depth=rot[:,0]*np.sin(pi*factor)*.179+factor*(.02+.052*rot[:,1])
 xyz=np.stack([np.sin(a)*rad,depth,np.cos(a)*rad],1)
 scale=1.-sigmoid((factor-.418)*1.74)
 ring=spinmat(factor*rot[:,0]*2.9,factor*rot[:,1]*3.2,factor*rot[:,2]*3.79,scale)
 M=R@ring@src
 q=xyz@R.T+O-multi(M,stems[j,:3])
 sel=scale>.008
 p=arraydraw(mesh.main+j[sel],M[sel],q[sel])
 if join<.993:p=np.r_[p,np.array([pose(mesh.seed,O,R*(1.-join))])]
 return p
def metal(O,R,u):
 # The five forks grow around the hub while a segmented barrel unfurls from the hunched arms.
 if u<=0:return []
 if u>=1.0:return [pose(1,O,R)]
 p=[]
 k=out(u*1.461,2.86)
 if k>.003:p.append(pose(mesh.center,O+R@v(0.,.062*(1.-k),0.),R*k))
 for i in range(5):
  a=sat((u-.056*(i%3))/.911)
  k=ease(a)
  if k<.002:continue
  arm=radians(i*72)
  C=v(.123*sin(arm),-.075,.123*cos(arm))
  V=mat(0,i*72,0)
  T=V@mat((1.-k)*74.,-76*(1.-k),42*(1.-k))@V.T
  M=R@T*k
  new=C*k+v(.041*sin(arm-.77),-.0018,.041*cos(arm-.77))*sin(pi*k)
  new[1]+=.071*(1.-k)
  p.append(pose(mesh.fork0+i,O+R@new-M@C,M))
 for i in range(36):
  a=(i%6)/6.;sector=i//6
  spin=sat((u-.07-.189*a-.037*(sector%3))/.668)
  h=ease(spin)
  if h<.002:continue
  angle=i*10
  M=mat(0,angle,0)
  T=M@mat(65*(1.-h),-57*(1.-h),101*(1.-h))@M.T
  scale=ramp(h,0.,.612)
  A=R@T*scale
  center=M@v(0.,.002,.201)
  end=mat(0,angle-83*(1.-h),0)@v(0.,-.071*(1.-h)+.018*sin(spin*pi*3),.213-.164*(1.-h)+.069*sin(h*pi))
  end[2]-=.012*cos(radians(angle));end[0]-=.012*sin(radians(angle));end[1]+=.002
  p.append(pose(mesh.rim00+i,O+R@end-A@center,A))
 return p
# The original chamfered mould is preserved. A block is a rigid casting on a helical path, not a texture.
def moulds():
 row=np.repeat(np.arange(6),66);idx=np.tile(np.arange(66),6)
 ang=2*pi*(idx+.017*np.sin(idx*(2*pi*13./66.)))/66
 M=spinmat(0.,ang,0.)
 base=multi(M,centers[row]);theta=np.arctan2(base[:,0],base[:,2])
 roots=rng.uniform(-1.,1.,(396,3))
 return row,ang,M,base,theta,roots
blocks=moulds()
def tyre(O,R,a):
 if a>=.99988:return [pose(0,O,R)],EMPTY
 if a<0:return [],EMPTY
 row,ang,M,base,theta,seed=blocks
 f=(theta/(2*pi)+.79)%1.
 j=row%3
 d=.36*f+.087*j+np.where(row<3,.0,.047)+.017*seed[:,0]
 spawn=sigmoid((a+.021-.735*d)/.203)
 k=1.-smoother((a-d)/.388)
 sway=k*(1.21+.51*seed[:,2])
 rr=np.linalg.norm(base[:,[0,2]],axis=1)
 rad=rr+.092*k+.13*np.sin(pi*k)+.029*k*seed[:,1]
 loc=theta+sway
 side=np.where(row>=3,1.,-1.)
 y=base[:,1]+side*(.104+.111*seed[:,0]+j*.027)*k+.169*k*np.cos(theta*3-.411)
 xyz=np.stack([np.sin(loc)*rad,y,np.cos(loc)*rad],1)
 twist=spinmat(seed[:,2]*1.44*k,loc,k*(side*.788+.24*seed[:,0]),spawn)
 final=spinmat(0.,-theta,0.)@M
 mat3=R@twist@final
 sel=spawn>.008
 Q=xyz@R.T+O-multi(mat3,centers[row])
 T=arraydraw(mesh.tread0+row[sel],mat3[sel],Q[sel])
 kg=ease((a+.014)/.48)
 L=np.diag([.687+.313*kg,.611+.389*kg,.687+.313*kg])
 obj=[pose(mesh.side,O,R@L)] if kg>.0001 else []
 return obj,T
def lugs(O,R,screw=0.,top=0.,loose=0.,chamfer=.0):
 p=[]
 for i in range(5):
  az=radians(36+i*72)
  anchor=v(.056*sin(az),-.072,.056*cos(az))
  delay=sat(screw[i]) if type(screw) in (tuple,list) else screw
  d=delay if type(screw) in (tuple,list) else (delay+loose*sin(2*pi*i/5.+.5))
  M=R@mat(0.,d*2986.-73*d*i,0.)
  pin=anchor-v(-sin(az)*chamfer,d,-cos(az)*chamfer)
  p.append(pose(mesh.lug0+i,O+R@pin-M@anchor,M))
 A=R@mat(0,top*1033.,0)
 p.append(pose(3,O-R[:,1]*top,A))
 return p
def treadstudy(b):
 u=sat(b/10.)
 O=v(.0,0,.05);R=mat(0.,-15+143*u,10*u)
 k=smoother((u-.051)/.381)
 c=cam(O,58.+23*sin(u*pi)-39*u*u,15.-6*u,.497+.453*smooth(u*1.64),59,.5,.516,-5.+13.*u,7.4,-.071*u)
 q,t=tyre(O,R,sat((u-.33)/.667) if u>.33 else -.01)
 p=metal(O,R,sat(u/.484))
 if u>.46:p+=lugs(O,R)
 objs=(p,q,disband(O,R,u/.487),t,snow(c,b,.938,.66))
 return c,styleB(b,11,.84,phase=-2.3+4.7*u,sky=.057+.261*u,key=.913,edge=.85,rim=.7,spark=1.17*k,sweep=-.36+.88*u,beam=.21),objs
if __name__=='__main__':
 name=sys.argv[1];samples=int(os.getenv('S',10))
 q=LightQueue(f'tests/{name}.txt',int(os.getenv('W',332)),which)
 for i,b in enumerate(map(float,sys.argv[2:])):
  q.send(f'tests/{name}/{i:03d}.png',lambda f:treadstudy(b),0,samples,1,.0)
 q.close()

def spill(seed,n):
 r=np.random.default_rng(seed);p=r.uniform(0.,1.,(n,8))
 theta=p[:,0]*2*pi
 rad=p[:,1]**.686
 L=np.array([np.sin(theta),np.cos(theta)]).T
 rot=r.uniform(-1.,1.,(n,3))
 return p,L,rad,rot
hail=spill(333,267)
motes=spill(855,1388)
def splinters(c,O,R,t,glass=True,delay=.072):
 p,L,rad,rot=hail if glass else motes
 age=t-delay*(p[:,2]+rad*.612)
 u=np.maximum(.0,age)
 g=rad*.284+(.46+1.71*p[:,3])*u
 d=(p[:,4]-.571)*(.087+3.2*u)-.087
 xyz=np.stack([g*L[:,0],d,g*L[:,1]],1)
 xyz=xyz@R.T+O
 xyz[:,2]-=1.319*u*u
 life=.24+p[:,7]*(1.02 if glass else .821)
 k=sigmoid((life-u)/.23)*sigmoid(u/.041)
 scale=(.00169+.0163*p[:,5]**3.3)*k if glass else (.00063+.00385*p[:,5]**6.)*k
 sel=(scale>.0003)&inview(c,.11,xyz,.046)
 if not glass:return dust(mesh.snow0+(p[sel,6]*3).astype(int),xyz[sel],scale[sel])
 r=rot[sel]*(2.41+8.6*u[sel,None])
 return arraydraw(mesh.cr00+(p[sel,6]*9).astype(int),spinmat(r[:,0],r[:,1],r[:,2],scale[sel]),xyz[sel])
def burst(b,O,R):
 u=(b-35.921)*3./7
 x=cells[:,0];z=cells[:,2];rad=cells[:,3];j=cells[:,4]
 grow=smoother((b-33.53-2.44*rad-.083*j)/.671)
 born=.052*rad+.03*j
 t=np.maximum(.0,u-born)
 d=np.sqrt(x*x+z*z)+.00001
 sp=(1.51+.83*j)*t
 dx=x/d*sp+.13*j*t;dz=z/d*sp+.36*t-1.76*t*t
 # The clear ice breaks towards the lens. Extreme off-axis pieces are culled after they pass.
 dy=-(.68+1.73*abs(np.sin(33.61*j)))*t
 dest=cells[:,:3]+np.stack([dx,dy,dz],1)
 dest[:,1]-=.012*(1.-grow)
 scale=grow*(1.-sigmoid((t-.33-.15*j)/.243))
 R2=R@spinmat((8.-16*j)*t,t*(23*j-9.),t*14.3*np.cos(37.*j),scale)
 pref=O+dest@R.T-multi(R2,cells[:,:3])
 sel=scale>.0021
 return arraydraw(mesh.cell000+np.where(sel)[0],R2[sel],pref[sel])
pulse=[48.,49.5,51.,52.5]
cTimes=[1.028,.937,1.003,1.077]
def bounce(t,i):
 m=cTimes[i]
 if t<0.:
  # Free fall from rest at -1.33 beats, center at z=0.316 on impact.
  return .5*9.81*((1.33*3./7.)**2-(max(0.,1.33+t)*3./7.)**2)+min(3.7,1.84*max(.0,-t-1.33))
 T=.457*m
 if t<T:return 4*.044*(t/T)*(1-t/T)*m*m-.0055*exp(-(t/.041)**2)
 u=(t-T)/.179
 if u<1:return 4*.00752*u*(1.-u)
 return .0
def groundpos(i,tt):
 t=tt-pulse[i]
 u=1.-ramp(t,-1.2,.73)
 phi=[-7.,18.,-46.,6.][i]+u*(39.-22*i)
 y=(i-1.5)*.286
 x=(-.073 if i%2 else .073)*u+.028*(1.5-i)
 z=.316+bounce(t,i)
 tilt=(-1 if i%2 else 1)*(8.*(1.-ramp(t,-.73,.0))+2.4*sin(t*12.21)*exp(-max(.0,t)*4.)*ramp(t,-1.21,-.15))
 return v(x,y,z),phi,tilt
def linegroup(b):
 objs=[]
 for i in range(4):
  c,roll,tilt=groundpos(i,b);objs+=wheel(c,roll=roll,tilt=tilt)
 return objs
powder=[spill(21001+i,1617) for i in range(4)]
def plume(c,i,b):
 t=(b-pulse[i])*3./7
 if t<-.035 or t>.91:return EMPTY
 p,L,rad,rot=powder[i]
 O,_,_=groundpos(i,pulse[i]);age=t-.049*p[:,2]+.021
 u=np.maximum(0.,age)
 speed=.37+1.69*p[:,3]
 spread=.027+.066*rad+speed*u/(1.+1.41*u)
 center=np.stack([O[0]+L[:,0]*spread*1.37,O[1]+L[:,1]*spread*.81,.003+(.61+2.06*p[:,4]**1.8)*u-5.211*u*u],1)
 life=.76-.13*p[:,6]
 k=sigmoid((life-u)/.21)*sigmoid(u/.013)
 scale=(.00091+.00591*p[:,5]**3.15)*k
 sel=(scale>.0002)&(center[:,2]>-.0008)&inview(c,.11,center,.031)
 if not np.any(sel):return EMPTY
 return dust(mesh.snow0+(p[sel,6]*3).astype(int),center[sel],scale[sel])
kicker=spill(7584,4333)
def skid(c,b,x):
 p,L,rad,rot=kicker
 t=np.mod((b-36.)*3/7.+p[:,0]*.671,.671)
 O=np.zeros((len(t),3))
 O[:,0]=x-.071-.087*rad-t*(.412+3.16*p[:,1])
 O[:,1]=.232*(p[:,2]-.5)+(p[:,3]-.5)*t*2.13
 O[:,2]=.002+.063*(1.-rad)*p[:,4]+t*(.43+2.69*p[:,5]**2)-4.97*t*t
 scales=(.0008+.0059*p[:,6]**3.4)*sigmoid((b-35.92)/.643)*sigmoid((40.24-b)/.877)
 active=(O[:,2]>.0)&(scales>.00041)&inview(c,.13,O)
 return dust(mesh.snow0+(p[active,7]*3.).astype(int),O[active],scales[active])
