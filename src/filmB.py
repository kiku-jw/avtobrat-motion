from frostprev import *
import frostprev as before
from splatter import crust,crumbs
# This reel is locked to a 140 pulse: two groups of three make the four contact beats.
# Negative X points backwards along the tire path. The camera rides with the hub.
def paired(b,u):
 return before.wake(b,u)
def movingWheel(pos,roll,indent=.0097,zero=0.):
 # All blocks follow the chord inside the contact patch. Sidewall bulge is a separate elastic volume.
 rows,ang,M,base,theta,seed=blocks
 R=mat(0,roll,0)
 T=R@M
 B=base@R.T
 radius=.31596
 depth=radius-indent
 # Press the running surface flat near the ground and tilt each block onto the contact chord.
 a=np.arctan2(B[:,0],-B[:,2])
 limit=np.arccos(depth/radius)
 edge=np.clip((limit+.056-np.abs(a))/.112,0.,1.)
 eff=sigmoid(edge)
 pad=np.minimum(.0,np.abs(a)-limit)
 shift=np.maximum(.0,radius*np.cos(a)-depth)
 Q=B.copy()
 Q[:,2]+=shift
 Q[:,1]*=1.+eff*.024
 # With a rotating carcass, the long chevron shoulder still steers the ice granules.
 flex=spinmat(.0,a*eff,.0)
 rot=flex@T
 q=Q+pos-multi(rot,centers[rows])
 seg=arraydraw(mesh.tread0+rows,rot,q)
 wheelparts=wheel(pos,roll=roll)
 wheelparts[0]=pose(mesh.side,pos,np.diag([1.,1.+indent*1.56,1.-indent/.332])@R)
 return wheelparts,seg
# Discrete seeded grains at the trailing edge, shed outwards on ballistic trajectories.
pepper=spill(111208,5760)
def flick(c,sec,travel,near=False):
 p,az,r,k=pepper
 elapsed=np.mod(sec+.648*p[:,0],.648)
 if near:
  age=np.mod(sec*.59+.412*p[:,0],.412)
  sign=np.where(p[:,1]>.5,-1.,1.)
  qx=-.08-.068*p[:,3]-.37*age-.29*age*p[:,4]
  qy=sign*(.014+.078*r+.219*age*(p[:,5]-.32))
  qz=.011+(.051+1.077*p[:,2]**2.81)*age-4.91*age*age
  rad=(.00014+.00145*p[:,6]**3.78)*sigmoid((sec+1.)*2.2)*sigmoid((.66-sec)*4.2)
  xyz=np.c_[qx,qy,qz];mask=(qz>.0087)&(rad>.00012)
 else:
  t=elapsed
  rampup=sigmoid((sec+.16)/.43)
  x=-.012-.097*p[:,1]-(1.+3.3*p[:,3])*t
  y=np.sign(p[:,4]-.5)*(.032+.052*r)+.48*t*k[:,0]
  z=.001+(.17+2.41*p[:,5]**3.3)*t-4.91*t*t
  xyz=np.c_[x,y,z]
  rad=(.00032+.00282*p[:,6]**5.1)*rampup
  mask=(z>.0005)&(rad>.00019)
 mask&=inview(c,.15,xyz,.052)
 return dust(mesh.snow0+(p[mask,7]*3).astype(int),xyz[mask],rad[mask])
def dolly(b,t):
 # Frozen lake, tracking to the trailing shoulder; the effective time slows on the cut.
 az,h,el,w,lens,roll,px,cy,z,focus,iris=keys(t,
 (0.,78.,.318,6.7,.743,58.,-6.2,.507,.535,.312,-.044,7.4),
 (.119,89.,.29,2.1,.868,50.,.8,.51,.54,.313,-.013,8.1),
 (.34,67.,.247,-2.1,.937,47.,-2.7,.472,.567,.311,-.082,7.9),
 (.611,47.,.207,-3.4,.738,44.,-5.1,.462,.584,.309,-.126,8.6),
 (.843,39.,.122,-2.9,.585,49.,-1.8,.506,.65,.308,-.116,10.),
 (1.,33.,.081,4.86,.357,68.,2.4,.546,.59,.307,-.054,11.7))
 sec=(b-27.5)*3/7
 travel=5.93*sec-1.078*sec*sec
 rollTyre=197.+degrees(travel/.312)
 pos=v(.0,.0,z)
 c=cam((-.028-.096*t*t,-.038,h),az,el,w,lens,px,cy,roll,iris,focus)
 p,T=movingWheel(pos,rollTyre,.31596-z)
 sky=.802+.083*sin(3.*t)
 style=styleB(b,16,exp=.91,phase=.57-1.765*t,sky=sky,key=1.03,edge=1.223,rim=.84,ground=1.,count=1.,scroll=-travel,wind=sec,flare=.211*gaus((t-.41)*5.1),glow=.139,streak=.682,spark=t)
 return c,style,(p,T,flick(c,sec,travel),crust(c,T,.46*ramp(t,.42,1.)),snow(c,b,1.02,.622,.42,-travel))
