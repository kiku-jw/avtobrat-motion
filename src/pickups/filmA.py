import projector,emblem
from iris import *
from lab import *
P=900./64.
cuts=[0.,5.52,13.94,17.385,26.,28.14,29.78,34.,36.53,37.99,42.,46.,53.98,57.58,64.]
which=rig+['stage/optic/ember.bin','stage/optic/tube.bin']+['stage/scan/co%02d.bin'%i for i in range(60)]
which+=projector.deck+emblem.mats+['builds/alpine.bin']
which[0]="stage/optic/cabin.bin"
which.append("builds/pass-cabin.bin")
assert len(which)==147
def stage():
 projector.build()
 octa(which[76],57,(1.,.77,.63))
 for i,path in enumerate(which[78:138]):
  src=np.fromfile(meshes[3+i],dtype='f').reshape(-1,3,8)
  skin=src[src[:,0,3]!=56]
  skin.tofile(path)
def track(c,dist,angle,k,coating=True):
 xyz,R=attach(c,dist)
 return glass(xyz,R,angle,k,True,coating)
def slit(c,dist,angle,opening,glass1=True,scale=1.):
 xyz,R=attach(c,dist)
 return glass(xyz,R*scale,angle,opening,opening<.998,glass1)
GATE=.0928
CLICK=63.715
LOCK=39.61
def dial(b,t):
 c,s,p=opto(min(b,5.5199))
 s[12]=9
 f=b*P
 if f<11.7:
  # The end barrel is a real foreground object. Compensate the 66 to 69 mm lens
  # switch and the principal point offset so the opening aligns on replay.
  u=sat(f/11.7)
  span=GATE-.131*(u*(.072+1.143*u-.215*u*u))
  frame=oriented(c)
  frame[:,1]=c[1,:3]*(69./66.)
  origin=c[0,:3]+c[1,:3]*(span*69./36.)
  angle=LOCK+1.14*u+23.*u*u
  p=[pose(69,origin,frame@mat(0,angle,0))]+p
  s[13]=radians(angle)
  s[18]=span
  c[1,3]=mix(.000217,c[1,3],ramp(f,.89,8.23))
 return c,s,p
def orbit(b,t):
 az,el,span,lens,roll,ch,x,y=keys(b,
     (5.52, 47,5.1,4.34,69,-4,.717,.5,.502),
     (6.33, 36,4.8,4.48,61,-2,.704,.5,.554),
     (7.54, 17,3.,3.59,54,3,.671,.5,.583),
     (8.13,  1,3.8,3.03,50,6,.705,.5,.579),
     (8.67,-26,11.,3.81,48,10,.746,.51,.575),
     (9.61,-95,34.,5.37,45,24,.665,.498,.548),
     (10.3,-143,31.6,4.53,50,15,.706,.504,.544),
     (11.2,-190,9.6,3.4,55,-4,.723,.5,.561),
     (12.3,-275,17.2,5.,46,-27,.707,.508,.524),
     (13.13,-322,8.,4.18,48,-15,.693,.526,.516),
     (13.72,-335,6.,2.66,55,-5,.697,.555,.515),
     (13.94,-337,5.,1.77,59,-3,.696,.578,.516))
 sel=ramp(b,13.,14.)
 x+=.046*sin(radians(az*2))*S1(b,5.52,6.21)*(1.-sel)
 span*=1.+.049*S1(b,5.52,6.3)*(1.-sel)
 c=cam(v(0.,0.,ch)*(1.-sel)+v(-1.753,-.448,.676)*sel,az,el,span,lens,x,y,roll,0. if b<6.67 or b>13.11 else 6.6)
 phase=1.95-.72*(b-5.52)
 p=auto()
 k=sat((b-5.52)/.65)
 opn=ramp(b,5.52,6.03)
 if b<6.27:
  dist=(.099-.134*(.47*k+.53*k*k))*lens/36.
  p+=slit(c,dist,-9.+73*ease(k),opn,b<5.688)
 if b>13.05:
  k=sat((b-13.064)/.824)
  d=mix(-.058,.191,ease(k))
  p+=slit(c,d,-72.+77*k,1.-ramp(b,13.435,13.88),b>13.67)
 gloss=ramp(b,5.54,5.932)
 key=1.-.29*gloss
 step=exp(-sq((b-6.)*4.54))
 exp1=mix(1.,.913,gloss)+.23*step
 return c,styleA(b,2,exp1,phase=phase,head=1.15+1.3*step,key=key,rim=.902,halo=.0,sweep=-3.+2.34*(b-6.59),power=.27,turn=-1.6,tail=1.59,warm=.16,glow=.153,travel=5.,flare=.4+step*.74),p
