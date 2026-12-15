from shop import *
from scipy.spatial import Voronoi,ConvexHull
D=Path('stage/ice')
D.mkdir(parents=True,exist_ok=True)
def path(n):return str(D/(n+'.bin'))
def save(m,n):
 if hasattr(m,'batch'):m=m.batch()
 m=np.ascontiguousarray(m,dtype='f').reshape((-1,3,8));assert len(m)>0 and np.isfinite(m).all()
 m.tofile(path(n))
def slot(t,j):return t[t[:,0,3]==j]
def load(n):return np.fromfile('assets/'+n+'.bin.ao',dtype='f').reshape((-1,3,8))
def wheelparts():
 t=load('winter')
 save(t[t[:,0,3]!=34],'side')
 tread=slot(t,34)
 core=[]
 pos=0
 for k,T in enumerate([714,918,1026]*2):
  band=tread[pos:pos+T*66].reshape((66,T,3,8));pos+=T*66
  raw=band[0]
  C=raw[:,:,:3].mean((0,1))
  test=raw[0,0,:3]@axes(1,2*pi*(1.+.017*sin(2*pi*13/66))/66).T
  assert np.linalg.norm(test-band[1][0,0,:3])<1.e-6
  # Cap the base, preserving the angled chevron on both ends.
  n=(18 if k%3!=2 else 20);z=22 if k%3==0 else 28
  tmp=raw.reshape((n-1,z-1,2,3,8))
  if k>=3:tmp=tmp[:,:,:,[0,2,1],:]
  a=tmp[:,:,0,0,:3]
  lo=np.r_[a[:,0],tmp[-1,0,0,1,:3][None]]
  hi=np.r_[tmp[:,:,1,2,:3][:,-1],tmp[-1,-1,0,2,:3][None]]
  m=Metal();m.strip(hi,lo,35,wrap=False)
  cap=m.batch();cap[:,:,7]=.51
  save(np.concatenate([raw,cap]),f'tread{k}')
  core.append(C)
 assert pos==len(tread)
 np.save(D/'blocks.npy',core)
 # Separate lug screws, mark is re-cut in the shader.
 bolt=load('bolts');p=bolt[:,:,:3].mean(1);idx=np.floor(np.arctan2(p[:,0],p[:,2])*5/(2*pi))%5
 for i in range(5):save(bolt[idx==i],f'lug{i}')
 cap=load('cap');save(cap[cap[:,0,3]!=46],'plate')
 # Light-gauge barrel ribbons with five cast spokes and central boss.
 t=load('alloy');p=t[:,:,:3].mean(1)
 theta=np.arctan2(p[:,0],p[:,2])
 rr=np.linalg.norm(p[:,[0,2]],axis=1)
 mid=t[:,0,3]
 barrel=(mid==40)|(mid==41)|((mid==43)&(rr>.197)&((p[:,1]<-.088)|(p[:,1]>.077)))
 center=(~barrel)&(rr<.0676)|((mid==47)&(rr<.13))|(mid==45)
 spoke=~(barrel|center)
 save(t[center],'center')
 for i in range(5):save(t[spoke & (np.rint(theta*5/(2*pi))%5==i)],f'fork{i}')
 for i in range(36):save(t[barrel & (np.rint(theta*36/(2*pi))%36==i)],f'rim{i:02}')
 print('Wheel',pos,len(tread),'moulds,',center.sum(),spoke.sum(),barrel.sum())
def face(m,p,depth,bevel,mat=60,dent=.06,offset=0.):
 p=np.asarray(p)
 center=p.mean(0);s=center.copy()
 pts=[]
 for i,a in enumerate(p):
  prev=p[(i-1)%len(p)];next=p[(i+1)%len(p)]
  ln=np.linalg.norm(prev-a);rn=np.linalg.norm(next-a)
  u=(prev-a)/ln+(next-a)/rn
  pts.append(u)
 base=np.c_[p[:,0],np.zeros(len(p))+offset,p[:,1]]
 lip=np.c_[p[:,0]+np.array(pts)[:,0]*bevel,np.zeros(len(p))+offset,p[:,1]+np.array(pts)[:,1]*bevel]
 Y=np.array([0.,1.,0.])
 m.strip(base-Y*(depth-bevel),base+Y*(depth-bevel),mat)
 for j in (-1,1):
  m.strip(base+Y*j*(depth-bevel),lip+Y*j*depth,mat+1)
  m.fan(lip+Y*j*depth,mat,pivot=np.array([s[0],offset+j*(depth+dent*bevel),s[1]]))
