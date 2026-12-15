// Full-scale cyc, overhead lamp and cylindrical architectural baffles.
constant float3 fireA(1.,.214,.043);
constant float3 torchA(1.,.495,.19);
constant float3 iceA(.559,.804,1.);
constant float3 zinc(.446,.601,.683);
constant float3 moonA(.83,.91,1.);
float wallDistance(float3 p,float3 v,float R){
 float b=dot(p.xy,v.xy),a=dot(v.xy,v.xy)+1.e-8;
 return (sqrt(max(.0f,b*b+a*(R*R-dot(p.xy,p.xy))))-b)/a;
}
float3 atrium(float3 eye,float3 dir,Style s,float b){
 float t=wallDistance(eye,dir,11.);
 float3 p=eye+dir*t;
 float height=p.z;
 float phi=atan2(p.y,p.x);
 float g=phi+.07*s.a.z;
 float3 col=float3(.0022,.0037,.0051);
 float vertical=sawline(63*g/PI);
 float cut=(.084+.78*S(.08,.44,vertical))*(.39+.5*S(.091,.26,vertical));
 float shade=(.045+.955*pow(abs(sin(3.0*phi+.305)),11.));
 float rays=pow(.5+.5*cos(8.*g+.36),6.);
 float pylon=1.-.67*TA(sawline(32*phi/PI),.013,.021);
 float surface=fb(p.xy*2.33+p.z*7.2);
 float3 halo=mix(zinc,torchA,s.c.z);

 col+=halo*(.011+.172*shade)*cut*exp(-abs(height-.49)*.421)*pylon*(.65+surface*.51);
 col+=fireA*(.00031+.042*shade)*exp(-abs(height-.31)*.873);
 col*=1.-.94*TA(height-.67,.159,.189);
 float bulb=TA(height-.537,.012+b*.24,.029+b*1.32);
 col+=torchA*(bulb*(.17+2.84*shade)+exp(-abs(height-.5)*7.8)*(.036+shade*.18))*pylon;
 float lightshard=TA(sawline(6.*g/PI+.492),.001+.007*b,.004+.041*b)*S(.17,.48,p.z)*(1.-S(3.,6.,p.z));
 col+=lightshard*iceA*.57;
 col*=.21+.84*s.b.y;
 if(dir.z>0.){
  float ds=(s.e.z-eye.z)/dir.z;
  if(ds>0.&&ds<t){
   float3 q=eye+dir*ds;
   float rd=length(q.xy);
   float theta=atan2(q.y,q.x);
   float cold=.5+.5*sin(theta*2.+.17);
   float3 rim=mix(torchA,moonA,cold*.72);
   float roll=1.-.75*TA(sawline(10.*theta/PI),.0,.0038);
   float band=TA(rd-2.41,.036+b*.14,.039+.63*b);
   float fine=TA(rd-2.544,.0031+b*.14,.0062+b*.313);
   float b1=TA(rd-2.534,.095,.101);
   float b2=TA(rd-2.448,.18,.187);
   float gleam=exp(-abs(rd-2.39)*5.95);
   col*=1.-b2*.81;
   col+=(rim*(band*5.5+fine*2.89+.151*gleam)*roll+iceA*b1*.015)*s.d.y;
   float rib=TA(sawline(theta*48./PI),.011,.062)*S(2.522,2.7,rd);
   col+=.055*zinc*gleam*rib;
  }
  float topT=(7.-eye.z)/dir.z;
  if(topT>.0&&topT<t){
   float3 roof=eye+dir*topT;
   float dist=length(roof.xy);
   float line=TA(sawline(roof.x*.49),.006,.012);
   col+=iceA*(.022+.051*line)*exp(-dist*.49);
  }
 }
 float3 rayCol=mix(float3(.166,.297,.37),torchA*.764,s.c.z);
 float3 fogPt=eye+dir*(t*.66);
 float steam=fb(fogPt.xy*.61+float2(s.f.x*.113,fogPt.z*.69));
 float lightfog=.012+.19*gauss((height-.9)*.59)*(.22+.53*steam+.25*shade)+.031*rays;
 col+=rayCol*lightfog*(.28+.72*s.b.y);
 return col*mix(.41,1.,s.b.x);
}
// Rectilinear lighting in the covered expressway.
float3 viaduct(float3 eye,float3 dir,Style s,float blur){
 float road=s.d.x;
 float tside=(5.6-sign(dir.y)*eye.y)/max(.0001,abs(dir.y));
 float ttop=dir.z>.0001?(4.55-eye.z)/dir.z:1999.;
 float d=min(78.,min(tside,ttop));
 float3 w=eye+dir*d;w.x-=road;
 float3 col=.004*zinc;
 float pulse=pow(.5+.5*cos(.716*w.x+.2),1.21);
 float R=abs(w.y),X=w.x;
 float dirt=.81+.44*noise(w.xz*5.6+w.y*1.95)+.044*noise(w.xz*332.);
 float3 white=float3(.628,.843,1.);
 float3 emb=float3(1.,.247,.051);
 if(ttop<tside){
  float beam=TA(sawline(X*.197),.026,.046);
  float line=TA(R-2.59,.087,.153)*(1.-TA(sawline(.119*X),.011,.019));
  float soft=exp(-abs(R-2.59)*1.43);
  col+=white*((.023+.071*soft)*dirt*(1.-.85*beam)+line*4.+1.13*beam*S(.3,.92,R)*(1.-S(1.6,1.9,R)));
  col+=emb*.69*TA(R-4.9,.022,.05);
 }else{
  float facet=sawline((X+w.z*.616)*.41);
  float slab=sawline(.156*X);
  float divider=TA(slab,.0,.009);
  float toe=TA(w.z-.369,.039,.057);
  float pane=TA(w.z-2.32,1.22,1.28);
  float brace=TA(facet,.033,.040);
  float d1=TA(facet,.001,.004)*pane*1.41;
  float line=TA(w.z-1.02,.029,.051)+TA(w.z-2.941,.009,.025);
  col+=zinc*(.015+(.038+.15*pulse)*dirt*(1.-.73*divider))*(1.-brace*.86);
  col+=white*(d1+(.28+.65*pulse)*pane*(1.-brace)*.053*pow(abs(sin(X*.47)),3.));
  col+=emb*(1.-.81*divider)*(5.92*line+.183*exp(-abs(w.z-1.)*3.2)+1.14*toe);
  col+=white*2.8*TA(w.z-3.94,.052,.081)*(.2+.8*pulse);
 }
 float fog=1.-exp(-.0171*d);
 float3 end=dir.x<0?float3(1.96,2.18,2.25):float3(.53,.23,.12);
 return mix(col,end*.42,pow(fog,1.48))+white*.55*pow(abs(dir.x),69.);
}
// A freestanding cyclorama cut by slots in the roof, swept by a moving key.
float3 vault(float3 eye,float3 dir,Style s,float b) {
 float t=wallDistance(eye,dir,10.9);
 float3 p=eye+dir*t;float phi=atan2(p.y,p.x);
 float height=p.z;
 float shift=phi-.083*s.a.z;
 float x=shift*7.32+.493*height;
 float sun=.5+.5*sin(shift*5.-.139);
 float pane=sawline((x*.174));
 float repeat=sawline(shift*4./PI);
 float vign=exp(-abs(height-1.2)*.33);
 float light=pow(max(.001f,sun),4.1);
 float3 blue=float3(.201,.381,.628);
 float3 ember=float3(1.,.299,.061);
 float3 key=mix(blue,ember,.5+.5*cos(shift*3.2471));
 float seam=sawline(x*.677);
 float rib=1.-.91*TA(seam,.014,.027);
 float beams=(.25+.75*S(.21,.49,repeat))*TA(pane-.089,.054,.059+.14*b);
 float strip=TA(pane-.152,.0034,.0061+.064*b);
 float grain=.62+.43*fb(p.xy*4.1+height*.773)+.081*noise(p.xy*88.+height*33.);
 float mask=smoothstep(.7,2.8,height)*(1.-smoothstep(6.,9.,height));
 float3 c=.0021*zinc+.003*key;
 c+=(.21*key+.78*moonA)*(beams*.64+strip*2.5)*light*mask*rib;
 c+=(key*.133+.011*zinc)*pow(max(.0,sin(shift*3.+.28)),4.)*mask*grain*rib;
 c+=key*(.021+.243*light)*vign*grain*(.768+.176*sin(2.*x));
 float a=smoothstep(.0,.44,height);
 c+=mix(iceA,fireA,.61)*exp(-abs(height-.27)*1.41)*(.018+light*.465);
 c+=1.13*torchA*TA(height-.315,.007,.017)*a*(1.-.9*TA(sawline(2.*shift/PI),.214,.231));
 float3 f=eye+dir*(t*.568);
 float haze=fb(f.xz*1.91+.17*f.y+float2(-s.f.x*.046,f.y*.7));
 c+=key*(.035+.22*light)*gauss((height-.6)*.83)*(.26+.84*haze);
 return c*(.23+.86*s.b.y);
}
// Looking out from a mountain pass as the sun drops behind the roof.
// Angles are fixed in world space. Diffuse bands in the cloud deck share their direction with the lacquer.
float3 hills(Texel h,float3 dir,Style s){
 float height=dir.z;
 float phi=atan2(dir.y,dir.x)-s.d.z;
 float dist=length(h.p.xy);
 float far=saturate((log2(dist)-6.7)/3.699);
 float u=.29+.71*pow(far,.773);
 float3 sun=float3(sp(s.d.z)*cos(.151),sin(.151));
 float3 cool=float3(.072,.113,.187);
 float3 ember=float3(.962,.361,.086);
 float3 haze=mix(float3(.417,.247,.191),float3(1.21,.49,.179),exp(-6.615*abs(phi)));
 float3 nv=h.n;
 float2 at=h.p.xy/max(.842,dist*.00246);
 float valley=fb(at*.213+17.39);
 float ridge=.076+.924*sat(dot(sun,nv)+.113*valley);
 float rock=fb(at*2.91+nv.z);
 float forest=S(.211,.71,fb(at*1.87)+.019);
 float3 soil=float3(.019,.027,.042)*(.672+.67*forest);
 float3 stone=mix(soil,float3(.042,.044,.048),rock);
 float3 surface=stone*(.216+.49*ridge)+cool*.108*sat(nv.z);
 float altitude=height-.012*valley;
 float snow=S(.047,.095,altitude+.007*(rock-.5)+.009*nv.z)*S(.24,.693,nv.z);
 surface+=mix(cool*.291,float3(.879,.513,.327),ridge)*snow*.41;
 surface+=ember*(.038+.198*ridge)*ridge*(.38+far)*(.438+.68*rock);
 float mist=saturate(.052+.54*far*far+.253*far+.083*valley+.211*gauss((height-.014)*26.8));
 float3 scattering=haze*(.158+.78*far)*(.73+.319*exp(-phi*phi*22.35));
 float3 c=mix(surface,scattering,mist);
 c+=torchA*.127*ridge*ridge*(.16+.84*valley)*(.41+.49*far);
 float yellow=gauss(phi*8.13)*gauss((height-.121)*13.71);
 c+=.23*ember*yellow*u;
 float low=gauss((height-.014-.021*far)*69.)*(.391+.57*valley);
 c+=low*float3(.129,.084,.061)*(.23+.771*far);
 float shadow=smoothstep(-.029,.021,height);
 return mix(float3(.018,.024,.033)+scattering*.133,c,shadow);
}
float3 solar(float3 eye,float3 dir,Style s,float blur) {
 float yaw1=atan2(dir.y,dir.x);
 float x=atan2(sin(yaw1-s.d.z),cos(yaw1-s.d.z));
 float h=asin(clamp(dir.z,-1.,1.));
 float a=abs(x);
 float lift=.151;
 float3 blue=float3(.043,.11,.197);
 float3 pink=float3(.419,.182,.137);
 float3 warm=float3(1.,.39,.118);
 float3 gold=float3(1.,.648,.307);
 float3 haze=mix(float3(.461,.279,.221),float3(1.26,.542,.238),exp(-4.2*a));
 float3 sky=mix(haze,pink,smoothstep(-.063,.288,h));
 sky=mix(sky,blue,smoothstep(.106,.399,h+.15*a));
 float radius=length(float2(x,h-lift));
 float glow=exp(-7.51*radius);
 float core=exp(-36.2*radius);
 float3 sun=float3(1.,.714,.373);
 float2 atmo=float2(x*2.3+.006*s.f.x,h*11.-.538*x);
 float cloud1=fb(atmo*1.49+37.21);
 float clouds=fb(atmo*3.79+cloud1*1.14+6.04);
 float billow=.55*cloud1+.45*clouds;
 float vapor=S(.33,.731,billow+.052)*S(.083,.24,h)*.86;
 float silver=gauss((billow-.479)*17.6)*S(.106,.23,h);
 float wisps=gauss((h-.208+.019*sin(13.*x))/.031)*S(.379,.74,fb(float2(x*3.97,h*81.)));
 float dust=S(.34,.816,fb(float2(x*6.7,h*194.)))*S(.083,.16,h);
 sky=mix(sky,blue*.48+pink*.071,vapor);
 sky+=warm*(.152*silver+.186*wisps+.023*dust)*(.49+glow);
 sky+=warm*(glow*1.04+.372*gauss((h-lift)*18.74)*exp(-a*3.1))*(1.13-.65*vapor);
 sky+=sun*(core*2.1+10.7*(1.-S(.0123,.0128+.061*blur,radius)));
 float3 base=mix(float3(.023,.037,.059),warm*.41,gauss(x*4.67));
 sky=mix(base,sky,smoothstep(-.034,.117,h));
 sky+=.173*warm*exp(-a*8.343)*gauss((h-.083)*14.3);
 return sky*(.17+.87*s.b.y);
}
// Smoked anodised acoustic fins and large diffusion frames in the marque room.
float3 alcove(float3 eye,float3 dir,Style s,float blur){
 float t=wallDistance(eye,dir,8.777);
 float3 p=eye+dir*t;
 float h=p.z;
 float arc=atan2(p.x,p.y)-.200713;
 float x=arc*8.777;
 float top=pow(sat((h+.18)*.133),.81);
 float a=abs(x);
 float reveal=smoothstep(18.81,22.23,s.d.z);
 float fin=fract(.5+x*4.152);
 float g=fb(p.xy*1.24+h*.882);
 float texture=(.74+.33*g+.11*noise(float2(x*123.,h*.84)));
 float metal=(.76+.24*sat(1.-fin*1.36))*(1.-.61*TA(fin-.229,.023,.059));
 float shadow=gauss((x-2.37)*.338)*gauss((h-2.87)*.471);
 float glow=gauss((x+.29)*.219)*gauss((h-3.122)*.379);
 float front=gauss((x+2.69)*.487)*gauss((h-1.02)*.34);
 float3 graphite=float3(.0047,.0086,.0133);
 float3 steel=float3(.376,.571,.733);
 float3 c=graphite+steel*(.018+.082*glow+.025*shadow+.013*front)*(.216+reveal);
 c+=float3(.853,.25,.056)*.089*front*(.287+.86*reveal);
 c*=metal*texture;
 float side=gauss((a-5.84)*1.039);
 float v=pow(saturate(h*.193),.39);
 float3 sideLight=x>.0?float3(1.,.428,.207):moonA;
 c+=sideLight*side*v*.161*texture;
 c+=sideLight*TA(a-5.962,.019,.039+blur*.28)*v*.861;
 c+=steel*gauss((h-.312)*.92)*(.036+.13*side)*(.262+g);
 c+=torchA*TA(h-.107,.007,.018+blur*.14)*(.15+.41*(1.-glow));
 float3 mist=eye+dir*(t*.622);
 float steam=fb(mist.xz*.6+.39*mist.y+float2(-s.f.x*.057,0.));
 c+=mix(iceA,moonA,steam)*gauss((h-1.41)*.336)*(.014+.069*side)*steam;
 c+=moonA*(.071+.03*pow(1.-top,2.))*gauss((h-7.97)*.814)*pow(sat(.5+.5*cos(3.*arc)),3.);
 return c;
}
float3 backA(float3 e,float3 d,Style s,float blur){
 if(s.a.x==2.||s.a.x==23.||s.a.x==24.)return vault(e,d,s,blur);
 if(s.a.x==26.)return alcove(e,d,s,blur);
 if(s.a.x==8.)return solar(e,d,s,blur);
 return s.e.x>.5?viaduct(e,d,s,blur):atrium(e,d,s,blur);}
