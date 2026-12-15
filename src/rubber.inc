float3 loft(float3 p,float3 dir,float rough,Style s){
 float3 r=normalize(spin(dir,s.a.z*.42)+float3(p.xy*.56,(p.z-.35)*.43));
 float u=atan2(r.x,abs(r.y)),e=asin(clamp(r.z,-1.f,1.f)),side=r.y<0?1.:-1.;
 float3 cobalt=float3(.122,.371,.739),cyan=float3(.44,.79,.99);
 float3 v=float3(.008,.014,.032)+smoothstep(.14,.73,r.z)*float3(.34,.50,.75);
 v+=float3(.67,.77,.91)*(.16+.42*(1.-smoothstep(-.9,-.18,r.z)));
 float2 uv=float2(u*side,e);
 float bank=ribbon(uv-float2(-.61,.44),float2(.41+rough,.79),.27+rough,.34);
 float pillar=ribbon(uv-float2(.82,.2),float2(.11+rough,1.2),.22+rough,-.35);
 float horizon=ribbon(uv-float2(.10,-.176),float2(1.11,.054+rough),.35+rough,.083);
 float rim=ribbon(uv-float2(.32,.79),float2(1.4,.089+rough),.24+rough,.21);
 float zenith=ribbon(r.xy-float2(-.19,.1),float2(1.27,.20+rough),.58,.11)*smoothstep(.46,.72,r.z);
 float scythe=ribbon(uv-float2(-1.26,-.20),float2(.095+rough,.63),.34+rough,.086);
 v+=(float3(1.0,.996,.973)*(3.9*bank+4.8*zenith+1.76*horizon+4.2*rim)+cyan*3.8*pillar+cobalt*4.*scythe)*s.b.x/(1.+3.9*rough);
 v+=s.b.y*cobalt*(smoothstep(.68,1.,r.x)*1.65+smoothstep(.68,1.,r.y)*.97);
 return v;
}
float3 winter(Texel h,float3 rd,Style s,float3 ref){
 uint m=h.mid;float3 p=h.local,n=h.n;
 float fc=saturate(dot(-rd,n));float fr=pow5(1.-fc);
 float3 wash=normalize(float3(-.742,-.46,.863));
 float3 rim=normalize(float3(.73,.3,.746));
 float3 source=normalize(float3(-.05,-.8,.923));
 float3 color=0.;float3 ice=float3(.32,.67,.981),white=float3(.81,.934,1.);
 float k=saturate(dot(n,spin(wash,s.a.z*.37)));
 float edge=pow(saturate(dot(n,rim)),2.8);
 float ht=saturate(n.z*.5+.5);float ao=smoothstep(.02,.96,h.ao);
 float fine=hash21(p.xz*4506.+p.y*float2(1932.,3183.));
 float3 illum=s.b.x*(.046+1.26*k+.18*ht)*white+s.b.y*edge*float3(.26,.6,1.)+.097*float3(.248,.37,.68);
 float3 spec=loft(h.p,reflect(rd,n),.30,s);
 if(m<40||m==49||m==51){
  float fres=.008+.036*fr;
  float3 broad=normalize(spin(source,s.a.z));
  float3 streak=normalize(float3(.6,.10,.52));
  float3 albedo=float3(.012,.014,.016);
  float rad=length(p.xz);
  float polish=m==32?1.76:m==33?1.49:m==34?1.21:1.;
  float d=pow(saturate(dot(n,normalize(broad-rd))),24.);
  float r=pow(saturate(dot(n,normalize(streak-rd))),16.);
  float moire=sin((rad-.258)*14350.)*.03;
  float3 mineral=m==32?float3(.05,.051,.053):float3(.016,.018,.022);
  color=(mineral*illum+spec*fres+d*.073*white*s.b.x+.11*r*ice*s.b.y+fr*.071*ice)*polish;
  float attenuation=.21+.79*pow(h.ao,1.18);
  if(m==34){
   attenuation*=.18+.82*smoothstep(.299,.316,rad+.00038+sq(p.y*10.)*.008);
   float2 surface=float2(atan2(p.z,p.x)*.317,p.y);
   float mottle=noise(surface*962.+p.z*43.);
   float grain=noise(surface*3897.)*.32+fine*.68;
   color*=.673+.265*mottle+.31*grain;
   color+=smoothstep(.936,.987,grain)*(.034+.032*k)*white;
  }else if(m==30||m==33){
   float rib=sin(atan2(p.z,p.x)*778.+rad*35.);
   float band=smoothstep(.242,.245,rad)*(1.-smoothstep(.271,.274,rad));
   color*=.888+.154*fine+moire+.067*band*rib;
  }
  color*=attenuation;
  if(m==32)color+=(.069+.091*s.c.w)*white;
  if(m==35)color*=.64;
  if(m==33)color+=float3(.006,.009,.013);
  if(m==51)color*=.35;
 }else if(m==40||m==42||m==47||m==48){
  color=(m==48?.014:(m==47?.006:.033))*illum;
  color+=(m==47?.009:m==40?.043:m==48?.042:.088)*mix(ref,spec,.35)+fr*.32*ref;
  color*=.24+.76*ao;
  if(m==48&&p.y<-.0758){
   float rad=length(p.xz);
   float ph=atan2(p.x,p.z);
   float da=fract(ph*3./PI+.5)-.5;
   float2 q=rot(p.xz,ph-da*PI/3.);
   float stem=(1.-S(.00051,.00082,abs(q.x)))*(1.-S(.0174,.0182,q.y));
   float branch=TA(q.y-.0098-.625*abs(q.x),.00043,.00088)*(1.-S(.0051,.00586,abs(q.x)));
   float twig=TA(q.y-.0054-.625*abs(q.x),.00038,.00074)*(1.-S(.0035,.0042,abs(q.x)));
   float hex1=TA(q.y-.0211,.00018,.00039);
   float snow=sat(stem+branch+twig+hex1);
   color=mix(color,(.361*mist+.346*ref+.48*ice*s.c.z),snow);
  }
 }else if(m==46||m==50){
  color=float3(.68,.97,.016)*(.64+.55*k)+ref*.009;
 }else{
  float rad=length(p.xz);float brush=(.923+.074*cos(rad*13520.)+.075*fine);
  float val=m==45?.43:m==44?.21:m==41?.52:.449;
  float a=atan2(p.z,p.x);
  float ring=noise(float2(rad*5068.,a*27.));
  float scuff=1.-.108*smoothstep(.73,.93,ring);
  color=(.171*illum+mix(ref,spec,m==43?.153:.09)*.88+float3(.019,.024,.039))*val*brush*(.25+.75*h.ao)*scuff;
 }
 float band=abs(dot(h.p,s.d.xyz)-s.c.x);
 float beam=exp(-band*322.)+.33*exp(-band*43.);
 color+=s.c.y*beam*float3(.32,.77,1.);
 if(s.a.x==11.&&m>=40&&m<48){
  float crystal=1.-smoothstep(s.c.z-.116,s.c.z+.0,length(h.local.xz)*4.2);
  color=mix(color,float3(.116,.291,.493)*.57+.495*ref+glacier*.21*edge,1.-crystal);
 }
 if((s.a.x==16.||s.a.x==19.)&&m==34){
  // Backscatter follows the indentations of the mould. Local coordinates stay locked to each block.
  float x=h.p.x,z=h.p.z;
  float fres=1.-sat(dot(-rd,n));
  float3 edgeDir=normalize(float3(-.66,.85,.479));
  float l=sat(dot(n,edgeDir));
  float3 shine=normalize(float3(-.64,-.63,.12)-rd);
  float peak=pow(sat(dot(n,shine)),19.);
  color+=float3(.24,.44,.69)*(.079*l+.034*peak)+.031*pow(fres,1.8);
  float2 chipUV=p.xy*float2(1021.,463.)+float2(4.32,1.625)*float(h.id%396);
  float sc=fb(chipUV*.187);
  float packed=sat(.57*sc+.251*noise(chipUV)+.22*noise(3.1*chipUV)+.17*(1.-h.ao));
  float stuck=S(.655,.77,packed)*(.65+.35*noise(chipUV*4.1));
  float powder=S(.67,.724,packed+.039*(1.-h.ao))*S(.41,.64,noise(chipUV*5.3));
  float cover=s.a.x==19.?1.:.287*S(.36,.92,s.c.z);
  float amount=cover*S(.0,.109,-x)*(1.-S(.164,.38,z));
  float3 crust=mist*(.166+.31*l+.131*k+.22*noise(chipUV*2.88));
  color=mix(color,crust,(stuck+.37*powder)*amount);
 }
 if(s.a.x==13.&&m==34){
  float snow=fb(p.xz*1450.+p.y*334.);
  float rimIce=S(.72,.866,snow)*(1.-S(.5,.94,h.ao))+.13*S(.674,.949,snow);
  color+=rimIce*pearl;
 }
 return color;
}
float3 shade(Scene scene,const device Vertex *geo,Params prm,Style s,Tracer tr,float3 eye,float3 dir,Hit hit,texture2d<half> hall){
 Texel h=sampleTriangle(hit,eye,dir,geo,prm);
 float3 r=reflect(dir,h.n);
 float3 ref=loft(h.p,r,.021,s);
 if(h.mid>=40&&h.mid!=49&&h.mid!=51){
  float3 world=roomLight(h.p,spin(r,.034*s.a.z),1.85,s,hall);
  ref=mix(ref,world*float3(.79,.91,1.04)*s.b.x,.47);
  float3 ro=h.p+h.n*.000034;
  auto h2=tr.intersect(ray(ro,r,.000047,1.48),scene);
  if(h2.type!=intersection_type::none){
   Texel other=sampleTriangle(h2,ro,r,geo,prm);
   float3 rv=loft(other.p,reflect(r,other.n),.158,s);
   if(other.mid<60)ref=mix(ref,winter(other,r,s,rv),.902);else ref+=glacier*.34;
  }
 }
 float3 c=winter(h,dir,s,ref);
 return c;
}
