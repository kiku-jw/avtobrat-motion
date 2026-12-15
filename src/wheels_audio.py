"""30-second picture lock B, 900 frames at 30p, 48 kHz production mix.
Do not export the stock track in isolation. The recordings are logged with their placements.
"""
from dub import *
from catalog import getfiles
import hashlib
root=Path('sound')
song=Path('library/music/mk318.mp3')
MUSIC["Snow"]=song
mix=Mix('Snow',140)
P=mix.P
# Source 95 beats per minute, landed tires are 9/14 s apart.
# The resulting tempo is 93 1/3. No time-stretch on the transient material.
def score(m):
 raw=audio('Snow')
 def cue(pos,nb,length,db1,pr,post,B,startfade=None,endfade=None):
  source=nb*60/95-.001
  start=max(0,source-pr*56/57)
  end=source+(length*P+post)*56/57
  z=tosr(raw[round(start*S):round(end*S)].copy(),56,57)
  z=eq(z,B)
  fade(z,startfade if startfade!=None else pr,endfade if endfade!=None else post)
  patch(m.music,P*pos-(source-start)*57/56,z*amp(db1))
  m.cues.append((round(P*pos,4),'Thunder by Arulo, source beat %d'%nb,318,round(source,3),round((P*pos-pr),3),round(P*(pos+length)+post,3),float(lvl(z)+db1),float(db(pk(z))+db1)))
 main=[hp(26),bass(84,-2.2),bell(186,1.8),bell(2600,-1.3),hi(8000,-.7)]
 # A hushed pickup, rim locks in on the first full bass note.
 cue(8,100,12,-5.4,1.28,.008,main,1.27,.015)
 cue(20,104,6,-6.52,.015,.028,main,.014,.318)
 # Give the ice its own downbeat; only the notes under the rolling rubber, then the full rhythm at price.
 cue(27.5,128,4.5,-11.32,.019,.011,[hp(32),lp(534),bass(75,-1.4)],.069,.256)
 cue(32,132,6,-10.64,.068,.009,[hp(27),lp(811),bell(169,.9)],.131,.417)
 cue(38,136,6,-5.37,.048,.012,main,.142,.132)
 # One frozen breath and four contacts. The downbeat returns to reveal the set.
 cue(54,112,6,-4.9,.07,.014,main,.07,.024)
 cue(60,124,4.01,-5.0,.019,.09,main,.017,.32)
 # Soft musical overflow. These are the actual final chord and decay.
 cue(64,144,6,-12.2,.072,.0,[hp(38),lp(3200,2)],.13,.89)
 m.automate([(0,-76),(4.9,-35),(6.0,-13),(7.3,-7),(7.89,-4.8),(8.02,-.56),(8.61,-.35),(11.29,-.99),(13.6,-.19),(15.48,-1.62),(16.48,-1.2),(17.91,-.2),(19.68,-.62),(20.58,-2.),(21.23,-1.39),(22.89,-1.21),(23.31,-2.74),(24.1,-1.87),(24.67,-4.),(25.14,-8.4),(25.491,-18.),(25.78,-46.),(27.43,-54.),(27.6,-5.46),(28.2,-.4),(30.16,.5),(32.1,-1.95),(33.8,-.23),(35.99,-4.31),(36.49,-1.49),(37.38,-.56),(38.,-.98),(40.2,-.41),(43.3,-.3),(44,-27),(48.,-75),(53.81,-21),(53.99,-.91),(54.45,-.15),(57.87,-.34),(61.64,-.9),(62.88,-1.17),(64,-2.9),(66.19,-5.3),(69.85,-15)])
