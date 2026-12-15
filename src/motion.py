import skia as sk
import numpy as np, os,sys,math,functools
from pathlib import Path
from math import *
from cam import sat, smooth, ease, out, into, mix, ramp
from PIL import Image
cache=functools.lru_cache
W,H=1080.,1350.
R=sk.Rect.MakeXYWH
FONTS={'mb':'Montserrat-Bold.otf','me':'Montserrat-ExtraBold.otf'}
@cache(18)
def font(key):
 filename=FONTS[key]
 folder='Roboto' if filename.startswith('Roboto') else 'Montserrat'
 path=Path(__file__).resolve().parents[1]/'fonts'/folder/filename
 if not path.is_file():raise FileNotFoundError(path)
 face=sk.Typeface.MakeFromFile(str(path))
 if not face:raise RuntimeError(f'Cannot load {filename}')
 f=sk.Font(face,1000)
 f.setSubpixel(True);f.setLinearMetrics(True);f.setHinting(sk.FontHinting.kNone)
 return f
@cache(2048)
def glyph(ft,ch):
 f=font(ft);code=f.unicharToGlyph(ord(ch))
 if not code:raise ValueError(f'Missing glyph {ft}, {ch}')
 path=f.getPath(code) if not ch.isspace() else None
 return path,f.getWidths([code])[0]
@cache(500)
def shape(txt,ft,tracking):
 dx=0.;full=sk.Path();letters=[];j=0
 for c in txt:
  p,w=glyph(ft,c)
  if p is not None:
   full.addPath(p,dx,0);letters.append((p,dx,w,c,j));j+=1
  dx+=w+tracking
 box=full.computeTightBounds()
 return full,letters,box
def rgba(c,a=1):
 if isinstance(c,str):c=int(c.lstrip('#'),16)
 return (int(round(sat(a)*255))<<24)|(int(c)&0xffffff)
def paint(c='ffffff',a=1,stroke=0,shader=None,blend=None,blur=0,cap=None):
 p=sk.Paint(AntiAlias=True,Color=rgba(c,a))
 if stroke:
  p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(stroke);p.setStrokeJoin(sk.Paint.kRound_Join)
 if shader:p.setShader(shader)
 if blend:p.setBlendMode(blend)
 if blur>0:p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,blur))
 if cap:p.setStrokeCap(cap)
 return p
def stops(cs):
 return [rgba(*v) if isinstance(v,tuple) else rgba(v) for v in cs]
plus=sk.BlendMode.kPlus;screen=sk.BlendMode.kScreen
def linear(x0,y0,x1,y1,cs,st=None):
 return sk.GradientShader.MakeLinear([sk.Point(x0,y0),sk.Point(x1,y1)],stops(cs),st)
def rad(x,y,r,cs,st=None):
 return sk.GradientShader.MakeRadial(sk.Point(x,y),r,stops(cs),st)
def rect(c,x,y,w,h,col,a=1,shader=None,blend=None,stroke=0,radius=0):
 if a<=0 or w<=0 or h<=0:return
 p=paint(col,a,stroke,shader,blend)
 if radius:c.drawRoundRect(R(x,y,w,h),radius,radius,p)
 else:c.drawRect(R(x,y,w,h),p)
def fill(c,col,a=1,shader=None,blend=None):
 if a>0:c.drawPaint(paint(col,a,shader=shader,blend=blend))
def line(c,x,y,x2,y2,w,col,a=1,blend=None,cap=None):
 if a>0 and w>0:c.drawLine(x,y,x2,y2,paint(col,a,w,blend=blend,cap=cap))
def circle(c,x,y,r,col,a=1,stroke=0,shader=None,blend=None):
 if a>0 and r>0:c.drawCircle(x,y,r,paint(col,a,stroke,shader,blend))
def oval(c,x,y,rx,ry,col,a=1,sw=0,shader=None,blend=None):
 if a>0 and rx>0 and ry>0:c.drawOval(R(x-rx,y-ry,2*rx,2*ry),paint(col,a,sw,shader,blend))
