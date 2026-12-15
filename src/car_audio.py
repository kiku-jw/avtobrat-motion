"""BMW, the close and wide sounds have separate perspectives. One cue sheet per print.
Beat positions on the camera timeline. Audio sources and anchors are in seconds.
"""
from dub import *
from catalog import getfiles
import hashlib
from scipy.interpolate import PchipInterpolator
P=60./128.
root=Path('sound')
root.mkdir(exist_ok=True)
tracks={140:('Cyberpunk City','Alejandro Magaña (A. M.)','cinematic'),180:('Gear','Andrew Ev','house'),677:('Epical Drums 02','Grigoriy Nuzhny','cinematic'),676:('Epical Drums 01','Grigoriy Nuzhny','cinematic'),133:('Dub Techno Groove','Alejandro Magaña (A. M.)','techno')}
for track in tracks:MUSIC['mk'+str(track)]=Path(f'stage/library/music/mk{track}.mp3')
def curve(z,pts,b0=0):
 return z*amp(np.interp(np.arange(len(z))/S/P+b0,*zip(*pts)))[:,None]
def ceiling_round(z):
 q=np.abs(z)
 return np.sign(z)*np.where(q<.534,q,.534+.336*np.tanh((q-.534)/.336))
def cutmusic(k):
 stem=np.zeros((N,2),'f')
 notes=[]
 title,by,genre=tracks[k]
 wav=audio('mk'+str(k))
 def cut(start,end,src,gain,ratio=1.,band=None,lead=.021,tail=.069,left=.0,right=.0):
  r=Fraction(ratio).limit_denominator(320)
  t1=max(0,round((src-left*ratio)*S))
  t2=min(len(wav),round((src+((end-start)*P+right)*ratio)*S))
  y=tosr(wav[t1:t2],r.numerator,r.denominator)
  d=(src-t1/S)/float(r)
  y=eq(y,band or [hp(28),bell(3210,-1.4),hi(9988,-.61)])
  fade(y,lead,tail)
  patch(stem,start*P-d,y*amp(gain))
  notes.append([round(start*P,4),title, k,round(src,5),round(start*P-d,4),round(start*P-d+len(y)/S,4),round(float(lvl(y)+gain),2),round(float(db(pk(y))+gain),2)])
 if k==140:
  # Six beats of this score occupy the eight beats of the camera from the reveal to the hood.
  ratio=.96
  cut(0.,3.916,12.103,-8.32,ratio,[hp(128),lp(3871)],.13,.32)
  cut(6.,14.,38.50,-6.1,ratio,lead=.391,tail=.151,left=.53,right=.027)
  cut(14.,18.,4.90,-6.2,ratio,[hp(95),lp(6670)],.164,.277,.047,.108)
  cut(18.,26.,19.3,-6.16,ratio,lead=.218,tail=.184,left=.187)
  cut(26.,38.,43.299,-6.63,ratio,lead=.037,tail=.296,left=.022)
  cut(38.,42.,77.899,-10.06,ratio,[hp(71),lp(1297)],.057,.159,.076)
  cut(46.,58.,81.697,-5.35,ratio,lead=.336,tail=.125,left=.369)
  cut(58.,64.,96.027,-5.49,ratio,[hp(49),lp(7600)],.112,.24,.093)
 elif k==180:
  # Source was recorded at 127. The cut is one bar after the pickup.
  r=128./127.;q=60./127.
  stamp=lambda n:.058+n*q
  cut(0.,3.813,stamp(286),-2.7,r,[hp(109),lp(4604)],.144,.36)
  cut(6.,14.,stamp(208),-6.36,r,lead=.29,tail=.059,left=.257)
  cut(14.,18.,stamp(288),-3.147,r,[hp(68),lp(4431)],.096,.163,.013)
  cut(18.,38.,stamp(436),-6.53,r,lead=.204,tail=.221,left=.187)
  cut(38.,42.,stamp(42),-9.01,r,[hp(41),lp(693)],.027,.212,.021)
  cut(46.,58.,stamp(488),-6.37,r,lead=.179,tail=.13,left=.173)
  cut(58.,64.,stamp(507),-7.06,r,lead=.081,tail=.143,left=.058)
 elif k==677:
  r=128./120.
  quality=[hp(32),bass(87,-1.),bell(2976,-1.73),hi(9033,-.37)]
  cut(0.,3.74,22.006,-6.1,r,quality,.084,.21)
  cut(6.,14.,70.005,-2.918,r,quality,.117,.096,.157)
  cut(14.,18.,62.006,-9.78,r,quality,.21,.17)
  cut(18.,26.,82.005,-3.67,r,quality,.054,.054,.042)
  cut(26.,38.,86.005,-4.99,r,quality,.041,.243,.014)
  cut(38.,41.99,98.005,-6.3,r,[hp(39),lp(1042)],.161,.217,.067)
  cut(46.,58.,102.005,-2.971,r,quality,.102,.069,.11)
  cut(58.,64.,114.005,-3.016,r,quality,.037,.353,.028)
 elif k==676:
  r=144./145.
  cut(.0,3.76,.0,-2.41,r,[hp(71),lp(4400)],.05,.23)
  cut(6.,13.974,44.69,-3.1,r,lead=.342,tail=.116,left=.31)
  cut(14.,18.,11.59,-5.61,r,[hp(92),lp(5500)],.096,.277,.076)
  cut(18.,38.,54.62,-1.91,r,lead=.086,tail=.137,left=.098)
  cut(38.,42.,25.24,-5.7,r,[hp(71),lp(759)],.069,.207,.052)
  cut(46.,58.,81.106,-2.71,r,lead=.135,tail=.191,left=.14)
  cut(58.,64.,99.33,-3.28,r,lead=.073,tail=.336,left=.064)
 elif k==133:
  r=128./130.
  q=60./130.
  cut(.0,3.74,1.85,-8.44,r,[hp(81),lp(1460)],.092,.38)
  cut(6.,14.,64*q,-7.8,r,lead=.21,tail=.134,left=.203)
  cut(14.,18.,14.*q,-7.45,r,[hp(89),lp(4891)],.06,.169,.093)
  cut(18.,38.,80*q,-7.75,r,lead=.089,tail=.178,left=.082)
  cut(38.,42.,100*q,-11.5,r,[hp(73),lp(1281)],.071,.189,.063)
  cut(46.,58.,160*q,-7.65,r,lead=.212,tail=.086,left=.232)
  cut(58.,64.,202.*q,-8.,r,lead=.062,tail=.351,left=.044)
 scale=-18.516-L(stem)
 stem*=amp(scale)
 stem=curve(stem,[(0,-1.8),(1.4,-1.4),(2.37,-3.),(3.73,-7),(4.8,-6),(5.6,-3.7),(6.,.0),(10.34,.0),(12.68,-.36),(13.78,-3.97),(14.512,-3.34),(15.74,-2.61),(17.4,-1.77),(18.05,-.69),(19.98,-.51),(21.37,-2.11),(22.31,-1.53),(22.8,.22),(25.14,-.07),(26.14,-4.01),(28.05,-3.34),(29.83,-2.91),(30.56,.0),(32.7,.13),(33.96,-2.87),(34.34,-4.31),(35.2,-3.49),(36.56,-2.5),(37.58,-2.87),(38.,-4.52),(39.87,-7.07),(40.63,-4.03),(41.43,-3.2),(42.,-22),(44.87,-21),(45.874,-4.13),(46.,.19),(47.17,.11),(51.67,.23),(53.83,-1.76),(55.49,-1.),(57.5,-2.7),(58.53,-.52),(59.51,-.15),(62.87,-.571),(63.517,-2.87),(64.,-14.04)])
 return stem,notes,scale
