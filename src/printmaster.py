"""Print the stereo mix once. Keep its original sync through the encoder's delay and trailing block."""
import json,os,sys,subprocess as sp
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d,uniform_filter1d
def encode(k):
 source=Path('sound',k+'.wav')
 s,master=wavfile.read(source)
 n=30*s
 assert s==48000 and master.shape==(n,2) and np.isfinite(master).all()
 assert np.max(np.abs(master))<=1.
 mix=master.astype('f',copy=True)
 tmp=Path('sound',k+'.working.m4a')
 final=Path('sound',k+'.m4a')
 encoded=Path('sound',k+'.packet.m4a')
 count=0
 for i in range(6):
  # AAC-LC, Apple's highest-quality constrained VBR mode for dense percussive material.
  sp.run(['ffmpeg','-nostdin','-y','-v','error','-f','f32le','-ar','48000','-ac','2','-i','pipe:0',
    '-c:a','aac_at','-b:a','320k','-aac_at_mode','cvbr','-aac_at_quality','2','-ar','48000','-ac','2','-t','30.0',str(tmp)],
    input=mix.tobytes(),check=True)
  sp.run(['ffmpeg','-nostdin','-y','-v','error','-i',str(tmp),'-map','0:a:0','-c:a','copy','-bsf:a',
    "setts=duration='min(DURATION,1440000-PTS)'",'-t','30.000',str(encoded)],check=True)
  info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(encoded)]))['streams'][0]
  assert info['duration_ts']==n and info['start_time']=='0.000000' and info['sample_rate']=='48000'
  raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(encoded),'-ar','192000','-c:a','pcm_f32le','-f','f32le','-'])
  audio=np.frombuffer(raw,'<f4').reshape(-1,4,2)[:n]
  assert len(audio)==n
  db=20*np.log10(np.max(np.abs(audio),axis=(1,2))+1e-9)
  snr=10*np.log10(np.mean(master**2)/np.mean((audio[:,0,:]-master)**2))
  print(k,i+1,'Peak',round(float(max(db)),3),'at',round(np.argmax(db)/s,5),'SNR',round(float(snr),2),info['bit_rate'],flush=True)
  if db.max()<=-1.405 or i==5:break
  # Only a millisecond-scale window around risky intersample crests is altered.
  excess=np.maximum(0.,db+1.93)
  attenuation=maximum_filter1d(excess,size=round(.021*s),origin=round(.004*s))
  attenuation=uniform_filter1d(attenuation,size=round(.007*s))
  mix*=10.**(-attenuation[:,None]/20.)
 assert db.max()<-1.22 and snr>25
 changed=(np.max(abs(master-mix),axis=1)>1.e-5)
 meta=dict(rate=int(info['bit_rate']),peakDBTP=round(float(db.max()),3),signalToErrorDb=round(float(snr),3),iterations=i+1,
   changedSeconds=round(float(changed.sum()/s),5),audioSamples=len(audio),channelCount=2)
 Path('tests/'+k+'-stereo.json').write_text(json.dumps(meta,indent=2))
 print(meta,flush=True)
 os.replace(encoded,final)
 tmp.unlink()
if __name__=='__main__':
 for k in sys.argv[1:]:encode(k)
