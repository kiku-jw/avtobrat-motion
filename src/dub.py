"""Stereo edit and printmaster. 48 kHz, floating point throughout. All sounds are recordings.
The music is edited only for placement in the films. No music-only exports."""
from media import *
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.io import wavfile
import json,os,math,sys
from fractions import Fraction

N=30*S
def fade(z,tin=.008,tout=.05):
 a=min(len(z),round(tin*S));b=min(len(z),round(tout*S))
 if a:z[:a]*=np.sin(np.linspace(0,np.pi*.5,a))[:,None]**2
 if b:z[-b:]*=np.cos(np.linspace(0,np.pi*.5,b))[:,None]**2
 return z
def eq(z,band):
 if band is None:return z
 sos=[]
 for k,hz,g,q in band:
  if k in ('high','low'):
   sos.extend(sig.butter(round(q),hz,btype=k,fs=S,output='sos'))
  else:
   A=10**(g/40); w=2*np.pi*hz/S; c=np.cos(w); a=np.sin(w)/(2*q)
   if k=='peak':bi=[1+a*A,-2*c,1-a*A,1+a/A,-2*c,1-a/A]
   elif k=='hs':
    t=2*np.sqrt(A)*a; u=A+1;v=A-1
    bi=[A*(u+v*c+t),-2*A*(v+u*c),A*(u+v*c-t),u-v*c+t,2*(v-u*c),u-v*c-t]
   elif k=='ls':
    t=2*np.sqrt(A)*a; u=A+1;v=A-1
    bi=[A*(u-v*c+t),2*A*(v-u*c),A*(u-v*c-t),u+v*c+t,-2*(v+u*c),u+v*c-t]
   else:raise RuntimeError(k)
   sos.append(np.asarray(bi)/bi[3])
 return sig.sosfilt(np.array(sos),z,axis=0).astype('f') if sos else z
def hp(hz,q=2):return ('high',hz,0,q)
def lp(hz,q=2):return ('low',hz,0,q)
def bell(hz,db,q=.81):return ('peak',hz,db,q)
def hi(hz,db,q=.707):return ('hs',hz,db,q)
def bass(hz,db,q=.707):return ('ls',hz,db,q)
def L(x):
 # ITU-R BS.1770 at 48k (two front channels).
 sos=np.array([[1.53512485958697,-2.69169618940638,1.19839281085285,1,-1.69065929318241,.73248077421585],
               [1,-2,1,1,-1.99004745483398,.99007225036621]])
 y=sig.sosfilt(sos,x,axis=0)
 n=len(y)//4800
 e=np.sum(y[:n*4800].reshape(n,4800,2)**2,axis=(1,2))/4800.
 W=np.convolve(e,np.ones(4)*.25,'valid')
 val=lambda q:-.691+10*np.log10(np.maximum(1.e-12,q))
 W=W[val(W)>-70]; W=W[val(W)>val(np.mean(W))-10]
 return val(W.mean())
def truepeak(z):
 return db(max(pk(tosr(z[max(i-1000,0):i+S*5+1000],S,S*4)) for i in range(0,len(z),S*5)))
def ceiling(x,ceildb=-1.94):
 # Linked lookahead gain. Predict intersample overshoots on the 4x interpolant.
 peak=[]
 for i in range(0,len(x),5*S):
  start=max(i-640,0)
  y=tosr(x[start:i+5*S+640],S,S*4)[4*(i-start):4*(i-start+5*S)]
  peak.append(np.abs(y.reshape((-1,4,2))).max(axis=(1,2)))
 p=np.concatenate(peak)
 p=maximum_filter1d(p,size=round(.012*S))
 over=np.maximum(db(p)-ceildb,0.)
 # Anticipate the transient by 4 ms; 50 ms release, extended when dense.
 cv=uniform_filter1d(over,round(S*.006))
 d=uniform_filter1d(maximum_filter1d(over,round(S*.061),origin=round(S*.022)),round(.021*S))
 ctl=uniform_filter1d(np.maximum(cv, .84*d),round(.0016*S))
 return x*amp(-ctl[:,None]),[round(float(np.max(ctl)),2), round(float(np.mean(ctl)),3),round(float((ctl>.2).mean()*100),1)]
def drift(z,pan):
 # constant-power pan. Preserve source stereo information.
 if pan is None:return z
 if isinstance(pan,(float,int)):pan=(pan,pan)
 p=np.linspace(pan[0],pan[1],len(z))
 z*=np.stack((np.cos((1+p)*np.pi*.25),np.sin((1+p)*np.pi*.25)),axis=1)*np.sqrt(2.)
 return z
