"""Prepare a real, lit interior and preserve the original coupe exterior and AO."""
from shop import *
def tube(mesh,a,b,width,mat,steps=14):
 a=np.array(a);b=np.array(b);axis=unit(b-a)
 t=np.linspace(0,2*pi,steps,endpoint=False)
 u=unit(np.cross(axis,[.71,-.273,.07]));v=np.cross(axis,u)
 r=u*np.cos(t)[:,None]+v*np.sin(t)[:,None]
 mesh.strip(a+width*r,b+width*r,mat,smooth=(r,r))
def rounded(mesh,origin,scale,pow1,mat,R=np.eye(3),slices=24):
 u=np.linspace(0,2*pi,4*slices,endpoint=False)
 def sc(x,q):return np.sign(x)*abs(x)**q
 coords=np.stack([np.zeros_like(u),np.sin(u),np.cos(u)],axis=1)
 l=None
 for t in np.linspace(-pi*.5+.00007,pi*.5-.00007,slices+1):
  g=coords*cos(t)+np.array([sin(t),0.,0.])
  points=sc(g,pow1)
  p=origin+(points*scale)@R.T
  n=unit(sc(g,2.-pow1)/scale)@R.T
  if l is not None:mesh.strip(l,p,mat,smooth=(N,n))
  l=p;N=n
def build():
 w=Metal()
 center=np.array([-.32,-.403,.949])
 R=axes(1,-.347)
 wheel=Metal()
 curve=[(.0172*sin(t),.1708+.0189*cos(t)) for t in np.linspace(0,2*pi,19)]
 wheel.lathe(0,(0,0,0),curve,26,count=144)
 wheel.lathe(0,(0,0,0),[(-.162,.001),(-.162,.042),(-.033,.042),(-.026,.076),(.018,.076,27),(.025,.071),(.028,.066),(.031,.021,27),(.033,.018,28),(.034,.016,26),(.034,.003)],26,count=48)
 for a in (0.,.5*pi,pi):
  T=axes(0,a)
  rounded(wheel,T@np.array([.004,-.098,0.]),np.array([.016,.067,.023]),.58,26,T,8)
  rounded(wheel,T@np.array([.022,-.092,-.0195]),np.array([.002,.062,.0051]),.57,27,T,8)
 v=wheel.batch();v[:,:,:3]=center+v[:,:,:3]@R.T;v[:,:,4:7]=v[:,:,4:7]@R.T
 w.blocks.append(v)
 # Binnacle, twin clocks and the dash stitched brow.
 rounded(w,[-.591,-.404,1.015],[.148,.208,.097],.61,26,axes(1,-.086),15)
 for y in (-.328,-.482):
  w.lathe(0,(-.464,y,1.008),[(-.029,.073),(.0,.067,27),(.004,.063),(-.003,.059),(-.003,.005)],26,count=48)
 tube(w,[-.519,-.72,.988],[-.519,.711,.988],.0042,27,8)
 tube(w,[-.507,-.71,.982],[-.507,.708,.982],.0018,29,8)
 # The mirror stays well below the front window and away from the headliner.
 r=axes(2,-.123)@axes(1,-.054)
 tube(w,[-.318,.0,1.336],[-.213,.0,1.279],.0165,26)
 rounded(w,[-.315,0.,1.332],[.024,.037,.012],.56,26,axes(1,-.369),9)
 rounded(w,[-.205,0.,1.274],[.022,.124,.0365],.56,26,r,15)
 rounded(w,[-.185,-.003,1.273],[.003,.115,.030],.52,28,r,11)
 rounded(w,[-.204,0.,1.233],[.014,.026,.0067],.58,26,r,7)
 # Headrest supports, side bolsters and double piping.
 for side in (-1,1):
  for dy in (-.078,.078):
   y=side*.415+dy
   tube(w,[.36,y,1.006],[.393,y,1.115],.0071,27)
  for x in (-1,1):
   y=side*.414+x*.125
   a=np.linspace(.0,1.,14)
   points=np.stack([.367+.012*a+.009*a**3,np.full_like(a,y),1.107+a*.147],1)
   for p,q in zip(points,points[1:]):tube(w,p,q,.00139,29,6)
  rounded(w,[.312,side*.414,.89],[.104,.238,.149],.62,26,axes(1,.264),14)
 # Floor pan, differentials and the forward air dam should occlude the sky under the car.
 w.box([-.04,0.,.287],[3.203,1.193,.144],24)
 w.box([-1.756,0.,.294],[.184,1.104,.13],24)
 w.box([1.458,0.,.348],[.323,.964,.118],24)
 w.box([-.088,0.,.198],[2.606,1.082,.069],24)
 tube(w,[-1.128,.24,.182],[1.699,.24,.182],.0412,18,12)
 tube(w,[-1.128,-.24,.182],[1.699,-.24,.182],.0412,18,12)
 base=np.fromfile('library/coupe.bin','f').reshape(-1,3,8)
 # Both hero views share the same outer projector barrels and Fresnel ridges.
 import projector
 lens=np.fromfile('stage/optic/carLED.bin','f').reshape(-1,3,8).copy()
 lens=lens[::1]
 codes=lens[:,0,3].copy()
 for k,m in {91:12,92:11,90:7,63:3,64:13,62:6,65:18}.items():lens[codes==k,:,3]=m
 lens[:,:,:3]=projector.mark+lens[:,:,:3]@projector.R.T
 lens[:,:,4:7]=lens[:,:,4:7]@projector.R.T
 piece=base[:,:,:3].mean(1)
 piece[:,1]=-abs(piece[:,1])
 q=(piece-projector.mark)@projector.R
 m=base[:,0,3].astype(int)
 r=np.linalg.norm(q[:,[0,2]],axis=1)
 hide=(((m==11)|(m==12))&(piece[:,1]<-.559))|((m==13)&(r<.051)&(abs(q[:,1])<.106))
 mirror=lens.copy()
 mirror[:,:,1]*=-1.;mirror[:,:,5]*=-1.
 geo=np.concatenate((base[~hide],lens,mirror,w.batch()),axis=0)
 geo.tofile('stage/optic/cabin.bin')
 print(len(geo),len(base),np.isfinite(geo).all())
if __name__=='__main__':build()
