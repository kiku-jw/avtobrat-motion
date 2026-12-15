// Read back the delivered file using the native Apple playback stack.
#import <Foundation/Foundation.h>
#import <AVFoundation/AVFoundation.h>
#import <CoreMedia/CoreMedia.h>
#import <CoreVideo/CoreVideo.h>
#include <cstdio>
#include <cmath>
static void ensure(bool ok,NSString* reason){
 if(!ok){fprintf(stderr,"%s\n",[(reason?:@"AVFoundation verification failed") UTF8String]);exit(1);}
}
static void verify(NSString *path){
 AVURLAsset *video=[AVURLAsset URLAssetWithURL:[NSURL fileURLWithPath:path] options:@{AVURLAssetPreferPreciseDurationAndTimingKey:@YES}];
 ensure(video.isPlayable,@"Not playable");
 ensure(fabs(CMTimeGetSeconds(video.duration)-30.)<.0005,@"Unexpected length");
 NSArray<AVAssetTrack *> *vt=[video tracksWithMediaType:AVMediaTypeVideo];
 NSArray<AVAssetTrack *> *at=[video tracksWithMediaType:AVMediaTypeAudio];
 ensure(vt.count==1 && at.count==1,@"Audio or video track count");
 ensure(CGSizeEqualToSize(vt[0].naturalSize,CGSizeMake(1080,1350)),@"Unexpected width/height");
 ensure(CGAffineTransformIsIdentity(vt[0].preferredTransform),@"Unexpected matrix");
 ensure(fabs(vt[0].nominalFrameRate-30.)<.004,@"Unexpected FPS");
 long counts[2]={};
 for(int stream=0;stream<2;stream++){
  NSError *e=nil;AVAssetReader *reader=[AVAssetReader assetReaderWithAsset:video error:&e];
  ensure(reader!=nil,e.localizedDescription);
  NSDictionary *fmt=stream?@{AVFormatIDKey:@(kAudioFormatLinearPCM),AVLinearPCMBitDepthKey:@16,AVLinearPCMIsFloatKey:@NO}:@{(NSString*)kCVPixelBufferPixelFormatTypeKey:@(kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange)};
  AVAssetReaderTrackOutput *decoder=[AVAssetReaderTrackOutput assetReaderTrackOutputWithTrack:stream?at[0]:vt[0] outputSettings:fmt];
  decoder.alwaysCopiesSampleData=NO;
  ensure([reader canAddOutput:decoder],@"Format negotiation failed");
  [reader addOutput:decoder];ensure([reader startReading], reader.error.localizedDescription);
  while(1) @autoreleasepool{
   CMSampleBufferRef s=[decoder copyNextSampleBuffer];
   if(!s)break;
   double pts=CMTimeGetSeconds(CMSampleBufferGetPresentationTimeStamp(s));
   if(!stream){
    CVImageBufferRef b=CMSampleBufferGetImageBuffer(s);
    ensure(b!=nil&&CVPixelBufferGetWidth(b)==1080&&CVPixelBufferGetHeight(b)==1350,@"Pixel buffer dimensions");
    ensure(fabs(pts-counts[0]/30.)<.0002,@"Frame presentation timestamp");
    counts[0]++;
   }else{
    const AudioStreamBasicDescription *d=CMAudioFormatDescriptionGetStreamBasicDescription(CMSampleBufferGetFormatDescription(s));
    ensure(d&&d->mChannelsPerFrame==2&&d->mSampleRate==48000,@"Unexpected PCM format");
    counts[1]+=CMSampleBufferGetNumSamples(s);
   }
   CFRelease(s);
  }
  ensure(reader.status==AVAssetReaderStatusCompleted,reader.error.localizedDescription);
 }
 ensure(counts[0]==900&&labs(counts[1]-1440000L)<1024,@"Incomplete media");
 printf("%s  %.3fs  %ld display frames  %ld stereo PCM frames\n",path.lastPathComponent.UTF8String,CMTimeGetSeconds(video.duration),counts[0],counts[1]);fflush(stdout);
}
int main(int argc,char **argv){for(int i=1;i<argc;i++) @autoreleasepool { verify([NSString stringWithUTF8String:argv[i]]); }return 0;}
