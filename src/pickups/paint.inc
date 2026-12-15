float3 response(Texel h,float3 dir,Style s,float3 refl,float3 roughRefl){
 float3 n=h.n;uint m=h.mid;float3 p=h.p;
 float fres=pow5(1.-saturate(-dot(dir,n)));
 float3 l=normalize(float3(-.46,-.8,.95));float3 light=float3(1.,.965,.93);
 float ko=saturate(dot(n,l)*.48+.52);
 float env=.011+.043*ko+.19*pow(saturate(n.z*.76+.24),2.22);
 env*=.74+.26*clamp((p.z-.18)/.5,0.,1.);
 float3 diff=env*s.b.x*light+float3(.042,.017,.013)*saturate(n.x*.66+n.y*.16+.46)*s.b.y;
 float vis=pow(h.ao,1.4)*smoothstep(-.07,.46,p.z+.22);
 float3 out;float3 spec=roughRefl*(.5+.5*vis);
 if(m>=30&&m<=37){
   float u=h.local.x;
   float z=h.local.z;
   float b=s.d.z;
   float3 stripe=m==31?float3(.044,.422,.786):(m==32?float3(.018,.093,.339):float3(.808,.022,.0097));
   float3 metalTint=(m==30||m==34)?float3(.813,.897,1.):stripe;
   float turn=S(20.023,21.77,b);
   float catch1=gauss((p.x-.353*p.z+3.17-(b-21.19)*2.842)*3.846);
   float gloss=gauss((z-.23+.26*u-.063*(b-22.))*7.41);
   float brush=.867+.187*hash21(float2(floor(h.local.z*771.),floor(h.local.x*1.34)));
   float edge=gauss((abs(z)-.475)*101.);
   float intensity=.052+.494*turn;
   if(m==35)return (.037+.117*roughRefl+.036*refl)*zinc*brush;
   if(m==36)return (.14+.98*refl+.19*roughRefl)*moonA*brush;
   if(m==37)return torchA*(.27+.851*turn)*brush;
   float3 matColor=metalTint*((.296+.621*(z+.5))*(.677+.53*gloss)+.16*roughRefl+.43*catch1)*brush;
   return (matColor+.026*refl+.041*edge+.187*catch1)*intensity;
 }else if(m==56){
  float ring=cos(h.local.z*2048.);
  float3 metal=mix(refl,spec,.315);
  float3 side=metal*.143+float3(.016,.0084,.0065)*(1.+.063*ring);
  float edge=smoothstep(.834,.979,h.ao);
  float3 seam=s.c.w*fireA*(2.51*edge+.031+.16*smoothstep(.39,.92,h.ao));
  side+=torchA*(.17+.81*s.c.w)*(.51*smoothstep(.1,.95,h.ao))*smoothstep(.891,.962,cos(h.ao*47.));
  return side+seam;
 }else if(m==0){
  if(s.a.x==8.)return passCoat(h,dir,s,refl,roughRefl,.48);
  float ang=saturate(-dot(n,dir));
  float3 pigment=mix(float3(.628,.086,.012),float3(.986,.269,.047),pow(1.-ang,1.121));
  float flake=hash21((p.xy+p.z*float2(.343,1.9))*2780.);
  pigment=mix(pigment,float3(.18,.222,.235),s.e.w);
  float3 under=diff*.738+spec*(.156+.057*(1.-ang));
  float3 bronze=float3(1.,.283,.049);
  float flank=S(.11,.466,-n.y)*gauss((n.z-.006)*4.321);
  float belt=gauss((p.z-.592-.048*p.x)*6.183);
  float3 secondary=bronze*(.009+.013*flank+.018*belt)*S(.194,.511,p.z);
  under+=secondary*(.41+.73*s.b.x);
  float3 coat=(.0385+.521*fres)*refl;
  float shape=.57+.43*pow(saturate(n.z*.44+.66),.73);
  float3 newpaint=under*pigment*shape+coat;
  float sweepLight=exp(-sq((p.x+.45*p.z-s.c.x)*3.98))*s.c.y;
  newpaint+=sweepLight*(.32*pigment+float3(.049,.046,.041))*saturate(.72+.49*n.z);
  newpaint+=pow(flake,6.)*(.019+.14*sweepLight)*min(1.2,luminance(spec))*(pigment+float3(.12));
  vis=.74*vis+.26*smoothstep(.0,.94,h.ao);
  out=newpaint*(.928+flake*.144);
  if(p.z<.435&&p.x<-1.8&&abs(p.y)<.38&&p.x>-2.08)out*=.16;
 }else if(m==25){
  float scratch=hash21(float2(floor(p.x*6856.),floor(p.y*36.)));
  float grain=(.975+.08*scratch)*(.87+.13*hash21(p.zy*6710.));
  float under=smoothstep(.05,.75,h.ao);
  float edge=saturate(.44+.5*n.z);
  float3 cool=float3(.72,.84,1.);
  float3 metal=mix(refl,roughRefl,.36);
  out=(.71*metal+float3(.038,.035,.032)+.11*edge*cool)*grain*(.82+.18*under);
  out+=float3(.95,.90,.84)*.3*pow(saturate(n.x),4.8);
  vis=pow(h.ao,1.52);
 }else if(m==3||m==7||m==8||m==13||m==19||m==5){
  float strength=(m==3||m==19)?.84:(m==8?.39:(m==5?.14:.27));
  out=diff*.09+(m==8||m==5?mix(spec,refl,.29):refl)*strength*float3(.82,.943,1.)+diff*.07*fres;
  if(m==3&&s.a.x==23.&&p.x< -2.&&p.z>.77&&abs(p.y)<.046){
   float d=length(p-float3(-2.0515,.00133,.804));
   if(d>.02844&&d<.04215){
    out=out*.49+(.188+.126*ko)*float3(1.,.986,.964);
    vis=.903+.097*vis;
   }
  }
  if(s.a.x==25.&&h.which==2&&m==3){
   float radius=length(h.local.xz);
   if(radius>.016&&radius<.0254){
    out=.362*moonA+out*.33;vis=.93;
   }
  }
  if(m==7&&p.x>1.97&&p.z<.41){out+=float3(.092,.069,.053)*(.65+.32*n.z)*smoothstep(.08,.42,h.ao);vis=.43+.57*vis;}
  if(m==8||m==5){
   out=mix(out,float3(luminance(out))*.91,.82);
   out+=float3(.018,.026,.034)*h.ao;
   if(m==8&&s.a.x==25.){
    float sweep=p.x+.337*(p.z-.34)-s.c.x;
    float edge=gauss(sweep*23.13)+.299*gauss((sweep+.059)*86.7);
    out+=float3(.033,.037,.045)*(.53+ko)+moonA*edge*(.32+.63*ko)*(.22+.78*sat(-n.y));
    vis=.77*vis+.23*sqrt(vis);
   }
   if(m==5){
    float2 local=p.xz-float2(p.x>0?1.238:-1.428,.34);float r=length(local);float a=atan2(local.x,local.y);
    float holes=smoothstep(.76,.9,sin(a*37.+r*168.))*smoothstep(.5,.8,cos(r*236.));
    out=mix(out,float3(.108,.11,.119)*(.9+.08*sin(r*2842.)),.53)*(1.-holes*.98);
    if(s.a.x==25.){
     // The friction face has concentric machining and staggered cross-drilled vent rows.
     float radius=length(local);
     float t=atan2(local.y,local.x);
     float row=clamp(round((radius-.094)/.0164),0.,4.);
     float cir=.094+row*.0164;
     float rotorAngle=a+s.d.x/.339;
     float sx=fract((rotorAngle+.048*row+.003*row*row)*25./6.283185+.5)-.5;
     float dist=length(float2(sx*cir*.2513274,radius-cir));
     float glint=gauss((cos(t-.59+s.c.x*.58))/.256);
     float sheen=gauss(sin(t+.41-s.c.x*.86)*6.2);
     float grooves=1.+.061*sin(8960.*radius)+.045*cos(3614.*radius)+.15*(hash21(float2(floor(radius*47510.),0.))-.51);
     float3 alloy=mix(moonA,torchA,.158);
     float3 rotor=alloy*grooves*(.061+.036*(1.+cos(t*2.))+.229*glint+.183*sheen+.037*spec);
     float hole=1.-S(.00229,.00299,dist);
     float cut=gauss((dist-.00323)*2680.);
     float rim=gauss((radius-.1683)*751.);
     rotor*=1.-hole*.976;
     rotor+=alloy*(.134*cut*sat(.34+132.*(cir-radius))+.26*rim);
     float center=1.-S(.079,.086,radius);
     out=mix(rotor,zinc*(.019+.084*spec+.107*gauss((radius-.079)*920.)),center);
     vis=.414+.48*h.ao;
    }
   }
  }
 }else if(m==1||m==2||m==4){
  out=(m==1?float3(.89):m==2?float3(.007):float3(.009,.214,.896))*diff*1.6+.031*refl;
  if(s.a.x==25.&&h.which==2&&(m==1||m==4)){
   out+=m==1?float3(.52,.53,.55):float3(.003,.138,.477);vis=.91;
  }
  if(s.a.x==23.&&p.x< -2.&&p.z>.77&&abs(p.y)<.04){
   float3 delta=p-float3(-2.0515,.00133,.804);
   float2 uv=float2(-delta.y,dot(delta,float3(.90017,0.,.43553)));
   float t=length(uv);
   float f=uv.x+uv.y*.53-.028*(s.a.z+.12);
   float shine=gauss(129.*f)+.29*gauss(423.*(f-.009));
   if(m==4||m==1){
    float bloom=1.-.47*smoothstep(.012,.0275,t);
    float tint=.81+uv.y*6.74-uv.x*4.67;
    out=mix(out,m==1?float3(.67,.694,.718):float3(.003,.159,.543),.91)*tint*bloom;
    out+=moonA*(.149*shine+.009);
    vis=.93+.07*vis;
   }else{out+=moonA*.044*shine;}

  }
 }else if(m==15||m==16||(m>=26&&m<=29)){
  float mask=S(.864,1.021,p.z)*(1.-S(.744,.78,abs(p.y)))*(1.-S(1.6,1.7,abs(p.x)));
  float3 trim=diff*.010+spec*.006+fres*.017*refl;
  float eps=hash21(floor((p.xz+.83*p.y)*3030.));
  float edge=pow(1.-sat(-dot(n,dir)),2.63);
  float sideLight=.32+.68*sat(n.y*.52-n.x*.31+n.z*.66+.273);
  float sunlit=(.56+.44*pow(sat(n.y*.66+.472),2.))*S(.82,1.29,p.z);
  float p1=gauss((p.x+.34*p.z+.249*s.a.z-.642)*1.749);
  float key=(.022+.036*p1+.119*sunlit)*(.2+.8*sideLight);
  float3 dark=float3(.237,.256,.316);
  float seat=S(.188,.286,p.x)*(1.-S(.516,.579,p.x))*smoothstep(.91,1.113,p.z);
  float3 suede=mix(dark,float3(.48,.199,.083),.42*seat);
  float3 cabin=suede*key*(.78+.29*eps)+float3(.87,.91,1.)*(.0034+.0136*edge+.012*sat(n.z))*sideLight;
  cabin+=torchA*(.023+.061*edge)*sunlit*seat;
  cabin+=moonA*spec*(.006+.013*edge);
  if(m==16)cabin*=.32;
  if(m==26)cabin*=.618;
  if(m==27)cabin=spec*.16+moonA*(.031+.148*edge);
  if(m==28)cabin=refl*.24+zinc*.054;
  if(m==29)cabin=fireA*.132;
  if(m>=26)mask=1.;
  float bounce=(.13+.87*s.b.x)*(s.a.x==8.?.618:.931);
  return mix(trim*vis,cabin*(.38+.62*h.ao)*bounce,mask);
 }else if(m==22){
  float3 neutral=mix(spec,float3(luminance(spec)),.86);
  vis=.73*vis+.27*smoothstep(-.04,.15,p.z);
  out=(.054*diff+.009*neutral+float3(.0027,.0031,.0038))*(.34+.61*vis);
  float rad=length(p.xz-float2(p.x>0?1.238:-1.428,.34));
  float tread=hash21(h.local.xz*2011.);
  float a=atan2(h.local.x,h.local.z);
  float ribs=TA(sawline(rad*74.1+.6),.023,.109);
  float mould=smoothstep(.23,.36,sawline((a+.018*rad)*24.8282));
  float bevel=S(.259,.27,rad)*(1.-S(.324,.338,rad));
  float ridge=gauss((rad-.269)*707.)+gauss((rad-.311)*676.)+.37*gauss((rad-.32)*1048.);
  float lugs=gauss((rad-.294)*113.)*S(.516,.944,cos(a*88.))*sat(.41+.24*sin(a*77.)+.29*cos(a*4.));
  out*=.881+.061*cos(842.*rad)+.19*tread;
  float3 surf=.013*spec+float3(.0057,.0061,.0066);
  float depth=(.61+.38*vis)*(.43+.57*sat(p.z*7.8));
  out+=(surf*(.463*ridge+.158*ribs+.22*mould+.63*lugs)+.00172*moonA*bevel)*depth;
  vis=.45+.55*vis;
 }else if(m==17){out=float3(.82,.024,.002)*(diff+.18*spec)+.05*refl;
  if(s.a.x==25.&&p.x< -1.54&&p.x> -1.63&&p.z<.52){
   float2 q=p.xz-float2(-1.588,.318);
   float offset=q.x-.134*q.y;
   float a=gauss((offset+.021)*206.)+.47*gauss((offset-.011)*393.);
   float rib=1.-smoothstep(.003,.007,abs(q.y+.134*q.x));
   float chrome=gauss((abs(q.y+.135*q.x)-.043)*483.);
   float decal=S(.002,.004,cos(427.*(q.y+q.x*.273)))*TA(q.y,.016,.017)*TA(offset,.006,.008);
   out=float3(.642,.019,.006)*(.117+.176*ko+.148*spec+.236*a)*(.98-.41*rib);
   out+=moonA*(.07*spec+.062*chrome+.43*decal);
   vis=.42+.56*sqrt(vis);
  }
 }else if(m==21){
  float3 red=float3(.69,.0005,.002);
  float field=p.z-.168*abs(p.y)+.025*cos(p.y*6.);
  float bars=smoothstep(-.14,.17,cos(field*274.));
  float cells=.7+.30*smoothstep(-.54,.7,cos((abs(p.y)-p.x)*541.));
  vis=.52+.47*vis;
  float darkband=smoothstep(.742,.794,field);
  out=red*(diff*.14+.075*spec+.009+s.b.w*(.012+2.85*bars*cells*darkband))+(.026+.36*fres)*refl;
  if(field>.807&&p.z>.907)out*=.29;
 }else if(m==23){
  out=float3(.85,.91,.97)*(.35+.41*s.b.x)+.07*refl;
 }else if(m==24||m==20){
  out=.006*spec+.008*diff+float3(.001,.0014,.002);
 }else if(m==6&&p.x< -1.96){
  float span=abs(p.y);
  float roughness=.85+.28*hash21(p.yz*3664.);
  float flank=pow(abs(n.y),1.21);
  float silver=sat((abs(p.z-.687)-.056)*48.)+S(.262,.301,span)+S(-.066,-.041,-span);
  float3 shield=mix(refl,spec,.46)*(.043+.139*flank+.146*sat(silver));
  out=(float3(.006,.009,.013)+shield*moonA)*roughness;
  vis=.143+.857*vis;
 }else if(m==12||m==11){
  vis=1.;
  float2 q=float2(abs(p.y)-.6212,p.z-.6916);
  float outer=smoothstep(.556,.576,abs(p.y));
  float prime=gauss(length(q)*71.);
  float w=.53+.47*sat(dot(-n,dir));
  float ticks=.92+.08*cos(atan2(q.x,q.y)*117.);
  float emission=m==12?(7.92-.831*outer)*ticks*w:(.196+3.64*prime);
  out=float3(.679,.858,1.)*(s.a.w*emission+.016)+.13*refl;
 }else{
  float val=(m==18?.0042:(m==15||m==16?.012:.017));
  out=diff*val+spec*(m==6||m==14?.04:.007)+fres*.034*refl;
 }
 return max(out*vis,float3(0.));
}
float3 shade(Scene scene, const device Vertex *geo,Params prm,Style s,Tracer tr,float3 eye,float3 dir,Hit hit,texture2d<half> hall){
 float3 trans=1.;float3 col=0.;
 for(int level=0;level<4;level++){
  if(hit.type==intersection_type::none){
   if(level>0)col+=trans*min(backA(eye,dir,s,.045),float3(.85));
   break;
  }
  Texel h=sampleTriangle(hit,eye,dir,geo,prm);
  if(h.p.x<-1.993&&h.p.z>.77&&h.p.z<.847&&abs(h.p.y)<.05&&(h.mid==1||h.mid==2||h.mid==4)){
   float3 axis=normalize(float3(-.442,0.,.897));
   if(dot(h.n,axis)>.84)h.n=normalize(axis+1.28*(h.p-float3(-2.052,.0016,.804)));
  }
  if(s.a.x==23.&&h.mid==3&&h.p.x< -2.&&abs(h.p.y)<.048&&h.p.z>.77){
   float3 axis=normalize(float3(-.43553,0.,.90017));
   float3 diff=h.p-float3(-2.0515,.00133,.804);
   float3 r=diff-axis*dot(diff,axis);
   float d=length(r);
   if(d>.04215||(d>.02671&&d<.02843)){
    float slope=dot(h.n,axis);
    h.n=normalize(h.n*.14+.86*(slope*axis+normalize(r)*(dot(h.n,r)/d)));
   }
  }
  float3 r=reflect(dir,h.n);
  float3 env=softbox(h.p,r,.009,s,hall);
  if(h.mid==57){return col+trans*mix(fireA,torchA,hash21(float2(h.id,78)))*7.2;}
  if(h.mid==56){return col+trans*response(h,dir,s,env,env);}
  if(h.mid==9||h.mid==10){
   float f=pow5(1.-saturate(dot(-dir,h.n)));
   float factor=.043+.773*f;
   float3 world=roomLight(h.p,r,1.32,s,hall);
   float3 g=mix(env,world,.25)*(.62+.38*s.b.x);
   if(h.mid==9){
    // Polarised glass. Keep the front and back of the cabin visible through the glass.
    float angle=sat(dot(-dir,h.n));
    float tint=S(.225,.84,angle);
    float grad=S(1.17,1.419,h.p.z);
    float g1=gauss((r.z-.619+r.y*.084)*5.61);
    float g2=gauss((h.p.z-.999+.14*h.p.y+.039*s.a.z)*14.44);
    float3 sky=mix(float3(.14,.298,.413),float3(.617,.783,.823),g1);
    float3 polarized=g*.361+sky*(.257+.252*grad+.166*g2);
    float shade9=s.a.x==8.?(.864+.079*grad):1.;
    float transmission=(1.-factor)*(.58+.24*tint)*(.92-.23*grad)*shade9;
    col+=trans*(polarized*(.036+.46*f)*float3(.74,.896,1.)+float3(.001,.0016,.0021));
    trans*=transmission*float3(.779,.87,.918);
   }else{
    float edgeStripes=smoothstep(.694,.763,abs(h.p.y))*gauss((h.p.z-.709)*18.);
    float rib=pow(sat(.51+.49*cos(926.1*h.p.x+51.3*h.p.z)),4.45);
    float3 marker=edgeStripes*(.028+.187*rib)*float3(1.,.281,.021);
    col+=trans*(g*.421*factor+float3(.00091,.0017,.0026)+marker);
    trans*=(1.-factor)*float3(.985,.982,.983);
   }
   eye=h.p+dir*.0002;hit=tr.intersect(ray(eye,dir,.00005,32.f),scene);
  }else{
   float3 rough=softbox(h.p,r,h.mid==22?.34:.115,s,hall);
   if(h.mid==0||h.mid==7||h.mid==8||h.mid==13||h.mid==3||h.mid==25){
    float3 ro=h.p+h.n*.00018;Hit rhit=tr.intersect(ray(ro,r,.00015,6.f),scene);
    if(rhit.type!=intersection_type::none){
     Texel h2=sampleTriangle(rhit,ro,r,geo,prm);
     float3 rr=softbox(h2.p,reflect(r,h2.n),.04,s,hall);
     float3 reflected=response(h2,r,s,rr,rr);
     env=reflected*.90;rough=mix(rough,reflected,.85);
    }
   }
   float3 surface=response(h,dir,s,env,rough);
   col+=trans*surface;
   break;
  }
 }
 return col;
}