S1=ramp
def sq(x):return x*x
def badge(b,t):
 u=.32*t+.68*smooth(t)
 p0=v(-2.031-.02*u,.009-.008*u,.818-.012*u)
 # Rack focus from the trailing drops to the face of the badge. The last move follows the hood.
 glint=gauss((b-13.96)*5.)
 p0+=v(.086,-.06,.031)*into((b-16.93)/.51,2.)
 az=37.-54*u+14*into(t,6);el=21.+47.*u
 span=key(b,(13.94,.28),(14.29,.241),(15.47,.201),(16.65,.161),(17.04,.156),(17.385,.120))
 dof=key(b,(13.94,2.8),(14.53,6.9),(15.74,12.5),(16.73,10.5),(17.385,4.4))
 off=key(b,(13.94,-.025),(14.27,-.011),(14.71,.002),(15.5,.004),(16.96,.003),(17.385,.019))
 c=cam(p0,az,el,span,80,.5,.492,-25+45*u+15*into(t,8),dof,off)
 return c,styleA(b,23,exp=1.03+1.51*glint,phase=-2.51+4.28*u,glow=.163+.2*glint,halo=.0,key=.94,sweep=-2.7+1.6*u,power=.125,flare=.6+glint),auto()+[pose(75)]
def gauss(x):return exp(-x*x)
def marquee(b):
 # The floor, body and windows see the same objects. The face turns into the key near its final stop.
 base=mat(-11.5,0.,0.)
 xyz=base@v(.02,2.944,2.012)
 width=1.824
 p=[]
 for i,(x,z) in enumerate(emblem.centers):
  onset=19.711+[.0,.195,.328,.466,.691][i]
  t=sat((b-onset)/1.611)
  drop=(1.-t)**3
  end=ease((b-25.37)/1.45)
  move=1.-ease(t)
  settle=.019*exp(-7.51*max(0.,t-.71))*sin((t-.71)*15.2) if t>.71 else 0.
  loc=xyz+base@v(x*width-.162*move,drop*.861+(i%2)*.057*move,z*width-3.574*drop+settle-end*1.17)
  if loc[2]<-1.1:continue
  orient=base@mat(-32.*move,0.,-87.*move-1.3*settle,width)
  p.append(pose(140+i,loc,orient))
 return p
def sections(b,t):
 # Follow one highlight from the hood to the shoulder as the camera opens to full profile.
 tx,ty,tz,a,el,w,L,roll,cx,cy,off,stop=keys(b,
   (17.385,-1.924,-.178,.833,14.,36.,.299,71,23.,.496,.504,.009,6.1),
   (17.78,-1.751,-.463,.771,20.4,18.3,.872,64,8.,.503,.525,-.073,5.3),
   (18.33,-1.531,-.61,.706,28.2,10.4,1.647,59,-2.9,.52,.538,-.397,4.68),
   (19.18,-1.151,-.327,.674,35.3,4.71,2.997,54,-4.1,.53,.537,-.272,4.63),
   (20.19,-.396,-.136,.701,47.6,2.01,4.372,51,-2.1,.53,.569,-.47,5.7),
   (21.36,-.112,-.003,.739,64.8,1.17,5.39,56,-.4,.513,.614,-.292,7.7),
   (22.38,-.055,.05,.748,73.88,1.41,5.66,64,.0,.508,.631,-.117,8.4),
   (23.75,-.05,.05,.748,78.2,2.55,5.506,68,.0,.5,.634,.0,8.45),
   (25.17,-.056,.041,.748,83.618,4.23,5.365,64,.0,.498,.632,.02,7.7),
   (25.689,.018,.0,.744,88.99,4.86,5.064,63,.13,.493,.614,-.115,6.9),
   (26.,.541,-.143,.754,106.13,5.4,3.888,56,3.7,.479,.576,-.271,6.1))
 c=cam((tx,ty,tz),a,el,w,L,cx,cy,roll,stop,off)
 phase=key(b,(17.385,1.83),(18.64,.43),(20.96,-1.63),(24.5,-2.746),(26.,-3.6))
 p=auto()+marquee(b)
 if b<18.16:p.append(pose(75))
 wash=ramp(b,18.31,21.49)
 head=.15+1.61*ramp(b,17.661,18.46)+2.67*gauss(4.37*(b-18.54))
 sw=key(b,(17.385,-1.57),(19.01,-.8),(20.51,.37),(22.24,2.419),(24.8,3.61),(26.,4.9))
 return c,styleA(b,26,exp=1.002,phase=phase,head=head,tail=1.374,key=.86+.193*wash,rim=.793,halo=.0,turn=-1.64,sweep=sw,power=.47,warm=.165,seam=.0,snow=b,glow=.118,flare=.63),p
