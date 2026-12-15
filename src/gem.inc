float3 chip(Texel h,float3 rd,Style s){
 float k=sat(.493+.5*dot(h.n,normalize(float3(-.3,-.6,1.))));
 float r=hash21(float2(h.which*7.121+length(h.local)*.007,11.3));
 float prism=h.mid==67?1.39:h.mid==69?.32:.65;
 float lum=(.081+1.2*r*r+1.58*pow(k,3.1))*prism;
 return mix(blueIce,pearl,.591+.303*r)*lum*(.72+.7*s.a.w);
}
float3 crystal(Scene scene,Buff geo,Params prm,Style s,Tracer tr,Hit hit,float3 eye,float3 dir,HDR hall){
 Texel h=sampleTriangle(hit,eye,dir,geo,prm);
 float3 light=0.,through=1.;
 float3 originalDir=dir;
 float3 start=h.p;
 bool sheet=h.mid==64||h.mid==65;
 bool inside=false;
 float3 glass=sheet?float3(.711,.861,.964):float3(.464,.806,.953);
 float3 refl=0.;
 float3 ground=polaris(eye,dir,s,.19);
 float rough=.015;
 for(int k=0;k<6;k++){
  if(hit.type==intersection_type::none){
   float3 sky=polaris(eye,dir,s,.17);
   float3 area=glint(eye,dir,s,hall,.097);
   float3 col=mix(sky,area,sheet?.019:.158);
   light+=through*col;through=0.;break;
  }
  if(k>0)h=sampleTriangle(hit,eye,dir,geo,prm);
  uint m=h.mid;float3 p=h.local;
  if(m<60){
   light+=through*winter(h,dir,s,glint(h.p,reflect(dir,h.n),s,hall));
   through=0.;break;
  }
  if(m>=67){
   light+=through*chip(h,dir,s);through=0.;break;
  }
  if(m==62){light+=through*mist*.071;}
  float3 noiseAt=p*1671.;
  float2 basis=noiseAt.xz+float2(.38,1.193)*noiseAt.y;
  float bubble=noise(basis);
  float band=noise(basis*float2(.27,.843)+11.1);
  float hole=pow(smoothstep(.779,.977,bubble),4.);
  float edge=(m==61||m==65)?1.:0.;
  float scale=sheet?.032:.022;
  float3 N=normalize(h.n+float3(bubble-.5,band-.5,noise(basis*.273)-.5)*scale);
  float3 r=reflect(dir,N);
  float fl=abs(dot(-dir,N));
  float3 spec=glint(h.p,r,s,hall,rough+hole*.13);
  float3 refr=refract(dir,N,inside?1.309:1./1.309);
  float tir=step(dot(refr,refr),.1);
  float surface=.027+.937*pow5(1.-fl);
  float f=max(tir,surface);
  float halo=pow(sat(dot(r,normalize(float3(.21,-.29,.741)))),144.);
  float glint1=pow(sat(dot(r,normalize(float3(-.417,-.884,.193)))),216.);
  float3 tint=mix(glacier,pearl,edge*.54);
  float3 direct=spec*(.073+.414*surface)+tint*(.049*edge+.61*hole);
  float3 lobe=(halo*float3(1.,.88,.77)+glint1*mist)*(8.1+.73*edge);
  float3 rime=(.048*edge+.26*hole)*mist;
  if(!sheet && k<2){
   float2 small=p.xz*1673.+p.y*float2(1371.,421.);
   float facet=S(.684,.98,noise(small));
   float tip=S(.051,.216,length(p.xz));
   float etch=.49+.51*cos((p.z-p.x*.576)*8167.);
   float frost=.187*facet*etch+.087*S(.56,.94,band)*(.33+.67*tip);
   rime+=pearl*frost;
   through*=1.-.46*frost;
   if(k==0)lobe+=pow(sat(dot(r,normalize(float3(-.36,.282,.139)))),238.)*float3(1.28,.98,.74)*2.17;
  }
  if(m==65){
   float q=smoothstep(.019,.11,s.c.w);
   rime+=glacier*(.023+.316*q);
  }
  if(m==64||m==65){
   // Frost grows inside each shard rather than across the sky.
   float speckle=fb(p.xz*219.+.3*noiseAt.y);
   float fume=.52*fb(p.xz*51.+27.3)+.48*speckle;
   float bubbles=S(.763,.943,noise(p.xz*946.+17.2));
   float dust= S(.391,.77,fume);
   float ivory=dust*(.29+.34*bubbles)+.08*speckle+.141*bubbles;
   rime+=mix(glacier,pearl,dust)*ivory*(.45+.53*fl);
   through*=.91-.451*dust;
   direct*=.367;
   float t=atan2(p.x-.021,p.z-.013);float d=length(p.xz-float2(.021,.013));
   float spread=S(s.c.w-.16,s.c.w+.061,d);
   float split=sawline((t+.026*noise(p.xz*31.7)+.018*noise(p.xz*169.)-.47*d)*3.98);
   float thread1=TA(split,.0017,.0091);
   float thread2=TA(sawline((t+d*.54)*17.28),.004,.009);
   float crack=(thread1+thread2*band*.49*TA(d-.24,.049,.092))*(1.-spread);
   rime+=mist*crack*1.54;
   if(m==65)rime*=.083+.917*(1.-spread);
   f=mix(f*.29,f,1.-spread);
  }
  if(k==0){
   refl=(spec*surface*.832+(lobe*.743+direct*.217)*(.37+.63*edge));
   light+=refl+through*rime;
  }else{
   float z=inside?sat(hit.distance*44.):.0;
   float3 fog=(.008+.085*edge)*glacier*(.2+.8*z);
   light+=through*(direct*(.18+.41*edge)+fog+.49*rime+.073*lobe);
   through*=mix(float3(1),glass,.81*z);
  }
  if(tir>.5){
   through*=.84*glass;
   dir=r;
  }else{
   through*=1.-f;
   dir=refr;
   if(m!=62)inside=!inside;
  }
  if(k==5)break;
  if(max(max(through.r,through.g),through.b)<.025)break;
  eye=h.p+dir*.000029;
  hit=tr.intersect(ray(eye,dir,.000015,3.8),scene);
 }
 float3 c=light+through*(.15*glint(start,dir,s,hall,.041)+glacier*.062+ground*.47);
 if(!sheet){
  float gliss=s.c.x;
  float a=dot(start,s.d.xyz)-gliss;
  float mark=exp(-sq(a*225.))+.32*exp(-sq(51.*a));
  c+=s.c.y*mark*mist*1.98;
 }
 return c;
}
