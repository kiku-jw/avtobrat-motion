import numpy as np
import sys
from pathlib import Path
def split():
 m=np.memmap('assets/auto.bin.ao',mode='r',dtype=np.float32).reshape(-1,3,8)
 mid=m[:,0,3].astype(int)
 front=m[:,:,0].mean(1)<0
 xc=np.where(front,-1.428,1.238); zc=np.where(m[:,:,1].mean(1)>0,.337,.342)
 rim=(np.isin(mid,[1,2,3,4,8,22]))&(abs(m[:,:,0].mean(1)-xc)<.367)&(abs(m[:,:,2].mean(1)-zc)<.4)
 with open('assets/bmw.bin','wb') as f:
  m[~rim].tofile(f);f.write(Path('assets/plate.bin').read_bytes())
 for i in [0,1]:
  a=m[rim&(front==i)].copy()
  a[:,:,0]-= -1.428 if i else 1.238
  a[:,:,2]-=np.where(a[:,:,1]>0,.337,.342)
  a.tofile('assets/running%d.bin'%i)
  print(i,a.shape,(a[:,:,0].min(),a[:,:,0].max()),a[:,:,2].min(),a[:,:,2].max())
if __name__=='__main__':split()
