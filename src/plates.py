"""Read each 30-frame clean RGB plate without a further lossy colour transform."""
import numpy as np,subprocess as sp
from pathlib import Path
from functools import lru_cache
import cv2 as cv
cv.setNumThreads(1)
@lru_cache(2)
def packet(kind,index):
    name=Path(f'renders/{kind}-plates/{index:04d}.mkv')
    if not name.exists():raise FileNotFoundError(name)
    return name
def frames(kind,requested=None,fmt='rgb24',size=None):
    if requested is None:requested=range(900)
    chan=4 if fmt=='rgba' else 3
    requested=sorted(set(requested))
    if not requested:return
    idx=sorted(set(f//30*30 for f in requested))
    for start in idx:
        src=packet(kind,start)
        todo=[f for f in requested if start<=f<start+30]
        cmd=['ffmpeg','-nostdin','-v','error','-threads','2','-i',str(src),'-filter_threads','2']
        select='' if len(todo)==30 else 'select='+ '+'.join(f'eq(n\\,{f-start})'for f in todo)
        scale='scale=%d:-1:flags=lanczos'%size if size else ''
        filters=','.join(t for t in (select,scale)if t)
        if filters:cmd+=['-vf',filters]
        cmd+=['-fps_mode','passthrough','-pix_fmt',fmt,'-f','rawvideo','pipe:1']
        w=size or 1080;h=round(w*1.25);stride=h*w*chan
        with sp.Popen(cmd,stdout=sp.PIPE,bufsize=stride*2)as proc:
            for f in todo:
                im=proc.stdout.read(stride)
                if len(im)!=stride:raise RuntimeError((kind,f,len(im),stride))
                yield f,np.frombuffer(im,'uint8').reshape(h,w,chan)
            assert not proc.stdout.read(1)
            assert proc.wait()==0
def examine(k,frames_list,name,w):
    dest=Path('renders')/name
    dest.mkdir(exist_ok=True)
    for f,img in frames(k,frames_list,size=w,fmt='bgr24'):
        cv.imwrite(str(dest/f'{f:04d}.png'),img,[cv.IMWRITE_PNG_COMPRESSION,1])
if __name__=='__main__':
    import sys
    k,name,w=sys.argv[1:4]
    examine(k,list(map(int,sys.argv[4:])),name,int(w))
