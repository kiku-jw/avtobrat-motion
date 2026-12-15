from physical import *
P=900./70.
cuts=[0.,11.345,15.735,20.01,27.81,31.971,36.834,40.02,44.,46.852,54.,62.994,70.]
def wake(b,t):
 # Lock focus on a branch of the crystal, then pull away to the full six-fold silhouette.
 alpha,az,el,span,roll,fstop,y,sp,tilt=keys(b,
 (0.,1.,33.,17.1,.091,-24.,11.,.571,31.,-7.),
 (1.,.919,47.,18.,.137,-19.,10.7,.566,22.,-8.),
 (2.28,.49,66.,23.,.267,-14.,10.09,.552,6.,-2.),
 (3.676,.0,79.,11.4,.461,-4.,8.2,.563,-13.,6.),
 (4.49,.0,92.,9.9,.523,1.,7.,.562,-29.,11.2),
 (5.64,.0,107.,4.6,.553,6.,6.16,.536,-52.,19.),
 (6.35,.0,106.,7.,.58,8.,6.12,.516,-74.,15.6),
 (7.183,.0,89.,11.,.629,2.,6.26,.498,-151.,2.5),
 (8.05,.0,71.,16.,.671,-7.,7.2,.506,-263.,-2.9),
 (8.936,.0,61.,19.,.754,-9.,6.77,.532,-302.,-2.713),
 (9.62,.0,43.,25.,.965,-16.,6.1,.531,-325.,3.13),
 (10.35,.0,28.,21.,1.081,-23.,5.67,.522,-351.,4.3),
 (11.345,.0,21.,9.,.911,-14.,6.7,.5,-392.,3.))
 O=v(0.,0.,.053)
 R=mat(0.,sp,tilt)
 target=O+R@v(-.001,-.003,.1163)*alpha
 off=-.003*alpha-.045*ramp(b,6.71,8.21)
 c=cam(target,az,el,span,74.-16.*ramp(b,3.4,8.3),.5,y,roll,fstop,off)
 k=sat((b-5.567)/2.968)
 morph=disband(O,R,k)
 rim=metal(O,R,sat((b-5.806)/2.89))
 if b>7.63:
  v1=ease((b-7.63)/.853)
  if v1>.001:
   pos=O-R[:,1]*(.101*(1.-v1))
   rim+=[pose(2,pos,R*v1),pose(3,pos-.026*(1.-v1)*R[:,1],R@mat(0,119*(1.-v1),0)*v1)]
 tires,fly=tyre(O,R,(b-8.569)/4.991)
 flash=gaus((b-8.015)*3.34)
 wind=1.18-.38*ramp(b,3.7,9.)
 flakes=snow(c,b,wind,.991)
 sky=.023+.111*ramp(b,5.59,7.)+.257*ramp(b,7.43,10.1)
 skin=(b-6.79)/1.279
 phase=-2.53+.59*b+.267*sin(1.36*b)
 sweep=-.136+.439*ramp(b,.17,4.73)
 beam=.731*(1.-ramp(b,4.3,5.6))
 return c,styleB(b,11,exp=.81+.25*flash,phase=phase,sky=sky,key=1.041,edge=1.107,rim=.57,sweep=sweep,beam=beam,axis=(.599,0,.817),spark=skin,glow=.145+.089*flash,streak=.52+.74*flash,flare=.677*flash), (morph,rim,tires,fly,flakes)
