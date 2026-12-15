// Cold vapour crossing the camera ray at the contact surface.
float3 driveFog(float3 eye,float3 dir,float3 c,float dst,Style s,Params prm,float2 rnd) {
 bool runoff=s.a.x==16.;
 bool impacts=s.a.x==17.;
 if(!runoff&&!impacts&&s.a.x!=18.)return c;
 float3 source=runoff?float3(-.216,.016,.12):float3(.0,.0,.124);
 float focus=dot(source-eye,dir);
 float span=runoff?1.284:.884;
 float density=0.,ice=0.;
 if(s.a.x==18.){
  float3 a=eye+dir*clamp(focus,0.,dst);
  float h=exp(-abs(a.z-.041)*19.);
  float k=fb(a.xy*6.2+float2(-.267*s.f.x,a.z*16.1));
  return mix(c,mist,.074*h*k);
 }
 for(int j=0;j<6;j++){
  float t=focus+span*((float(j)+.14+.72*rnd.x)*.33333-1.);
  if(t<.02||t>=dst)continue;
  float3 p=eye+t*dir;
  float3 point=p;
  float factor=.0;
  if(impacts){
   for(int i=0;i<4;i++){
    float age=s.e.w-(48.+1.5*float(i));if(age<.0||age>2.14)continue;
    float2 pos=float2((1.5-float(i))*.028,(float(i)-1.5)*.286);
    float2 d=(p.xy-pos)*float2(.84,1.18);
    float r=length(d);
    float band=gauss((r-.043-age*.217)/(.079+.188*age));
    float h=gauss((p.z-.033-.077*age)/(.039+.183*age));
    factor+=h*band*exp(-age*1.732)*1.61;
   }
   point.x-=.22*s.e.w;
  }else{
   float trail=-p.x;
   float z=gauss((p.z-.071-.159*trail)/(.047+.24*max(.0,trail)));
   factor=z*S(.032,.23,trail)*exp(-trail*1.23)*gauss(p.y/(.166+.29*max(trail,.0)));
   point.x+=s.f.x*1.342;point.z-=s.f.x*.315;
  }
  if(factor>.001){
   float2 np=float2(point.x*4.+point.y*2.43,point.z*9.73-point.y*5.17);
   float vapor=smoothstep(.127,.811,fb(np));
   density+=factor*(.143+1.187*vapor);
   ice+=factor*gauss((p.z-.047)*14.);
  }
 }
 float fog=saturate(1.-exp(-density*(runoff?.205:.377)));
 return mix(c,mist*(.751+.24*s.a.w),fog)+glacier*.015*ice;
}