def make_objects():
 card=Mix('A',128.)
 buses={k:np.zeros((N,2),'f')for k in ['motor','road','lens','water','metal','weight','air','room','tunnel']}
 def at(bus,id,b,hit,lead,tail,vol,rate=1.,pan=.0,band=None,ins=.009,outs=.061,room=.0,label='',env=None,rev=False):
  # Peak-match to the recorded event's local envelope, not to its silence or the file peak.
  left=max(0,round((hit-lead)*S));right=min(len(audio(id)),round((hit+tail)*S))
  frac=Fraction(rate).limit_denominator(360)
  t0=P*b-((right/S-hit) if rev else (hit-left/S))/float(frac)
  u=audio(id)[left:right].copy()
  if rev:u=u[::-1]
  y=tosr(u,frac.numerator,frac.denominator)
  y=eq(y,band)
  fade(y,ins,outs)
  y*=amp(min(vol-lvl(y),max(-6.71,vol+12.3)-db(pk(y))))
  if env:y=curve(y,env,t0/P)
  drift(y,pan)
  patch(buses[bus],t0,y)
  if room:patch(buses['tunnel' if 29.46<b<37.99 else 'room'],t0,y*room)
  card.used.add(str(id))
  card.cues.append([round(b*P,5),label,id,hit,round(t0,4),round(t0+len(y)/S,4),round(lvl(y),1),round(float(db(pk(y))),1)])
 def basshit(b,n,level,rate=.66,pan=.0):
  at('weight',669719,b,[.674,3.191,4.559,5.862][n],.056,.581,level,rate,pan,[hp(33),lp(476),bell(172,-1.7)],.009,.387,.277,'low metal contact')
 def air(b,dt,slant,level,pan,rate,high,src):
  d=slant*dt;e=dt-d
  at('air',454213,b,src,d*rate,e*rate,level,rate,pan,[hp(114),lp(high),bell(606,.81)],d,e,.21,'camera wind')
 # Drum, key and starter. The final roll ends before the iris answers.
 at('lens',399012,.0,.0,.0,1.571,-21.98,1.162,(-.164,.056),[hp(298),lp(9427),bell(3360,-2.73)],.018,.318,.186,'odometer drive')
 at('weight',333320,.216,1.024,.109,.739,-25.81,.993,.104,[hp(152),lp(5336),bell(2290,-2.98)],.015,.186,.13,'starter solenoid')
 at('motor',478597,.194,.253,.11,1.435,-17.18,.983,-.071,[hp(38),bass(81,-1.),bell(484,.967),hi(5491,-.841)],.011,.43,.224,'BMW ignition',[(0,2.11),(.67,1.72),(1.65,-.97),(2.73,-4.06)])
 at('motor',335345,2.189,181.303,.442,.833,-16.66,.969,(.16,-.06),[hp(47),bell(252,-1.5),bell(1127,.927,.9),hi(4814,-.8)],.235,.184,.37,'six cylinder pickup',[(1.37,-7),(1.99,-2.7),(2.36,.431),(3.29,-.6),(3.763,-42)])
 at('lens',399011,2.477,.083,.079,.218,-25.933,.847,.04,[hp(123),lp(9726)],.005,.089,.31,'odometer stop')
 at('motor',335345,4.157,177.0,.351,1.017,-33.5,.987,.025,[hp(54),lp(1206)],.131,.311,.12,'idle behind the answer')
 at('lens',516490,4.163,3.937,.217,.262,-21.63,.914,(.26,-.073),[hp(128),hi(8320,-1.9)],.048,.167,.28,'focus drive')
 at('lens',516487,4.965,5.326,.084,.194,-24.11,.869,-.22,[hp(248),lp(8642)],.015,.119,.23,'iris spring')
 at('lens',87149,5.554,.024,.023,.212,-17.61,.852,.015,[hp(137),hi(4381,-2.1)],.005,.082,.59,'curtain opens')
 air(5.783,.693,.632,-22.46,(-.23,.17),.974,5514,31.35)
 basshit(5.989,0,-20.34,.823)
 # Orbit. Only the fast side of the arc carries the pass-by, not every cut.
 at('motor',478597,8.247,14.784,1.246,1.559,-21.51,1.048,(-.223,.248),[hp(48),lp(4620),bell(286,-1.8)],.48,.581,.391,'engine rocks in studio')
 at('road',453404,10.289,3.153,1.321,1.832,-26.17,1.243,(.63,-.69),[hp(208),lp(4934)],.856,.906,.38,'long orbit pass')
 air(11.47,1.71,.493,-22.6,(-.514,.327),1.047,6839,43.93)
 at('lens',338220,13.579,.036,.035,.293,-21.43,.816,(-.162,.034),[hp(167),hi(4115,-1.41)],.004,.123,.311,'shutter winds')
 at('lens',155385,13.938,10.075,.072,.413,-17.22,1.012,.055,[hp(145),bell(3373,-1.86),hi(7330,-1.32)],.018,.162,.627,'flash at badge')
 # Rain, then a single distinct drop on the resonant metal panel.
 at('water',344463,14.424,13.083,.29,1.59,-28.42,.867,(-.13,.072),[hp(173),lp(11687)],.174,.421,.18,'rain on windscreen')
 at('water',82366,14.67,3.508,.326,1.102,-29.13,1.08,(-.224,.081),[hp(182),bell(767,-3.7),hi(4138,1.62)],.078,.312,.411,'rain on the hood')
 at('water',83742,15.627,1.493,.11,.316,-28.836,1.719,.163,[hp(244),lp(8397)],.076,.359,.61,'single drop')
 air(17.364,.881,.536,-19.471,(-.4,.27),.638,7317,37.12)
 at('metal',516487,18.127,5.326,.072,.221,-23.278,.668,.173,[hp(117),lp(6890)],.012,.071,.367,'light relay')
 at('lens',516487,18.497,7.77,.193,.278,-31.29,.661,(-.2,.128),[hp(220),lp(4630)],.091,.181,.192,'lens pullback')
 # Fine, non-periodic water texture under the rack of focus.
 at('water',82366,16.186,6.617,.591,.641,-30.06,1.348,(.29,-.33),[hp(402),bell(3316,-2.45),lp(9260)],.144,.368,.41,'spray clings to the paint')
 # Five individual pieces key into the wall. Their arrival overlaps into one metallic chord.
 at('metal',323368,20.392,.241,.214,.304,-21.431,.67,(-.28,.236),[hp(61),bell(2764,-2.45),lp(8512)],.079,.229,.481,'marque rising')
 at('metal',369962,21.278,8.195,.12,1.619,-23.21,.891,(-.194,.197),[hp(72),lp(6731),bell(771,-2.1)],.091,.542,.214,'mass of the sign')
 for i,(beat,hit,pan,speed,level) in enumerate([(20.891,2.845,-.29,.861,-25.4),(21.108,.228,-.173,1.139,-30.21),(21.258,1.199,-.059,1.039,-30.65),(21.407,2.005,.062,.93,-29.611),(21.709,4.403,.23,.687,-23.1)]):
  at('metal',595082,beat,hit,.045,.19,level,speed,pan,[hp(114),lp(8930),bell(2908,-2.44)],.007,.121,.51,'plate '+str(i+1))
 basshit(21.773,2,-19.61,.627,.163)
 air(25.99,.816,.712,-20.86,(.316,-.312),.857,3916,54.79)
 at('motor',335345,25.378,178.674,1.207,.716,-26.71,.837,(-.125,.087),[hp(61),lp(1820)],.734,.171,.26,'idle under the profile')
 # From exhaust to tunnel. The edit borrows the actual acceleration, rather than a repeating rev.
 at('motor',335345,26.188,163.59,.42,2.637,-17.15,.963,(-.043,-.178),[hp(41),bass(121,-1.2),bell(367,-2.034),hi(4483,.711)],.156,.569,.297,'M4 twin blip',[(25.1,-5.6),(26.11,-.2),(27.3,-.41),(28.06,1.),(29.743,.93),(30.66,-3.11),(32.,-7.72)])
 at('road',563289,29.691,5.176,.784,3.039,-28.39,.941,(-.18,.13),[hp(98),lp(4617)],.619,.689,.19,'tunnel road texture')
 basshit(29.812,1,-20.86,.558)
 at('motor',478597,30.883,16.963,.573,2.637,-17.19,1.041,(-.26,.262),[hp(51),bell(389,.81),lp(7246)],.364,.653,.526,'car launches under roof',[(29.718,-7.21),(30.57,.0),(31.54,.16),(33.48,1.02),(34.229,-4.8),(35.34,-9.3)])
 at('road',453404,33.893,3.142,1.657,2.309,-18.04,1.107,(-.621,.625),[hp(136),lp(7259)],.781,.741,.28,'road flashes past',[(31.,-6.26),(32.23,-1.82),(33.9,.866),(34.6,-6.28),(35.08,-9.5),(36.8,-2.37),(38.,-6.73)])
 at('motor',496171,33.887,9.355,1.263,.672,-20.325,1.028,(-.13,.209),[hp(68),lp(5167),bell(932,-3.3)],.491,.386,.572,'turbo unload at the brake shot')
 # Speed-ramp through the caliper. Retain just enough wind and mechanical pitch for the insert.
 at('metal',448403,34.321,.496,.29,.713,-30.76,.704,(.261,-.329),[hp(141),lp(5900)],.167,.38,.478,'rolling bearing')
 at('metal',466716,34.704,1.591,.104,.644,-30.76,.294,.184,[hp(118),lp(2240)],.094,.796,.69,'rotor rings')
 at('road',708723,35.317,2.048,.783,.638,-23.97,.717,(.24,-.17),[hp(347),lp(6281)],.519,.582,.52,'tread speed ramp',[(33.7,-2.86),(34.51,-2.),(35.61,.25),(36.53,1.35),(37.3,-4.75)])
 at('motor',496171,37.69,9.263,1.492,.343,-17.61,1.139,(-.211,.147),[hp(76),bell(418,-2.1),lp(6742)],.395,.169,.413,'under load')
 air(37.827,.65,.577,-22.578,(.26,-.28),.942,8165,63.68)
 # The car is now heard through the firewall. Match the 3-4 lever detent to frame 562.
 at('motor',669623,39.401,3.571,1.321,1.673,-17.2,.839,.021,[hp(57),bell(313,-2.21),lp(1687)],.183,.334,.042,'from inside',[(37.17,-6.),(38.06,.5),(39.2,1.),(39.64,-4.87),(40.11,-7.56),(40.53,-1.61),(41.57,.13),(42.027,-19.)])
 at('metal',536187,39.457,1.088,.183,.369,-30.421,.736,(-.096,.052),[hp(173),lp(6382),hi(4117,-1.86)],.123,.223,.063,'stitch and leather')
 at('metal',697836,39.974,8.344,.32,.641,-16.72,.927,.069,[hp(56),bell(1060,1.32),hi(6173,-1.6)],.063,.142,.211,'fourth gear engages')
 at('weight',697835,39.991,8.321,.12,.374,-21.89,.866,-.04,[hp(43),lp(471)],.039,.181,.098,'transmission mount')
 at('motor',345329,40.887,10.033,.731,.816,-19.773,1.138,.015,[hp(39),lp(1970),bell(262,2.36)],.277,.327,.124,'back on the throttle')
 at('road',563289,40.37,11.044,1.048,1.017,-25.75,.895,(.19,-.031),[hp(116),lp(4240)],.381,.466,.089,'through the firewall')
 # Brake, let the motor tick, then the wide air of the terrace.
 at('metal',574251,42.126,.668,.059,.213,-29.71,.859,.167,[hp(118),lp(7214)],.057,.164,.45,'brake catches')
 at('motor',335345,43.329,176.73,.797,1.478,-27.21,.974,-.095,[hp(49),lp(1981),bell(190,1.36)],.239,.452,.361,'low idle after stop',[(41.5,-3.5),(42.28,1.83),(43.7,-.021),(44.39,-2.71),(46.3,1.3)])
 at('metal',516487,43.034,6.841,.062,.187,-34.42,.661,-.194,[hp(423),lp(7701)],.019,.155,.51,'metal cools')
 at('weight',669719,42.036,4.562,.066,.343,-22.264,.621,-.021,[hp(35),lp(494)],.022,.38,.344,'rear axle settles')
 air(45.967,1.208,.806,-22.39,(-.32,.314),.649,3170,83.14)
 basshit(46.017,3,-20.24,.634)
 at('air',454213,47.13,19.38,.712,4.04,-28.14,.941,(.382,-.217),[hp(62),lp(8212)],.469,.743,.37,'mountain air')
 # Last move into the optics and the dry closing frame.
 at('motor',478597,53.822,17.014,1.201,2.497,-19.432,1.263,(.435,-.423),[hp(53),bell(287,.75),lp(6903)],.624,.713,.29,'engine into optics')
 at('metal',516487,54.372,4.834,.048,.194,-25.15,.827,.159,[hp(207),lp(7296)],.017,.135,.54,'projector click')
 air(56.431,1.063,.683,-20.86,(.317,-.21),1.073,7940,92.331)
 at('lens',516490,57.361,8.33,.37,.294,-20.63,.926,(-.151,.13),[hp(164),hi(5316,-1.38)],.153,.147,.331,'iris closes into the lens')
 at('lens',338220,57.579,.405,.083,.184,-18.434,.939,-.061,[hp(132),lp(8512)],.023,.093,.72,'curtain return')
 basshit(57.673,0,-23.41,.632)
 at('lens',399012,58.113,24.536,.216,.414,-26.04,.619,(-.173,.158),[hp(123),lp(5639)],.143,.27,.36,'iris ring returns')
 at('metal',369962,58.084,8.196,.017,1.781,-28.41,.584,.013,[hp(78),lp(1111)],.119,1.034,.337,'optics resonance')
 at('motor',478597,61.269,5.368,1.61,1.347,-29.4,.958,(.057,-.087),[hp(38),bell(156,.87),lp(1880)],.846,.537,.27,'engine lingers in the dark')
 at('air',454213,61.37,29.63,1.637,1.343,-31.74,.926,(.271,-.159),[hp(74),lp(4528)],.744,.47,.23,'closing air')
 at('lens',516487,63.41,7.765,.152,.214,-26.71,.816,.061,[hp(221),hi(6983,-.764)],.076,.091,.35,'aperture ratchet')
 at('lens',87149,63.715,.023,.021,.192,-23.14,.961,.014,[hp(141),lp(8811)],.007,.102,.068,'end click')
 return card,buses

