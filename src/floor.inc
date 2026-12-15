float3 drops(Scene scene,Buff geo,Params prm,Style s,Tracer tr,float3 eye,float3 dir,Hit hit,HDR hall){
 Texel h=sampleTriangle(hit,eye,dir,geo,prm);
 float3 r=reflect(dir,h.n);float3 ref=refract(dir,h.n,1./1.334);
 float k=pow5(1.-saturate(-dot(h.n,dir)));
 float3 raw=softbox(h.p,r,.013,s,hall);
 float3 q=h.p+ref*.000082;
 Hit below=tr.intersect(ray(q,ref,.000048,.021),scene);
 float3 inner=float3(.005,.002,.001);
 if(below.type!=intersection_type::none){
  Texel base=sampleTriangle(below,q,ref,geo,prm);
  float3 sample=softbox(base.p,reflect(ref,base.n),.083,s,hall);
  inner=response(base,ref,s,sample,sample);
 }
 float lit=pow(saturate(dot(r,normalize(float3(-1.,.494,.23)))),52.);
 float rim=pow(saturate(dot(r,normalize(float3(.124,-1.,.47)))),39.);
 float wet=smoothstep(.029,.193,h.ao);
 float3 color=inner*(.496-.28*k+.331*wet)+raw*(.042+.54*k);
 float flash=pow(saturate(dot(r,normalize(float3(-.75,.63,.055)))),101.);
 color+=2.3*(lit*torchA*.72+rim*iceA*.44+1.36*flash*moonA)*(.27+s.b.x);
 color+=.519*fireA*smoothstep(.42,.69,-h.n.x)*gauss((h.ao-.213)*6.21);
 return color*(.49+.51*wet);
}