float3 softbox(float3 pos,float3 r,float blur,Style s,HDR hall){
 float3 v=normalize(r+float3(.123*pos.xy,(pos.z-.72)*.173));
 v=spin(v,s.a.z*.145);
 float u=atan2(v.x,abs(v.y)),e=asin(clamp(v.z,-1.,1.));
 float side=v.y<0?-1.:1.;
 float3 img=roomLight(pos,r,1.31+blur*23.3,s,hall)*mix(float3(.84,.846,.93),float3(.97,.932,.856),s.c.z);
 float3 refl=img*(.381+.265*S(-.42,.83,r.z))+float3(.0032,.0041,.006);
 float2 uv=float2(u*side,e);
 float longKey=ribbon(uv-float2(.195,.674),float2(1.53,.121+blur),.55+blur,.072);
 float line1=ribbon(uv-float2(.073,.46),float2(.83,.012+.45*blur),.44+blur,.11);
 float kick=ribbon(uv-float2(1.305,.309),float2(.14+blur,.92),.51+blur,-.47);
 float flank=ribbon(uv-float2(.21,.027),float2(1.61,.022+blur),.42,.021);
 float icebox=ribbon(uv-float2(-.821,.29),float2(.112+blur,1.02),.47+blur,.27);
 float crown=ribbon(v.xy-float2(.0,.05),float2(.91,.151+blur),.61+blur,.126)*S(.33,.73,v.z);
 float qr=abs(length(v.xy)-.695);
 float ring=TA(qr,.009+.43*blur,.025+.98*blur)*S(.42,.64,v.z);
 float3 rim=mix(iceA,torchA,S(-.77,.45,r.x));
 float3 keyColor=mix(float3(.88,.937,1.),float3(1.,.888,.741),s.c.z);
 refl+=((keyColor*(longKey*2.35+line1*3.81+.957*crown)+iceA*(icebox*1.42)+.63*rim*ring*s.d.y)*s.b.x+
         (torchA*kick*3.83+fireA*flank*3.4+iceA*.17*flank)*s.b.y)/(1.+blur*4.75);
 if(s.e.x>.5){
  float tt=min(15.,min((5.6-sign(r.y)*pos.y)/max(.001,abs(r.y)),r.z>0.?(4.55-pos.z)/r.z:80.));
  float3 w=pos+tt*r;
  float flash=TA(sawline((w.x-s.d.x)*.197),.024,.038+blur);
  float band=TA(w.z-1.,.027,.132+blur);
  refl=.32*refl+1.61*iceA*flash+2.82*torchA*band+2.0*iceA*TA(abs(w.y)-2.59,.08,.161+blur)*S(4.,4.3,w.z);
  refl+=zinc*.3*pow(abs(r.x),11.);
 }
 if(s.a.x==2.||s.a.x==23.||s.a.x==24.){
   float band=TA(sawline((u+.347*e-s.a.z*.52)*.87)-.064,.043,.071+.44*blur);
   float slash=TA(sawline((u-.238*e-s.a.z*.18)*.31),.049,.076+.55*blur);
   float bandPower=s.a.x==23. ? S(.018,.31,length(v.xy)) : 1.;
   refl=refl*.56+(band*.66+slash*1.6)*mix(torchA,moonA,S(-.4,.12,r.y))*S(-.91,.74,r.z)*bandPower;
   if(s.a.x==23.){
    float3 top=moonA*.77*gauss((v.y-.39*v.x-.20*s.a.z)*4.73)+torchA*1.23*gauss((v.y-.33*v.x-.26*s.a.z-.182)*29.);
    refl=mix(top+img*.27,refl,S(.044,.31,length(v.xy)));
   }
 }
 if(s.a.x==8.){
   float d=atan2(r.y,r.x)-s.d.z;
   float a=atan2(sin(d),cos(d));
   float el1=asin(clamp(r.z,-1.,1.));
   float q=length(float2(a,el1-.151));
   float disc=1.-S(.009,.016+blur*.28,q);
   float3 dusk=mix(float3(.113,.186,.269),float3(.793,.282,.109),gauss((el1-.121)*6.03)*(.217+.824*exp(-abs(a)*1.42)));
   dusk*=.24+.76*S(-.027,.065,el1);
   dusk+=float3(1.,.612,.263)*(12.4*disc+4.27*exp(-q*15.2)+.19*gauss((el1-.09)*31.2)*exp(-abs(a)));
   refl=refl*.493+dusk*.96;
 }
 if(s.a.x==26.||s.a.x==8.||s.a.x==2.){
   float3 accent=mix(iceA,float3(1.,.693,.374),S(-.32,.734,v.x));
   float overhead=ribbon(v.xy-float2(.08,-.382+.039*s.a.z),float2(.86,.104+.65*blur),.49,-.206)*S(.536,.766,v.z);
   float soft=ribbon(uv-float2(.121,.335),float2(1.96,.166+.61*blur),.79,.061);
   float top=ribbon(uv-float2(.227,.51),float2(1.8,.011+.581*blur),.421,.046);
   float black=ribbon(uv-float2(.017,.163),float2(1.814,.037+.691*blur),.68,.093);
   float stripe=ribbon(uv-float2(.911,.306),float2(.161+.422*blur,1.614),.612,.324);
   float door=s.a.x==26.?.723:(s.a.x==8.?.284:.422);
   refl*=1.-.61*door*sat(black);
   refl+=door*((moonA*(1.16*overhead+.583*soft+1.687*top)+accent*.647*stripe)*s.b.x)/(1.+blur*3.71);
 }
 return refl;
}