def lvl(z): # 50 ms RMS, 10 ms hop
 d=2*(S//100)
 e=np.mean(np.square(z[:len(z)//d*d].reshape(-1,d,2)),axis=(1,2))
 return float(db(np.sqrt(np.max(np.convolve(e,np.ones(3)/3.,'valid'))))) if len(e) else db(rms(z))
def patch(x,t,y):
 start=round(t*S);end=start+len(y)
 lo=max(0,start);hi=min(end,len(x))
 if hi>lo:x[lo:hi]+=y[lo-start:hi-start]
class Mix:
 def __init__(self,id,bpm):
  self.id=id;self.P=60/bpm;self.N=N
  self.music=np.zeros((N,2),'f');self.fx=np.zeros_like(self.music)
  self.cues=[];self.used=set()
 def secs(self,b):return b*self.P
 def at(self,id,when,anchor,before,after,lev,speed=1.,pan=0.,band=None,ins=.007,outs=.036,room=0.,label='',env=None):
  # 'when' is in beats. 'anchor' is a specific transient, measured in source seconds.
  lo=max(0,round((anchor-before)*S));hi=round((anchor+after)*S)
  y=audio(id)[lo:hi].copy()
  if abs(speed-1.)>.0001:
   ratio=Fraction(float(speed)).limit_denominator(180)
   y=tosr(y,ratio.numerator,ratio.denominator)
  t=self.secs(when)-(anchor-lo/S)/speed
  y=eq(y,band);fade(y,ins,outs)
  gain=min(lev-lvl(y),max(lev+11.0,-5.0)-db(pk(y)))
  y*=amp(gain)
  if env:
   time=np.arange(len(y))/S+t
   y*=amp(np.interp(time/self.P,*zip(*env)))[:,None]
  drift(y,pan)
  if room:
   # A few early reflections to match the live warehouse. Keep spaced impacts dry.
   bounce=eq(y,[hp(143),lp(5000)])
   for delta,val,pan2 in [(.0126,.21,-.66),(.019,.16,.54),(.031,.122,.25),(.041,.11,-.50),(.057,.092,-.12),(.078,.062,.56),(.103,.043,-.41),(.137,.032,.21)]:
    patch(self.fx,t+delta,drift(bounce.copy(),pan2)*(room*val))
  patch(self.fx,t,y)
  self.used.add(str(id))
  self.cues.append((round(self.secs(when),4),label,id,round(anchor,5),round(t,4),round(t+len(y)/S,4),round(lvl(y),1),round(float(db(pk(y))),1)))
 def track(self,when,source,until,pre=.012,post=.006,lev=0.,band=None,startfade=None,endfade=None):
  t=self.secs(when)
  lo=max(0,round((source-pre)*S));hi=min(len(audio(self.id)),round((source+self.secs(until-when)+post)*S))
  x=audio(self.id)[lo:hi].copy()
  if band:x=eq(x,band)
  start=t-(source-lo/S)
  fade(x,pre if startfade==None else startfade,post if endfade==None else endfade)
  patch(self.music,start,x*amp(lev))
  self.cues.append((round(t,4),f'music {when:g} to {until:g}',self.id,round(source,5),round(start,4),round(start+len(x)/S,4),round(lvl(x)+lev,1),round(float(db(pk(x)))+lev,1)))
 def automate(self,points):
  assert all(b[0]>a[0] for a,b in zip(points,points[1:]))
  self.music*=amp(np.interp(np.arange(N)/S/self.P,*zip(*points)))[:,None]
 def finish(self,aim=-13.,trim=0.,eqspec=None):
  z=self.music+self.fx
  z=eq(z,eqspec or [hp(22,2)])
  fade(z,.007,.143)
  pre=L(z);gain=aim-pre+trim
  z*=amp(gain)
  z,red=ceiling(z)
  level=L(z);tp=truepeak(z)
  print('film',self.id,'L %.2f, TP %.2f, gain %.2f dB, limiter [peak, avg, %% active]'%(level,tp,gain),red,flush=True)
  print('correlation %.2f | 60ms rms Music %.2f, FX %.2f'%(np.corrcoef(z.T)[0,1],lvl(self.music),lvl(self.fx)),flush=True)
  report={'film':self.id,'duration':len(z)/S,'LUFS-I':float(level),'truePeak':float(tp),'limiting':red,'sources':sorted(self.used),'events':sorted(self.cues)}
  for i in range(0,30,5):
   print('%02d - %02d'%(i,i+5), ' / '.join('%.1f + %.1f'%(lvl(self.music[j*S:(j+1)*S])+gain,lvl(self.fx[j*S:(j+1)*S])+gain) for j in range(i,i+5)))
  Path('tests/dub'+self.id+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
  wavfile.write('sound/'+self.id+'.wav',S,z.astype('f'))
  return z