def room(x,deep=False):
 # Ring-out after a recorded broadband contact excites the room.
 base=audio(369962)
 offset=round(8.205*S);n=round(S*(1.174 if deep else .693))
 y=base[offset:offset+n,0].copy()
 ir=eq(np.column_stack((y,np.roll(y,731))).astype('f'),[hp(151),lp(5441 if deep else 7461),bell(2220,-1.8)])
 nrm=np.linalg.norm(ir,axis=0)
 ir=ir/nrm
 ir[:,1]=np.roll(ir[:,1],-241)
 out=np.zeros_like(x)
 for s in [0,1]:
  z=sig.oaconvolve(.69*x[:,s]+.31*x[:,1-s],ir[:,s])[:len(x)]
  offset=round(S*(.062 if deep else .021))
  out[offset:,s]=z[:-offset]
 # Short physical echoes. The tunnel side walls trade a reflection on alternate sides.
 send=eq(x,[hp(167),lp(5003)])
 edges=[(.011,.19,-.71),(.019,.167,.496),(.038,.118,.552),(.051,.139,-.33),(.081,.117,.32),(.111,.074,-.42),(.162,.066,.46),(.213,.038,-.52),(.284,.034,.34)]
 if deep:edges=[(.027,.249,.76),(.061,.182,-.436),(.101,.13,.472),(.144,.137,-.386),(.208,.116,.36),(.267,.112,-.688),(.346,.087,.616),(.421,.063,-.27),(.539,.04,.36),(.699,.031,-.4)]
 out=eq(out,[hp(191),lp(6843)])*(.173 if deep else .104)
 for t,g,pan in edges:
  s=round(t*S)
  out[s:,0]+=send[:-s,1]*g*(1.-pan)
  out[s:,1]+=send[:-s,0]*g*(1.+pan)
 return out