def rear(b,t):
 u=.53*t+.47*smooth(t)
 j=gauss((b-26.21)*2.69)
 c=cam((2.019,-.02-.37*u,.846),169.-24*u,1.5+11*u,1.94-.975*u,67,.52,.512,-3.-10*u,4.3,-.02)
 return c,styleA(b,seq=2,exp=1.1,phase=-1.17+2.67*u,key=.78,rim=.63,tail=1.73+2.9*j,halo=0.,glow=.196,flare=.814),auto()
def vent(b,t):
 u=.489*t+.511*smooth(t)
 zoom=ease((b-29.037)/.736)
 span=key(b,(28.14,.382),(28.58,.256),(29.32,.19),(29.569,.149),(29.779,.074),(30.,.041))
 c=cam((2.087,-.421-.045*zoom,.332),150.+30*u,11.-11*u,span,62,.503,.491,16.-16.*u,6.4+5.4*zoom,.003)
 return c,styleA(b,seq=2,exp=1.13,phase=-2.3+4.69*u,rim=.85,tail=1.45,sweep=2.23,power=.26),auto()
def integrated(t):
 u=sat(t)
 return (u**4)*(2.5-3.*u+u*u)+max(0.,t-1.)
def focuswheel(b):
 # Overcranked hero camera. Integrate the retime so road, tunnel, rubbers and rotors
 # all travel the same physical distance as exposure time contracts and expands.
 dt=b-34.
 start,end=.615,.981
 down,up=.422,.819
 low=.028
 t=dt*start - (start-low)*down*integrated(dt/down)+(end-low)*up*integrated((dt-1.317)/up)
 rate=start-(start-low)*ease(dt/down)+(end-low)*ease((dt-1.317)/up)
 speed=12.344*(4.+t)+.44*(4.+t)**2
 return speed,rate
def onroad(b,t,kind):
 if kind==0:
  x,y,z,az,el,w,l,r,px,py=keys(b,
   (29.78,-.61,-.148,.49,9.,.51,2.69,27,7.,.518,.523),
   (30.94,-.21,.0,.614,22.,.36,3.996,33,1.,.536,.523),
   (32.29,-.14,.0,.627,43.,2.3,4.954,37,-6.,.537,.55),
   (33.39,-.168,-.02,.615,72.,4.25,5.671,35,-1.,.535,.566),
   (34.,-.332,-.15,.604,105.4,6.7,5.117,34,6.,.524,.564))
 elif kind==1:
  x,y,z,az,el,w,l,r,px,py=keys(b,
   (34.,-1.425,-.846,.354,122.,4.,.583,47,18.,.414,.547),
   (34.98,-1.42,-.824,.394,79.,8.,.964,35,6.,.47,.55),
   (36.53,-1.385,-.625,.542,36.2,3.,1.893,25,-11.,.558,.487))
 else:
  x,y,z,az,el,w,l,r,px,py=keys(b,
   (36.53,-.1,.0,.687,129.,4.83,5.389,33,4.,.511,.54),
   (37.33,-.056,.0,.654,147.,2.2,4.282,33,7.,.518,.527),
   (38.,.11,.0,.626,174.,1.1,2.78,32,3.,.5,.512))
 speed=(b-30)*12.344+.44*sq(b-30)
 if kind==1:speed,rate=focuswheel(b)
 c=cam((x,y,z),az,el,w,l,px,py,r,0. if b<31.14 else 5.5,-.009)
 tunnel=sat((b-29.78)/1.47)
 p=auto(-degrees(speed/.339))
 if b<31.154:
  d=.085-tunnel*(.341+.672*tunnel)
  xyz,R=attach(c,d)
  p.append(pose(77,xyz,R))
 return c,styleA(b,25 if kind==1 else 4,sweep=-1.876+.78*(b-34.31),phase=.03*speed,exp=1.04,road=1.,travel=speed,halo=.0,tail=2.55,head=1.66,warm=.11,turn=-.84,flare=.641,glow=.161,snow=tunnel),p