score(mix)
air=np.zeros_like(mix.music)
dust=np.zeros_like(air)
low=np.zeros_like(air)
ice=np.zeros_like(air)
shop=np.zeros_like(air)
ring=np.zeros_like(air)
# Machine, rubber, crystal and wind are separate stems. All foreground timings are source transients.
def sound(bus,ident,b,src,pre,post,level,rate=1.,pan=.0,fil=None,fadein=.008,fadeout=.086,send=.07,note='field',env=None,back=False):
 balance={'frost line':-1.2,'stem moves':-6.9,'edge sings':-6.7,'rim glint':-5.0,
 'rim winds into place':-1.45,'retainer':-1.25,'bearing slide':-1.65,'metal edge':-1.27,
 'snow compresses':-1.6,'loose snow drifts':-1.26,'short torque':-2.1,'rim seats':-1.7,
 'fastener 1':-2.9,'fastener 2':-5.2,'fastener 3':-3.9,'fastener 4':-3.45,'fastener 5':-2.53,
 'cap':-2.31,'near shards':-1.2,'snow puff 4':-2.14,'soft tread press':-1.45,'chips':-4.24,
 'return to frost':-1.66,'crest':-2.5,'chime':-3.0,'snow settles':-1.83}
 level+=balance.get(note,0.)
 lo=max(0,round((src-pre)*S)); end=min(round((src+post)*S),len(audio(ident)))
 z=audio(ident)[lo:end].copy()
 ratio=Fraction(float(rate)).limit_denominator(180)
 inv=ratio.denominator/ratio.numerator
 time=b*P-(src-lo/S)*inv
 if back:
  z=z[::-1]
  time=b*P-(end/S-src)*inv
 z=tosr(z,ratio.numerator,ratio.denominator)
 z=eq(z,fil)
 fade(z,fadein,fadeout)
 z*=amp(min(level-lvl(z),max(level+11.9,-5.9)-db(pk(z))))
 if env:z*=amp(np.interp((np.arange(len(z))/S+time)/P,*zip(*env)))[:,None]
 drift(z,pan)
 patch(bus,time,z)
 if send:patch(ring,time,z*send)
 mix.used.add(str(ident))
 mix.cues.append((round(b*P,4),note,ident,round(src,5),round(time,4),round(time+len(z)/S,4),round(lvl(z),1),round(float(db(pk(z))),1)))
def gust(b,duration,peak,level,p,rate,src=3.36,cut=1100):
 if 47<b<53 or b in (1.264,14.18,24.477,60.72):return
 # Use the texture of the lake for swells. Do not duplicate a whistling tire.
 wind_in=peak*duration
 sound(air,454213,b,26.414+.87*b,wind_in*rate,(duration-wind_in)*rate,level-5.24,rate,p,[hp(93),lp(min(7200,cut*3.6)),bell(1100,1.83,.79)],wind_in,(duration-wind_in),.37,'lift in the wind')
def boom(b,n,level,rate,p,delay=0.):
 sound(low,669719,b+delay,[.674,3.191,4.559,5.862][n],.052,.465,level,rate,p,[hp(32),lp(694),bell(163,-1.35,1.1)],.008,.217,.36,'low contact')
def thud(b,src,level,rate,p):
 sound(low,445781,b,src,.029,.242,level,rate,p,[hp(39),lp(1830),bell(164,2.4,1.08)],.007,.13,.26,'rubber springs')
# Air on the lake remains continuous. Sparse enough to keep the empty half beat alive.
sound(air,454213,0,81.56,0,31.,-27.4,1.,None,[hp(75),lp(7500),bell(185,-1.2)],.117,.164,.02,'icy wind',[(0,2.4),(1.23,1.7),(3.88,1.),(5.9,2.06),(7.89,3.58),(8.33,-1.),(14,-5.7),(26,-9.8),(31.5,-6.),(35.84,1.4),(39.,-.3),(42.57,-4.),(44.,-.3),(45.8,5.24),(47.75,3.44),(49.1,-.7),(53.4,.3),(56.,-4.2),(62.,-5.6),(63.96,2.16),(66.89,1.),(69.84,2.1)])
# A lone glint, followed by dry crystals. Avoid the bouncing stones in the lake take.
sound(ice,177219,.36,1.289,.123,.282,-21.36,.84,(-.21,.03),[hp(176),lp(11500)],.028,.16,.69,'frost line')
sound(ice,466716,.19,1.589,.029,.59,-26.0,.461,(-.21,.145),[hp(589),lp(3800)],.016,.497,1.,'rim glint')
sound(ice,177217,.894,1.572,.232,1.04,-25.4,1.068,(.11,-.21),[hp(182),hi(5100,-1.43)],.086,.217,.89,'frost filaments')
sound(ice,262634,4.15,1.453,1.29,.149,-23.98,.764,(-.31,.256),[hp(193),lp(12200)],.157,.092,.65,'stem moves')