def glow(c,x,y,rx,ry,col,a=1,blend=screen):
 if a<=0:return
 c.save();c.translate(x,y);c.scale(rx,ry)
 s=rad(0,0,1.,[col,(col,.466),(col,.10),(col,0.)],[0,.314,.706,1])
 c.drawRect(R(-1,-1,2,2),paint('ffffff',a,shader=s,blend=blend));c.restore()
def stroke(c,pts,col,a=1,w=1,close=False,blend=None,cap=None):
 if not pts or a<=0:return
 p=sk.Path();p.moveTo(*pts[0])
 for pt in pts[1:]:p.lineTo(*pt)
 if close:p.close()
 c.drawPath(p,paint(col,a,w,blend=blend,cap=cap))
def poly(c,pts,col,a=1,shader=None,blend=None):
 if a<=0:return
 p=sk.Path();p.moveTo(*pts[0])
 for pt in pts[1:]:p.lineTo(*pt)
 p.close();c.drawPath(p,paint(col,a,shader=shader,blend=blend))
def arc(c,x,y,r,start,span,sw,col,a=1,cap=None):
 if sw>0 and abs(span)>.005 and r>0 and a>0:c.drawArc(R(x-r,y-r,r*2,r*2),start,span,False,paint(col,a,sw,cap=cap))
def stripe(c,x,y,w,h,k,col,a=1):
 poly(c,[(x+k*h,y),(x+w+k*h,y),(x+w,y+h),(x,y+h)],col,a)
def slashes(c,x,y,w,h,col,a=1,k=.42,n=3,gap=.28):
 h=max(1,h);t=(w-h*k)/(n+(n-1)*gap)
 for i in range(n):stripe(c,x+i*t*(1+gap),y,t,h,k,col,a)
def measure(txt,ft,h,tr=0):
 z=shape(txt,ft,tr)[2];return z.width()/z.height()*h
def typepath(c,txt,x,y,w,h,col='ffffff',ft='mb',tr=-15,skew=0,a=1,sw=0,shader=None,blend=None,fx=None,clip=False,angle=0,blur=0,mode='draw'):
 if a<.001 or w<.1 or h<.1 or not txt:return
 full,letters,b=shape(txt,ft,tr);scaleY=h/b.height();scaleX=(w-abs(skew)*h)/b.width()
 if scaleX<.0001:return
 c.save()
 if angle:c.rotate(angle,x+w*.5,y+h*.5)
 if clip:c.clipRect(R(x-3,y-2,w+6,h+4),doAntiAlias=True)
 c.translate(x+max(0.,skew*h),y);c.skew(-skew,0);c.scale(scaleX,scaleY);c.translate(-b.left(),-b.top())
 p=paint(col,a,sw/sqrt(scaleX*scaleY),shader,blend,blur=blur/sqrt(scaleX*scaleY))
 if fx is None:
  if mode=='draw':c.drawPath(full,p)
  else:
   pt=sk.Path();full.transform(c.getTotalMatrix(),pt);c.restore();return pt
 else:
  count=len(letters)
  for g,dx,width,ch,i in letters:
   tx,ty,sx,sy,rot,alpha=fx(i,count)
   if alpha<=.002 or sx<.0001 or sy<.0001:continue
   c.save();c.translate(dx+tx/scaleX,ty/scaleY);cx=width*.5;cy=b.centerY()
   c.translate(cx,cy);c.rotate(rot);c.scale(sx,sy);c.translate(-cx,-cy)
   p.setAlphaf(sat(a*alpha));c.drawPath(g,p);c.restore()
 c.restore()
def word(c,txt,x,y,w,h,col='ffffff',ft='mb',tr=-15,skew=0,a=1,sw=0,angle=0,**kw):
 return typepath(c,txt,x-w/2,y-h/2,w,h,col,ft,tr,skew,a,sw,angle=angle,**kw)