float3 planeB(Scene scene,Buff geo,Params prm,Style s,Tracer tr,float3 eye,float3 dir,float2 rnd,float dst,HDR hall){
 float3 p=eye+dst*dir;
 float2 q=p.xy-float2(s.e.y,0);
 float fines=noise(q*164.+.51);
 float mist1=fb(q*3.73);
 float pebbles=hash21(q*782.);
 float low=fb(28.*q+fines*.141);
 float3 pigment=mix(float3(.053,.172,.299),float3(.463,.734,.937),s.a.w);
 float3 col=pigment*(.231+.492*mist1+.183*low+.345*fines+.12*pebbles);
 float ice=1.-S(.229,.714,mist1);
 float vein=abs(.44-fb(q*8.7+mist1));
 col=mix(col,col*1.16+fines*.126*glacier,(1.-S(.002,.024,vein))*(.34+.44*low));
 float2 drift=disk(rnd.y,rnd.x);
 float3 N=normalize(float3(float2(fines-.5,noise(q*527.)-.5)*(.023+.083*ice),1.));
 float3 r=reflect(dir,N);
 r=normalize(r+float3(drift*.027,drift.x*.042)*(.31+.72*ice));
 float3 other;
 float3 o=p+.00012*Z;
 Hit h2=tr.intersect(ray(o,r,.00004,2.37),scene);
 if(h2.type!=intersection_type::none){
  Texel ref=sampleTriangle(h2,o,r,geo,prm);
  if(ref.mid<60){
   float3 re=loft(ref.p,reflect(r,ref.n),.121,s);
   other=winter(ref,r,s,re);
  }else other=glacier*.461;
  other*=.527*exp(-h2.distance*.7)+.13;
 }else other=polaris(o,r,s,.331)*.87;
 float warm=smoothstep(.15,.52,-dir.z);
 col=mix(col,other,.157+.298*(1.-ice)+.426*pow5(1.+dir.z));
 float shadow=1.;
 for(int i=0;i<4;i++){
  if(float(i)>=s.e.x)break;
  uint refIndex=uint(i)*4;
  float3 center=prm[16+4*refIndex+3].xyz;
  float3 x=prm[16+4*refIndex].xyz;float3 y=prm[16+4*refIndex+1].xyz;
  float2 dist=p.xy-center.xy;
  float2 loc=float2(dot(dist,normalize(x.xy+.000001)),dot(dist,normalize(y.xy+.000001)));
  float elev=max(0.,center.z-.317);
  float d0=length(max(abs(loc)-float2(.029,.073),0.));
  float d1=length(loc*float2(.692,1.17));
  float sm=exp(-d0*24.-elev*13.);
  float a=.898*exp(-d1*d1*20.-elev*3.);
  float dirShadow=gauss((loc.x+loc.y*.47)*4.52)*gauss((loc.y-.093)*3.42)*exp(-elev*4.1);
  shadow*=(1.-.987*sm)*(1.-.922*a)*(1.-.46*dirShadow);
 }
 if(s.a.x==17.||s.a.x==18.){
  float impact=s.a.x==17.?s.e.w:54.+(s.f.x-23.14)*2.33;
  float crack=0.,blast=0.;
  for(int k=0;k<4;k++){
   float age=impact-(48.+1.5*float(k));
   if(age<0.)continue;
   float2 pos=float2((1.5-float(k))*.028,(float(k)-1.5)*.286);
   float2 off=p.xy-pos;
   float dist=length(off);
   float arc=atan2(off.y,off.x);
   float flow=age*.94+.073;
   float band=1.-S(flow-.226,flow,dist);
   float crease=sawline(arc*1.43239+sin(arc*3.+float(k))*.44+.763*dist+.29*low+.149*fines);
   float split=sawline(arc*3.8197186-.51*dist+.368*fines+.11*low);
   float knot=.587+.413*pebbles;
   float stress=(TA(crease,.004,.036)+TA(split,.004,.021)*.46)*gauss(dist*2.39);
   crack+=band*stress*(.48+.52*exp(-.75*age))*knot;
   blast+=gauss((dist-flow+.017*low)*39.)*exp(-2.16*age);
  }
  col+=glacier*(.48*crack+.0*blast)*(.25+.75*shadow);
 }

 // Strata in the lake, white trapped air and the granular drift just behind a landing.
 float pressure=noise(q*float2(5.33,33.)+float2(.76,1.47));
 float vein2=sawline(q.y*.47+q.x*.764+pressure*.006+.08*low);
 float lobe=S(.671,.939,pressure)*smoothstep(.08,.28,abs(q.y));
 float grit=(.13+.94*lobe)*(.41+.59*pebbles);
 col+=mist*(.174*TA(vein2,.001,.0033)+.075*TA(vein2,.003,.015))*grit;
 col=mix(col,glacier*(.489+.411*low),(.01+grit*.161)*S(.23,.77,mist1));
 if(s.a.x==16.){
  float tail=s.e.w;
  float spindrift=S(.681,.83,fb(float2(q.x*3.29,q.y*17.1)+17.4)+.22*noise(q*97.));
  float streaks=S(.6,.97,low)*.47;
  float factor=S(1.16,1.991,tail)*.91+.06+.15*streaks;
  col=mix(col,pearl*(.43+.36*pebbles+.14*fines),sat(factor*spindrift));
  float2 dz=p.xy-float2(-.02,-.098);
  shadow*=1.-.66*exp(-abs(p.x)*9.-abs(p.y)*11.);
 }else if(s.a.x>=17.&&s.a.x<=18.){
  float contact=0.;
  for(int i=0;i<4;i++){
   float age=s.e.w-(48.+1.5*float(i));
   float2 d=p.xy-float2((1.5-float(i))*.035,(float(i)-1.5)*.27);
   float2 drift=d*float2(.756,1.236);
   float imprint=gauss(length(drift)*5.33)*S(-.001,.183,age);
   contact+=imprint;
  }
  float ridge=S(.533,.83,mist1*.42+.2*low+.38*noise(q*19.));
  float powder=contact*ridge*(.186+.39*fines+.42*pebbles);
  col=mix(col,pearl*(.62+.38*low),sat(powder)*.91);
 }
 float3 glow=glacier*(.025+.032*pow(pebbles,4.));
 col=col*(.943*shadow+.023)+glow*(.41+.59*shadow)*(.16+.87*s.a.w);
 float fade=S(1.22,8.41,dst);
 return mix(col,polaris(eye,dir,s,.04),fade*shadow);
}
float4 castView(Scene scene,Buff geo,Params prm,Style s,HDR hall,Map marks,float3 eye,float3 dir,float2 uv,float2 rnd){
 Tracer tr;tr.assume_geometry_type(geometry_type::triangle);tr.force_opacity(forced_opacity::opaque);
 float dst=dir.z<-.0001&&eye.z>0.&&s.b.z>.01?-eye.z/dir.z:1.e5;
 if(s.a.x==19. && dir.z<-.035 && dst<1.87)dst=sheet(eye,dir,s,marks);
 Hit hit=tr.intersect(ray(eye,dir,.000017f,min(dst,24.f)),scene);
 float3 c=0;
 if(hit.type==intersection_type::none){
  if(s.a.x==19.&&dst<1.9)c=snowPrint(eye,dir,s,dst,marks,rnd);
  else if(dst<8.41)c=planeB(scene,geo,prm,s,tr,eye,dir,rnd,dst,hall);
  else c=polaris(eye,dir,s);
 }else{
  Texel h=sampleTriangle(hit,eye,dir,geo,prm);
  if(h.mid>=67)c=chip(h,dir,s);
  else if(h.mid>=60)c=crystal(scene,geo,prm,s,tr,hit,eye,dir,hall);
  else c=shade(scene,geo,prm,s,tr,eye,dir,hit,hall);
  c+=mist*.0097*s.a.w*hit.distance;
 }
 float lenRay=(hit.type==intersection_type::none?dst:hit.distance);
 if(s.a.x>=16.&&s.a.x<=18.)c=driveFog(eye,dir,c,lenRay,s,prm,rnd);
 return ck(c);
}
