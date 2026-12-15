// Ice cave, free sky, and arctic studio luminaires
constant float3 ink(.0021,.0039,.012);
constant float3 sea(.132,.399,.671);
constant float3 blueIce(.058,.333,.941);
constant float3 glacier(.431,.79,.988);
constant float3 mist(.751,.897,.99);
constant float3 pearl(.94,.962,1.);
constant float3 violet(.399,.479,.871);
float3 glint(float3 p,float3 r,Style s,HDR hall,float broad=.03){
 float3 v=normalize(yaw(r,s.a.z*.277)+p*.42);
 float2 q=float2(atan2(v.x,abs(v.y)),asin(clamp(v.z,-1.,1.)));
 float side=sign(v.y);
 q.x*=side;
 float3 world=roomLight(p,r,1.2+17.*broad,s,hall);
 float stripe=ribbon(q-float2(.112,.612),float2(1.45,.093+broad),.48,-.41);
 float h=ribbon(q-float2(-.582,-.126),float2(.071+broad,1.42),.58,-.112);
 float k=ribbon(q-float2(.641,.231),float2(.157+broad,1.186),.32,.41);
 float edge=TA(q.y+.18+.28*q.x,.026,.066+broad);
 float blaze=smoothstep(.39,.97,abs(v.z))*pow(max(.0,.69+.31*cos(q.x*4.1+.69)),4.3);
 float3 light=pearl*(stripe*4.6+6.82*k+.48*edge)+glacier*(h*3.7+blaze*2.61);
 float3 c=world*mist*(.26+.42*s.a.w)*s.b.x;
 c+=float3(.005,.019,.033)+sea*(.07+.31*S(.04,.91,v.z))+s.a.w*mist*(.09+.61*sat(.67+v.z));
 c+=light*(.56+.44*s.b.y)/(1.+3.12*broad);
 c+=violet*.67*pow(sat(v.y),4.);
 return c;
}
float lineB(float val,float low,float high){return 1.-S(low,high,abs(val));}
float skyhills(float x,float t){
 float a=noise(float2(4.73*x,1.13+.71*t));
 float h=.45*noise(float2(10.13*x,.642+t))+.21*noise(float2(21.87*x,.237))+.115*noise(float2(46.98*x,.24))+.041*noise(float2(123.4*x,1.213))+.018*noise(float2(221.*x,2.4));
 return .16*(.72*a+h)-.056;
}
// Low afternoon light over glacial ridges with a little drifting snow.
float3 skylineB(float3 eye,float3 direction,Style s,float softness){
 float a=atan2(direction.x,direction.y);
 float h=asin(clamp(direction.z,-1.,1.));
 float z=h+.009*eye.z;
 float x=a+.028*eye.x;
 float2 q=float2(x,z);
 float time=s.f.x;
 float key=s.a.x==16.?.524: s.a.x==15.?.381:.677;
 float2 dist=q-float2(key,.167);
 float radius=length(dist);
 float luminanceSun=exp(-5.73*radius);
 float2 surface=float2(x,z);
 float clouds=fb(surface*float2(1.13,6.88)+float2(-.043*time,1.187));
 float3 sky=mix(float3(1.07,1.32,1.61),float3(.034,.118,.289),S(-.047,.327,z));
 sky=mix(sky,sky*1.239+.168*pearl,S(.32,.964,clouds));
 float3 sun=float3(1.61,1.278,.958);
 float heat=S(.466,.996,s.a.w);
 float beam=noise(float2(dist.x*68.,.293))*gauss(dist.x*6.18);
 float glare=gauss(dist.y*256.)*gauss(dist.x*4.);
 sky+=sun*(luminanceSun*.981+13.*exp(-radius*79.)+.091*glare+.13*beam*luminanceSun)*(.09+.698*heat);
 if(s.a.x==16.||s.a.x==18.){
   float disc=1.-S(.026,.029,radius);
   sky+=float3(2.4,1.67,1.11)*(disc*6.74+.706*exp(-11.31*radius)+.173*exp(-4.89*abs(dist.y)-2.3*abs(dist.x)));
   sky=mix(sky,float3(.078,.244,.471)*(.37+clouds),S(.11,.36,z)*.54);
  }
 float zfar=skyhills(x+.742,.71)+.017;
 float mid=skyhills(x*1.46+21.45,.831)*.85;
 float near1=skyhills(x*1.18+.131,1.943)*.61-.031;
 float cold=clouds*.34;
 float face=fb(float2(71.*x+31.*z,-11.*x+16.*z));
 float high=noise(float2(124.*x-16.*z,z*67.));
 float t=1.-S(-.003-.03*softness,.009+.019*softness,z-zfar);
 sky=mix(sky,mix(glacier,mist,.682)*(.95+face*.38+.6*luminanceSun),.647*t);
 float3 ridge=mix(sea*.86,mist*.91,S(.272,.838,.27*face-.026*high+.37));
 float r=1.-S(-.002-.03*softness,.006+.02*softness,z-mid);
 sky=mix(sky,ridge*.746+sun*luminanceSun*.174,r*.731);
 float span=1.-S(-.002-.04*softness,.004+.031*softness,z-near1);
 sky=mix(sky,ridge*.661+z*.362,.66*span);
 float fog=gauss((z+.025)*11.07);
 sky=mix(sky,(mist+.463*sun*luminanceSun)*1.043,fog*(s.a.x==16.?.453:.744));
 float farColor=.132+.867*S(.228,.91,s.a.w);
 if(s.a.x==18.)sky=mix(sky,mix(glacier,pearl,.73),S(.14,.341,z)*.81);
 return sky*farColor;
}

