"""Five pieces of machined aluminium for the reveal. Each piece is bevelled on both faces."""
from shop import *
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def cut(points):
 q=np.asarray(points); remain=list(range(len(q)));tris=[]
 while len(remain)>3:
  for i,now in enumerate(remain):
   l=remain[i-1];r=remain[(i+1)%len(remain)]
   a,b,c=q[l],q[now],q[r]
   if cross(b-a,c-a)<=.00001:continue
   if any(min(cross(b-a,q[j]-a),cross(c-b,q[j]-b),cross(a-c,q[j]-c))>=0 for j in remain if j not in (l,now,r)):continue
   tris.append([l,now,r]);del remain[i]
   break
  else:raise ValueError('non simple')
 tris.append(remain)
 return np.array(tris)
def make(i,points):
 q=np.array(points,dtype=float)
 area=sum(cross(a,b)for a,b in zip(q,np.roll(q,-1,axis=0)))
 if area<0:q=q[::-1]
 ctr=(q.min(axis=0)+q.max(axis=0))*.5
 q-=ctr
 t=cut(q)
 d=unit(np.roll(q,-1,axis=0)-q)
 n=np.stack([-d[:,1],d[:,0]],axis=1);f=np.roll(n,1,axis=0)
 offset=(n+f)/(1.+np.sum(f*n,axis=1)[:,None])
 mesh=Metal()
 def ring(y,s):
  p=q+offset*s
  return np.stack([p[:,0],np.full_like(p[:,0],y),p[:,1]],axis=1)
 z=[(-.080,.0101,36),(-.0784,.0048,36),(-.074,.0011,36),(-.070,0.,35),(.040,0.,37),(.044,.0037,36),(.054,.0049,35),(.064,.0049,36),(.070,.0102,36)]
 for (x,r,m),(y,u,_) in zip(z,z[1:]):mesh.strip(ring(x,r),ring(y,u),m)
 mesh.triangles(ring(*z[0][:2])[t],30+i)
 mesh.triangles(ring(*z[-1][:2])[t],35)
 mesh.save(f'stage/optic/metal{i}.bin')
 return ctr
# The centre-line slope of all three inlays matches the leg of the M.
pieces=[[(.05,.68),(.338,1.),(.645,1.),(.366,0),(.043,0),(.228,.688),(.004,.512)]]
for k in range(3):
 x=.56+.187*k
 pieces.append([(x,.0),(x+.149,0),(x+.57+.149,1.),(x+.57,1.)])
pieces.append([(1.133,0.),(1.703,1.),(2.069,1.),(2.055,.461),(2.402,1.),(2.811,1.),(2.811,0.),(2.478,0.),(2.478,.496),(2.148,0.),(1.778,0.),(1.791,.498),(1.509,0.)])
mats=[f'stage/optic/metal{i}.bin'for i in range(5)]
centers=[(np.max(p,axis=0)+np.min(p,axis=0))*.5-[1.406,.5] for p in pieces]
if __name__=='__main__':
 for i,p in enumerate(pieces):make(i,p)
