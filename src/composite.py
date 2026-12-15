"""Both deliverables are encoded from a single 1080x1350 RGB composite, never from one another."""
import os,sys,time,subprocess as sp
import cv2 as cv
from lettering import *
from plates import frames
cv.setNumThreads(1)

# Limit replacement to the three approved regions. Unchanged plates are decoded
# straight from the previous cut, new camera frames stay lossless until encode.
RANGES=((0,12),(647,759),(810,900))
def retouched():
 first=0
 for start,stop in RANGES:
  if first<start:
   yield from frames('A',range(first,start),fmt='rgba')
  for f in range(start,stop):
   file=Path('renders/pickups')/f'{f:04d}.png'
   img=cv.imread(str(file),cv.IMREAD_UNCHANGED)
   if img is None or img.shape!=(1350,1080,4):
    raise ValueError(str(file))
   yield f,cv.cvtColor(img,cv.COLOR_BGRA2RGBA)
  first=stop
 assert first==900

def as_skia(rgba):
 return sk.Image.fromarray(rgba,colorType=sk.ColorType.kRGBA_8888_ColorType,
        alphaType=sk.AlphaType.kOpaque_AlphaType,copy=False)
def paintframe(k,f,source,surf,c,arr):
 # Temporal shutter on animated glyphs only; the photographed scene has its own lens samples.
 img=as_skia(source)
 assert img.width()==1080 and img.height()==1350
 b=f*(64. if k=='A' else 70.)/900.
 if (k=='A' and (12.02<b<21.23 or 25.89<b<30.46 or 34.04<b<37.94 or 54.03<b<58.19)) or (k=='B' and (9.59<b<15.51 or 24.01<b<39.98 or 46.91<b<53.92)):
  return source
 samples=3
 acc=np.zeros_like(arr,dtype=np.uint16)
 for j in range(samples):
  t=f+((j+.5)/samples-.5)*.363
  shot(c,img,t,k)
  surf.flushAndSubmit()
  cv.add(acc,arr,dst=acc,dtype=cv.CV_16U)
 return cv.convertScaleAbs(acc,alpha=1./samples)
def flags(q,maxr,buf,threads):
 return ['-an','-c:v','libx264','-threads:v',str(threads),'-preset','slow','-profile:v','high','-level:v','4.1','-pix_fmt','yuv420p','-crf',str(q),'-maxrate',maxr,'-bufsize',buf,
 '-x264-params','aq-mode=3:aq-strength=0.74:deblock=-1,-1:rc-lookahead=48:colorprim=bt709:transfer=bt709:colormatrix=bt709',
 '-g','60','-video_track_timescale','30000','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-movflags','+faststart+write_colr']