float3 polaris(float3 eye,float3 dir,Style s,float soft=0.){
 float phi=atan2(dir.x,dir.y);
 float alt=asin(clamp(dir.z,-1.,1.));
 float2 ray=float2(phi,alt);
 float time=s.f.x;
 float x=phi+eye.x*.163;
 float y=alt+eye.z*.091;
 float2 p=float2(x,y);
 float cloud=fb(rot(p+float2(.096*time,-.047*time),-.741)*float2(2.1,7.17));
 float3 dark=mix(ink,float3(.0038,.016,.041),sat(.31+.62*cloud));
 float3 teal=mix(sea,glacier,.502+.367*sin(1.91*x+1.071));
 float shot=s.a.z;
 float r1=abs(x*.72-y*1.46+.217-.111*shot);
 float r2=abs(x*1.087+y*.28-.31+.033*shot);
 float glow=.66*gauss(r1*3.8)+.36*gauss(r2*9.11);
 float3 fog=teal*(.019+.135*glow)*(.146+.82*cloud);
 fog+=violet*.047*(.5+.5*sin(2.147*x-2.681*y))*gauss((y+.22)*6.);
 float3 theatre=dark+fog;
 float2 pt=float2(x+.018*time,y);
 float rayangle=pt.x+.811*pt.y;
 float banklight=.5+.5*cos(rayangle*23.3+.642);
 float shaft1=.114*pow(banklight,5.2)*gauss((y-.13)*4.6)*S(.023,.43,abs(x));
 theatre+=sea*shaft1;
 float mag=length((p-float2(-.771,.302))*float2(.65,1.08));
 float shaft=.13*pow(sat(.497+.497*cos(6.13*x+3.81*y+.39)),5.)*gauss((y-.223)*3.283);
 theatre+=glacier*(.11*exp(-mag*2.91)+shaft)*s.b.w;
 float glow2=gauss((y-.034)*4.69);
 float pulse=gauss((x-.142-.218*shot)*4.89);
 float bank=pow(max(.001,.5+.5*sin(6.4*p.x+.82*p.y+1.01)),4.1);
 float3 portal=mix(blueIce*.039,glacier*.162,bank);
 portal+=mist*(.586+1.18*pulse)*glow2*(.66+.47*cloud);
 float3 brilliant=mix(mist*1.31,float3(.142,.362,.693),S(-.02,.44,alt));
 float3 sunleak=float3(1.,.894,.794);
 float sun=length(float2(x+.311+.054*shot,y-.19));
 brilliant+=sunleak*(4.36*exp(-sun*14.1)+.32*exp(-sun*2.6));
 brilliant*=.553+.671*cloud;
 float z2=y-.011-.018*sin(x*4.118);
 if(s.a.w>.25){
  float r=skyhills(x,.29);
  float d1=1.-S(-.008-.12*soft,.021+.12*soft,z2-r);
  float d2=1.-S(-.004-.074*soft,.016+.074*soft,z2-skyhills(x,.91)+.022);
  float surface=fb(p*45.+float2(shot*.002,1.91));
  float angle=smoothstep(.267,.584,surface);
  float3 grey=mix(sea*.61,mist*.971,angle)*(.715+.336*cloud);
  brilliant=mix(brilliant,mix(mist,grey,.58),d1*.721);
  brilliant=mix(brilliant,grey*.72,d2*.68);
  brilliant=mix(brilliant,mist*1.18,.64*gauss((y-.025)*16.));
  portal+=sea*.127*d2+glacier*.129*d1;
 }
 float sky=s.a.w;
 float3 c=mix(theatre,portal,S(.04,.568,sky));
 c=mix(c,brilliant,S(.53,.99,sky));
 float3 main=mix(glacier,pearl,sky);
 if(s.a.x>=15.&&s.a.x<=18.){
  float3 land=skylineB(eye,dir,s,soft);
  c=mix(c,land,S(.23,.78,s.a.w));
 }
 c+=main*(.23+2.24*sky)*s.e.z*gauss(length(p-float2(.114,.184))*4.144);
 return c;
}