def hexagon(radius,center=(0.,0.),n=6,offset=0.):
 theta=np.arange(n)*2*pi/n+offset
 return radius*np.stack([np.sin(theta),np.cos(theta)],1)+center
def needle(m,start,end,half,thick,frost=.27,offset=0.,facets=True,mat=60):
 start,end=np.array(start),np.array(end)
 v=end-start;d=unit(v);n=np.array([-d[1],d[0]])
 p=[start-half*.3*d,start+n*half*.79+d*half*.22,start+n*half+d*half*.94,end+n*half*.884-d*half*.62,end,end-n*half*.884-d*half*.62,start-n*half+d*half*.94,start-n*half*.79+d*half*.22]
 face(m,p,thick,half*frost,mat,.139,offset)
 if facets:
  for side in (-1.,1.):
   for k in range(2):
    loc=side*(.56+.153*k)*half
    pt=start+n*loc+d*half*1.02
    sz=end+n*loc-d*half*.96
    if np.linalg.norm(sz-pt)<half:continue
    P=[pt,pt+n*half*.035,sz+n*half*.035,sz]
    front=-thick+offset-half*.038
    m.quad(*[(p[0],front,p[1]) for p in P],62)
def dendrite():
 # The flake is made from articulated columns, plates and fins, not a transparency map.
 m=Metal()
 for i,r in enumerate((.0461,.0393,.0347,.0281,.0216,.0117)):
  face(m,hexagon(r),.0036+.00152*i,min(.0018,r*.089),60,i*.108,offset=.0007*sin(i*4.51))
 for t in np.arange(6)*pi/3+pi/6:
  d=np.array([sin(t),cos(t)])
  needle(m,.018*d,.052*d,.0044,.0035,.29,-.003,False)
 save(m,'seed')
 parts=[];axesinfo=[]
 def part(m,name,center,ps):
  save(m,name);parts.append(name);axesinfo.append([center[0],0.,center[1],ps])
 m=Metal()
 needle(m,(0.,.021),(0.,.189),.00651,.00638,.36,.0003)
 needle(m,(0.,.039),(0.,.169),.00243,.00116,.25,-.0059)
 face(m,hexagon(.01388,(.0,.1789)),.0052,.00138,60,.36,offset=.00036)
 face(m,hexagon(.0082,(.0,.1789)),.0064,.00136,60,.18,offset=.00017)
 face(m,hexagon(.0114,(.0,.0908)),.0069,.00156,60,.46)
 part(m,'main',[0,.101],.0)
 for side in [-1,1]:
  for j,(z,len0,w) in enumerate([(.038,.034,.00521),(.054,.046,.00438),(.071,.043,.0032),(.092,.063,.00593),(.107,.0434,.00428),(.122,.021,.00327),(.136,.0308,.00449),(.152,.018,.00332),(.166,.011,.00236)]):
   m=Metal()
   o=np.array([side*.00232,z]);d=np.array([side*sin(pi/3),.5])
   tip=o+d*len0
   dep=w*.863;off=sin(94*z)*.001
   needle(m,o,tip,w,dep,.32,off,j in (1,3,4,6))
   if j in (1,3,4,6):
    face(m,hexagon(w*1.48,tip-d*w*.33),dep+.0005,w*.285,offset=off)
   if j in (1,2,3,4,6):
    for k,s in enumerate([.41,.615,.78]):
     if k==1 and j!=3:continue
     if j==6 and s>.65:continue
     a=o+d*len0*s
     e=np.array([0.,1.]) if k!=1 else np.array([side*.866,-.5])
     length=len0*(.314-.046*k)
     needle(m,a,a+e*length,w*.444,dep*.74,.239,off-.00021,False)
   part(m,'arm%02d'%len(parts),(o+tip)/2.,z/.1949)
 m=Metal()
 for i,a in enumerate([.052,.067,.117,.146]):
  for k in range(3):
   face(m,hexagon(.00482-.00052*k,(0.,a)),.00111,.00057,60,.06,-.0057-k*.00048)
 part(m,'veins',[0.,.099],.28)
 np.save(D/'arms.npy',axesinfo)
 (D/'branch').write_text('\n'.join(parts))
 print('dendrite',len(parts),len(parts)*6+1)
