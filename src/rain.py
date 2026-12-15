from shop import *
from scipy.spatial import cKDTree
rng=np.random.default_rng(7261)
t=np.fromfile('library/coupe.bin','f').reshape((-1,3,8))
P=t[:,:,:3].mean(1);N=t[:,:,4:7].mean(1)
ok=(t[:,0,3]==0)&(P[:,0]<-1.61)&(abs(P[:,1])<.52)&(P[:,2]>.71)&(N[:,2]>.36)
X=t[ok][:,:,:3];V=t[ok][:,:,4:7]
area=np.linalg.norm(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]),axis=1)
print(len(X),area.sum()*.5);num=21640
ix=rng.choice(np.arange(len(X)),size=num,p=area/area.sum())
u=rng.uniform(0,1,(num,2))
u[u.sum(1)>1]=1-u[u.sum(1)>1];w=np.column_stack([u,1.-u.sum(1)])[:,:,None]
p=(X[ix]*w).sum(1);normal=unit((V[ix]*w).sum(1));rel=p-np.array([-2.052,.0016,.804])
r=np.clip(.000265*np.exp(rng.normal(.601,.89,num)),.000124,.00391)*(.863+.28*rng.random(num))
keep=(rel[:,0]>-.16)&(rel[:,0]<.29)&(abs(rel[:,1])<.234)&(rel[:,2]>-.061)&((rel**2).sum(1)**.5>(.047+r))&(rng.random(num)<(.62-.37*np.cos(43*p[:,1]+31*p[:,0])))
p=p[keep];normal=normal[keep];r=r[keep]
tree=cKDTree(p);valid=np.ones(len(p),bool)
for i in np.argsort(r)[::-1]:
 if valid[i]:
  near=tree.query_ball_point(p[i],r[i]*2.35)
  mask=np.linalg.norm(p[i]-p[near],axis=1)<1.18*(r[i]+r[near])
  valid[np.array(near)[mask]]=False
  valid[i]=True
p=p[valid];normal=normal[valid];r=r[valid]
print('Water beads',len(p))
group=[]
for low,high,S,H in [(0,.000421,7,3),(.000421,.00092,10,4),(.00092,.00173,14,5),(.00173,.009,22,7)]:
 ii=(r>=low)&(r<high)
 cent=p[ii];z=normal[ii]
 x=unit(np.cross(z,np.array([0,1,0])));y=np.cross(z,x)
 xR=rng.uniform(.96,1.36,len(cent));yR=rng.uniform(.92,1.08,len(cent))
 tip=rng.uniform(.49,.956,len(cent))
 height=.88*rng.uniform(.688,1.143,len(cent));R=r[ii]/np.sin(tip)
 a=np.linspace(0,2*pi,S,endpoint=False)
 ring=np.sin(a)[None,:,None]*x[:,None,:]*xR[:,None,None]+np.cos(a)[None,:,None]*y[:,None,:]*yR[:,None,None]
 phase=rng.uniform(0,2*pi,(len(cent),1,1))
 ring=ring*(1.+.054*np.cos(a[None,:,None]*3+phase)+.029*np.sin(a[None,:,None]*4-phase*.643)+.116*np.cos(a[None,:,None]+phase*.368))
 def circle(k):
  phi=tip*k/H
  n=unit(ring*np.sin(phi)[:,None,None]+z[:,None,:]*(np.cos(phi)/height)[:,None,None])
  v=cent[:,None,:]+R[:,None,None]*(np.sin(phi)[:,None,None]*ring+((np.cos(phi)-np.cos(tip))*height-.06*np.sin(tip))[:,None,None]*z[:,None,:])
  out=np.ones((*v.shape[:2],8),'f');out[:,:,:3]=v;out[:,:,4:7]=n;out[:,:,3]=85;out[:,:,7]=1.-k/H;return out
 l=circle(0)
 for j in range(H):
  h=circle(j+1);hn=np.roll(h,-1,axis=1);ln=np.roll(l,-1,axis=1)
  if j!=0:group.append(np.stack([l,ln,h],axis=2).reshape(-1,3,8))
  group.append(np.stack([ln,hn,h],axis=2).reshape(-1,3,8))
  l=h
a=np.concatenate(group);print('Triangles',len(a));a.tofile('stage/optic/drops.bin')