def snowcut(b,t):
 sec=(b-32.)*3./7
 # Follow the rubber at the same local speed, then rise into a view down the track.
 travel=key(t,(.0,-.321),(.17,-.155),(.33,-.017),(.493,.13),(.665,.24),(.825,.328),(1.,.485))
 tgtx,ty,h,az,el,width,lens,px,py,roll,iris,f=keys(t,
 (.0,-.128,-.051,.071,31.,9.,.278,71.,.535,.54,2.8,11.5,-.017),
 (.16,-.117,-.064,.039,23.,15.,.212,74.,.479,.48,.39,13.,-.015),
 (.322,-.135,-.021,.024,9.,23.,.186,78.,.49,.498,-4.,15.,-.019),
 (.49,-.153,.001,.015,-3.5,34.,.205,67.,.506,.557,-3.,13.,.000),
 (.674,-.243,.0,.01,-6.6,47.,.248,64.,.503,.538,2.,12.,0.),
 (.91,-.371,.0,.011,-2.5,61.,.289,63.,.501,.505,.6,10.,0.),
 (1.,-.485,.0,.012,.55,76.,.379,53.,.499,.471,-.8,8.,0.))
 lock=ramp(t,.32,.59)
 tx=mix(tgtx,-travel,lock)
 c=cam((tx,ty,h),az,el,width,lens,px,py,roll,iris,f)
 P0=v(0,0,.3126)
 # One period of the stamp begins at theta=0 when the block sits at the very bottom.
 rollTyre=180.+degrees(travel/.31596)
 p,T=movingWheel(P0,rollTyre,.009)
 st=styleB(b,19,exp=.89,phase=-.66+.53*t,sky=.792,key=1.14,edge=1.05,rim=.75,ground=1.,count=1.,scroll=travel,wind=sec,glow=.081,streak=.223,spark=t)
 return c,st,(p,T,flick(c,sec-1.338,travel,True),crust(c,T,1.038),crumbs(c,travel))
def replay(fn,a,e):
 def frame(b,t):
  c,s,x=fn(mix(a,e,t),t)
  s[20]=b*3./7.
  return c,s,x
 return frame
cuts=[0.,11.345,15.48,21.14,23.95,27.5,32.,40.02,44.,46.852,54.,62.994,70.]
pre=[paired,replay(before.wrap,11.345,15.735),replay(before.separate,20.01,27.81),replay(before.socket,27.81,31.971),replay(before.shatter,31.971,36.834),dolly,snowcut,price,question,land,set4,loop]
def shot(f):
 j,b,t=take(f,P,cuts)
 return pre[j](b,t)
def sample(f):
 j,b,t=take(f,P,cuts)
 if j==0:return (18,9,.29) if b<3.17 else (10,8,.31) if b<6.14 else (6,14,.267) if b<9.24 else (5,15,.29)
 if j==1:return (6,12,.35) if b<13.41 else (10,7,.38)
 if j==2:return 6,12,.383
 if j==3:return 6,12,.316
 if j==4:return (6,12,.291) if b<26.58 else (4,21,.321)
 if j==5:return (4,24,.212) if t<.49 else (5,18,.14)
 if j==6:return (7,14,.179) if t<.55 else (10,8,.228)
 if j==7:return 6,11,.33
 if j==8:return (4,21,.318) if t<.46 else (7,8,.288)
 if j==9:return 5,22,.297
 if j==10:return 12,5,.325
 return (10,8,.294) if b<64. else (13,8,.305)
import choreography as chor
# Install the custom grips in the inherited camera moves.
before.disband=chor.irisIce;before.tyre=chor.ribboncast
before.groundpos=chor.centers4;before.bounce=chor.bounceZ
before.linegroup=chor.gathering;before.plume=chor.rising
def groupClose(b,t):
 # Low dolly under a narrow sun. Collars and tread depth stay visible throughout the orbit.
 h,y,az,el,w,roll,aim=keys(t,
  (.0,.383,.553,13.61,16.96,1.525,.0,.0),
  (.238,.348,.581,18.3,8.71,1.559,-1.3,.027),
  (.411,.316,.574,22.83,5.8,1.615,-1.48,.017),
  (.528,.313,.51,26.6,5.1,1.66,-.75,.018),
  (.716,.319,.482,34.8,5.57,1.644,.0,.021),
  (.915,.328,.49,43.7,6.78,1.543,.66,.023),
  (1.,.321,.488,46.13,7.23,1.469,.35,.014))
 camera=cam((.034,aim,h),az,el,w,59,.5,y,roll,15.,-.067)
 hit=gaus((b-54.014)*2.3)
 spec=styleB(b,18,.947+hit*.12,phase=-1.74+3.5*t,sky=.903+.056*sin(pi*t),key=1.065,edge=1.074,ground=1.,count=4.,crack=.77,wind=b,flare=.066+hit*.1,glow=.117,streak=.38)
 return camera,spec,(chor.gathering(b),snow(camera,b,.83,.624,.21,-.164*t))
pre[10]=groupClose
# Time dilation at maximum tension. Keep the public timing of the lake and tire marks.
def fissure(b,t):
 old=key(t,(0.,31.971),(.236,33.722),(.492,35.73),(.59,36.035),(.705,36.178),(.82,36.356),(1.,36.834))
 c,s,p=before.shatter(old,(old-31.971)/4.863)
 s[20]=b*3./7.
 s[1]*=.955+.073*gaus((old-35.976)*4.2)
 return c,s,p
pre[4]=fissure