def lever(b,t):
 # Push out of third, feel the detent, then pull cleanly into fourth and let the spring settle.
 enter=ease((b-39.217)/.377)
 exit=ease((b-39.591)/.383)
 kick=0. if b<39.974 else exp(-6.53*(b-39.974))*sin((b-39.974)*26.36)
 p0=v(.0,.225,.0)
 tilt=1.-enter-exit-.069*kick
 R=mat(1.16*sin((enter+exit)*pi)-.59*kick,7.41-16.*t,-tilt*8.78)
 pos=p0-R@p0
 cen=pos+R@v(0,-.026,0.)
 look=cen*v(.893,1.,.335)
 span=key(b,(37.99,.257),(38.716,.192),(39.33,.176),(39.929,.159),(40.336,.157),(41.73,.176),(42.,.194))
 c=cam(look,72.+37.24*t,16.2-21.*t,span,62,.5,.494,-12.+20.*t+kick*1.07,7.4,.001)
 n=3 if b<39.443 else (4 if b>39.917 else 0)
 return c,styleA(b,6,exp=.95+.122*exit,phase=-2.15+3.82*t+.209*kick,ground=0.,snow=n,dim=.58,glow=.177),[pose(73,pos,R)]
def ask(b,t):
 u=.64*t+.36*smooth(t)
 c=cam((1.651,.0,.811),176.+9.*u,6.-4*u,1.92+.972*u,64,.5,.576,2.-2.*u,5.,-.312)
 k=1.-.876*ease(t*1.14)
 return c,styleA(b,1,phase=1.6-2.2*t,exp=.542+.384*k,head=0.,key=.23+.37*k,rim=.03+.27*k,tail=2.95+1.91*gauss((b-42.12)*3.4),warm=.923,halo=.0,height=5.8,glow=.219,flare=.611),auto()
def sunset(b,t):
 # Longer portrait lens. The sun moves across the curved roof because the camera moves.
 a,h,span,L,cx,cy,roll,z=keys(b,
    (46.,61.37,2.29,5.215,59.,.515,.529,-3.82,.716),
    (46.5,56.49,1.49,5.474,61.,.516,.537,-2.19,.694),
    (47.59,49.43,.47,5.547,62.,.517,.546,-.41,.688),
    (49.3,44.18,.76,5.183,64.,.522,.541,.0,.69),
    (51.69,37.65,1.74,4.809,63.,.536,.532,.0,.711),
    (53.21,32.14,2.87,4.446,62.,.532,.521,.0,.73),
    (53.98,23.76,3.41,3.342,59.,.545,.515,.0,.731))
 c=cam((-.126-.39*into(t,9),.0,z),a,h,span,L,cx,cy,roll,7.4,-.095)
 return c,styleA(b,8,phase=0.,exp=.985+.128*gauss((b-46.)*2.83),snow=radians(34.61),key=.71,rim=.804,head=1.57,tail=1.87,warm=.321,seam=.0,halo=.0,glow=.113,flare=.435),[pose(146),*auto()[1:],pose(145)]
