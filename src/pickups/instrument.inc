#define INSTRUMENT
constant float3 pewter(.51,.636,.75);
constant float3 enamel(1.,.843,.608);
float3 toolLight(float3 r,float3 pos,float blur,Style s,HDR hall){
 float3 a=normalize(r+pos*float3(.23,.15,.32));
 float3 c=roomLight(pos,r,1.92+19.*blur,s,hall)*.19;
 float2 uv=float2(atan2(a.x,-a.y),asin(a.z));
 float x=s.a.z;
 float key=ribbon(uv-float2(.41*x-.16,.427),float2(.25+blur,1.63),.6,-.428);
 float key2=ribbon(uv-float2(1.34+.23*x,-.42),float2(.21+blur,1.36),.3,.63);
 float hair=ribbon(uv-float2(-.948+.36*x,.216),float2(.046+blur,1.596),.57,-.37);
 float hair2=ribbon(uv-float2(.76-.21*x,0.),float2(.027+blur,1.6),.65,.61);
 float rim=ribbon(a.xy-float2(-.261,.15),float2(.93,.084+blur),.87,-.52)*smoothstep(.19,.7,abs(a.z));
 float screen=pow(saturate(-a.y+.11),4.);
 float3 lights=moonA*(1.6*key+2.4*rim)+pewter*5.3*hair+mix(fireA,torchA,.5)*(4.9*key2+5.11*hair2);
 lights+=fireA*.62*sq(1.-screen)*(.5+.5*cos(6.*uv.y+.67));
 return (c+lights/(1.+3.4*blur))*(.17+.85*s.b.x);
}
float3 details(Texel h,float3 dir,Style s,Map marks,HDR hall){
 float3 p=h.local;float3 n=h.n;
 float3 r=reflect(dir,n);
 float3 loc=h.p;
 if(s.a.x==24.&&h.which>=69&&h.which<=71){
  float3 rx=float3(.23205,-.97272,0.);
  float3 ry=float3(.96913,.23119,-.0858);
  float3 obj=float3(dot(r,rx),dot(r,ry),dot(r,cross(rx,ry)));
  r=normalize(mix(r,obj,s.d.z));
  loc=mix(loc,.0*loc,s.d.z);
 }
 bool entrance=s.a.x==7.&&h.which==69&&h.id==0;
 if(entrance){
  // Evaluate the foreground lens in its own lighting space. The odometer
  // keeps its original lighting, focus and shutter speed behind the glass.
  loc.xz=rot(p.xz,-s.d.y);loc.y=p.y;
  n.xz=rot(h.localN.xz,-s.d.y);n.y=h.localN.y;
  dir=normalize(loc+float3(0.,s.e.z*66./36.,0.));
  if(dot(n,dir)>.0)n=-n;
  r=reflect(dir,n);
  s.a.z=-1.90-.932*s.f.x;
  s.a.w=.42;
  s.b.x=.616;
  s.c.z=.40;
  s.e.y=.25;
 }
 float3 re=toolLight(r,loc,.086,s,hall);
 float3 spec=toolLight(r,loc,.015,s,hall);
 float dotV=saturate(-dot(dir,n));float fr=pow5(1.-dotV);
 float a=atan2(p.x,p.z);float d=length(p.xz);
 float3 steel=mix(float3(.572,.608,.628),float3(1.,.571,.233),s.c.z*.52);
 float3 g=mix(float3(.008,.014,.022),float3(.002,.0025,.0035),.64);
 float3 gold=float3(1.,.338,.081);
 float rad=atan2(p.z,-p.y);
 float grain=hash21((p.xy+p.zz*float2(.212,1.413))*3301.);
 float cut=hash21(float2(floor(d*194006.),floor(5.07*a)));
 float ring=.064*cos(d*94722.)+.127*(cut-.42);
 float3 base=(re*.051+g)*(.854+ring+.33*grain)+.018*fr*spec;
 float3 col=base;
 uint m=h.mid;
 if(m==60||m==82){
  float cell=rad*1.59154943;
  float f=fract(cell+.5)-.5;
  int id=int(floor(cell+.5)+10.)%10;
  float2 uv=float2((id%5+.5)*512.,(id/5+.5)*640.)+float2(510.*p.x/.17,-f*640.);
  float glyph=tag(marks,uv,s.e.y);
  if(m==82){
   float u=s.d.z;
   float2 ax=p.xz/float2(mix(.0521,.074,u),mix(.068,.074,u));
   float h=mix(2.48,2.,u);
   float rad=pow(pow(abs(ax.x),h)+pow(abs(ax.y),h),1./h);
   float ring=1.-S(mix(.331,.05,u)-.012,mix(.331,.05,u)+.012,abs(rad-1.+.16*(1.-u)));
   glyph=mix(glyph,ring,S(0.,.48,u));
  }
  float k=1.-smoothstep(.074,.085,abs(p.x));
  float h1=smoothstep(.008,.105,.109-abs(h.p.z));
  float3 black=.0037*pewter+.016*re+.004*spec;
  float tick=TA(abs(p.x)-.074,.0009,.0016)*TA(sawline(f*5.),.021,.041);
  col=black*(.761+.496*grain)+tick*pewter*.392;
  float3 ink=mix(enamel,moonA,.33)*(.58+.17*k+.25*s.b.x)*(.88+.19*grain);
  float3 digits=ink*(.73+.65*h1)*(.95+.05*noise(p.xz*641.));
  col=mix(col,digits,.994*glyph);
  col*=.165+.83*h1;
  col+=fireA*.118*gauss((abs(h.p.z)-.091)*51.);
  col*=.511+.489*k;
 }else if(m==61||m==71){
  col=(.0092*re+g)*(.742+.598*grain)+.014*fr*spec;
  if(m==71){
   float2 uv=float2(p.x*2810.+1916.,1880.-(p.z+.144)*3650.);
   float glyph=tag(marks,uv,s.e.y+1.27);
   col+=enamel*glyph*.53;
  }
 }else if(m==62)col=base*(.63+.436*grain);
 else if(m==63)col=steel*(.18*re+.341*spec+.031)*(.91+ring+.196*grain);
 else if(m==64)col=steel*(.105*re+.069*spec+.016)*(.786+.42*grain);
 else if(m==65)col=.00135*pewter+.0021*re;
 else if(m==66)col=gold*(.375*re+.4*spec+.099)*(.86+.32*grain);
 else if(m==67)col=mix(gold,enamel,.48)*(.72+s.a.w*.84)+.062*spec;
 else if(m==68){
  float glyph=tag(marks,float2(fract(a/6.2831853+.25)*4096.,1286.+(.0692-d)*26046.),s.e.y);
  col=base*.51+glyph*(enamel*(.41+.184*grain)+re*.055);
 }else if(m==69||m==73){
  if(s.a.x==9.&&length(h.p.xz)>.064)return float3(.0011,.00168,.00199);

  float brush=hash21(float2(floor(p.x*61.),floor(17021.*p.z)));
  float shadow=smoothstep(.0019,.015,p.z+.16*p.x+p.x*p.x*2.6);
  float cold=.5+.5*sin((h.id-s.d.x)*2.51327+1.23*s.a.z);
  float edge=m==73?1.:0.;
  float3 leaf=mix(pewter,enamel,.59*cold)*(.017+.037*cold+.0021*s.b.x);
  col=leaf*(.29+.73*shadow)*(.941+.21*brush)+(.01+.035*shadow)*re;
  col+=(.09*spec+.119*pewter)*edge;
 }else if(m==90){
  float knurl=.69+.31*cos(a*231.+sin(d*9221.)*.68);
  col=steel*(.077+.338*spec+.401*re)*(.79+ring+.32*grain)*knurl+.011*iceA;
 }else if(m==91){
  float f=cos(a*164.)*cos(d*6364.);
  col=iceA*(s.a.w*(d<.05?3.31:5.98)*(.93+.092*f)+.015)+spec*.161;
 }else if(m==92){
  float mask=1.-smoothstep(.019,.022,d);
  float sun=.32+.91*gauss(d*81.)+.15*gauss((d-.017)*700.);
  col=mix(iceA,moonA,.31)*mask*(s.a.w*sun*3.98+.09)+.213*re;
 }else if(m==80){if(s.a.x==9.)return float3(.0011,.00168,.00199);
  float2 uv=float2(p.x*27921.+2048.,3222.-p.z*27921.);
  float glyph=tag(marks,clamp(uv,float2(50.,2399.),float2(3900.,4083.)),s.e.y);
  int section=(p.x<-.014?0:(p.x>.014?2:1))*2+(p.z<.0?2:1);
  float inGear=step(abs(float(section)-s.d.z),.45)*smoothstep(.013,.018,abs(p.z))*step(-.042,p.x);
  col=base*.37+glyph*mix(enamel*.72,fireA*4.6,inGear)+spec*.013;
 }else if(m==87||m==88||m==89){
  float t=p.y;
  float line=TA(sawline(a*2./PI+.25),.014,.028);
  float gr=hash21(float2(floor(t*571.),floor(a*9.)));
  float power=.061+.97*S(.046,.9,s.d.z);
  col=(.016*pewter+.069*spec+.073*re)*(.32+.79*grain)*(.44+.63*gr)*power;
  col+=line*mix(iceA,torchA,S(.04,.54,p.y))*S(.03,.14,t)*.81*power;
  if(m==88)col+=moonA*1.85;
  if(m==89)col+=mix(torchA,iceA,S(.041,.7,t))*power*(.17+.78*S(-.24,.33,sin(4.*a+.611)));
 }else if(m==81){
  float bump=fb(float2(a*.08,p.y)*449.);
  float strip=sawline((a+.132)*1.27324);
  float seam=TA(strip,.004,.009);
  float stitch=TA(abs(strip-.016),.002,.004)*smoothstep(-.02,.26,cos(p.y*912.));
  col=(.021*pewter+.031*re)*(.22+1.27*bump)*(.99-.64*seam)+stitch*torchA*.214;
 }
 if(s.a.x==9.&&h.which==69){
  float light=gauss((atan2(loc.x,loc.z)-.714-.536*s.a.z)*4.77);
  col+=enamel*s.c.w*light*(.098*gauss((d-.05)*288.)+.286*gauss((d-.054)*407.));
 }
 if(entrance)col*=.832/s.a.y;
 if(s.a.x==24.&&h.which==139&&m!=92)col=mix(float3(.0011,.00168,.00199),col,s.d.y*s.d.y);
 return col;
}
float3 precision(Scene scene,Buff geo,Params prm,Style s,Tracer tr,float3 eye,float3 dir,Hit hit,Map marks,HDR hall){
 float3 c=0.;float3 through=1.;
 for(int k=0;k<3;k++){
  if(hit.type==intersection_type::none){
   float dist=(dir.z<-.0001&&eye.z>0.)?-eye.z/dir.z:9999.;
   if(dist<36.){float3 p=eye+dist*dir;c+=through*(.014*zinc+.27*backA(p,reflect(dir,Z),s,.13));}
   else c+=through*backA(eye,dir,s,.0);break;}
  Texel h=sampleTriangle(hit,eye,dir,geo,prm);
  if(h.mid==82){
   float u=s.d.z;
   float k=S(.55,.97,u);
   c+=through*(1.-k)*details(h,dir,s,marks,hall);
   if(k<.0001)break;
   through*=k;
   eye=h.p+dir*.0001;hit=tr.intersect(ray(eye,dir,.0001,24.),scene);continue;
  }
  if(h.mid==70){
   float3 p=h.local;
   float3 r=reflect(dir,h.n);
   float d=length(p.xz);
   float sweep=s.a.z*.026;
   float g=gauss((p.x+.77*p.z+sweep+.012)*84.);
   float zone=smoothstep(.001,.045,d);
   float rim=gauss((d-.046)*250.);
   float3 highlight=toolLight(r,h.p,.061,s,hall);
   float3 spectral=mix(float3(.35,.74,1.),float3(.88,.48,1.),.52+.48*sin(p.x*104.+p.z*72.));
   c+=through*(spectral*(highlight*.021+.107*rim+.029*g+.11*gauss((p.x+.77*p.z+sweep+.021)*412.)*zone*zone)+fireA*.045*pow(zone,4.))*(1.-s.e.w)*(s.a.x==24.?s.c.w:1.);
   through*=1.-(.132+.26*zone)*(1.-s.e.w)*(s.a.x==24.?s.c.w:1.);
   eye=h.p+dir*.000034;hit=tr.intersect(ray(eye,dir,.000015,36.),scene);
  }else if(h.mid>=60){c+=through*details(h,dir,s,marks,hall);break;}
  else{c+=through*shade(scene,geo,prm,s,tr,eye,dir,hit,hall);break;}
 }
 return c;
}