float4 castView(Scene scene,Buff geo,Params prm,Style s,HDR hall,Map marks,float3 eye,float3 dir,float2 uv,float2 rand){
 Tracer tr;tr.assume_geometry_type(geometry_type::triangle);tr.force_opacity(forced_opacity::opaque);
 float gdist=(dir.z<-.0001&&eye.z>0.&&s.b.z>.01)?-eye.z/dir.z:1.e5;
 float rayLimit=s.a.x==8.&&gdist>28.?1712.f:min(gdist,66.f);
 Hit hit=tr.intersect(ray(eye,dir,.000087f,rayLimit),scene);
 float3 c=0.;
 if(hit.type!=intersection_type::none){
#ifdef INSTRUMENT
  uint k=uint(prm[16+4*hit.instance_id].w+.5);
  if(k==145){
   Texel top=sampleTriangle(hit,eye,dir,geo,prm);
   float3 land=hills(top,dir,s);
   if(gdist<40.)land=mix(float3(.031,.028,.025),land,S(28.,40.,gdist));
   return ck(land);
  }
  if(k==76)return ck(mix(fireA,torchA,hash21(float2(hit.instance_id,78)))*8.6);
  if(k==75)return ck(drops(scene,geo,prm,s,tr,eye,dir,hit,hall));
  if(s.a.x==24.&&k==138){
   Texel glass=sampleTriangle(hit,eye,dir,geo,prm);
   if(glass.mid==10){
    float3 r=reflect(dir,glass.n);
    float3 env=softbox(glass.p,r,.031,s,hall);
    float surface=(.031+.223*pow5(1.-sat(dot(-dir,glass.n))))*s.c.w;
    float3 glint=mix(env,roomLight(glass.p,r,1.1,s,hall),.35)*surface;
    float3 q=glass.p+dir*.00008;
    Hit insert=tr.intersect(ray(q,dir,.00004,2.),scene);
    return ck(precision(scene,geo,prm,s,tr,q,dir,insert,marks,hall)*(1.-surface)+glint);
   }
  }
  if(k>=67&&k<140&&k!=138)return ck(precision(scene,geo,prm,s,tr,eye,dir,hit,marks,hall));
#endif
  c=shade(scene,geo,prm,s,tr,eye,dir,hit,hall);
  float3 p=eye+dir*hit.distance;
  float head=(s.a.w-.1)*gauss(17.*(abs(p.y)-.62))*gauss(19.*(p.z-.69))*S(1.59,1.83,-p.x);
  c+=iceA*.031*max(.0,head)*S(.21,.66,dir.x);
  c+=zinc*(.00041+.0024*s.b.y)*min(10.,hit.distance);
 }else if(gdist<42.){
  float3 p=eye+dir*gdist;float2 xy=p.xy-float2(s.d.x,0.);
  float2 edge=max(abs(p.xy)-float2(1.63,.722),0.);
  float contact=exp(-length(edge)*5.194);
  float occ=exp(-.65*(sq(p.x*.58)+sq(p.y*.93)));
  float t1=length((abs(p.xy-float2(-.097,0.))-float2(1.336,.767))*float2(4.,6.));
  float light=(1.-.94*occ)*(1.-.94*contact)*(1.-.995*exp(-t1*2.6));
  light=mix(light,1.,.86*s.c.w);
  float occlusion=1.;
  float shade1=1.;
  float tyre=length((abs(p.xy-float2(-.097,0.))-float2(1.336,.752))*float2(5.941,5.31));
  float2 rnd=disk(rand.x,rand.y);
  if(length(p.xy)<3.51){
   float3 aoDir=normalize(float3(rnd*.764,1.));
   Hit near=tr.intersect(ray(p+.00034*Z,aoDir,.0001,.892),scene);
   if(near.type!=intersection_type::none)occlusion=.073+.927*S(0.,.846,near.distance);
   occlusion*=1.-.93*exp(-1.081*sq(tyre));
  }
  if(s.a.x==8.){
   float3 litSun=normalize(float3(sp(s.d.z)*cos(.151)+.061*rnd,sin(.151)+.037*rnd.x));
   Hit hSun=tr.intersect(ray(p+.00053*Z,litSun,.0001,13.4),scene);
   if(hSun.type!=intersection_type::none)shade1=.21;
  }
  light*=occlusion*mix(.681,1.,shade1);
  float rain=fb(xy*1.77+7.46);
  float rough=1.-.84*smoothstep(.29,.72,rain);
  float wet=0.;
  if(s.a.x==8.||s.a.x==26.){
   float2 uv1=rot(xy,.722);
   float pools=fb(uv1*float2(.711,2.31)+.83*noise(xy*6.2));
   wet=S(.292,.761,pools);
   rough=rough*(s.a.x==8.?.619:.811)+.159*(1.-wet);
  }
  float grain=hash21(1650.*xy);
  float dirt=fb(xy*93.+.033*grain);
  float2 bump=float2(dirt-.488,noise(400.*xy)-.5);
  if(s.a.x==8.)bump*=.94-.618*wet;
  float3 NN=normalize(float3(bump*(.009+.047*rough),1.));
  float3 r=reflect(dir,NN);
  float2 q=disk(rand.y,rand.x);
  r=normalize(r+float3(q*.026,q.x*.052)*(.19+.94*rough));
  float3 loc=p+Z*.00017;
  Hit bounce=tr.intersect(ray(loc,r,.0001,11.),scene);
  float3 other;
  if(bounce.type!=intersection_type::none){
   Texel h=sampleTriangle(bounce,loc,r,geo,prm);
   float3 re=softbox(h.p,reflect(r,h.n),.15,s,hall);
   other=response(h,r,s,re,re);
   if(h.mid==9||h.mid==10)other+=re*.026;
   other*=.237*exp(-.31*bounce.distance)+.04;
   if(s.a.x==8.||s.a.x==26.)other*=1.37+.639*wet;
  }else{
   other=backA(p,r,s,.12*rough)*.43;
   other*=.54+.46*light;
  }
  float3 pigment=mix(float3(.006,.009,.012),float3(.018,.021,.028),rain);
  float3 key=mix(iceA,torchA,s.c.z);
  c=light*(pigment+key*exp(-sq(length(p.xy)-2.92)*.55)*.026)*(.22+1.32*dirt+.41*grain);
  c+=other*(.27+.61*pow5(1.+dir.z)+.13*(1.-rough))*(.16+.84*light)*(.392+.767*dirt);
  if(s.a.x==8.){
   float3 sun=float3(sp(s.d.z)*cos(.151),sin(.151));
   float glare=pow(max(.0,dot(sun,r)),182.);
   float hot=pow(max(.0,dot(sun,r)),2184.);
   float bare=(bounce.type==intersection_type::none)?1.:.0;
   float3 lightSky=mix(zinc,torchA,S(.009,.171,r.z));
   float2 paving=rot(xy,.624);
   float stone=TA(sawline(paving.x*.38+.28),.0007,.0015)+TA(sawline(.756*paving.y+.34),.0011,.0023);
   c*=.941+.196*wet;
   c+=bare*shade1*(.375*glare+.459*hot)*torchA*(.15+1.14*wet)*(.135+grain)*light;
   c+=lightSky*.023*light*wet*(.51+grain);
   c*=1.-.29*sat(stone)*S(.24,1.6,length(xy));
   float pooling=exp(-.36*abs(p.z))*(.66+.34*rain);
   c+=moonA*gauss((length(p.xy)-3.35)*1.338)*pooling*.0051;
  }
  c*=mix(.51,1.,occlusion)*(.662+.338*shade1);
  c+=zinc*.0031*sat(gdist*.25);
  if(s.e.x>.5){
   float lane=smoothstep(.015,.0,abs(abs(p.y)-1.64)-.062)*S(.06,.09,fract(xy.x*.106))*(1.-S(.61,.64,fract(xy.x*.106)));
   float l2=TA(abs(p.y)-3.27,.042,.058);
   c+=moonA*(lane+.52*l2)*.298*(.32+.56*dirt)*light;
   c+=iceA*.051*pow(sat(1.+dir.z),4.)*S(6.,25.,gdist);
  }
  if(gdist>16.&&s.a.x!=8.)c=mix(c,backA(eye,dir,s,.0),smoothstep(16.,42.,gdist));
  if(s.a.x==8.)c=mix(c,float3(.031,.028,.025),S(16.,28.,gdist));
 }else c=backA(eye,dir,s,0.);
 if(s.a.x==8. && dir.z>-.16){
  float3 r0=eye+dir*min(8.f,hit.type==intersection_type::none?10.f:hit.distance);
  float low=gauss((dir.z+.085)*7.4);
  float profile=gauss((abs(uv.x)-.38)*5.07);
  float mist=fb(r0.xz*.722+float2(s.f.x*.133,r0.y*.77));
  c+=torchA*.046*low*profile*mist*mist;
  float3 sun=float3(sp(s.d.z)*cos(.151),sin(.151));
  float h=dot(dir,sun);
  float3 view=normalize(prm[3].xyz);
  float3 stray=float3(1.,.493,.224);
  float flare=pow(sat(h),163.);
  float band=gauss(243.*(dir.z-sun.z+.014*uv.x))*pow(sat(h),18.);
  float shown=S(.76,.877,dot(view,sun));
  c+=stray*(.059*flare+.117*band+.017*gauss((dir.z-.136)*12.4))*shown;
 }
 return float4(c,1.);
}