def angel(b,t):
 L=projector.mag;O=projector.mark;R=projector.R
 u=.64*t+.36*smooth(t)
 rush=ease((b-55.73)/1.68)
 align=ease((b-55.65)/1.77)
 k=1.-(.58*u+.42*align)
 p0=O+v(-.037,.04,.006)*k
 span=key(b,(53.98,.684),(54.57,.445),(55.94,.224),(56.64,.16),(57.34,.085),(57.58,.154*L))
 c=cam(p0,projector.az+(38.-projector.az)*k,projector.el+7.8*k,span,66.+6.*k,.5+.041*k,.5-.017*k,2.7+24.*k,7.8+24.*u,.016*L+.002*k)
 flash=gauss((b-54.41)*2.5)+.72*gauss((b-56.515)*3.75)
 close=ease((b-56.56)/.995)
 p=[pose(138),*auto()[1:],pose(139,O,R)]+glass(O,R*L,34.-42.*u-56.*rush,1.-close,True,True)
 head=(1.-close)*(.83+2.59*flash)+.42*close+1.32*gauss((b-57.578)*4.43)
 s=styleA(b,24,exp=.956-.124*rush,phase=-1.6+2.53*u+.90*rush,head=head,key=.85-.234*rush,rim=.56,flare=.68+.76*flash-.23*rush,glow=.157+.124*flash+.019*rush,travel=6.,snow=rush,halo=1.-ease((b-56.898)/.669)**.55,seam=1.-rush)
 return c,s,p
def last(b,t):
 # The shutter opens once. The barrel indexes on the existing ratchet and
 # seats at the click. The aperture holds its size behind the copy.
 p0=v(0.,0.,0.)
 span=key(b,(57.58,.154),(58.08,.115),(58.82,.0986),(60.1,.0966),(62.87,.0939),(64.,GATE))
 open1=ease((b-57.57)/.88)
 roll=2.7*(1.-ease(t*1.59))
 c=cam(p0,90.,.0,span,66,.5,.5,roll,15.,.016)
 spin=key(b,(57.58,-64.),(58.28,-35.),(59.32,-19.7),(61.71,.5),(63.07,10.56),(63.28,12.7),(63.52,26.8),(CLICK,LOCK),(63.831,LOCK+.39),(64.,LOCK))
 p=glass(p0,mat(),spin,open1,open1<.999,False)
 p.append(pose(73,(0.,.167,0.),mat(0.,0.,180.,9.)))
 light=1.83-3.73*t
 snap=gauss((b-63.638)*5.35)
 s=styleA(b,9,exp=.832,head=.42+1.32*gauss((b-57.578)*4.43),key=.616,phase=light,ground=0.,dim=.25,glow=.176,travel=1.,seam=snap)
 return c,s,p
functions=[dial,orbit,badge,sections,rear,vent,lambda b,t:onroad(b,t,0),lambda b,t:onroad(b,t,1),lambda b,t:onroad(b,t,2),lever,ask,sunset,angel,last]
def shot(f):
 j,b,t=take(f,P,cuts)
 if j==7:b=f/P
 return functions[j](b,t)
def sample(f):
 j,b,t=take(f,P,cuts)
 if j==0:
  if b<.86:return 3,52,.316
  if b<2.46:return 2,32,.31
  return 12,6,.366
 if j==1:
  if b<6.45 or b>13:return 3,22,.36
  return 29,2,.388
 if j==2:return 92,1,.311
 if j==3:
  if b<19.51:return 18,5,.338
  if b<21.7:return 5,13,.361
  if b<24.92:return 18,4,.381
  return 7,8,.398
 if j in (4,5):return 46,1,.377
 if j==6 and b<31.1:return 3,25,.41
 if j==7:
  _,rate=focuswheel(b)
  return (1,max(78,round(278*rate)),.348) if rate>.19 else (3,29,.336)
 if j in (6,8):return 3,24,.442
 if j==9:return (5,14,.304) if 39.18<b<40.27 else (13,4,.36)
 if j==10:return 52,1,.371
 if j==11:return 128,1,.354
 if j==12:return 9,7,.356
 if b>63.12:return 7,12,.39
 return 12,6,.38
if __name__=='__main__':stage()