def objects():
 card,buses=make_objects()
 buses['room']=room(buses['room'],False)
 buses['tunnel']=room(buses['tunnel'],True)
 g={'lens':-.91,'weight':-.09,'metal':-1.139,'motor':-1.27,'air':.67,'room':.74,'tunnel':-.62,'water':-2.34,'road':-1.03}
 # A little harmonic energy in the lower mids survives small mono speakers.
 z=buses['motor']
 lf=eq(z,[lp(111,3)])
 presence=eq(np.tanh(lf*6.5)-2.3*lf+1.61*lf**2,[hp(95),lp(700),bell(210,1.51)])
 buses['motor']=eq(.879*z+.101*presence,[bell(442,-.63),hi(3618,-.379)])
 buses['metal']=eq(buses['metal'],[hp(54),hi(7860,-.727)])
 for bus in buses:buses[bus]*=amp(g[bus])
 allfx=sum(buses.values())
 if os.getenv('STEM'):wavfile.write(root/'A-objects.wav',S,(allfx*amp(.5)).astype('f'))
 return card,buses,allfx
def printmix(k,target,card,buses,allfx):
 song,notes,shift=cutmusic(k)
 song=eq(song,[bass(83,-1.07),bell(210,1.41),bell(2458,-.931,1.11)])
 z=song+allfx
 z=curve(z,[(0.,.327),(1.31,.31),(3.64,.05),(4.1,.87),(5.7,-.18),(6.1,.081),(12.97,.11),(14.33,.02),(15.007,.11),(17.51,.4),(19.49,.25),(21.381,-.49),(23.18,.06),(25.83,-.11),(28.5,-.55),(31.217,-.38),(33.66,-.681),(34.466,.21),(37.413,-.31),(38.91,.24),(39.78,.39),(40.2,.05),(43.,-.64),(45.54,.21),(46.,.0),(53.13,.31),(54.418,-.187),(56.61,-.31),(57.836,.2),(61.14,.33),(63.8,.17)])
 z=eq(z,[hp(28,2),hi(10942,.48),bell(3813,-.981),bell(359,-.39)])
 fade(z,.009,.108)
 gain=-13.18-L(z)
 z*=amp(gain)
 for i in range(3):
  shot,red=ceiling(ceiling_round(z),-1.971)
  adjust=-13.09-L(shot)
  if abs(adjust)<.038:break
  z*=amp(adjust);gain+=adjust
 z=shot
 true=truepeak(z)
 print(target,'LUFS, dBTP',round(L(z),2),round(true,2),'Gain',round(gain,2),'Limiting',red,'score vol',round(shift,2),'Correlation',round(np.corrcoef(z.T)[0,1],3),flush=True)
 with open('tests/'+target+'-balance.txt','w')as f:
  print('second music',*buses,'mix',file=f)
  for s in range(30):print('%02d'%s,' '.join('%4d'%max(-99,min(99,round(lvl(v[s*S:s*S+S])+g))) for v,g in [(v,gain)for v in [song,*buses.values()]]+[(z,0.)]),file=f)
 wavfile.write(root/(target+'.wav'),S,z.astype('f'))
 fx=getfiles()
 def data(file):return dict(path=str(file),sha256=hashlib.sha256(file.read_bytes()).hexdigest())
 sources=[]
 for id in sorted(card.used):
  pg,e=fx[id]
  path=pth(int(id))
  assert e['license']=='cc0' and e['filesize']==path.stat().st_size,(id,path,e['filesize'])
  sources.append({**data(path),**{key:e.get(key)for key in ['title','creator','license','foreign_landing_url']}})
 title,by,genre=tracks[k]
 report={'duration':len(z)/S,'LUFS-I':float(L(z)),'truePeak':float(true),'limiting':red,'music':{**data(MUSIC['mk'+str(k)]),'title':title,'artist':by,'source':'https://mixkit.co/free-stock-music/'+genre+'/','terms':'https://mixkit.co/license/modal/musicFree/'},'sources':sources,'events':sorted(card.cues+notes)}
 (root/(target+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2))
 print('all',len(sources),'matched',flush=True)
if __name__=='__main__':
 card,buses,allfx=objects()
 for t in (sys.argv[1:] or ['677:A']):
  k=t.split(':')[0]
  target=t.split(':')[1] if ':'in t else 'test'+k
  printmix(int(k),target,card,buses,allfx)
