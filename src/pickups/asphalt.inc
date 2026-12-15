// Thin film of water over coarse paving. A microfacet lobe broadens the
// reflection with distance; the contact of the real tire still stays sharp.
float3 passPaving(Scene scene,Buff geo,Params prm,Style s,Tracer tr,float3 eye,float3 dir,float d,float2 rand){
 float3 p=eye+d*dir; p.z=.0;
 float2 st=p.xy;
 float2 rnd=disk(rand.x,rand.y);
 float2 q=disk(rand.y,rand.x);
 float3 sun=sunBearing(s);
 float3 lamp=normalize(sun+.022*float3(-sun.y*q.x,sun.x*q.x,q.y));
 float sunlit=1.;
 float occ=1.;
 float2 hub=abs(st+float2(.095,.0))-float2(1.333,.766);
 float gap=length(hub*float2(5.16,3.97));
 float2 edge=max(abs(st+float2(.103,.0))-float2(1.537,.634),.0);
 float area=exp(-length(edge)*4.132);
 float falloff=1.-.93*exp(-sq(gap)*2.14);
 float3 org=p+Z*.00019;
 if(length(st)<14.){
  Hit cast=tr.intersect(ray(org,lamp,.0001,14.36),scene);
  if(cast.type!=intersection_type::none)sunlit=.0;
 }
 if(length(st)<3.21){
  float3 ao=normalize(float3(rnd*.96,.864));
  Hit top=tr.intersect(ray(org,ao,.0001,1.187),scene);
  if(top.type!=intersection_type::none)occ=.058+.942*S(.0,1.187,top.distance);
 }
 float level=.681;
 float grain=hash21(1683.*st);
 float cluster=noise(st*181.1);
 float pebble=fb(st*53.4+float2(.051,-.027)*grain);
 float rain=fb(st*1.77+7.46);
 float2 rc=rot(st,.722);
 float pools=fb(rc*float2(.711,2.31)+.712*noise(st*6.2));
 float water=S(.241,.775,pools*.681+.319*rain+.14*(pebble-.5));
 float rough=mix(.78,.137,water);
 float2 bump=float2(pebble-.497,noise(311.*st)-.5);
 float2 wave=float2(noise(rc*float2(7.41,49.1)+7.31),noise(rc*float2(9.72,69.3)+.321))-.5;
 float2 slope=bump*(.015+.046*rough)+wave*(.010+.014*rough);
 float3 n=normalize(float3(slope,1.));
 float3 r=reflect(dir,n);
 r=normalize(r+float3(q*.048,q.x*.089)*(.107+.881*rough));
 if(r.z<0.)r.z=-r.z;
 float3 reflected;
 float3 bounceAt=org+.00015*Z;
 Hit bounce=tr.intersect(ray(bounceAt,r,.00012,r.z<.144?1711.:10.),scene);
 bool bare=true;
 if(bounce.type==intersection_type::none){
  reflected=passSky(bounceAt,r,s,.061*rough);
 }else{
  Texel h=sampleTriangle(bounce,bounceAt,r,geo,prm);
  if(h.which==145)reflected=passRidge(h,r,s);
  else{
   bare=false;
   float3 re=passScatter(h.p,reflect(r,h.n),.152,s);
   reflected=response(h,r,s,re,re);
   if(h.mid==9||h.mid==10)reflected+=re*.054;
   reflected*=.579+.274*exp(-.37*bounce.distance);
  }
 }
 float3 soot=mix(float3(.00576,.00777,.0104),float3(.0239,.0259,.0324),rain);
 float3 amber=float3(1.,.496,.196);
 float3 sunward=amber*pow(sat(dot(r,sun)),38.);
 float gain=.47+.361*rain+.517*pebble+.119*grain;
 float3 pigment=soot*(1.-.42*water)*gain;
 float graze=pow5(sat(1.+dir.z));
 float fresnel=.031+.871*graze;
 float3 diffuse=pigment*(.527+.569*occ+.43*sunlit);
 diffuse+=amber*(.018+.02*rain)*sunlit*(.817+.251*grain+.207*cluster);
 diffuse+=float3(.791,.904,.991)*.0163*water*occ*(.74+.67*pebble);
 diffuse+=sunward*(.0221+.013*water)*sunlit;
 diffuse*=.591+.427*pebble+.32*cluster+.153*grain;
 diffuse*=falloff*occ*(1.-.818*area);
 float strength=(.081+.322*water+.098*pebble);
 float3 specular=reflected*strength*fresnel*(.293+.761*occ)*(.677+.286*pebble+.24*cluster);
 specular*=.241+.77*falloff;
 float spot=pow(sat(dot(r,sun)),286.);
 float flare=pow(sat(dot(r,sun)),2274.);
 if(bare){
  specular+=amber*(.213*spot+.213*flare)*sunlit*(.157+1.39*water)*(.284+.847*grain);
 }
 float2 paving=rot(st,.624);
 float groove=TA(sawline(paving.x*.38+.28),.0008,.0021)+TA(sawline(.756*paving.y+.34),.0012,.0027);
 float3 light=diffuse+specular*(.573+.652*level);
 float nearBody=(1.-S(1.43,2.384,abs(st.x+.091)))*(1.-S(.532,1.237,abs(st.y)));
 float under=(1.-S(1.576,2.197,abs(st.x+.086)))*(1.-S(.622,.946,abs(st.y)));
 light*=(1.-.89*nearBody)*(1.-.81*under)*(.452+.548*falloff);
 light*=.63+.37*sunlit+.162*(1.-sunlit)*occ;
 light*=1.-.26*sat(groove)*S(.24,1.6,length(st));
 light+=float3(.0011,.0015,.00193)*sat(d*.25);
 light+=float3(.006,.00668,.0079)*S(2.23,5.98,length(st));
 return mix(light,float3(.031,.028,.025),S(14.,28.,d));
}
