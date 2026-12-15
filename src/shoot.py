from cam import *
from pathlib import Path
from functools import lru_cache
import importlib,time
kind,seq,name,start,stop=sys.argv[1:6]
film=importlib.import_module('film'+kind)
W=int(os.getenv('W',1080))
path=Path('renders')/seq
path.mkdir(exist_ok=True,parents=True)
q=(LightQueue if kind=='B' else Queue)(name,W,film.which)
resume=int(os.getenv('RESUME',0))
total=0;i=0
framefn=lru_cache(96)(film.shot)
for f in range(int(start),int(stop)):
 if (path/f'{f:04d}.png').is_file() and resume:continue
 n,k,shutter=film.sample(f)
 if os.getenv('LITE'):
  if k<=2:n,k=8,1
  else:n,k=(2,6) if k>=14 else (3,3)
 if os.getenv('N'):n,k=map(int,os.getenv('N').split('x'))
 q.send(str(path/f'{f:04d}.png'),framefn,f,n,k,shutter)
 total+=n*k;i+=1
q.close()
print(name,i,total,flush=True)
