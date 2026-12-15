"""Expand the existing four mountain ranges behind the camera for reflections.
The front view and both boundaries are the exact same geometry as in the earlier cut.
"""
from pathlib import Path
import numpy as np
from shop import Metal,unit
from scipy.ndimage import gaussian_filter
from scipy.interpolate import CubicSpline
def panorama():
    src = Path("stage/optic/ranges.bin")
    dest = Path("builds/alpine.bin")
    mesh=Metal()
    faces=np.fromfile(src,dtype='f').reshape(-1,3,8)
    mesh.blocks.append(faces)
    rng=np.random.default_rng(6049)
    for j,(d,steps) in enumerate([(115.,18),(254.,20),(550.,22),(1253.,19)]):
        # Original strip vertices at the two edges.
        side=faces[faces[:,0,3]==38+j].reshape(steps-1,-1,6,8)
        left=np.vstack([side[:,-1,1],side[-1,-1,5]])
        right=np.vstack([side[:,0,0],side[-1,0,2]])
        count=2240
        bearing=np.linspace(1.97,2*np.pi-.37,count)
        drop=np.linspace(-1,.38,steps)
        az,dy=np.meshgrid(bearing,drop)
        def ridge(freq):
            x=np.linspace(1.8,6.1,round(freq*4.3))
            return CubicSpline(x,rng.normal(size=len(x)))(az+.026*dy**2+.007*np.sin(8.*az+dy))
        rough=ridge(5)*.52+ridge(13)*.31+ridge(24)*.18+ridge(68)*.112+ridge(112)*.05+ridge(235)*.026+ridge(513)*.022
        summit=(.044+.016*j)+(.016+.041*j/3)*(.5+.5*np.sin(az*4.532+j*3.04))+.031*rough
        summit+=np.exp(-((az-4.)/.38)**2)*.087*j/3.+np.exp(-((az-5.42)/.22)**2)*.046
        fall=(1.13+.11*rough)*(np.abs(dy+.055*rough)**1.37)
        height=summit-(summit+.081)*fall+rng.normal(0,.00085,dy.shape)
        height[0]=-max(.12,32./d)
        rad=d*(1.+dy*.243+.008*rough)
        for a,ref in [(az-1.97,left),(2*np.pi-.37-az,right)]:
            k=np.exp(-(a/.131)**2)
            t=np.linalg.norm(ref[:,:2],axis=-1)[:,None]
            height=height*(1-k)+k*ref[:,2,None]/t
            rad=rad*(1-k)+k*t
        p=np.stack([rad*np.cos(az),rad*np.sin(az),rad*height],axis=-1)
        p[:,0]=left[:,:3]
        p[:,-1]=right[:,:3]
        n=unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
        n=unit(gaussian_filter(n,sigma=(.67,1.12,0.)))
        n[:,0]=left[:,4:7]
        n[:,-1]=right[:,4:7]
        for i in range(steps-1):
            mesh.strip(p[i],p[i+1],38+j,False,(n[i],n[i+1]))
    mesh.save(dest)
    assert dest.read_bytes()[:src.stat().st_size]==src.read_bytes()
if __name__=='__main__':panorama()