def copy(c,txt,x,y,h,col='ffffff',ft='mb',tr=78,a=1,align=.5,width=None,**kw):
 if a<.003 or h<1:return
 w=measure(txt,ft,h,tr) if width==None else width
 return typepath(c,txt,x-w*align,y-h/2,w,h,col,ft,tr,a=a,**kw)
def enter(progress,h,offset=.41,sgn=1,mode=0,late=0.,bend=0.):
 def fx(i,n):
  k=i/(n-1) if n>1 else 0
  if sgn<0:k=1.-k
  t=sat((progress-offset*k)/(1.-offset))
  b=sat(t);v=1-out(b,3);ex=(late-offset*(1.-k))/(1.-offset)
  q=into(ex,3)
  if mode==0:return (0,h*(v-q)*1.12*sgn,1.,1.-.22*v,0,1.)
  if mode==1:return ((v-q)*h*1.17*sgn,0,1-.77*v,1.+.5*v,bend*v,ramp(b,0,.32)*(1-q))
  if mode==2:return (0,(q-v)*.33*h,.11+.89*(1-v),1.-.84*v+.144*sin(pi*b),bend*v,1.-v)
  if mode==3:return (0,(v-q)*h*.43*(-1)**i,1.-.45*v,1.+.37*v,bend*v,1.-v)
  if mode==4:return (0,0,1-.45*v,1+v*2.,(i-n*.5)*v*bend,(1-v)*(1-q))
 return fx
def punch(c,txt,x,y,w,h,t,col='ffffff',ft='mb',skew=0.,tr=-15,dur=.85,mode=0,sgn=1,a=1.,late=0.,stagger=.38,angle=0.,bend=0,**kw):
 if t<0 or a<=0:return
 fx=enter(t/max(.001,dur),h,stagger,sgn,mode,late,bend) if t<dur or late>0 else None
 return word(c,txt,x,y,w,h,col,ft,tr,skew,a,fx=fx,clip=(mode==0),angle=angle,**kw)
def ruler(c,x,y,w,n,h,col,opacity=1,start=0):
 t=sk.Path()
 for i in range(n+1):
  u=(i+start)%n;k=(i+start)//n
  ht=1 if i%10==0 else .57 if i%5==0 else .29
  tx=x+w*u/n;t.moveTo(tx,y);t.lineTo(tx,y+h*ht)
 c.drawPath(t,paint(col,opacity,1.7))
def gate(c,x,y,w,h,d,sw,col,a=1):
 path=sk.Path()
 for px,dx in [(x,1),(x+w,-1)]:
  for py,dy in [(y,1),(y+h,-1)]:
   path.moveTo(px,py+d*dy);path.lineTo(px,py);path.lineTo(px+d*dx,py)
 c.drawPath(path,paint(col,a,sw))
def mark(c,x,y,r,col,a=1):
 line(c,x-r,y,x+r,y,2,col,a);line(c,x,y-r,x,y+r,2,col,a)
def graphic(c,img,a=1,x=0,y=0,w=W,h=H,mode=None):
 if img is None or a<.001:return
 p=paint('ffffff',a,blend=mode)
 c.drawImageRect(img,R(x,y,w,h),sk.SamplingOptions(sk.FilterMode.kLinear),p)
def framebuf(w):
 arr=np.zeros((int(w*1.25),w,4),'uint8')
 info=sk.ImageInfo.Make(w,int(w*1.25),sk.ColorType.kRGBA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
 surface=sk.Surface.MakeRasterDirect(info,arr)
 c=surface.getCanvas();c.scale(w/W,w/W);return surface,c,arr
def fileimg(fn):
 if not Path(fn).exists():return None
 return sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(fn)))
def composepng(draw,fn,w,im,f):
 surf,c,arr=framebuf(w)
 draw(c,im,f);surf.flushAndSubmit();Image.fromarray(arr[:,:,:3]).save(fn,compress_level=1)
