from pathlib import Path
from functools import lru_cache
import numpy as np
import scipy.signal as sig
import ctypes as C
from math import gcd
from shutil import which
import subprocess as sp
S=48000
MUSIC={}
class INFO(C.Structure):
 _fields_=[('frames',C.c_int64),('sr',C.c_int),('ch',C.c_int),('format',C.c_int),('sections',C.c_int),('seekable',C.c_int)]
from ctypes.util import find_library
import os
lib=os.getenv('SNDFILE_LIB') or find_library('sndfile')
if not lib and Path('/opt/homebrew/lib/libsndfile.dylib').exists():lib='/opt/homebrew/lib/libsndfile.dylib'
if not lib:raise RuntimeError('Install libsndfile or set SNDFILE_LIB to its absolute path')
sf=C.CDLL(lib)
sf.sf_open.argtypes=[C.c_char_p,C.c_int,C.POINTER(INFO)]
sf.sf_open.restype=C.c_void_p
sf.sf_readf_float.argtypes=[C.c_void_p,C.c_void_p,C.c_int64]
sf.sf_readf_float.restype=C.c_int64
sf.sf_close.argtypes=[C.c_void_p]
def pth(id):
 local=Path('stage/library/fx')/(str(id)+'.mp3')
 if local.exists():return local
 return MUSIC[id] if id in MUSIC else Path('library/fx')/(str(id)+'.mp3')
def tosr(x,source,out):
 if source==out:return x
 g=gcd(source,out);return sig.resample_poly(x,out//g,source//g,axis=0,window=('kaiser',9.1)).astype('f')
@lru_cache(32)
def audio(id):
 info=INFO()
 file=pth(id)
 handle=sf.sf_open(str(file).encode(),16,C.byref(info))
 if not handle:
  return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(file),'-c:a','pcm_f32le','-ar',str(S),'-ac','2','-f','f32le','-']),'<f4').reshape((-1,2))
 try:
  assert info.sr>0 and info.ch in (1,2) and 0<info.frames<info.sr*500
  buf=np.empty((info.frames,info.ch),'f')
  n=sf.sf_readf_float(handle,buf.ctypes.data_as(C.c_void_p),info.frames); buf=buf[:n]
  if info.ch==1:buf=np.column_stack((buf,buf))
  return tosr(buf,info.sr,S)
 finally:sf.sf_close(handle)
def pk(x):return float(np.max(np.abs(x)))
def db(x):return 20*np.log10(1.e-9+x)
def rms(x):return np.sqrt(np.mean(np.square(x)))
def amp(a):return 10.**(a/20.)
