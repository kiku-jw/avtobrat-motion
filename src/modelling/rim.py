"""R16 winter wheel: bead, cheeks, machined alloy, lip, fasteners, press-on cap."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from extract import *
b.ops.wm.read_factory_settings(use_empty=True)
D={'Blackwall':30,'Snow shoulder':31,'Emboss':32,'Side ring':33,'Tread':34,'Barrel':40,'Silver':41,'Forged':42,'Diamond':43,'Bolts':44,'Titanium':45,'Hub logo':46,'Pit':47,'Cap':48,'Tyre bead':49,'Hot mark':50,'Inside':51}
M={key:mat(key,.1) for key in D}
BAND,ALLOY,LUG,CAP=[],[],[],[]
def surf(pts,fs,m,dest,smooth=True,bevel=0,seg=2):
 o=mesh(m,[(x*.001,y*.001,z*.001) for x,y,z in pts],fs,M[m],smooth)
 if bevel>0:
  mod=o.modifiers.new('Turned edge','BEVEL');mod.width=bevel*.001;mod.segments=seg;mod.harden_normals=True
  mod.limit_method='ANGLE';mod.angle_limit=.34
  if not smooth:mod.affect='EDGES'
  normal=o.modifiers.new('Machining','WEIGHTED_NORMAL');normal.keep_sharp=True
 dest.append(o);return o
def lathe(profile,material,dest,sign=1,n=224,cx=0,cz=0,offset=0,smooth=True):
 vs=[];faces=[]
 for a,r in profile:
  for i in range(n):
   t=i*2*pi/n+offset;vs.append((r*sin(t)+cx,-sign*a,r*cos(t)+cz))
 for j in range(len(profile)-1):
  for i in range(n):
   k=j*n+i;l=j*n+(i+1)%n;face=(k,k+n,l+n,l)
   faces.append(face if sign>0 else face[::-1])
 return surf(vs,faces,material,dest,smooth)
def radius_section(a,r,w=.33,h=.46):
 return [(a+h*cos(t*pi/5),r+w*sin(t*pi/5)) for t in range(10,-1,-1)]
def wording(txt,centre,r,mm,span,sign,m='Emboss',font='Akrobat-Black.otf',depth=.48):
 d=b.data.curves.new(txt,'FONT');d.body=txt;d.align_x='CENTER';d.align_y='CENTER';d.resolution_u=4;d.space_character=1.075
 d.font=b.data.fonts.load(str(Path.home()/'Library/Fonts'/font));d.extrude=.00042;d.bevel_depth=.0016;d.bevel_resolution=1
 o=b.data.objects.new(txt,d);b.context.scene.collection.objects.link(o);o.data.materials.append(M[m])
 b.context.view_layer.objects.active=o;o.select_set(True);b.ops.object.convert(target='MESH');b.context.view_layer.update()
 points=[V(p) for p in o.bound_box];orig=sum(points,V((0.,0.,0.)))/8
 sx,sy,sz=o.dimensions
 for v in o.data.vertices:
  h=(v.co.y-orig.y)*mm/sy;w=(v.co.x-orig.x)*sign/sx;z=(v.co.z-orig.z)/sz
  t=radians(centre+w*span);rad=r+h;ax=102.5-((rad-258.)/18.)**2*.88+z*(depth+.72)+.09
  v.co=(sin(t)*rad*.001,-sign*ax*.001,cos(t)*rad*.001)
 o.select_set(False);BAND.append(o)
for side in [1,-1]:
 prof=[(0,309),(18,308.98),(33,308.7),(53,307.92),(67,306.6),(78,304.3),(85,301.6),(89,298.88),(92,295.65),(94.25,292.4),(96.35,289.42),(97.48,286.6),(98.6,282.9),(99.12,280.6),(99.85,278.4),(100.16,276.6),(100.82,274.1),(101.45,271.6),(101.95,267.34),(102.33,263),(102.5,258),(102.4,253.33),(102.08,248.7),(101.44,242.2),(100.28,236.3),(99.24,231.3),(98.3,228.8),(96.6,225),(94.23,221.83),(91.26,218.83),(89.58,215),(89.43,211.1),(89.37,206.5),(88.78,204.75),(86.75,203.4),(82,202.9),(75,202.73),(72.89,203.7),(72.5,207.),(73.8,214.32),(76.,221.),(84.,239.),(88.,263.),(87.,278.),(82.,288.),(76.,291.),(65.,294.),(42.,296.),(19.,296.7),(0.,297.)]
 lathe(prof,'Blackwall',BAND,side,n=264)
 for a,r,w,h in [(101.11,240.4,.31,.72),(101.5,242.79,.33,.52),(101.6,272.1,.54,.55),(101.2,274.2,.22,.68),(99.5,279.4,.37,.39),(98.89,281.1,.22,.41),(98.05,228.5,.43,.67),(94.15,221.8,.78,.85),(96,224.,.47,.55)]:
  lathe(radius_section(a,r,w,h),'Side ring',BAND,side,n=208)
 wording('205/55 R16',0,258.8,19.3,56,side)
 wording('WINTER',180,258.7,18.,47,side,'Emboss','Unbounded-Bold.ttf')
 wording('RADIAL   •   TUBELESS',88,258.,7.1,32,side)
 wording('M + S',-89,258.,12.1,22,side)
 wording('91 H',45,258.,10.8,14,side)
 wording('SNOW  /  ICE',-47,258.,8.,21,side)
 wording('DIRECTION',-131,258.,7.2,23,side)
 wording('16',134,258.,10.,8,side)
 vs=[];fs=[]
 for i in range(432):
  a=2*pi*i/432;start=len(vs)
  for r,ax in [(283.6,98.95),(287.8,97.46),(292.8,94.63)]:
   for k in [-1,0,1]:
    t=a+k*.00165+.0022*(r-283.6)
    vs.append((r*sin(t),-side*(ax+(0 if k else .48)),r*cos(t)))
  for j in range(2):
   for k in range(2):
    z=start+j*3+k;f=(z,z+3,z+4,z+1);fs.append(f if side>0 else f[::-1])
 surf(vs,fs,'Side ring',BAND)
# Forged barrel and diamond-cut rim edges, profile ordered from back to front.
lathe([(-97,199),(-97.5,204),(-97.,207.7),(-95.,210.5),(-91.,212.2),(-86.,212.4),(-83.5,208.),(-83.5,204.),(-81.,202.),(-68.,201.3),(-55.,198.),(-33.,197.6),(12.,196.9),(23.,187.9),(46.,187.4),(53.,193.6),(61.,199.),(82.,202.2),(86.8,205.1),(87.8,210.2),(89.,212.1),(91.,212.3),(92.,210.),(92.3,205.),(89.,202.),(86.,199.2),(84.4,197.3),(80.,195.2),(64.,193.),(54.,185.8),(49.,180.3),(22.,180.5),(8.,189.9),(-72.,193.3),(-93.,196.),(-97.,199.)],'Barrel',ALLOY)
lathe([(87.,209.),(87.,213.),(89.,214.6),(92.4,214.2),(94.25,212.),(94.53,206.7),(93.,204.38),(89.,202.3),(86.,203.2),(87.,209.)],'Silver',ALLOY,n=300)
for a,r in [(94.33,208.2),(94.17,210.7),(89.84,199.4),(-95.,210.3)]:lathe(radius_section(a,r,.6,.39),'Diamond',ALLOY)
lathe([(38.,36.),(37.,62.),(44.,70.),(51.,76.3),(59.,77.4),(65.,72.4),(69.,63.65),(69.45,47.8),(73.,41.04),(74.,37.),(74.,34.4),(71.,32.3),(44.,32.34),(38.,36.)],'Forged',ALLOY,n=172)
lathe([(69.75,36.),(74.33,37.1),(74.89,36.54),(74.58,35.4),(71.,34.),(69.75,36.)],'Diamond',ALLOY,n=144)
# The split spokes are curved in depth, with a separate milled face.
def arm(angle,bank,top):
 if bank==0:
  rows=[(58.,0.,16.96,66.),(70.,-.55,17.1,69.8),(88.,-1.3,15.4,74.6),(96.,-1.45,15.1,76.88),(102.,-1.72,14.,78.32)]
 else:
  rows=[(89.,-1.26+bank*4.8,9.6,74.1),(102.,-1.72+bank*5.50,9.6,78.32),(121.,-1.35+bank*7.63,9.4,82.36),(155.,-2.10+bank*10.3,8.19,88.83),(182.,-2.48+bank*12.48,7.93,91.86),(194.,-2.5+bank*13.10,8.21,92.36),(206.,-2.5+bank*13.31,13.7,92.62)]
 pts=[];fs=[]
 for ri,(r,a,w,ax) in enumerate(rows):
  w*=1.26 if bank==0 else (1.08+.52*smooth((r-85.)/75.))
  if top:
   w*=.625
   if bank and ri==0:w*=.45
   if bank==0 and ri==len(rows)-1:w*=1.
   if bank: ax-=.11
   if bank==0:ax+=.345
   depths=[(w,ax+.7),(-w,ax+.7),(-w-.27,ax-.08),(w+.27,ax-.08)]
  else:depths=[(w*.86,ax),(-w*.86,ax),(-w,ax-4.63),(-w*.96,ax-21.),(-w*.66,ax-25.),(w*.66,ax-25.),(w*.96,ax-21.),(w,ax-4.63)]
  k=len(depths);t=radians(angle+a)
  for d,y in depths:pts.append((sin(t)*r+cos(t)*d,-y,cos(t)*r-sin(t)*d))
  if ri:
   for j in range(k):
    i=(ri-1)*k+j;h=(ri-1)*k+(j+1)%k;fs.append((i,h,h+k,i+k))
 fs.extend([tuple(range(k))[::-1],tuple(range(len(pts)-k,len(pts)))])
 surf(pts,[tuple(reversed(f)) for f in fs],'Diamond' if top else 'Forged',ALLOY,False,.26 if top else 1.2,3)
for i in range(5):
 a=i*72.
 for bank in (0,-1,1):
  for top in (False,True):arm(a,bank,top)
 tx=radians(a+36.);x,z=56*sin(tx),56*cos(tx)
 lathe([(60,9),(68,13.5),(69.8,13.55),(70.,12.5),(70.,8.5),(69.,8.1),(60.,9.)],'Pit',ALLOY,n=60,cx=x,cz=z)
 lathe([(69.3,12),(70.03,12.78),(70.7,12.12),(70.24,11.35),(69.3,12)],'Titanium',ALLOY,n=60,cx=x,cz=z)
 lathe([(41,0),(41,6.24),(65,6.24),(69.5,8.71),(71.,10.12),(72.22,10.12),(73.57,8.4),(74.13,.003)],'Bolts',LUG,n=44,cx=x,cz=z)
 lathe([(71.82,9.9),(73.,10.),(82.6,9.95),(83.2,8.5),(83.33,5.87),(82.7,5.33),(82.9,.02)],'Titanium',LUG,n=6,cx=x,cz=z,offset=tx+.16,smooth=False)
 for kk in range(7):
  lathe(radius_section(44+kk*2.4,6.33,.49,.7),'Titanium',LUG,n=16,cx=x,cz=z)
# Valve and cap
x,z=191.*sin(.60),191.*cos(.60)
lathe([(77,0),(77,5.5),(80,5.5),(83,3.25),(91,3.25),(91,3.8),(98.8,3.8),(99.6,3.3),(100,.012)],'Pit',ALLOY,n=28,cx=x,cz=z)
lathe([(63.,.04),(63.,32.),(70.5,33.66),(73.,35.7),(75.5,34.92),(76.2,33.16),(76.5,32.),(77.,.001)],'Cap',CAP,n=144)
lathe([(76.11,32.77),(76.8,33.03),(77.55,32.65),(77.58,31.82),(76.4,30.87),(76.11,32.77)],'Diamond',CAP,n=144)
# Three rising slashes. Repeated on the motion graphic.
for i in (-1,0,1):
 ax=77.8
 q=9*i
 vs=[(-9+q,-ax,-11.),(-3+q,-ax,-11.),(9+q,-ax,11.),(3+q,-ax,11.)]
 surf(vs,[(0,1,2,3)],'Hub logo',CAP,False)
b.context.view_layer.update()
for name,objs in [('side',BAND),('alloy',ALLOY),('bolts',LUG),('cap',CAP)]:
 extract('assets/'+name+'.bin',objs,D)
