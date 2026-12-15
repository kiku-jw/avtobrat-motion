// Radiance on secondaries from a real surface. Preserve the clear line of the
// distant ridge even on the narrow roll of a panel. Jitter spans the clearcoat lobe.
float3 passMirror(Scene scene,Buff geo,Params prm,Style s,Tracer tr,Texel h,float3 r,float2 rnd,thread float3 &rough){
 float3 origin=h.p+h.n*.00018;
 float width=h.mid==9?.0044:(h.mid==0?.0131:(h.mid==8?.037:.012));
 float3 ax=normalize(cross(abs(r.z)>.93?X:Z,r));
 float3 v=normalize(r+width*(rnd.x*ax+rnd.y*cross(r,ax)));
 float tg=v.z<-.0001?-origin.z/v.z:1.e5;
 float limit=tg<28.?tg:(v.z<.224?1712.:7.1);
 Hit bounce=tr.intersect(ray(origin,v,.00013,max(.0002,limit)),scene);
 if(bounce.type!=intersection_type::none){
  Texel q=sampleTriangle(bounce,origin,v,geo,prm);
  if(q.which==145){
   float3 land=passRidge(q,v,s);
   rough=mix(rough,land,.193);
   return land;
  }
  float3 other=passScatter(q.p,reflect(v,q.n),.13,s);
  float3 obj=response(q,v,s,other,other);
  if(q.mid==9)obj=other*.057+float3(.0021,.0031,.0042);
  rough=mix(rough,obj,.738);
  return obj;
 }
 if(tg<28.)return passGround(origin,v,s);
 return passSky(origin,v,s,width*.24);
}
float3 passShade(Scene scene,Buff geo,Params prm,Style s,Tracer tr,float3 eye,float3 dir,Hit hit,float2 rand){
 float3 tone=1.,col=0.;
 float2 rnd=disk(rand.x,rand.y);
 float3 sun=sunBearing(s);
 for(int level=0;level<5;level++){
  if(hit.type==intersection_type::none){
   if(level>0){
    float3 beyond=dir.z<-.04?passGround(eye,dir,s):passSky(eye,dir,s,.01);
    col+=tone*min(beyond,1.6);
   }
   break;
  }
  Texel h=sampleTriangle(hit,eye,dir,geo,prm);
  if(h.which==145)return col+tone*passRidge(h,dir,s);
  uint m=h.mid;
  float3 r=reflect(dir,h.n);
  float3 rough=passScatter(h.p,r,m==22?.292:.115,s);
  float3 env=rough;
  if(m==0||m==9||m==10||m==7||m==8||m==13||m==3||m==25||m==19||m==6||m==4||m==1)
   env=passMirror(scene,geo,prm,s,tr,h,r,rnd,rough);
  if(m==9||m==10){
   float mu=sat(-dot(dir,h.n));
   float f=pow5(1.-mu);
   float F=.043+.755*f;
   if(m==9){
    float grad=S(.978,1.43,h.p.z);
    float windscreen=S(.56,.762,abs(h.n.x));
    float film=(.364+.165*windscreen+.076*mu)*(1.-.213*grad);
    float3 tint=float3(.741,.869,.928);
    float3 tintSpec=float3(.871,.938,.984);
    float silver=.315+.685*S(-.413,.682,r.x-.46*r.y+.191);
    float az=pow(sat(dot(r,sun)),7.7);
    float3 skyglow=mix(float3(.157,.215,.289),float3(1.,.631,.339),az);
    float veil=gauss((r.z+.112*fb(r.xy*5.)-.71)*3.81);
    env+=skyglow*veil*(.205+.387*silver);
    env*=.657+.478*silver;
    env=mix(env,float3(1.1,.966,.891)*luminance(env),.263);
    float polar=.5+.49*sq(1.-sat(h.n.z*.41+.49));
    env*=.886+.246*polar;
    float3 horizon=float3(.61,.339,.151)*pow(az,.416)*(1.-S(.0,.23,r.z));
    env+=horizon*.18;
    col+=tone*(env*tintSpec*(.124+.822*f)+float3(.00112,.00182,.00257));
    tone*=tint*(1.-F)*film;
   }else{
    float edgeStripes=smoothstep(.694,.763,abs(h.p.y))*gauss((h.p.z-.709)*18.);
    float rib=pow(sat(.51+.49*cos(926.1*h.p.x+51.3*h.p.z)),4.45);
    float3 marker=edgeStripes*(.028+.187*rib)*float3(1.,.281,.021);
    col+=tone*(env*.893*F+float3(.00183,.00267,.00397)+marker);
    tone*=(1.-F)*float3(.985,.982,.983);
   }
   eye=h.p+dir*.00023;
   hit=tr.intersect(ray(eye,dir,.000056,1712.f),scene);
  }else{
   float3 surface;
   if(m==0){
    float3 light=normalize(sun+.012*float3(rnd.x*(-sun.y),rnd.x*sun.x,rnd.y));
    float lit=0.;
    if(dot(light,h.n)>.0){
     Hit vis=tr.intersect(ray(h.p+.00031*h.n,light,.00027,7.33),scene);
     lit=vis.type==intersection_type::none?1.:.0;
    }
    surface=passCoat(h,dir,s,env,rough,lit);
   }else{
    surface=response(h,dir,s,env,rough);
    if(m==22)surface*=.88*(.31+.69*S(-.01,.161,h.p.z));
    if(m==8&&h.which<3)surface*=1.44;
    if(m==6&&h.p.x< -1.94)surface*=1.26;
    if(m==18&&h.p.x< -1.746&&h.p.z<.529){
     float side=.38+.62*sat(-h.n.x+.211*h.n.z);
     float valve=gauss((h.p.z-.328)*8.42);
     float occ=.25+.72*h.ao;
     float3 graphite=moonA*(.0039+.016*sat(.43+.55*h.n.z))*(.39+.61*side);
     surface+=graphite*occ*valve+float3(1.,.639,.387)*.012*sat(h.n.z)*h.ao;
    }
    if(m==24&&h.p.x< -1.954&&h.p.z<.396)surface+=moonA*.0021*sat(h.n.z+.071);
    if((m==1||m==4||m==3)&&h.p.x< -2.&&abs(h.p.y)<.049&&h.p.z>.77){
     surface+=m==1?float3(.31,.34,.36):(m==4?float3(.003,.091,.334):float3(.049,.053,.064));
    }
    if(m==22)surface+=moonA*.0023*sat(h.n.z*.49+.51)*S(.0,.22,h.p.z);
    if(m==8&&h.which<3)surface+=moonA*(.011+.032*sat(h.n.z*.9+.15))*(.29+.71*h.ao)*S(.019,.173,h.p.z);
    if(m==3&&h.p.z>.754)surface*=1.32;
   }
   col+=tone*surface;
   break;
  }
 }
 return col;
}
