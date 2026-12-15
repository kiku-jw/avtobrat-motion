#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <simd/simd.h>
#include <png.h>
#include <fstream>
#include <iostream>
#include <vector>
#include <string>
#include <sys/stat.h>
#include <algorithm>
#include <chrono>
#include <cmath>
using namespace std;
using F4=simd_float4;
static double startTime=chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count();
static double timer(){return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count()-startTime;}
static void check(bool success,const char* msg){ if(!success){cerr<<msg<<"\n";exit(2);} }
static void saveRGBA(const char* name,int w,int h,unsigned char *raw){
 string temp=string(name)+".part";
 auto f=fopen(temp.c_str(),"wb");check(f,"can't write PNG");
 auto p=png_create_write_struct(PNG_LIBPNG_VER_STRING,nullptr,nullptr,nullptr);
 auto info=png_create_info_struct(p);png_init_io(p,f);
 png_set_compression_level(p,1);
 png_set_filter(p,PNG_FILTER_TYPE_BASE,PNG_FILTER_SUB);
 png_set_IHDR(p,info,w,h,8,PNG_COLOR_TYPE_RGBA,PNG_INTERLACE_NONE,PNG_COMPRESSION_TYPE_DEFAULT,PNG_FILTER_TYPE_DEFAULT);
 png_write_info(p,info);for(int i=0;i<h;i++) png_write_row(p,raw+i*w*4);
 png_write_end(p,info);png_destroy_write_struct(&p,&info);fclose(f);check(!rename(temp.c_str(),name),"rename error");
}
static id<MTLAccelerationStructure> accel(id<MTLDevice> dev,id<MTLCommandQueue> queue,MTLAccelerationStructureDescriptor *desc){
 auto sizes=[dev accelerationStructureSizesWithDescriptor:desc];
 id<MTLAccelerationStructure> as=[dev newAccelerationStructureWithSize:sizes.accelerationStructureSize];
 auto scratch=[dev newBufferWithLength:max(NSUInteger(1),sizes.buildScratchBufferSize) options:MTLResourceStorageModePrivate];
 auto cmd=[queue commandBuffer];auto enc=[cmd accelerationStructureCommandEncoder];
 [enc buildAccelerationStructure:as descriptor:desc scratchBuffer:scratch scratchBufferOffset:0];
 [enc endEncoding];[cmd commit];[cmd waitUntilCompleted];if(cmd.error){NSLog(@"%@",cmd.error);exit(2);}return as;
}
int main(int argc,const char**argv){ @autoreleasepool {
 check(argc>=3,"usage: trace shader.metal shots.txt");
 id<MTLDevice> dev=MTLCreateSystemDefaultDevice();check(dev&&dev.supportsRaytracing,"device has no raytracing");
 id<MTLCommandQueue> queue=[dev newCommandQueue];
 NSError *err=nil;NSString *src=[NSString stringWithContentsOfFile:[NSString stringWithUTF8String:argv[1]] encoding:NSUTF8StringEncoding error:&err];
 MTLCompileOptions *options=[MTLCompileOptions new];
 id<MTLLibrary> lib=[dev newLibraryWithSource:src options:options error:&err];
 if(err)NSLog(@"%@",err);
 if(!lib)return 2;
 id<MTLComputePipelineState> ps=[dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"draw"] error:&err];
 if(!ps){NSLog(@"%@",err);return 2;}
 ifstream in(argv[2]);int W,H,meshCount;in>>W>>H>>meshCount;
 bool packed=W<0;W=abs(W);
 check(meshCount>0&&meshCount<=1024&&W>0&&H>0,"bad input");
 vector<string> files(meshCount);vector<int> offsets(meshCount),ntri(meshCount);NSUInteger bytes=0;
 for(int i=0;i<meshCount;i++){
  in>>files[i];struct stat sb{};check(!stat(files[i].c_str(),&sb),"missing geometry");
  offsets[i]=int(bytes/96);ntri[i]=int(sb.st_size/96);check(ntri[i]*96==sb.st_size,"bad file size");bytes+=sb.st_size;
 }
 auto geo=[dev newBufferWithLength:bytes options:MTLResourceStorageModeShared];check(geo!=nil,"could not allocate geometry");
 NSMutableArray<id<MTLAccelerationStructure>> *bottom=[NSMutableArray array];
 for(int i=0;i<meshCount;i++){@autoreleasepool{
  auto f=fopen(files[i].c_str(),"rb");check(f&&fread((char*)geo.contents+offsets[i]*96,96,ntri[i],f)==ntri[i],"bad mesh");fclose(f);
  auto triangles=[MTLAccelerationStructureTriangleGeometryDescriptor descriptor];triangles.vertexBuffer=geo;triangles.vertexStride=32;triangles.vertexBufferOffset=offsets[i]*96;triangles.vertexFormat=MTLAttributeFormatFloat3;triangles.triangleCount=ntri[i];triangles.opaque=YES;
  auto desc=[MTLPrimitiveAccelerationStructureDescriptor descriptor];desc.geometryDescriptors=@[triangles];auto blas=accel(dev,queue,desc);[bottom addObject:blas];
 }}
 if(argc>4&&string(argv[3])=="pre"){
  auto bakePS=[dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"bake"] error:&err];
  if(!bakePS){NSLog(@"%@",err);return 2;}
  for(int i=0;i<meshCount;i++){@autoreleasepool{
   auto cmd=[queue commandBuffer];auto en=[cmd computeCommandEncoder];[en setComputePipelineState:bakePS];
   [en setAccelerationStructure:bottom[i] atBufferIndex:0];[en setBuffer:geo offset:0 atIndex:1];
   simd_uint4 args={(unsigned)(offsets[i]*3),(unsigned)(ntri[i]*3),(unsigned)atoi(argv[4]),(unsigned)(argc>5)};
   [en setBytes:&args length:sizeof(args) atIndex:2];
   [en dispatchThreads:MTLSizeMake(ntri[i]*3,1,1) threadsPerThreadgroup:MTLSizeMake(128,1,1)];
   [en endEncoding];[cmd commit];[cmd waitUntilCompleted];if(cmd.error){NSLog(@"%@",cmd.error);return 3;}
   FILE *fw=fopen((files[i]+".ao").c_str(),"wb");check(fw,"cannot write bake");fwrite((char*)geo.contents+offsets[i]*96,96,ntri[i],fw);fclose(fw);
   cout<<"Baked "<<files[i]<<" in "<<timer()<<"s"<<endl;
  }}
  return 0;
 }
 // Panoramic plate in scene linear light. Build the specular mip chain once per reel.
 const char *path=getenv("LIGHT_MAP"); if(!path)path="library/light/hangar_interior.raw";
 auto texdesc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA16Float width:2048 height:1024 mipmapped:YES];
 texdesc.storageMode=MTLStorageModeShared;
 texdesc.usage=MTLTextureUsageShaderRead;
 auto lighting=[dev newTextureWithDescriptor:texdesc];check(lighting!=nil,"Failed to create reflection texture");
 {
   auto srcLight=fopen(path,"rb");check(srcLight!=nullptr,"Missing light texture");
   vector<uint16_t> l(2048*1024*4);check(fread(l.data(),2,l.size(),srcLight)==l.size(),"Cannot read reflection map");fclose(srcLight);
   [lighting replaceRegion:MTLRegionMake2D(0,0,2048,1024) mipmapLevel:0 withBytes:l.data() bytesPerRow:2048*8];
   auto cm=[queue commandBuffer];auto op=[cm blitCommandEncoder];[op generateMipmapsForTexture:lighting];[op endEncoding];[cm commit];[cm waitUntilCompleted];check(!cm.error,"Mip generation failed");
 }
 auto stamp=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatR8Unorm width:4096 height:4096 mipmapped:YES];
 stamp.storageMode=MTLStorageModeShared;stamp.usage=MTLTextureUsageShaderRead;
 auto marks=[dev newTextureWithDescriptor:stamp];
 { vector<uint8_t> l(4096*4096);
   auto f=fopen(getenv("FROST")?"stage/lake.gray":"stage/atlas.gray","rb"); if(f){check(fread(l.data(),1,l.size(),f)==l.size(),"stamp");fclose(f);}
   [marks replaceRegion:MTLRegionMake2D(0,0,4096,4096) mipmapLevel:0 withBytes:l.data() bytesPerRow:4096];
   auto cm=[queue commandBuffer];auto op=[cm blitCommandEncoder];[op generateMipmapsForTexture:marks];[op endEncoding];[cm commit];[cm waitUntilCompleted];check(!cm.error,"decals");}
 int sw=(W+3)/4,sh=(H+3)/4;
 auto bloomA=[dev newBufferWithLength:sw*sh*16 options:MTLResourceStorageModePrivate];
 auto bloomB=[dev newBufferWithLength:sw*sh*16 options:MTLResourceStorageModePrivate];
 auto pre=[dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"gather"] error:&err];if(!pre){NSLog(@"%@",err);return 3;}
 auto blur=[dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"scatter"] error:&err];if(!blur){NSLog(@"%@",err);return 3;}
 auto post=[dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"finish"] error:&err];if(!post){NSLog(@"%@",err);return 3;}
 auto pix=[dev newBufferWithLength:W*H*4 options:MTLResourceStorageModeShared];
 auto acc=[dev newBufferWithLength:W*H*16 options:MTLResourceStorageModePrivate];cout<<"Scene "<<bytes/96<<" tris, "<<W<<"x"<<H<<", prepared in "<<timer()<<"s"<<endl;
 string filename;int frame=0,steps,ns;auto arguments=[dev newBufferWithLength:sizeof(F4)*(16+4*8192) options:MTLResourceStorageModeShared]; F4 *data=(F4*)arguments.contents;string prev;id<MTLAccelerationStructure> tlas=nil;
 MTLSize tgroup=MTLSizeMake(8,8,1),grid=MTLSizeMake(W,H,1);
 while(in>>filename>>ns>>steps){@autoreleasepool{
  check(ns>0&&steps>0,"bad sampling");double t0=timer();
  for(int step=0;step<steps;step++){@autoreleasepool{
   int n;in>>n;check(n>0&&n<=8192,"bad instance count");data[0]={(float)W,(float)H,(float)ns,(float)n};data[1]={(float)step,(float)steps,0,0};
   vector<float> psPacked;
   if(packed){
     in.get();in.read((char*)(data+2),sizeof(F4)*14);
     psPacked.resize(n*13);in.read((char*)psPacked.data(),52*n);check(in.good(),"read transforms");
   }else for(int i=2;i<16;i++){float x,y,z,w;in>>x>>y>>z>>w;data[i]={x,y,z,w};}
   vector<MTLAccelerationStructureInstanceDescriptor> is(n);
   for(int i=0;i<n;i++){
    int which;if(packed)which=int(psPacked[i*13]);else in>>which;check(which>=0&&which<meshCount,"mesh index");
    is[i].accelerationStructureIndex=which;is[i].mask=255;is[i].options=MTLAccelerationStructureInstanceOptionOpaque;
    for(int k=0;k<4;k++){
     float x,y,z;
     if(packed){auto p=psPacked.data()+i*13+1+k*3;x=p[0];y=p[1];z=p[2];}
     else in>>x>>y>>z;check(in.good(),"bad matrix");
     is[i].transformationMatrix.columns[k]=MTLPackedFloat3Make(x,y,z);
     data[16+4*i+k]={x,y,z,k==3?float(offsets[which]):(k==0?float(which):0.f)};
    }
   }
   string key(reinterpret_cast<char*>(is.data()),is.size()*sizeof(is[0]));
   if(key!=prev||!tlas){
    auto array=[dev newBufferWithBytes:is.data() length:is.size()*sizeof(is[0]) options:MTLResourceStorageModeShared];
    auto instances=[MTLInstanceAccelerationStructureDescriptor descriptor];instances.instanceDescriptorBuffer=array;instances.instancedAccelerationStructures=bottom;instances.instanceCount=n;
    tlas=accel(dev,queue,instances);prev=key;
   }
   // Split long paths into small dispatches so a busy desktop stays interactive.
   int chunk=max(1,min(ns,W>1300?2:6));
   for(int k=0;k<ns;k+=chunk){ @autoreleasepool{
    data[1].z=k;data[1].w=min(chunk,ns-k);
    auto cmd=[queue commandBuffer];auto en=[cmd computeCommandEncoder];[en setComputePipelineState:ps];[en setTexture:lighting atIndex:0];[en setAccelerationStructure:tlas atBufferIndex:0];[en setBuffer:geo offset:0 atIndex:1];[en setBuffer:pix offset:0 atIndex:2];[en setBuffer:arguments offset:0 atIndex:3];[en setTexture:marks atIndex:1];
    [en setBuffer:acc offset:0 atIndex:4];for(id<MTLAccelerationStructure> bb in bottom)[en useResource:bb usage:MTLResourceUsageRead];
    [en dispatchThreads:grid threadsPerThreadgroup:tgroup];[en endEncoding];[cmd commit];[cmd waitUntilCompleted];if(cmd.error){NSLog(@"%@",cmd.error);return 3;}
   }}
  }}
  { auto cmd=[queue commandBuffer];
    for(int i=0;i<3;++i){
     auto en=[cmd computeCommandEncoder];[en setComputePipelineState:i==0?pre:i==1?blur:post];
     [en setBuffer:acc offset:0 atIndex:0];[en setBuffer:pix offset:0 atIndex:1];[en setBuffer:bloomA offset:0 atIndex:2];[en setBuffer:bloomB offset:0 atIndex:3];[en setBuffer:arguments offset:0 atIndex:4];
     [en dispatchThreads:i==2?grid:MTLSizeMake(sw,sh,1) threadsPerThreadgroup:tgroup];[en endEncoding];}
    [cmd commit];[cmd waitUntilCompleted];if(cmd.error){NSLog(@"%@",cmd.error);return 3;}
  }
  double tr=timer();saveRGBA(filename.c_str(),W,H,(unsigned char*)pix.contents);
  cout<<++frame<<" "<<filename<<" gpu "<<tr-t0<<" total "<<timer()-t0<<" elapsed "<<timer()<<endl;
 }}
 return 0;}}