def wrap(b,t):
 O=v(0,0,.169)
 u,az,el,width,camroll,cy,stop,unused=keys(b,
   (11.345,-31.,20.,23.,.501,-33.,.517,5.8, .0),
   (12.068,-16.,39.,26.,.43,-23.,.533,6.46, .0),
   (13.173,-6.,71.,21.,.362,-11.,.47,7.18, .0),
   (14.33,-.1,83.,14.,.309,-1.,.414,8.92,.0),
   (15.354,2.8,93.,8.,.311,5.,.397,9.77,.0),
   (15.735,5.4,104.,4.,.291,11.,.384,9.26,.0))
 R=mat(0.,u,0.)
 v1=ease((b-11.37)/2.4)
 target=O+v(-.073*(1.-v1),-.064-.038*v1,.279-.018*v1)
 c=cam(target,az,el,width,65,.495,cy,camroll,stop,-.005+.005*v1)
 body,tread=tyre(O,R,(b-8.569)/4.991)
 temp=[pose(1,O,R),pose(2,O,R),pose(3,O,R)]
 light=ramp(b,12.87,15.26)
 return c,styleB(b,seq=12,exp=1.,phase=-2.68+4.45*t,sky=.178+.09*sin(pi*t),edge=.974,sweep=-.21+.41*light,beam=.29,crack=.52,axis=(1.,0.,.0)),(body,temp,tread,snow(c,b,.773,.661))
def tread(b,t):
 u=.53*t+.47*smooth(t)
 O=v(0.,0.,.373)
 R=mat(0.,-18+36.*u,0.)
 # The engraved depth crosses a row of real winter sipes, with the focus set at the crest.
 w=.186-.045*sin(u*pi)+.107*into(u,4)
 a=11.-23*u
 ay=radians(61.+42*u)
 T=O+v(-.312*sin(ay),-.037+.082*u,.312*cos(ay))
 c=cam(T,a,18.-24*u,w,71,.485,.489,-32.+47.*u,9.4,.002)
 lm=key(b,(15.66,-.172),(17.07,-.077),(18.22,.057),(19.62,.19),(20.02,.24))
 return c,styleB(b,13,exp=.911,phase=2.5-3.69*u,sky=.251,sweep=lm,beam=.34,axis=(.0,.87,.463),key=.873,edge=1.123,streak=.634), (wheel(O,roll=-18+36*u),snow(c,b,.73,.35))
def separate(b,t):
 roll,tilt,az,el,w,y,rollcam,sep,lug,top,hz=keys(b,
 (20.01,25.,13.,78.,15.,.571,.483,8.,.0,.0,.0,.38),
 (20.51,7.,7.,51.,14.,.893,.513,-4.,.161,.051,.086,.38),
 (21.38,-23.,7.,29.,15.,1.076,.507,-17.,.338,.148,.24,.416),
 (22.21,-69.,4.,16.,17.,1.23,.5,-26.,.421,.226,.33,.441),
 (23.39,-92.,0.,6.,18.,1.31,.508,-32.,.439,.249,.41,.464),
 (24.43,-133.,-4.,-3.,24.,1.21,.516,-35.,.448,.236,.396,.468),
 (25.55,-183.,-7.,11.,11.,1.13,.51,-31.,.387,.23,.361,.447),
 (26.48,-222.,-3.,29.,3.,1.001,.517,-16.,.246,.222,.285,.414),
 (27.18,-238.,1.,49.,2.,.799,.517,-7.,0.,.21,.268,.386),
 (27.81,-249.,4.,61.,5.,.624,.506,-3.,0.,.195,.24,.371))
 O=v(0.,0.,hz);A=mat(0.,roll,tilt)
 u=ramp(b,20.,21.64)
 H=O-A[:,1]*sep
 v1=1.-ramp(b,25.7,27.1)
 axis=unit(v(.38,-.73,.51))
 T=O-A[:,1]*(.41*sep+.38*top)
 off=-.037-.024*v1
 c=cam(T,az,el,w,58.,.508,y,rollcam,6.3,off)
 k=smooth(t)
 p=[pose(0,O,A@mat(0.,47.*sin(pi*k),0)),pose(1,H,A)]
 p+=lugs(H,A,lug,top,.051*u*v1,.051*u*v1)
 flash=gaus((b-27.173)*3.9)
 sky=.471-.281*sin(pi*t)
 return c,styleB(b,12,.921,phase=-3.18+5.71*t,sky=sky,sweep=.94-1.08*k,beam=.18,axis=axis,rim=.914,flare=.295*flash,glow=.156+.102*flash),(p,snow(c,b,.966,.673))
