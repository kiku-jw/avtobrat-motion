from physical import *
# Sample actual vertices on each shoulder, using barycentric interpolation.
# Random facets travel with the tread, shedding fine chips as they arc upwards.
def bind(bits=39):
 batches=[]
 gen=np.random.default_rng(760461)
 for side in range(6):
  m=np.fromfile('stage/ice/tread%d.bin'%side,dtype='f').reshape(-1,3,8)
  rad=np.linalg.norm(m[:,:,0:3:2].mean(axis=1),axis=1)
  r2=np.max(rad)
  rate=sigmoid((rad-(r2-.007))/.006)*(.15+.87*(1.-sigmoid((rad-(r2-.0018))/.0018)))
  for i in range(66):
   p=m[gen.choice(len(m),bits,replace=True,p=rate/rate.sum())]
   f=gen.dirichlet([1,1,1],bits)
   posts=(p*f[:,:,None]).sum(1)
   xyz=posts[:,:3]+posts[:,4:7]*gen.uniform(-.00017,.00049,(bits,1))
   id=gen.choice([mesh.snow0,mesh.snow1,mesh.snow2],bits,p=[.07,.23,.7])
   size=gen.uniform(.00019,.00120,bits)*(gen.random(bits)**1.45+.31)
   batches.append(np.c_[np.full(bits,i+side*66),xyz,id,size,gen.random(bits)])
 return np.concatenate(batches)
icegrain=bind()
def crust(c,seg,level,cover=False):
 r=icegrain
 ind=r[:,0].astype(int)
 affine=seg[ind]
 px=multi(affine[:,1:10].reshape(-1,3,3).transpose(0,2,1),r[:,1:4])+affine[:,10:]
 rad=r[:,5]
 # Occluded binds at the front are culled with a soft sector at the trailing side.
 t=sigmoid((-px[:,0]-.01)/.097)*sigmoid((.358-px[:,2])/.123)
 resid=(.55+.45*np.sin(r[:,1]*127.+r[:,2]*561.+r[:,0]*.31))
 size=rad*level*t*(.53+1.26*resid)
 vis=(size>.000127)&inview(c,.061,px,.032)&(px[:,2]>.0087)
 return dust(r[vis,4],px[vis],size[vis])
# Powder trapped near the trough, migrating with the snow instead of with the lens.
def roadside():
 g=np.random.default_rng(82215)
 out=[]
 for side in [-1,1]:
  p=g.uniform(-.83,.475,3119)
  yy=side*(.0943+g.normal(0.,.0047,len(p)))
  ht=.014+.0025*np.exp(-((abs(yy)-.097)*91.)**2)
  radius=.00019+.0024*g.uniform(0.,1.,len(p))**4
  out.append(np.c_[p,yy,ht-.00063+.0005*g.standard_normal(len(p)),radius,g.integers(0,3,len(p))])
 return np.concatenate(out)
banks=roadside()
def crumbs(c,cx):
 xyz=banks[:,:3]-v(cx,0.,0.)
 size=banks[:,3]*sigmoid((.049-xyz[:,0])/.131)
 vis=(size>.00019)&inview(c,.027,xyz,.038)
 return dust(mesh.snow0+banks[vis,4],xyz[vis],size[vis])