gust(1.264,1.62,.345,-23.9,(-.24,.19),.556,cut=475)
gust(7.44,1.77,.715,-18.86,(.38,-.21),.742,src=3.04,cut=1750)
sound(ice,268862,6.13,9.314,.389,.874,-20.06,.961,(-.16,.316),[hp(210),hi(5385,-1.86)],.066,.196,.46,'ice peels from spokes')
sound(ice,141284,7.978,.339,.04,.33,-30.57,.76,(-.31,.27),[hp(418),lp(8100)],.328,.067,.81,'approach to metal',None,True)
sound(shop,323368,7.88,.241,.203,.184,-18.72,1.175,(-.44,.06),[hp(78),hi(3700,-2.1)],.048,.078,.24,'rim winds into place')
sound(shop,595082,8.013,3.527,.082,.357,-20.7,.807,.09,[hp(234),bell(2500,-2.)],.012,.148,.69,'metal edge')
thud(8.002,.763,-19.0,.864,.06)
# Blocks wrap from both sides, friction follows the macro camera.
sound(dust,451981,10.311,7.808,.353,.479,-23.8,1.12,(-.415,.34),[hp(137),lp(10479)],.132,.087,.31,'particles')
sound(dust,451964,11.346,9.294,.21,.428,-17.6,.745,(.29,-.18),[hp(51),hi(6103,-1.9)],.072,.19,.43,'soft tread press')
sound(shop,399012,12.482,24.56,.339,.335,-23.9,.831,(.31,-.21),[hp(298),lp(4900)],.124,.135,.34,'ribs align')
thud(13.541,4.438,-23.6,.852,.12)
gust(14.18,1.67,.65,-24.5,(-.23,.27),.612,cut=1900)
# Each flank on its own path, resolving into a single tire at the edge of frame.
sound(dust,730046,10.781,.55,.321,.462,-29.31,.899,(.61,-.34),[hp(283),lp(8850)],.094,.114,.17,'outer blocks')
sound(low,445781,11.346,2.615,.08,.298,-23.96,.759,-.078,[hp(47),lp(2600)],.028,.117,.12,'mould joins')
sound(air,708700,13.68,2.19,.639,.67,-29.63,.596,(-.29,.31),[hp(430),lp(6143)],.773,.862,.073,'marking sweep')
# Exploded view. One pull and one lock, with space between them.
sound(shop,551497,15.515,.2,.13,.239,-26.63,.808,(.079,.375),[hp(76),bell(2880,-1.9),hi(6400,-2.2)],.011,.083,.41,'retainer')
sound(shop,448403,15.762,.498,.192,.624,-26.83,.918,(-.35,.38),[hp(89),lp(6936)],.028,.145,.31,'bearing slide')
gust(15.968,1.22,.47,-19.8,(.41,-.33),.868,cut=2510)
gust(18.721,2.5,.49,-24.5,(-.55,.53),1.122,cut=876)
sound(shop,466716,20.61,1.591,.08,.521,-29.88,.762,(.32,-.14),[hp(326),lp(5184)],.34,.084,.39,'rim curves in',None,True)
boom(20.689,0,-17.36,.792,-.095)
sound(shop,595082,20.68,2.841,.055,.281,-18.88,.674,.125,[hp(118),hi(3628,-1.97)],.005,.174,.27,'rim seats')
# The five lug contacts follow the actual 3D closing times. The center cap is the largest.
sound(shop,466716,21.697,.845,.297,.391,-32.88,1.026,(-.133,.177),[hp(162),bell(2948,-4.),lp(5720)],.037,.106,.18,'short torque')
for i,(xb,src,p,g,sp) in enumerate([(21.697,.228,.24,-22.,.804),(21.964,1.196,-.18,-25.04,.692),(22.230,2.004,.1,-23.26,.822),(22.497,5.287,-.23,-23.,.795),(22.762,4.403,.21,-21.98,.692)]):
 sound(shop,595082,xb,src,.053,.226,g,sp,p,[hp(156),hi(4158,-3.),bell(1660,-2.2)],.006,.12,.24,'fastener '+str(i+1))
