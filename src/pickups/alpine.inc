// Dusk radiance in world space, independent of the studio lighting rig.
// The specular ray can see all four ranges, including the hills behind the camera.
float3 sunBearing(Style s){return float3(sp(s.d.z)*cos(.151),sin(.151));}
float3 passSky(float3 p,float3 r,Style s,float blur){
 float up=r.z;
 float yaw=atan2(r.y,r.x);
 float az=acos(clamp(cos(yaw-s.d.z),-1.,1.));
 float3 sky=0.;
 float front=1.-S(.72,1.68,az);
 if(front>.0)sky=solar(p,r,s,blur);
 if(front<1.){
  float2 pt=r.xy*float2(1.93,1.21)+float2(.0019*s.f.x+.647*up,up*6.713);
  float wind=fb(pt*1.324);
  float vapour=fb(pt*float2(2.78,2.91)+wind*.861);
  float bands=S(.379,.655,wind*.68+.32*vapour);
  float3 horizon=mix(float3(1.394,.539,.167),float3(.991,.675,.393),S(.91,2.731,az));
  float3 blue=mix(float3(.422,.616,.916),float3(.046,.107,.218),S(.146,.761,up));
  float3 civil=mix(horizon,blue,S(.067,.348,up+.067*(wind-.5)));
  float3 clouds=mix(float3(.396,.274,.323),float3(.045,.087,.171),S(.137,.483,up));
  civil=mix(civil,clouds,bands*.83*S(.14,.393,up));
  civil+=float3(1.,.741,.46)*.674*gauss((up-.221-.082*wind)*15.31)*(.472+.52*vapour);
  sky=mix(civil,sky,front);
 }
 // Cloud azimuth becomes ill-defined at the zenith. Blend to planar cloud
 // coordinates as the reflection travels up the windshield.
 float2 ceiling=r.xy*3.73+float2(.082*s.f.x,.972);
 float zenith=fb(ceiling*float2(.46,1.52)+.441*fb(ceiling*2.2));
 float3 vault=mix(float3(.036,.068,.108),float3(.163,.206,.282),S(.189,.822,zenith));
 return mix(sky,vault,S(.42,.815,r.z));
}
float3 passScatter(float3 p,float3 r,float blur,Style s){
 float3 sun=sunBearing(s);
 float z=r.z;
 float sky=S(-.071-blur*.86,.212+blur*.76,z);
 float a=sat(dot(sun,r));
 float sunSide=pow(a,9.);
 float3 warm=float3(1.,.43,.125);
 float3 land=mix(float3(.036,.043,.061),float3(.208,.097,.063),sunSide);
 float3 ground=float3(.044,.034,.031)*(.78+.32*z)+warm*(.079+.21*sunSide)*gauss((z+.142)*4.77)*pow(sat(dot(sun.xy,r.xy)),6.);
 land=mix(ground,land,S(-.319,-.017,z));
 float3 zenith=float3(.068,.123,.236);
 float3 view=mix(float3(.474,.502,.587),zenith,S(.144,.713,z));
 view+=warm*(.29*gauss((z-.164)*4.732)+.82*sunSide+1.36*pow(a,76.));
 float3 colour=mix(land,view,sky);
 return colour;
}
float3 passGround(float3 p,float3 r,Style s){
 float t=p.z/max(.001,-r.z);
 float2 st=p.xy+t*r.xy;
 float f=fb(st*1.77+7.46);
 float wet=S(.29,.697,fb(rot(st,.722)*float2(.711,2.31)+.83*noise(st*6.2)));
 float3 sky=passScatter(p,reflect(r,Z),.12,s);
 float3 asphalt=float3(.026,.023,.026)*(.58+.79*f);
 float3 colour=asphalt+sky*(.087+.38*pow5(1.+r.z))*(.338+.78*wet);
 float2 edge=max(abs(st)-float2(1.71,.737),.0);
 colour*=1.-.948*exp(-4.71*length(edge));
 return mix(colour,float3(.031,.028,.025),S(11.,28.,t));
}
float3 passRidge(Texel h,float3 r,Style s){
 float3 mountain=hills(h,r,s);
 float back=1.-S(-.218,.619,dot(r,sunBearing(s)));
 float height=S(-.033,.147,r.z);
 float3 blue=float3(.017,.028,.05)+float3(.071,.081,.105)*height;
 return mix(mountain,blue+.309*mountain,back*.893);
}
float3 passCoat(Texel h,float3 dir,Style s,float3 env,float3 baseSpec,float lit){
 float3 n=h.n,p=h.p;
 float3 sun=sunBearing(s);
 float mu=sat(-dot(dir,n));
 float rim=pow5(1.-mu);
 float facing=sat(dot(n,sun));
 float3 r=reflect(dir,n);
 float nearSun=sat(dot(r,sun));
 float flake=hash21((h.local.xy+h.local.z*float2(.343,1.9))*1660.);
 float metallic=.927+.139*flake;
 float edge=S(-.29,.49,n.z);
 float sky=sat(.46+.51*n.z-.15*n.y);
 float side=sat(-.26*n.x-.83*n.y+.171*n.z);
 float upper=S(-.074,.242,n.z);
 float floorOcclusion=S(.163,.548,p.z);
 float occ=(.47+.53*floorOcclusion)*(.449+.551*sky);
 float3 amber=float3(1.,.562,.228);
 float gain=.385;
 float3 deep=float3(.824,.041,.0029);
 float3 pigment=mix(deep,float3(1.,.166,.011),.119*rim+.437*upper+.23*edge);
 float3 tint=mix(float3(1.,.124,.009),float3(1.,.391,.077),.69*rim+.21*upper);
 float3 irradiance=float3(.021,.025,.031)+float3(.187,.209,.228)*sky*sky;
 irradiance+=float3(.064,.059,.054)*side*(.44+.56*sky);
 irradiance+=amber*(.412+.89*facing)*lit*facing;
 float variation=.419+.72*upper+.18*side;
 float3 base=pigment*irradiance*occ*variation;
 float grazing=sat(1.-mu);
 float3 broad=baseSpec*tint*(.089+.126*grazing);
 float3 shoulder=amber*tint*lit*pow(nearSun,142.)*(.57+.68*rim);
 float3 fine=tint*pow(flake,9.)*(.009+.083*luminance(baseSpec)+.214*lit*facing);
 float F=.044+.647*rim;
 // Separate the neutral reflection on the lacquer from the tinted return in the aluminium flake.
 float3 silver=env*F*(2.81+.71*gain)*mix(.546,1.,S(-.06,.132,r.z));
 float3 colour=env*tint*(.217+.26*gain)*(.631+.43*sky);
 float3 heat=amber*pow(nearSun,21.)*rim*.462*sat(n.z*2.21);
 heat+=amber*lit*pow(nearSun,1627.)*(.372+1.39*rim);
 float3 coat=silver+colour+heat;
 float3 c=coat+(base+broad*occ+shoulder+fine*occ)*(1.-.46*F)*metallic;
 float t=.712;
 float3 fire=float3(1.,.106,.0051);
 float bottom=1.-S(.21,.481,p.z);
 float shade=S(-.115,.183,n.z);
 float ember=exp(-abs(r.z-.21)*7.33)*sat(.833+.85*n.z);
 c*=float3(1.061-.056*bottom,.962-.063*bottom,.899-.041*bottom);
 c*=1.-t*(.217-.145*shade+.115*bottom);
 c+=t*(.041+.098*ember)*fire*occ*(.43+.79*upper)*(.54+.62*lit);
 c+=t*fire*baseSpec*(.055+.193*ember)*(.433+.687*upper);
 c+=t*float3(1.,.776,.473)*lit*(.127+.54*pow(nearSun,48.))*rim;
 float ao=.75*pow(h.ao,1.32)+.25*S(.0,.861,h.ao);
 if(p.z<.435&&p.x<-1.8&&abs(p.y)<.38&&p.x>-2.08)ao*=.16;
 return c*ao;
}