def socket(b,t):
 O=v(0.,.0,.366)
 az,el,span,rc,q,stop,ap,off=keys(b,
  (27.81,28.,13.,.381,-21.,-36.,.197,.261,.036),
  (28.47,39.,16.,.317,-12.,-22.,.142,.209,.011),
  (29.513,68.,11.,.279,4.,-8.,.06,.164,-.013),
  (30.47,77.,6.,.217,11.,1.4,0.,.092,-.018),
  (31.115,90.,1.,.167,4.,4.,.0,.0,.0),
  (31.971,98.,3.,.196,.0,12.,.0,.0,.002))
 A=mat(0.,q,0.)
 T=O+v(0.,-.079-stop,.0)
 impact=gaus((b-31.141)*9.)
 c=cam(T,az,el,span-.009*impact,62,.5,.491,rc,8.43,off)
 p=[pose(0,O,A),pose(1,O,A)]
 amounts=[]
 for i in [1,4,2,0,3]:
  end=28.636+i*.394
  d=.199*(1.-ramp(b,27.678+i*.221,end))
  amounts.append(d)
 p+=lugs(O,A,amounts,ap)
 return c,styleB(b,12,.883,phase=-2.36+4.83*t,sky=.162,edge=.939,flare=.421*impact,glow=.168+.064*impact),p
def shatter(b,t):
 az,el,span,rc,q,focus=keys(b,
  (31.971,96.,5.,.201,2.,17.,-.079),
  (32.86,77.,7.,.246,-4.,46.,-.082),
  (33.74,69.,9.,.371,-12.,71.,-.091),
  (34.73,77.,14.,.743,-9.,92.,-.111),
  (35.501,94.,9.,.924,3.,131.,-.088),
  (35.89,101.,6.,1.033,7.,147.,-.086),
  (36.232,92.,11.,.981,4.,156.,-.041),
  (36.834,78.,7.,.739,-6.4,195.,-.08))
 O=v(0.,0.,.68)
 R=mat(0.,q,0.)
 c=cam(O,az,el,span,58,.5,.514,rc,8.4,focus)
 v1=gaus((b-35.97)*3.752)
 ring=ramp(b,33.61,35.78)
 sweep=-.11+.641*ring
 sky=.137+.088*ring
 time=(b-35.87)*3./7.
 shards=burst(b,O,R)
 return c,styleB(b,14,exp=.89+.062*v1,phase=1.57-4.61*t,sweep=sweep,beam=.042,axis=(.052,-.3,.46),sky=sky,crack=-.186+.76*ramp(b,34.774,35.979),edge=.991,flare=.47*v1,glow=.163+.046*v1,streak=.711), (wheel(O,roll=q),shards,splinters(c,O,R,time),splinters(c,O,R,time,False),snow(c,b,.974,.76))
pre=[wake,wrap,tread,separate,socket,shatter]
def shot(f):
 j,b,t=take(f,P,cuts)
 return pre[j](b,t)
def running(b,t):
 az,el,span,rc,px,h=keys(b,
   (36.834,108.,7.,.557,-17.,.575,.318),
   (37.37,133.,4.6,.74,-12.,.535,.294),
   (38.42,151.,2.3,.887,-4.,.472,.267),
   (39.31,135.,5.,.936,5.,.458,.339),
   (40.02,103.,9.,.964,9.,.517,.382))
 O=v(0.,0.,.3151)
 c=cam((0,0,h),az,el,span,42,px,.581,rc,6.2,-.089)
 travel=(b-36.834)*2.768-.281*(b-36.834)**2
 r=204.+degrees(travel/.316)
 parts=wheel(O,roll=r)
 ex=gaus((b-40.)*2.77)
 return c,styleB(b,16,.903+.25*ex,phase=-2.6+4.6*t,sky=.739+.164*t,key=.961,edge=1.09,ground=1.,count=1.,scroll=-travel,flare=.29,wind=t,glow=.161),(parts,skid(c,b,.0),snow(c,b,1.31,.83,.32,-4.51*t))