sound(shop,551497,23.385,1.001,.079,.199,-22.07,.853,.04,[hp(117),lp(9027)],.011,.119,.42,'cap')
thud(23.373,3.5,-17.5,.792,-.061)
# Thin pressure crack, a short suspension, low snap and the spray across the cut.
sound(ice,262634,24.47,.925,.727,.275,-22.3,.711,(-.42,.14),[hp(250),lp(12690)],.073,.152,.49,'first trace')
sound(ice,177219,25.04,1.288,.288,.429,-21.07,1.169,(.27,-.32),[hp(141),hi(6329,-1.44)],.026,.086,.56,'tension propagates')
gust(25.364,1.47,.81,-19.3,(.19,-.09),.428,cut=555)
sound(ice,268862,25.827,10.32,.462,.913,-16.61,.917,(-.192,.29),[hp(128),bell(3800,-1.8),hi(7100,-1.24)],.212,.22,.65,'near shards')
sound(ice,377484,25.977,3.286,.099,.72,-16.49,.673,(.16,-.285),[hp(51),lp(5573)],.064,.286,.54,'ice shelf')
boom(25.916,1,-16.88,.491,.082,.017)
sound(ice,177217,26.863,2.419,.345,.603,-23.,1.027,(.64,-.51),[hp(536),lp(12430)],.082,.093,.69,'fallout')
# This shot is built from three field-recorded winter pass-bys. The source clock
# follows the actual wheel velocity and the block pitch, with a floor to prevent pitch dives.
from scipy.interpolate import PchipInterpolator
def rolling(bus,ident,b0,b1,start,level,band,gain,rate,pan,note):
 time=np.arange(round(b0*P*S),round(b1*P*S))/S
 if len(time)<20:return
 b=time/P
 spd=np.interp(b,*zip(*rate))
 offset=(start*S)+np.cumsum(spd)
 raw=audio(ident)
 assert min(offset)>.0 and max(offset)<len(raw)-3
 y=np.column_stack([np.interp(offset,np.arange(len(raw)),raw[:,i]) for i in range(2)]).astype('f')
 y=eq(y,band)
 y*=amp(level-lvl(y))
 y*=amp(np.interp(b,*zip(*gain)))[:,None]
 sec=np.maximum(0.,time-27.5*P)
 displ=5.93*sec-1.078*sec*sec
 slow=np.clip((b-32.)/8.02,.0,1.)
 trail=PchipInterpolator([0,.17,.33,.493,.665,.825,1.],[-.321,-.155,-.017,.13,.24,.328,.485])(slow)
 # Modulation of the field recording only. There is no oscillator in the audio chain.
 phase=np.where(b<32.,displ,trail+.321+(5.93*4.5*P-1.078*(4.5*P)**2))
 ripple=(phase/.03007916+.037*np.sin(phase*40.22))%1.
 squeeze=.931+.069*np.cos(2.*np.pi*ripple)
 y*=squeeze[:,None].astype('f')
 fade(y,.041,.167)
 drift(y,pan)
 patch(bus,time[0],y)
 mix.used.add(str(ident))
 mix.cues.append((round(float(time[0]),4),note,ident,start,round(float(time[0]),4),round(float(time[-1]),4),round(lvl(y),1),round(float(db(pk(y))),1)))
