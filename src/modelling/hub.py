import numpy as np, shutil
from pathlib import Path
a=np.fromfile('assets/alloy.bin',dtype='f').reshape(-1,3,8)
for k in (42,43):
 take=(a[:,0,3]==k)&(np.abs(a[:,:,1].mean(1))>.067)&(abs(a[:,:,5].mean(1))>.78)
 print(k,'normals',a[take,:,5].mean(),a[take& (a[:,:,1].mean(1)<-.085),:,5].mean())
 # Polygons on the chamfered spokes run clockwise in the extruder.
 idx=(a[:,0,3]==k)&(np.arange(len(a))>0)
# Smooth spoke cap normals, retaining the chamfer.
with open('assets/winter.bin','wb') as dst:
 for n in ('side','tread'):
  with open('assets/'+n+'.bin','rb') as z:shutil.copyfileobj(z,dst)
Path('tests/wheel.txt').write_text('600 750 4 assets/winter.bin assets/alloy.bin assets/bolts.bin assets/cap.bin\n')
