from frost import *
from lab import *
from icebox import path,D
from types import SimpleNamespace
P=900./70.
arms=(D/'branch').read_text().splitlines()
stems=np.load(D/'arms.npy');cells=np.load(D/'cells.npy');centers=np.load(D/'blocks.npy')
names=['side','plate','seed','center','pearl']+['tread%d'%i for i in range(6)]+['fork%d'%i for i in range(5)]+['rim%02d'%i for i in range(36)]+['lug%d'%i for i in range(5)]+arms+['cell%03d'%i for i in range(len(cells))]+['cr%02d'%i for i in range(9)]+['snow%d'%i for i in range(3)]
meshid={k:i+4 for i,k in enumerate(names)}
mesh=SimpleNamespace(**meshid)
which=dims[:3]+[path('plate')]+[path(n) for n in names]
def styleB(b,seq=10,exp=.95,phase=0.,sky=0.,key=1.,edge=1.,ground=0.,rim=1.,sweep=-1.,beam=0.,spark=1.,crack=0.,axis=(1.,0.,0.),flake=0.,count=0.,scroll=0.,flare=0.,wind=0.,glow=.16,streak=.43):
 return [seq,exp,phase,sky,key,edge,ground,rim,sweep,beam,spark,crack,*axis,flake,count,scroll,flare,wind,b*3/7,glow,streak,1.]
axisY=[mat(0,i*60,0) for i in range(6)]
def flake(aspect=np.eye(3),o=v(0,0,0)):
 p=[pose(mesh.seed,o,aspect)]
 for r in axisY:
  R=aspect@r
  p+=[pose(mesh.main+i,o,R) for i in range(len(arms))]
 return p
def prison(rot=np.eye(3),center=v(0,0,0)):
 return [pose(mesh.cell000+i,center,rot)for i in range(len(cells))]
def model(b):
 if b<10:
  t=b/10;u=ease(t)
  L=.079+.404*u
  c=cam((.012*(1.-u),0,.113*(1.-u)),24.+59*u,16.-13*u,L,75,.533,.479,-31+29*t,8+.2*b,.001-.004*u)
  return c,styleB(b,sky=0.,phase=-2.81+4.2*t,glow=.177,sweep=-.221+.44*t,beam=.39,axis=(.841,0.,-.557)),flake(mat(-5,1.3*b,3))
 if b<20:
  u=(b-10)/10
  a=90-74*u
  c=cam((0,0,.316),a,5+14*u,.953,58,.5,.493,-8+13*u,5.4)
  return c,styleB(b,sky=u*1.08,phase=-1.91+4.37*u,ground=1.,count=1.),wheel((0,0,.316),roll=-16+82*u)
 if b<30:
  u=(b-20)/10
  c=cam((0,0,0),95-47*u,5+6*u,.94,62,.5,.49,4-11*u,8.)
  return c,styleB(b,sky=.81*u,phase=-.6+2.33*u,glow=.174,crack=u*.147),wheel((0,0,0))+prison()
 if b<40:
  u=(b-30)/10
  c=cam((0.,-.085,.258),62+26*u,16-9*u,.392-.143*u,68,.5,.469,-17+13*u,10.,-.002)
  return c,styleB(b,sky=.31,phase=2.61-4.3*u,crack=.7),wheel((0,0,0))
 u=(b-40)/10
 c=cam((0.,-.082,0.),41+49*u,13-10*u,.203+.114*u,71,.5,.46,-27+26*u,6.,.001)
 return c,styleB(b,sky=.28,phase=1.5-2.3*u),wheel((0,0,0))
if __name__=='__main__':
 name=sys.argv[1];samples=int(os.getenv('S',10))
 q=Queue(f'tests/{name}.txt',int(os.getenv('W',332)),which)
 for i,b in enumerate(map(float,sys.argv[2:])):
  q.send(f'tests/{name}/{i:03d}.png',lambda f:model(b),0,samples,1,.0)
 q.close()