# 11.1 second fissure, brittle flakes, a lower pressure tail.
sound(ice,452229,26.664,9.581,.291,.436,-22.69,.783,(-.35,.56),[hp(395),lp(12432)],.129,.232,.53,'ice spray')
sound(ice,621138,26.161,.044,.042,.326,-24.86,.648,.291,[hp(93),lp(5118)],.013,.136,.48,'fissure spreads')
sound(dust,592379,27.611,.778,.45,.485,-23.36,.88,(-.116,.34),[hp(286),lp(8360),hi(5200,-2.3)],.11,.31,.33,'ice shower contacts ground')
# Clean sheet. Band split the close tire texture and side-of-road take to exclude the engines.
rolling(low,713619,27.211,32.51,2.086,-23.32,[hp(55),bell(174,-2.2),lp(827)],[(27,-18),(27.58,-3.2),(28.6,.5),(29.9,1.2),(31.46,.76),(32,-2.9),(32.4,-13)],[(27,1.03),(28,1.),(29.8,.906),(31,.811),(32.51,.704)],(-.18,.066),'ice under loaded rubber')
rolling(air,708706,27.12,32.692,.656,-24.15,[hp(312),lp(10747),bell(2260,-2.35,1.24)],[(27.1,-23),(27.61,-1.3),(29.,.0),(30.11,.37),(31.55,-.2),(32.,-2.1),(32.68,-19.)],[(27,1.126),(28.6,1.017),(30.,.925),(31.8,.728),(33,.641)],(-.26,.27),'shoulder edge on ice')
rolling(ice,593623,28.174,31.884,1.208,-29.26,[hp(336),bell(1431,-3.5),lp(6997)],[(28.,-28),(28.5,-13),(29.32,-1.86),(30.14,-.55),(31.1,-2.1),(31.9,-20.)],[(28,.887),(30.,.771),(32.,.579)],(.44,-.364),'faint passing scratch')
rolling(dust,450715,29.618,38.379,3.985,-21.73,[hp(154),bell(780,-1.93),lp(12932)],[(29.61,-27),(30.33,-6.95),(31.87,-1.5),(32.17,.43),(33.41,.81),(35.15,1.39),(36.14,-.571),(37.74,-8.9),(38.2,-19.9)],[(29.62,1.136),(31.34,1.024),(32.01,.839),(32.63,.669),(34.36,.688),(35.74,.627),(37.74,.527)],(.199,-.162),'snow pass slows into macro')
# Granular contact. Separate the low compacted surface from the ice passing the shoulder.
rolling(dust,612665,30.88,38.56,.537,-22.51,[hp(244),lp(11441),bell(4087,-1.83)],[(30.8,-25),(31.64,-8),(32.02,-1.7),(33.7,1.),(34.97,.12),(36.1,-2.1),(37.61,-7),(38.56,-28)],[(30.88,1.003),(31.94,.913),(32.35,.767),(34.6,.719),(36.52,.602),(38.4,.485)],(-.213,.325),'packing snow')
rolling(low,612662,31.29,38.06,1.092,-24.33,[hp(71),lp(1781),bell(644,-1.49)],[(31.28,-30),(31.97,.63),(33.,-.34),(34.6,-1.7),(35.4,.46),(36.68,-4.),(38.,-27)],[(31.2,.876),(32.36,.652),(34.41,.572),(37.91,.447)],(.11,-.09),'compressed layer below the tread')
rolling(ice,420392,28.541,31.623,15.447,-28.74,[hp(336),lp(9543),hi(3753,-1.68)],[(28.52,-23),(29.12,-6.),(29.72,.396),(30.24,-1.63),(30.8,-5.1),(31.67,-27.)],[(28.53,1.23),(29.44,1.093),(30.21,1.032),(31.6,.821)],(.29,-.14),'small grains on smooth ice')
# The tread releases snow when it bends out of the footprint.
sound(dust,452229,32.034,7.445,.236,.304,-28.71,.812,(.31,-.14),[hp(137),lp(11624)],.043,.142,.17,'front lamella')
sound(dust,451981,32.63,7.813,.326,.576,-30.37,.584,(-.245,.15),[hp(104),lp(9073)],.18,.37,.169,'loose snow under rubber')
sound(dust,506426,33.66,3.122,.272,.29,-35.34,.813,(.24,-.21),[hp(74),lp(9015)],.125,.273,.173,'rubber flex')
sound(dust,452229,34.357,1.775,.255,.389,-30.12,.761,(-.074,.169),[hp(190),hi(6156,-2.5)],.121,.16,.16,'sipes open')
sound(dust,451964,35.314,6.192,.211,.434,-31.46,.674,(-.05,-.19),[hp(83),lp(11135)],.094,.27,.13,'last turn')
sound(low,450848,36.074,.033,.03,.446,-24.94,.594,.026,[hp(45),lp(922)],.013,.193,.391,'snow die')
sound(ice,177217,36.477,2.433,.571,.656,-25.85,.761,(-.295,.245),[hp(334),lp(11961)],.253,.317,.286,'cold inscription')
sound(dust,730045,37.294,.52,.292,.709,-32.71,.712,(.289,-.211),[hp(297),hi(5149,-1.452)],.184,.386,.13,'grains fall out')
gust(39.97,.779,.604,-20.536,(-.316,.13),.798,cut=2551)
sound(ice,466716,40.071,1.587,.053,.472,-40.361,.634,.116,[hp(415),lp(4070)],.011,.28,.563,'reflection on price')
# In the pause there is only the wheel spinning into the air, then wind.
gust(44.307,.833,.412,-18.39,(-.49,.33),1.12,cut=2511)

