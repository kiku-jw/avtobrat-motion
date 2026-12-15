"""Flatten one tread period into a height field. Generate a separate embossed type die.
Both are read with anisotropic filtering from the 3D ground shader."""
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageFont, ImageDraw
from scipy.ndimage import gaussian_filter
from scipy.interpolate import LinearNDInterpolator, griddata
cv2.setNumThreads(1)
size=4096
atlas=np.zeros((size,size),'u1')
scale=16384
pitch=.31596*2*np.pi/66
h=512;w=3584
width=.21875
stamp=np.zeros((h,w),'f')
for row,num in enumerate([714,918,1026]*2):
 x=np.fromfile('stage/ice/tread%d.bin'%row,'f')[:num*24].reshape(-1,8)
 phi=np.arctan2(x[:,0],x[:,2])/(2*np.pi)*66
 d=x[:,1]/width+.5
 r=(np.linalg.norm(x[:,[0,2]],axis=1)*1000)
 # Maximum pressure depths after displacement. Taper each outer shoulder.
 m=np.clip((r-308.32+.00029*(x[:,1]*1.e3)**2)/7.65,0.,1.)
 xy=np.unique(np.column_stack([d,phi,m]),axis=0)
 lo=int(xy[:,0].min()*w)-1; hi=int(xy[:,0].max()*w)+2
 # Barycentric height across each triangle, avoid bridging cuts in the mesh.
 for X,Y,Z in np.stack([d,phi,m],axis=1).reshape(-1,3,3):
  edges=np.stack([Y-X,Z-X])
  trans=edges[:,:2]*[w,h]
  if abs(np.linalg.det(trans))<.003:continue
  inv=np.linalg.inv(trans)
  f=X[:2]*[w,h]
  left,top=np.floor(f+np.minimum(0,trans.min(0))).astype(int)
  right,bottom=np.ceil(f+np.maximum(0,trans.max(0))).astype(int)
  xx=np.arange(left,right)+.5-f[0]; yy=np.arange(top,bottom)+.5-f[1]
  a=xx[None,:]*inv[0,0]+yy[:,None]*inv[1,0]
  b=xx[None,:]*inv[0,1]+yy[:,None]*inv[1,1]
  v,u=np.nonzero((a>=-1e-6)&(b>=-1e-6)&(a+b<=1.000001))
  rr=X[2]+a[v,u]*edges[0,2]+b[v,u]*edges[1,2]
  idx=((v+top)%h,u+left)
  stamp[idx]=np.maximum(stamp[idx],rr)
soft=gaussian_filter(stamp,4.2,mode='wrap')
atlas[:1536,256:3840]=np.tile(np.rint(255*soft).astype('u1'),(3,1))
plate=Image.new('L',(3584,1536),0)
draw=ImageDraw.Draw(plate)
font=ImageFont.truetype('fonts/Montserrat/Montserrat-ExtraBold.otf',946)
x1,y1,x2,y2=draw.textbbox((0,0),'7 мм',font=font)
draw.text(((3584-x2-x1)//2,(1536-y2-y1)//2),'7 мм',fill=255,font=font)
glyph=np.array(plate)
glyph=cv2.resize(glyph,(3584,1536),interpolation=cv2.INTER_CUBIC)
dist=cv2.distanceTransform(255-glyph,cv2.DIST_L2,5)-cv2.distanceTransform(glyph,cv2.DIST_L2,5)
# Exact signed distance at the glyph edge (pixels within a 10mm band).
atlas[2048:3584,256:3840]=np.round(255*np.clip(.5-dist/288,0,1)).astype('u1')
atlas.tofile('stage/lake.gray')
cv2.imwrite('tests/press.png',cv2.resize(atlas,(512,512),interpolation=cv2.INTER_AREA))