def price(b,t):
 O=v(.0,.0,.316)
 a=key(t,(0.,119.),(.24,99.),(.54,74.),(1.,52.))
 h=14.-8*t+4.72*gaus((t-.243)*2.34)
 s=key(t,(0.,.836),(.367,1.036),(.82,.998),(1.,.973))
 v1=out(t,2.42)
 r=-214.+211.*v1
 c=cam(O,a,h,s,57,.5,.547,7.-9.2*v1,7.1,-.07)
 return c,styleB(b,15,exp=.912,phase=1.88-3.83*t,sky=.882-.083*t,key=.81,edge=1.,ground=1.,count=1.,scroll=-(r+214.)*.316*pi/180.,crack=.61,glow=.147),(wheel(O,roll=r),snow(c,b,1.02,.56))
def question(b,t):
 u=out(t,4.1)
 O=v(.0,.0,.316+.412*u+1.152*into(t,3.7))
 r=-.4+392.4*u
 a=50.+27*u+9*t
 s=1.018-.131*u+.056*into(t,3.82)
 c=cam(O,a,9.-14*u+10*into(t,4.3),s,63,.506,.596-.097*into(t,3.59),2-8.*u,7.,-.076)
 halo=gaus((b-44.49)*11.36)
 return c,styleB(b,15,.907,phase=-1.226+2.25*t,sky=.77-.668*ramp(b,44.,44.51),key=1.01,edge=1.02,ground=1.-ramp(b,44.,44.39),count=1.,flare=.18*halo,crack=.37,glow=.148),(wheel(O,roll=r,tilt=-13*u+6*t+14.94*into(t,3.69)),snow(c,b,.873,.677,-.037))
def land(b,t):
 # Each contact drives the suspended crystals and the expanding floor impression.
 t1=key(b,(46.852,0.),(48.,.0),(49.5,.335),(51.,.687),(52.5,1.),(54.,1.))
 x,yy,z,a,h,span,r,cy=keys(b,
  (46.852,.114,-.429,1.88,86.,5.,.943,-6.,.498),
  (47.189,.103,-.405,1.61,69.,4.,.928,-4.9,.475),
  (47.5,.066,-.383,1.127,53.,2.,.903,-4.4,.436),
  (47.833,.021,-.375,.586,44.,2.,.931,-3.3,.47),
  (48.,0.,-.338,.359,39.,3.95,.963,-2.8,.555),
  (49.5,.0,-.264,.365,27.,8.83,1.109,-.97,.562),
  (51.,.0,-.142,.406,17.,12.,1.372,2.4,.552),
  (52.51,0.,.0,.383,12.,15.,1.516,4.,.553),
  (54.,.0,.0,.318,14.,18.,1.544,4.9,.523))
 hit=sum(gaus((b-at-.061)*11.27) for at in pulse)
 c=cam((x,yy,z),a,h,span-.027*hit,59,.499,cy+.011*hit,r+.44*hit,6.7,-.075)
 p=linegroup(b);sky=.167+.297*t
 return c,styleB(b,17,exp=.936+.083*hit,phase=1.787-4.43*t,sky=sky,key=1.,edge=1.11,ground=1.,count=4.,wind=b,flare=.244*hit,glow=.171,streak=.53), (p,snow(c,b,1.01,.622,.0,-.306*t),*[plume(c,i,b) for i in range(4)])
