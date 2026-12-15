#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <vector>
#include <string>
#include <filesystem>
using namespace std;
struct Point{float x,y,z,m,nx,ny,nz,ao;};
using Tri=array<Point,3>;
using Edge=array<Point,2>;
const int N=60;
const double from=-2.344, to=2.187, delta=(to-from)/N;
double s(Point p){return p.x+.327*(p.z-.8);}
double cross(Point a,Point b,Point c){return double(b.y-a.y)*(c.z-a.z)-double(b.z-a.z)*(c.y-a.y);}
Point lerp(Point p,Point q,double k){
 Point res=p;
 float* a=&res.x;float* b=&q.x;
 for(int j=0;j<8;j++)a[j]=float(a[j]+(b[j]-a[j])*k);
 return res;
}
vector<Point> clip(const vector<Point>& src,double bound,int sign,vector<Point>*section){
 vector<Point> ret;Point u=src.back();double a=(s(u)-bound)*sign;
 for(auto v:src){
  double b=(s(v)-bound)*sign;
  if((a>=0)!=(b>=0)){
   Point h=lerp(u,v,a/(a-b));ret.push_back(h);
   if(section)section->push_back(h);
  }
  if(b>=0)ret.push_back(v);
  u=v;a=b;
 }
 return ret;
}
vector<Point> hull(vector<Point> v){
 sort(v.begin(),v.end(),[](Point a,Point b){return a.y!=b.y?a.y<b.y:a.z<b.z;});
 vector<Point> a;
 for(int j=0;j<2;++j){size_t base=a.size();
  for(auto p:v){
   while(a.size()>=base+2&&cross(a[a.size()-2],a.back(),p)<=1.0e-10)a.pop_back();
   a.push_back(p);
  }
  a.pop_back();reverse(v.begin(),v.end());
 }
 return a;
}
void save(const char*file, vector<Tri>&tris){
 FILE *f=fopen(file,"wb");if(!f)abort();fwrite(tris.data(),sizeof(Tri),tris.size(),f);fclose(f);
}
vector<Tri> slabs[N];
vector<Point> cuts[N+1];
int main(){
 filesystem::create_directories("stage/scan");
 FILE*f=fopen("library/coupe.bin","rb");Tri t;
 while(fread(&t,sizeof(t),1,f)==1){
  double mn=min({s(t[0]),s(t[1]),s(t[2])}), mx=max({s(t[0]),s(t[1]),s(t[2])});
  int lo=clamp(int((mn-from)/delta),0,N-1),hi=clamp(int((mx-from)/delta),0,N-1);
  if(lo==hi){slabs[lo].push_back(t);continue;}
  for(int i=lo;i<=hi;++i){
   vector<Point> p(t.begin(),t.end());
   if(i>lo)p=clip(p,from+i*delta,1,&cuts[i]);
   if(i<hi&&!p.empty())p=clip(p,from+(i+1)*delta,-1,nullptr);
   for(int j=2;j<int(p.size());++j)slabs[i].push_back({p[0],p[j-1],p[j]});
  }
 }
 fclose(f);
 for(int i=1;i<N;i++){
  if(cuts[i].size()<4)continue;
  auto poly=hull(cuts[i]);Point center={};
  for(Point v:poly){center.x+=v.x;center.y+=v.y;center.z+=v.z;}
  center.x/=poly.size();center.y/=poly.size();center.z/=poly.size();
  for(int j=0;j<2;j++){
   float sign=j?-1:1;
   auto coat=[&](Point x,float weight){
    x.x-=sign*.00041f;
    x.nx=.950f*sign;x.ny=0;x.nz=.3104f*sign;
    x.m=56;x.ao=weight;return x;
   };
   for(int k=0;k<poly.size();k++){
    Point a=poly[k],b=poly[(k+1)%poly.size()];
    Point c=lerp(a,center,.026),d=lerp(b,center,.026);
    slabs[i-1+j].push_back({coat(a,1.),coat(b,1.),coat(c,.824)});
    slabs[i-1+j].push_back({coat(c,.824),coat(b,1.),coat(d,.824)});
    slabs[i-1+j].push_back({coat(c,.824),coat(d,.824),coat(center,.0)});
   }
  }
 }
 for(int i=0;i<N;i++){
  if(slabs[i].empty()){printf("empty slice %d\n",i);return 1;}
  char path[64];snprintf(path,sizeof(path),"stage/scan/x%02d.bin",i);save(path,slabs[i]);
 }
 for(int w=0;w<2;w++){
  auto file=string("assets/running")+to_string(w)+".bin";f=fopen(file.c_str(),"rb");vector<Tri> parts[2];
  while(fread(&t,sizeof(t),1,f)==1)parts[t[0].y>0].push_back(t);
  fclose(f);
  for(int i=0;i<2;i++)save((string("stage/scan/w")+to_string(w)+to_string(i)+".bin").c_str(),parts[i]);
 }
 printf("cut %d sections and 4 chassis rollers\n",N);
}
