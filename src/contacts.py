"""Sample-accurate contact events derived from the tread instance angles in film B.
A rough surface audibly varies the force and duration of each impulse.
"""
from dub import *
from scipy.interpolate import PchipInterpolator
def render(blk,control):
 row,theta,seed=blk
 local={};used=set()
 rng=np.random.default_rng(880303)
 roundtrip=2*np.pi
 rowphase=theta/roundtrip
 P=3./7.
 sec=(np.arange(12*30*8)/240.)
 r=lambda:rng.random()
 for seg in range(3):
  z=np.zeros((N,2),'f')
  if seg==0:
   t=(rowphase+.583)%1.
   # Closed face contact happens near the last third of the eased travel.
   d=.358*((2.*t)%1.)+.052*np.abs(row-2.5)+.019*seed[:,1]+.057
   when=P*(8.569+4.991*(d+.303))
   pan=(row-2.5)*.141-.237*np.sin(theta)
   force=(.34+.66*np.sin(theta)**2)*(.7+.3*((seed[:,0]+1)*.5))
  elif seg==1:
   # One footprint length for each tread pitch, traversed at the retimed ground speed.
   seconds=4.5*P
   travel=5.93*seconds-1.078*seconds**2
   pos=np.r_[tuple((cycle+(.5-197./360.-rowphase)%1.)*.312*roundtrip for cycle in range(4))]
   pos=pos[pos<travel]
   a=(5.93-np.sqrt(5.93**2-4.312*pos))/(2*1.078)
   when=27.5*P+a
   pan=-.21+.332*a/seconds+.08*rng.uniform(-1.,1.,len(a))
   force=np.power(.976-.33*a/seconds,1.21)*rng.uniform(.27,1.,len(a))
  else:
   # Grains release along the back edge of the loaded tire, then fall silent as the
   # camera loses the patch. Cross from close ice scratching into compressed powder.
   u=np.linspace(.0,1.,2001)
   dist=PchipInterpolator([0,.17,.33,.493,.665,.825,1.],[-.321,-.155,-.017,.13,.24,.328,.485])(u)+.321
   pos=np.sort((((.321/(.31596*roundtrip))-.0-rowphase)%1.)*.31596*roundtrip)
   pos=pos[(pos>0)&(pos<dist[-1])]
   t=np.interp(pos,dist,u)
   when=P*(32.+8.02*t)+.038
   pan=.261-.431*t+.16*rng.uniform(-1,1,len(t))
   force=rng.uniform(.48,1.,len(t))*(1.-.63*t)
  for i,tt in enumerate(when):
   mut=r()
   if seg==0:
    if mut<.225:id=399012;offset=rng.choice([22.817,21.278,24.569]);pitch=.57+.42*r();damp=.117
    else:id=445781;offset=rng.choice([.765,1.65,1.935,2.616,3.503,4.439]);pitch=1.19+.74*r();damp=1.
   elif seg==1:
    if mut<.17:id=730045;offset=rng.choice([.123,.393,.669,1.401,1.713]);pitch=1.11+.71*r();damp=.147
    else:id=445781;offset=rng.choice([.765,1.65,1.935,2.616,3.503,4.439]);pitch=.79+.61*r();damp=.848
   else:
    if mut<.267:id=445781;offset=rng.choice([.765,1.65,1.935,2.616,3.503,4.439]);pitch=.62+.433*r();damp=.513
    else:id=730046;offset=rng.choice([.132,.327,.531,.855,1.113]);pitch=.71+.365*r();damp=1.
   used.add(id)
   # Jitter is the natural delay to maximum compression, not a change in wheel rotation.
   point=tt+rng.uniform(.0002,[.0057,.0029,.012][seg])
   n=int(S*rng.uniform(.014,[.061,.03,.079][seg]))
   idx=np.arange(n)
   x=audio(id)
   center=offset*S+pitch*(idx-.224*n)
   pos=center.astype(int)
   pos=np.minimum(pos,len(x)-2);pos=pos.clip(min=0)
   v=(x[pos,0]*(1.-center+pos)+x[pos+1,0]*(center-pos))
   v-=v.mean()
   u=idx/n;v*=np.minimum(1.,u*5.42)*np.square(1.-u)
   v*=damp*force[i]*(.067+.92*r()**2)/(np.max(abs(v))+.00019)
   patch(z,point-.224*n/S,drift(np.column_stack((v,v)).astype('f'),float(pan[i])))
  z=eq(z,[[hp(171),lp(7650),bell(1366,-2.73)],[hp(134),lp(4831),bell(473,-2.01)],[hp(191),lp(8563),bell(1831,-3.7)]][seg])
  x=[[(10.,-26.),(10.43,-2.3),(10.84,.6),(11.38,-1.62),(11.916,.33),(12.4,-2.7),(12.93,-18.),(13.526,-53.)],[(27.5,-22.),(28.2,-1.2),(28.94,.4),(30.34,-.46),(31.5,1.),(31.958,-.92),(32.01,-29.)],[(32.,-24.),(32.16,-.64),(33,1.),(34.31,.449),(35.94,-2.14),(36.73,-5.91),(37.93,-22.),(38.99,-67.)]][seg]
  z*=amp(np.interp(np.arange(N)/(P*S),*zip(*x)))[:,None]
  target=control[seg]
  z*=amp(target-lvl(z))
  local[seg]=(z,len(when))
 return local,used