# Each tire has its own attack, displacement, rebound and tail.
for i,(frame,src,pre,post,rate,level,p) in enumerate([
 (617,(451964,4.15),.113,.385,.954,-16.7,.05),
 (636,(451981,1.934),.042,.613,1.14,-17.37,-.211),
 (656,(384424,.121),.081,.631,.98,-16.95,-.226),
 (675,(450848,.013),.012,.507,.823,-17.83,-.304)]):
 b=frame/30/P
 gust(b-.077,[.539,.385,.359,.44][i],.779,[-21.9,-24.3,-23.57,-22.13][i],(p-.16,p+.038),[.91,1.071,.954,.749][i],cut=[1600,1279,1710,1380][i])
 thud(b,[1.65,4.44,2.615,6.35][i],[-16.48,-15.96,-18.32,-14.62][i],[.814,.94,.827,.751][i],p*.44)
 boom(b,i,[-15.95,-18.,-14.84,-14.58][i],[.779,.681,.627,.48][i],p*.35,[.031,.013,.0,.035][i])
 sound(dust,src[0],b+[.033,.061,.041,.011][i],src[1],pre,post,level-1.,rate,(p,p*1.72),[hp([87,122,86,97][i]),lp([9854,7480,8200,9771][i])],min(pre*.36,.031),[.136,.225,.21,.188][i],.24,'snow puff '+str(i+1))
 if i==0:
  sound(shop,730974,b+.13,.308,.068,.498,-26.3,.625,.184,[hp(198),lp(3788)],.033,.276,.37,'short rim ring')
  sound(dust,451981,b+.391,14.29,.156,.488,-24.31,1.32,(.14,.423),[hp(144),lp(8200)],.072,.189,.09,'powder fizz')
 if i==1:
  thud(b+.335,5.382,-26.44,.997,p)
 if i==2:
  sound(ice,621138,b+.035,.042,.038,.356,-25.62,1.325,.16,[hp(224),lp(6836)],.012,.1,.51,'surface tick')
 if i==3:
  sound(dust,451981,b+.358,9.42,.302,.716,-22.13,.806,(-.32,.21),[hp(81),lp(9549)],.093,.338,.17,'final drift')
  sound(ice,268862,b+.474,13.03,.089,.532,-27.19,1.112,(.31,-.19),[hp(660),lp(9542)],.056,.198,.61,'chips')
  sound(low,445781,b+.287,4.435,.025,.147,-24.03,.756,p,[hp(43),lp(655)],.007,.112,.13,'last spring')
# Pull up into the clear, arc across all four. Back through the badge to the opening cue.
gust(54.34,1.19,.551,-22.5,(.35,-.32),.722,cut=3218)
sound(dust,451981,56.36,11.461,.402,.686,-23.62,1.058,(-.381,.345),[hp(159),lp(7552)],.059,.293,.11,'snow settles')
gust(60.72,2.28,.463,-24.13,(.34,-.29),.792,cut=1177)
sound(shop,551497,63.154,.194,.115,.265,-22.68,.772,.117,[hp(151),hi(4841,-2.63)],.009,.119,.23,'crest')
gust(63.865,1.159,.449,-19.73,(-.32,.24),1.01,cut=2512)
sound(ice,466716,63.965,1.583,.036,.716,-26.1,.461,.062,[hp(428),lp(5200)],.012,.519,.74,'chime')

