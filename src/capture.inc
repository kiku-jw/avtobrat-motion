kernel void draw(Scene scene [[buffer(0)]], Buff geo [[buffer(1)]],device uchar4* out [[buffer(2)]],Params prm [[buffer(3)]],device float4* acc [[buffer(4)]], HDR hall [[texture(0)]], Map marks [[texture(1)]],uint2 pix [[thread_position_in_grid]]){
 uint index=pix.y*uint(prm[0].x)+pix.x;
 uint ns=uint(prm[0].z),step=uint(prm[1].x),steps=uint(prm[1].y),first=uint(prm[1].z),count=uint(prm[1].w);
 Style s={prm[10],prm[11],prm[12],prm[13],prm[14],prm[15]};
 float4 sum=(step==0&&first==0)?float4(0.):acc[index];
 float2 seed=float2(hash21(float2(pix)),hash21(float2(pix.yx+257u)));
 for(uint k=first;k<first+count;k++){
  float i=float(k+step*ns);float2 j=fract(seed+float2(.754877666,.569840296)*i);
  float2 rnd=fract(seed.yx+float2(.6180339,.358372)*i);
  float2 uv=(float2(pix)+j-prm[0].xy*.5)*float2(1.,-1.)/prm[0].x;
  uv*=1.+.012*dot(uv,uv);
  GlassCam ray0=lens(prm,uv,(float(k)+seed.x)/float(ns),rnd);
  float4 L=castView(scene,geo,prm,s,hall,marks,ray0.e,ray0.d,uv,rnd);
  float3 l=clamp(L.rgb*max(s.a.y,0.f),0.f,24.f);
  sum+=float4(select(l,float3(0),isnan(l)),L.w);
 }
 acc[index]=sum*float(step+1==steps&&first+count==ns?1.f/float(ns*steps):1.f);
}
#define BIND device const float4* acc [[buffer(0)]],device uchar4* out [[buffer(1)]],device float4* small [[buffer(2)]],device float4* broad [[buffer(3)]],Params prm [[buffer(4)]],uint2 pix [[thread_position_in_grid]]
int ix(int2 p,int2 sz){p=clamp(p,int2(0),sz-1);return p.x+p.y*sz.x;}
float3 interp(device const float4* buf, float2 st, int2 sz){
 int2 p=int2(floor(st));float2 f=fract(st);
 return mix(mix(buf[ix(p,sz)].xyz,buf[ix(p+int2(1,0),sz)].xyz,f.x),mix(buf[ix(p+int2(0,1),sz)].xyz,buf[ix(p+1,sz)].xyz,f.x),f.y);
}
kernel void gather(BIND){
 int2 wh=int2(prm[0].xy),sz=(wh+3)/4;
 float3 a=0;
 for(int y=0;y<4;y++)for(int x=0;x<4;x++){
  float3 c=acc[ix(4*int2(pix)+int2(x,y),wh)].rgb;
  float b=max(c.r,max(c.g,c.b));
  a+=c*mix(.11,.94,smoothstep(.2,1.83,b))/(1.+.041*b);
 }
 small[ix(int2(pix),sz)]=float4(a*.0625,1.);
}
kernel void scatter(BIND){
 int2 wh=int2(prm[0].xy),sz=(wh+3)/4;int2 p=int2(pix);
 float3 g1=0,g2=0,horiz=0;
 float scale=wh.x/1080.f;
 for(int j=-3;j<=3;j++)for(int i=-3;i<=3;i++){
  float q=float(i*i+j*j);
  g1+=small[ix(p+int2(i,j),sz)].rgb*exp(-q*.306);
 }
 for(int j=0;j<63;j++){
  float t=(j+.5)/63.;float2 r=sp(j*2.39996323)*(.13+t*t*23.7)*scale;
  g2+=interp(small,float2(p)+r,sz);
 }
 for(int j=1;j<=31;j++){
  float t=float(j)/31.;float d=(3.+t*t*103.)*scale;float2 delta=float2(d,0.);
  horiz+=(interp(small,float2(p)+delta,sz)+interp(small,float2(p)-delta,sz))*(1.-t*.91);
 }
 broad[ix(p,sz)]=float4(.68*g1*.101+.32*g2/63.+horiz*.0267*prm[15].z*float3(.81,.925,1.08),1.);
}
kernel void finish(BIND){
 int2 wh=int2(prm[0].xy),sz=(wh+3)/4;int2 p=int2(pix);
 float4 cfg=prm[15];float2 uv=(float2(p)+.5)/float2(wh)-.5;
 float3 c=acc[ix(p,wh)].rgb;
 float dd=dot(uv,uv);float2 offset=uv*dd*(2.13*wh.x/1080.f);
 c.r=mix(c.r,interp(acc,float2(p)+offset,wh).r,.64);
 c.b=mix(c.b,interp(acc,float2(p)-offset,wh).b,.74);
 float3 scatter=interp(broad,(float2(p)+.5)*.25-.5,sz);
 c+=scatter*cfg.y;
 float3 warm=float3(1.025,.978,.947),cool=float3(.961,.994,1.04);
 c*=mix(warm,cool,cfg.w)*exp(-1.18*dd);
 float lum=luminance(c);
 c=mix(c,float3(lum),.027+.37*smoothstep(1.32,9.2,lum));
 float3 v=ACES(.952*c);
 v=1.055*pow(v,float3(1./2.4))-.055;
 v=mix(v,float3(luminance(v)),.071);
 v=max(v,.0f);
 float3 lift=mix(float3(.013,.019,.025),float3(.009,.019,.029),cfg.w);
 v=v*(1.-lift)+lift;
 float grain=hash21(float2(pix)+fract(cfg.x*.361)*487.)+hash21(float2(pix.yx)+.87+fract(cfg.x*.0271)*732.)-1.;
 v+=grain*(.0048+.0081*sqrt(saturate(luminance(v))));
 out[ix(p,wh)]=uchar4(saturate(float4(v,1.))*255.+.5);
}