def shards():
 rng=np.random.default_rng(12621)
 for i in range(9):
  pts=rng.normal(size=(19,3));pts=unit(pts)*rng.uniform(.7,1.22,(19,1))
  pts*=np.array([1.,rng.uniform(.18,.68),rng.uniform(.45,1.81)])
  m=Metal();m.triangles(pts[ConvexHull(pts).simplices],63);save(m,f'cr{i:02}')
 for i in range(3):
  m=Metal();a=np.eye(3);p=[a[0],a[1],-a[0],-a[1]]
  for j in [-1,1]:m.fan(p,67+i,pivot=a[2]*j)
  save(m,f'snow{i}')
 m=Metal()
 face(m,hexagon(.994),.33,.135,60,.34)
 save(m,'pearl')
def frazil():
 # A ring-shaped ice shell following the tyre. Individual front panes are Voronoi cells.
 rng=np.random.default_rng(2168)
 n=103;r=.375
 samples=rng.uniform(-.405,.405,size=(180,2))
 samples=samples[np.linalg.norm(samples,axis=1)<.315]
 u=np.linspace(0,2*pi,24,endpoint=False)
 s=np.c_[np.sin(u),np.cos(u)]
 points=np.r_[samples,.346*s,.425*s]
 v=Voronoi(points)
 attrs=[]
 for i in range(len(points)-len(u)):
  ids=v.regions[v.point_region[i]]
  if not ids or -1 in ids:continue
  p=v.vertices[ids]
  cen=p.mean(0);hypot=np.linalg.norm(cen)
  if hypot>.39:continue
  dx=rng.uniform(.0,.004)
  plank=Metal()
  front=-.134-dx
  shape=p*.997+cen*.003
  # A hairline edge shadow is left at the split.
  p1=np.c_[shape[:,0],np.ones(len(shape))*(front+.00517),shape[:,1]]
  p2=p1.copy();p2[:,1]=-.11003
  vec=np.c_[shape[:,0]-cen[0],np.zeros(len(shape)),shape[:,1]-cen[1]]
  p3=p1-.00344*unit(vec);p3[:,1]=front
  plank.strip(p1,p3,65);plank.strip(p1,p2,64)
  wobble=rng.uniform(.0009,.004)
  plank.fan(p3,64,pivot=[cen[0],front-wobble,cen[1]])
  plank.fan(p2,64,pivot=[cen[0],-.10806,cen[1]])
  save(plank,'cell%03d'%len(attrs))
  attrs.append((cen[0],-.121,cen[1],hypot,rng.random()))
 for i in range(30):
  a0=(i+.004)*pi/15;a1=(i+.996)*pi/15;ac=(i+.5)*pi/15
  m=Metal();ri=.321;ro=.363+.013*rng.random()
  m.lathe(1,(0,0,0),[(-.118,ri),(-.113,ro,65),(-.103,ro+.004,64),(.121,ro,65),(.13,ro-.005),(.127,ri),(-.118,ri)],64,3,start=a0,end=a1,knurl=1)
  for a in [a0,a1]:
   m.quad(*[(sin(a)*r,y,cos(a)*r) for r,y in [(ri,-.118),(ro,-.113),(ro,.121),(ri,.127)]],65)
  save(m,'cell%03d'%len(attrs))
  attrs.append((.345*sin(ac),-.004,.345*cos(ac),.345,rng.random()))
 np.save(D/'cells.npy',attrs);print('ice shell',len(attrs))
if __name__=='__main__':
 wheelparts();dendrite();shards();frazil()
