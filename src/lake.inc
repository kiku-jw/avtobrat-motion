// World space contact. The height map is an unrolled cast of the 396 modeled tread blocks.
// x is the direction of travel. Coordinate 0 is the center of the die cast into the snow.
float3 snowHeight(float2 q,float cx,Map stencil,float lod){
 float y=abs(q.y);
 float g=q.x-cx;
 float nearPatch=1.-S(.054,.127,g);
 float lanes=1.-S(.075,.099,y);
 float packet=nearPatch*lanes;
 float pitch=.03007916;
 float stamp=tag(stencil,float2(2048.-16384.*q.y,512.+512.*fract(-q.x/pitch)),lod);
 float die=0.,pocket=0.;
 if(abs(q.x)<.067 && y<.109){
  float2 st=float2(2048.-16384.*q.y,2816.-13200.*q.x);
  die=S(.37,.62,tag(stencil,st,lod+.11));
  pocket=1.-S(.023,.049,abs(q.x));
  pocket*=1.-S(.073,.089,y);
 }
 float pressure=1.-S(.023,.111,g);
 float left=1.-S(.074,.095,y);
 float raised=gauss((y-.097)*93.)*nearPatch;
 float height=0.014+.00195*raised;
 float bed=pressure*left;
 // The ribs compact by an additional 5.5 mm, leaving narrow ridges between them.
 float ink=mix(.00254+.0059*stamp,.0033+.00675*die,pocket);
 height-=ink*bed;
 return float3(height,bed*mix(stamp,die,pocket),bed*die);
}
float roughSnow(float2 q){
 float big=noise(q*71.4f);float g=noise(q*236.);
 return .00213*(big-.46)+.000832*(g-.5);
}
float atSnow(float2 q,float cx,Map stamp,float lod){
 float3 a=snowHeight(q,cx,stamp,lod);
 return a.x+roughSnow(q)*(1.-a.y*.83);
}
float sheet(float3 ro,float3 rd,Style s,Map stamp){
 float g=-rd.z;
 float cx=s.e.y;
 float step=clamp(.00165/max(g,.04f),.00053,.012);
 float dz=.0181;
 float lod=clamp(log2(13.*ro.z/g),.93,3.41);
 float t=(ro.z-dz)/g;
 float2 xx=ro.xy+float2(cx,0.);
 // March in height slices and bracket the first visible intersection. Avoid unstable tangents.
 float z1=0.;
 for(int k=0;k<15;k++){
  float2 q=xx+rd.xy*t;
  z1=atSnow(q,cx,stamp,lod)-dz;
  if(z1>0.){
   float b=t,a=t-step;
   for(int j=0;j<3;j++){
    float tmp=.5*(a+b);
    if(atSnow(xx+tmp*rd.xy,cx,stamp,lod)>ro.z-g*tmp)b=tmp;else a=tmp;
   }
   return (a+b)*.5;
  }
  step=clamp((.00121-.169*z1)/g,.00056,.0093);

  t+=step;dz-=step*g;
 }
 return t;
}
float3 snowPrint(float3 eye,float3 dir,Style s,float dst,Map marks,float2 rnd){
 float3 p=eye+dir*dst;
 float cx=s.e.y;
 float2 q=p.xy+float2(cx,0.);
 float lod=clamp(log2(13.*dst),1.07,3.2);
 float3 a=snowHeight(q,cx,marks,lod);
 float n1=noise(q*2019.);
 float n2=noise(q*3873.+71.);
 float n3=noise(q*671.);
 float gran=hash21(floor(q*4127.017));
 float2 jitter=float2(n3-.5,n1-.5)*.0005;
 q+=jitter;
 float d=mix(.00024,.00049,sat(dst-.3));
 float hx=atSnow(q+float2(d,0),cx,marks,lod)-atSnow(q-float2(d,0),cx,marks,lod);
 float hy=atSnow(q+float2(0,d),cx,marks,lod)-atSnow(q-float2(0,d),cx,marks,lod);
 float2 bumps=(float2(n2+n3,n1+n2)-1.)*.245*(1.-.48*a.y);
 float3 N=normalize(float3(bumps-float2(hx,hy)/float2(2.1*d),1.));
 float3 L=normalize(float3(-.22,-.98,.49));
 float light=sat(dot(N,L));
 float3 h=normalize(L-dir);
 float rough=fb(q*34.);
 float under=gauss((p.x+.055)*6.07)*gauss((p.y-.016)*6.19);
 float core=gauss((p.x+.043)*11.2)*gauss(p.y*7.61);
 float contact=1.-.937*sat(.69*under+.62*core);
 float visibility=1.;
 for(int i=0;i<5;i++){
  float dist=.00187+.00084*float(i*i);
  float2 offset=L.xy*dist;
  float z=atSnow(q+offset,cx,marks,lod+.18);
  visibility=min(visibility,.11+.89*S(-.0018,.0026,p.z+L.z*dist-z));
 }
 float ambient=.81+.2*N.z-.21*a.y-.45*a.z;
 float shade=(.789+.61*(rough-.49)+.107*(n1-.47)+.133*(n2-.52)+.084*(gran-.56));
 float3 diffuse=float3(.189,.387,.692)*ambient+float3(1.722,1.52,1.271)*light*visibility;
 float sparkle=S(.79,.972,gran)*S(.54,.9,n2)*pow(sat(dot(N,h)),7.);
 float3 spec=(4.78*pow(sat(dot(N,h)),113.)+sparkle*5.87)*visibility*float3(1.,.97,.92);
 float glitz=.19*S(.69,.98,n3)*pow(gran,3.);
 float3 color=diffuse*shade+spec+float3(.78,.913,1.)*glitz;
 float3 deep=float3(.056,.161,.324);
 color=mix(color,deep*(.67+.4*n3)+.49*spec,.776*a.z);
 color*=contact*(.975-.07*under)+.018;
 float ambientFill=.038*gauss(p.x*7.8);
 color+=sea*ambientFill;
 return color;
}
