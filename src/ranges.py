"""Distant slopes on three radii. The geometry is viewed from the terrace, not projected onto a card."""
from shop import *
from scipy.ndimage import map_coordinates,gaussian_filter
def build():
 mesh=Metal()
 rng=np.random.default_rng(701)
 for idx,(distance,toe,peak,slope,count,steps) in enumerate([(115.,-.015,.027,.038,1196,18),(254.,.004,.047,.063,1121,20),(550.,.017,.071,.067,1274,22),(1253.,.036,.082,.084,1561,19)]):
  a=np.linspace(-.37,1.97,count)
  d=np.linspace(-1.,.38,steps)
  X,Y=np.meshgrid(a,d)
  seed=rng.standard_normal((217,1743))
  def pn(freq,z,p):
   return map_coordinates(seed,[(Y*.164+p)*freq*1.24+51.,(z+X)*freq+182.],order=3,mode='wrap')
  # Warp the drainage along the fall line before adding leading ribs and scree.
  war=pn(4.,.03,1.)*.033+pn(11.6,.46,.304)*.011+pn(70.,2.83,1.)*.0018
  u=X+.132*war
  band=(1.+np.sin(u*5.97+idx*5.14))*.5
  ridge=pn(4.2,.11,.032)*.0088+pn(9.614,.37,.012)*.0057
  ramp=1.-np.abs(Y+war*2.22+.14*ridge)**1.17
  h=toe+(.002+(peak-toe)*(.61+.49*band))*ramp-slope*(1.-ramp)
  h+=ridge+.0039*pn(25.,.28,.23)+.00165*pn(54.,.37,.228)
  h+=(.020+.001*idx)*np.exp(-((X-[.28,1.37,1.101,.905][idx])/.168)**2)
  h-=.013*np.exp(-((X-.537)/.166)**2)
  # Chutes, branching spurs and broken rock.
  for i,f in enumerate([13.,32.,79.,168.,335.,571.]):
   t=map_coordinates(seed,[(Y*.061+2.21)*f,(X+3.554+war*.513+.181*Y**2)*f],order=1,mode='wrap')
   h+=(np.abs(t)-.744)*.0055*(.619**i)
  h+=rng.normal(size=h.shape)*(.00087 if idx<=1 else .00037)
  h[0]=-max(.12,32/distance)
  ri=distance*(1.+Y*.243+war*.54)
  p=np.stack([ri*np.cos(X),ri*np.sin(X),ri*h],axis=2)
  n=unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
  n1=unit(gaussian_filter(n,sigma=(.65,1.14,0)))
  for i in range(steps-1):mesh.strip(p[i],p[i+1],38+idx,False,(n1[i],n1[i+1]))
 mesh.save('stage/optic/ranges.bin')
if __name__=='__main__':build()