sound(ice,177217,64.378,1.555,.16,1.594,-25.77,.894,(-.21,.36),[hp(268),hi(7250,-1.73)],.062,.445,.36,'return to frost')
gust(69.685,.895,.698,-21.38,(.33,-.21),.683,cut=1878)
# Space derived only from the recorded contact and ice stems.
def reflections(x):
 src=eq(x,[hp(183),lp(6334)])
 out=np.zeros_like(x)
 # Early reflections, a late scatter across the ice. Stereo cross reflections taper off.
 for delta,coef,pan in [(.019,.144,-.61),(.033,.194,.55),(.058,.13,-.37),(.077,.094,.21),(.107,.105,.42),(.148,.087,-.33),(.183,.059,.58),(.214,.046,-.421),(.249,.046,.76),(.293,.042,-.38),(.347,.037,.3),(.369,.019,-.67),(.404,.02,.35),(.454,.014,-.38),(.536,.011,.18)]:
  a=round(delta*S)
  out[a:,0]+=src[:-a,1]*(coef*(1-pan))
  out[a:,1]+=src[:-a,0]*(coef*(1+pan))
 return out
# Create diffuse reflections from a stereo recording of air, decorrelated between sides.
# The frozen sound against the bass is the lingering resonance of the metal cap.
def diffuse(x,seconds,spread):
 n=int(S*seconds); env=np.linspace(0,1,n)[:,None]
 w=audio(454213)
 ir=np.column_stack((w[int(25*S):int(25*S)+n,0],w[int(54*S):int(54*S)+n,1]))
 ir=eq(ir,[hp(189),lp(7350)])
 ir=ir*(1.-np.exp(-env*130))*np.exp(-env*4.63)
 ir/=np.linalg.norm(ir,axis=0)
 out=np.column_stack([sig.oaconvolve(.65*x[:,i]+.35*x[:,1-i],ir[:,i])[:len(x)] for i in [0,1]]).astype('f')
 return spread*out
def soft(z,drive=.95):
 return np.tanh(z*drive)/drive
def sustain():
 result=np.zeros_like(air)
 for b,rate,level,src,length,attack,decay,p in [(-.05,.118,-29.,1.587,.487,.04,1.41,(-.15,.21)),(.0,.233,-32.5,1.589,.63,.127,.839,(.25,-.21)),(2.67,.172,-33.1,1.586,.476,.179,.825,(.0,-.13)),(7.92,.138,-33.,1.588,.72,.067,1.42,(-.03,.2)),(17.26,.116,-32.,1.587,.567,.42,1.1,(-.12,.13)),(21.65,.173,-32.,1.586,.663,.31,1.3,(.11,-.25)),(24.1,.118,-29.,1.587,.55,.38,1.71,(-.3,.22)),(26.03,.136,-33.,1.591,.51,.094,.92,(.22,-.15)),(43.98,.231,-34.,1.586,.721,.118,1.21,(.23,-.15)),(53.98,.116,-32.5,1.589,.593,.13,1.14,(-.14,.26)),(63.9,.118,-29.,1.587,.486,.067,1.73,(-.14,.19)),(64.3,.233,-33.9,1.589,.611,.247,.91,(.25,-.19))]:
  sound(result,466716,b,src,.012,length,level,rate,p,[hp(120),lp(910),bell(400,-1.6)],attack,decay,0.,'resonance of the alloy')
 return result
