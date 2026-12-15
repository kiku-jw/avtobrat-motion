#include <metal_stdlib>
#include <metal_raytracing>
using namespace metal;
using namespace raytracing;
typedef instance_acceleration_structure Scene;
typedef intersector<triangle_data,instancing> Tracer;
typedef intersector<triangle_data,instancing>::result_type Hit;
typedef const device float4* Params;
struct Vertex {float4 p; float4 n;};
struct Texel {float3 p,n,local,localN;float ao;uint mid;uint which;uint id;};
struct Style {float4 a,b,c,d,e,f;};
constant float PI=3.14159265f;
constant float3 X(1.,0.,0.), Y(0.,1.,0.), Z(0.,0.,1.);
float sq(float a){return a*a;}
float pow5(float a){return sq(sq(a))*a;}
float luminance(float3 v){return dot(v,float3(.2126,.7152,.0722));}
float2 rot(float2 a,float ang){float c=cos(ang),s=sin(ang);return float2(c*a.x-s*a.y,c*a.y+s*a.x);}
float3 spin(float3 a,float ang){return float3(rot(a.xy,ang),a.z);}
float hash21(float2 p){float3 p3=fract(float3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float2 disk(float x,float y){return float2(cos(y*6.28318531),sin(y*6.28318531))*sqrt(x);}
float noise(float2 p){float2 i=floor(p);float2 f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash21(i),hash21(i+float2(1,0)),f.x),mix(hash21(i+float2(0,1)),hash21(i+1.),f.x),f.y);}
float3 tonemap(float3 v){
 v=max(v,0.f);
 float3 mapped=clamp((v*(2.51*v+.03))/(v*(2.43*v+.59)+.14),0.f,1.f);
 float k=smoothstep(.84,5.4,max(max(v.r,v.g),v.b));
 mapped=mix(mapped,float3(1.),.045*k);
 return clamp(1.055*pow(mapped,float3(1./2.4))-.055,0.f,1.f);
}
Texel sampleTriangle(Hit hit,float3 ro,float3 rd,const device Vertex *geo,Params prm){
 Params tr=prm+16+hit.instance_id*4;
 uint index=(uint(tr[3].w)+hit.primitive_id)*3;
 Vertex a=geo[index],b=geo[index+1],c=geo[index+2];
 float2 uv=hit.triangle_barycentric_coord;
 float4 n=a.n*(1.-uv.x-uv.y)+b.n*uv.x+c.n*uv.y;
 float3 local=a.p.xyz*(1.-uv.x-uv.y)+b.p.xyz*uv.x+c.p.xyz*uv.y;
 float3 nor=normalize(tr[0].xyz*n.x+tr[1].xyz*n.y+tr[2].xyz*n.z);
 if(dot(nor,rd)>0)nor=-nor;
 return {ro+rd*hit.distance,nor,local,normalize(n.xyz),saturate(n.w),uint(a.p.w+.5),uint(tr[0].w+.5),hit.instance_id};
}
float ribbon(float2 uv,float2 size,float b,float tilt=0.){
 float2 q=rot(uv,tilt)/size;
 float e=1.-smoothstep(1.-b,1.+b,abs(q.y));
 return e*(1.-smoothstep(.58,1.15,abs(q.x)))*(1.+.48*q.y);
}
float3 roomLight(float3 p, float3 raydir, float mip, Style s, texture2d<half> hall){
 constexpr sampler linearRepeat(coord::normalized, s_address::repeat, t_address::clamp_to_edge,filter::linear, mip_filter::linear);
 float3 v=normalize(raydir+float3(p.xy*.079,(p.z-.90)*.087));
 float2 st=float2(.5+(atan2(v.y,v.x)+s.d.w+.041*s.a.z)/6.2831853,.5-asin(clamp(v.z,-1.f,1.f))*.31830989);
 float3 c=float3(hall.sample(linearRepeat,st,level(mip)).rgb);
 return c;
}

typedef texture2d<half> HDR;
typedef texture2d<float> Map;
float3 world(float3 p,float3 dir,float mip,Style s,HDR hall){return roomLight(p,dir,mip,s,hall);}
float2 sp(float x){ return float2(cos(x),sin(x));}
float3 sd3(float3 p){return p*p;}
float4 ck(float3 c,float t=1.){return float4(c,t);}
float3 yaw(float3 p,float theta){return spin(p,theta);}
float S(float a,float b,float x){return smoothstep(a,b,x);}
float sat(float x){return saturate(x);}
float gauss(float x){return exp(-x*x);}
float sawline(float x){return abs(fract(x+.5)-.5);}
float TA(float d,float l=.005,float r=.012){return 1.-smoothstep(l,r,abs(d));}
float3 hsvScreen(float3 x,float3 y){return 1.-(1.-x)*(1.-y);}
float fb(float2 xy){return .54*noise(xy)+.283*noise(rot(xy*2.12,.412))+.123*noise(rot(xy*4.989,-.815))+.054*noise(xy*9.381);}
float NM(float3 pt){return noise(pt.xy+pt.z*float2(.318,1.823));}
float tag(Map marks,float2 p,float lod=0.){
 constexpr sampler tex(coord::normalized,address::clamp_to_edge,filter::linear, mip_filter::linear);
 return marks.sample(tex,p*(1./4096.),level(lod)).r;
}
float3 ACES(float3 v){
  v=max(v,0.f);
  return saturate((v*(2.51*v+.03))/(v*(2.43*v+.59)+.14));
}
typedef const device Vertex* Buff;
struct GlassCam{float3 e,d;};
GlassCam lens(Params prm,float2 uv,float u,float2 rnd){
 float4 org=mix(prm[2],prm[6],u),fw=mix(prm[3],prm[7],u);
 float3 right=mix(prm[4],prm[8],u).xyz;float3 up=mix(prm[5],prm[9],u).xyz;
 float2 ap=disk(rnd.x,rnd.y)*fw.w;
 float3 off=(right*ap.x*.843+up*ap.y)/length(right);
 float3 dir=normalize(fw.xyz+uv.x*right+uv.y*up-off/max(.00001f,org.w));
 return {org.xyz+off,dir};
}