def set4(b,t):
 h=key(b,(54.,17.18),(56.,15.84),(57.55,12.89),(61.06,6.6),(63.,5.1))
 a=key(b,(54.,15.3),(55.2,12.6),(56.9,12.21),(60.,25.14),(61.91,33.41),(63.,42.35))
 w=key(b,(54.,1.569),(55.713,1.567),(58.15,1.693),(60.541,1.696),(62.327,1.633),(63.,1.473))
 rc=key(b,(54.,4.93),(56.9,-1.714),(59.,-1.1),(62.9,2.31))
 cy=key(b,(54.,.513),(55.714,.547),(56.947,.544),(58.966,.486),(62.97,.461))
 O=v(-.02,-.032,.342)
 c=cam(O,a,h,w,60,.499,cy,rc,8.,-.19)
 pulse=gaus((b-54.042)*2.92)
 return c,styleB(b,18,.982+.17*pulse,phase=-2.167+4.642*t,sky=.782+.098*sin(pi*t),key=.896,edge=1.,count=4.,crack=.6,ground=1.,flare=.197+.38*pulse,glow=.173), (linegroup(b),snow(c,b,1.03,.67,.22,-.1*t))
def loop(b,t):
 # Match cut between the small engraved crystal and its full-scale optical version.
 if b<63.95:
  k=sat((b-62.994)/.963)
  o=v(0.,0.,.38)
  w=.197-.1526*out(k,2.319)
  c=cam((0.,-.0778,.38),67.+23*ease(k),6.6*(1.-ease(k)),w,58,.5,.5,14.-14*ease(k),8.+13*k,.002*(1.-k))
  return c,styleB(b,19,exp=.973+.619*into(k,4),phase=1.44-2.74*k,sky=.107,edge=.913,spark=1.28+2.19*ease(k),glow=.174+.156*into(k,4)),wheel(o,roll=50*(1.-out(k)))
 alpha,a,e,w,r,stop,cy,spin,tilt=keys(b,
  (63.95,.0,90.,0.,.469,.0,13.,.5,0.,.0),
  (64.58,.0,76.,6.,.731,-9.,10.,.381,39.,13.),
  (65.53,.0,63.,8.9,.781,-11.,7.3,.332,75.,11.14),
  (67.4,.0,73.,15.,.783,1.,8.7,.337,118.,6.9),
  (68.81,.0,79.,15.,.676,7.,9.11,.363,154.,-2.39),
  (69.21,.139,66.,13.4,.446,2.,9.41,.434,92.,-6.),
  (69.85,.986,33.85,16.96,.096,-23.21,10.9,.568,32.,-7.),
  (70.,1.,33.,17.1,.091,-24.,11.,.571,31.,-7.))
 O=v(0.,0.,.053)
 A=mat(0,spin,tilt)
 T=O+A@v(-.001,-.003,.1163)*alpha
 c=cam(T,a,e,w,74,.5,cy,r,stop,-.003*alpha)
 k=gaus((b-63.94)*2.9)
 return c,styleB(b,10,exp=.807+.086*k,phase=1.132-3.662*t,sky=.017,edge=.97,rim=.632,sweep=-.313+.611*ramp(b,64.11,69.),beam=.337,glow=.166,streak=.529),(flake(A,O),snow(c,b,1.09,.823))
pre.extend([running,price,question,land,set4,loop])
def sample(f):
 j,b,t=take(f,P,cuts)
 if j==0:
  if b<3.17:return 14,7,.301
  if b<6.14:return 10,6,.346
  if b<9.24:return 5,15,.306
  return 4,14,.41
 if j==1:return (5,12,.369) if b<13.7 else (9,6,.41)
 if j==2:return 9,8,.343
 if j==3:return 5,10,.387
 if j==4:return 5,11,.316
 if j==5:
  if b<33.61:return 6,8,.347
  return (6,10,.378) if b<35.91 else (5,16,.31)
 if j==6:return 3,26,.435
 if j==7:return 4,14,.42
 if j==8:return (3,22,.39) if b<45.37 else (8,5,.406)
 if j==9:return 4,16,.276
 if j==10:return 12,4,.433
 if b<63.99:return 8,8,.322
 return 9,7,.383