def master(name):
 from physical import blocks
 from contacts import render
 row,ang,M,base,theta,seed=blocks
 events,ids=render((row,theta,seed),[-24.87,-26.13,-25.47])
 for i,(z,count) in events.items():
  bus=[shop,low,dust][i];bus[:]+=z
  mix.cues.append(([4.3243,11.7857,13.7143][i],['rubber folds around rim','tread on ice','tread in powder'][i],445781,0.,[4.41,11.786,13.715][i],[5.8,13.72,17.15][i],round(float(lvl(z)),1),round(float(db(pk(z))),1),{'contacts':count,'sources':sorted(ids)}))
 mix.used.update(map(str,ids))
 resonance=sustain()
 space=reflections(ring)+diffuse(eq(ring,[hp(300),lp(7967)]),1.43,.37)+diffuse(resonance,2.8,.44)
 # A slight second and third harmonic keeps the bass notes on small speakers.
 lf=eq(mix.music,[lp(97,4)])
 color=eq(np.tanh(lf*5.)-1.56*lf+.903*lf*lf,[hp(84,3),lp(810),bell(183,2.08)])
 music=eq(mix.music,[bass(88,-2.4),bell(688,.6),hi(6140,-.9)])+.397*color
 music=soft(music,1.51)
 time=np.arange(N)/S
 level=amp(np.interp(time,[0.,2.95,3.4,10.8,12.,13.8,15.4,16.6,17.66,18.91,20.3,22.5,23.08,27.2,27.7,29.85],[1.4,1.57,.06,0.,.75,.84,-1.12,.42,-.4,.15,.7,.2,0.,.49,1.05,1.34]))

 elements={'music':music,'resonance':resonance,'air':air,'snow':dust,'body':low,'ice':ice,'metal':shop,'space':space}
 gains={'music':-.22,'air':-.27,'snow':-2.35,'body':-2.3,'ice':-1.04,'metal':-2.,'space':1.85,'resonance':-1.39}
 z=sum(h*amp(gains[k]) for k,h in elements.items())
 z*=level[:,None]
 z=eq(z,[hp(28),bell(370,-.46),bell(3600,-.91,1.04),hi(10681,.43)])
 fade(z,.007,.118)
 aim=-12.7
 gain=aim-L(z)
 z*=amp(gain)
 # Rounded transient peaks before clean intersample protection.
 def roundcrest(y):
  a=np.abs(y)
  return np.sign(y)*np.where(a<.48,a,.48+.404*np.tanh((a-.48)/.404))
 for i in range(3):
  t=roundcrest(z)
  t,red=ceiling(t,-1.89)
  delta=-13.03-L(t)
  if abs(delta)<.055:break
  z*=amp(delta)
  gain+=delta
 z=t
 print('Integrated',round(float(L(z)),2),'true peak',round(float(truepeak(z)),2),'gain',round(float(gain),2),'limit',red,flush=True)
 print('second',*elements.keys(),'mix')
 for s in range(30):
  print('%2d'%s,' '.join('%4d'%max(-99,min(99,round(lvl(h[S*s:S*s+S])+g))) for h,g in [(v,gain+gains[k])for k,v in elements.items()]+[(z,0.)]))
 wavfile.write(root/(name+'.wav'),S,z.astype('f'))
 if os.getenv('STEM'):
  wavfile.write(root/'B-objects.wav',S,(sum(h*amp(gains[k]) for k,h in elements.items() if k!='music')*amp(3.)).astype('f'))
 fx=getfiles()
 def data(file):return dict(path=str(file),sha256=hashlib.sha256(file.read_bytes()).hexdigest())
 sounds=[]
 for id in sorted(mix.used):
  pg,e=fx[id]
  path=pth(int(id))
  assert e['license']=='cc0' and e['filesize']==path.stat().st_size
  sounds.append({**data(path),**{k:e.get(k)for k in ['title','creator','license','foreign_landing_url']}})
 report={'duration':len(z)/S,'LUFS-I':float(L(z)),'truePeak':float(truepeak(z)),'limiting':red,
 'music':{**data(song),'title':'Thunder','artist':'Arulo','source':'https://mixkit.co/free-stock-music/hip-hop/','terms':'https://mixkit.co/license/modal/musicFree/'},'sources':sounds,'events':sorted(mix.cues)}
 (root/(name+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2))
 print('all',len(sounds),'matched')
if __name__=='__main__':master(sys.argv[1] if len(sys.argv)>1 else 'B')
