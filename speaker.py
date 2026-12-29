"""Local speaker matching. No audio or transcripts are retained by calibration."""
from core import here,root,time,json,os,fail
import numpy as np
import win32crypt
import threading
from difflib import SequenceMatcher

prompts=['Jarvis please check my system and tell me the time',
         'The sky is clear and the sun is shining today',
         'I would like to listen to music after dinner',
         'Jarvis show me my system diagnostics']
def unit(x):
 return x/max(1e-8,float(np.linalg.norm(x)))

class Speaker:
 def __init__(self):
  self.file=root/'voice-profile.dpapi'
  self.model=None;self.profile=None;self.lock=threading.RLock()
  self.cancel()
  if self.file.exists():
   try:
    data=json.loads(win32crypt.CryptUnprotectData(self.file.read_bytes(),None,None,None,1)[1])
    self.profile=np.asarray(data['vectors'],np.float32)
    if self.profile.ndim!=2 or len(self.profile)!=3:raise ValueError()
    self.note='Voice profile ready'
   except Exception as e:self.profile=None;fail(e);self.note='Profile unreadable. Calibrate again.'
 def cancel(self):
  with self.lock:
   self.mode='';self.samples=[];self.note='Voice profile ready' if self.profile is not None else 'Voice commands locked until calibration'
   self.deadline=0;self.done=False
 def begin(self,test=False):
  with self.lock:
   self.cancel()
   if test and self.profile is None:return
   self.mode='check' if test else 'enroll';self.deadline=time.time()+90
   self.note='Speak the line below at your normal volume.'
 def erase(self):
  with self.lock:
   self.file.unlink(missing_ok=True);self.profile=None;self.cancel()
 def info(self):
  with self.lock:
   i=3 if self.mode=='check' else min(3,len(self.samples))
   return dict(saved=self.profile is not None,mode=self.mode,note=self.note,prompt=prompts[i] if self.mode else '',step=i+1,done=self.done)
 def vector(self,pcm):
  if self.model is None:
   import sherpa_onnx as so
   self.model=so.SpeakerEmbeddingExtractor(so.SpeakerEmbeddingExtractorConfig(model=str(here/'speaker.onnx'),num_threads=2))
  s=self.model.create_stream()
  s.accept_waveform(16000,np.asarray(pcm,dtype=np.float32)/32768)
  s.input_finished()
  if not self.model.is_ready(s):raise ValueError()
  return unit(np.asarray(self.model.compute(s),np.float32))
 def trim(self,data):
  x=np.frombuffer(data,'<i2').astype(np.float32)
  n=len(x)//320
  if n<16:return None
  rms=np.sqrt(np.mean(x[:n*320].reshape(-1,320)**2,axis=1))
  level=np.percentile(rms,92)
  active=np.flatnonzero(rms>max(6,level*.08))
  if len(active)<10 or level<12:return None
  start=max(0,active[0]-3)*320;end=(active[-1]+4)*320
  return np.clip(x[start:end]*min(90,3400/level),-32766,32766)
 def matches(self,data,short=False):
  ref=self.profile
  if ref is None:return False
  x=self.trim(data)
  if x is None or len(x)<(4800 if short else 7200):return False
  mean=unit(ref.mean(0))
  if self.vector(x)@mean < (.43 if short else .48):return False
  # A matching name must not authorize someone else's trailing command.
  if len(x)>28800:
   for a in range(0,len(x)-17599,14400):
    if self.vector(x[a:a+24000])@mean<.34:return False
   if self.vector(x[-19200:])@mean<.37:return False
  return True
 def sample(self,data,text):
  with self.lock:
   if not self.mode:return
   x=self.trim(data)
   i=3 if self.mode=='check' else len(self.samples)
   if x is None or len(x)<16000:
    self.note='Too short or quiet. Move closer and repeat the whole line.';return
   target=prompts[i].lower()
   if SequenceMatcher(None,target,text.lower()).ratio()<.64:
    self.note='Phrase unclear. Pause briefly, then read the same line again.';return
   if self.mode=='check':
    ok=self.matches(data)
    self.cancel();self.done=ok;self.note='Voice matched. No command was sent.' if ok else 'Voice did not match. No command was sent.'
    return
   v=self.vector(x)
   if self.samples and v@unit(np.mean(self.samples,axis=0))<(.48 if i==3 else .40):
    self.note='Voice mismatch. Make sure only you are speaking and repeat.';return
   if i<3:
    self.samples.append(v);self.note='Sample accepted. Read the next line.';self.deadline=time.time()+90;return
   profile=np.stack(self.samples)
   old=self.profile;self.profile=profile
   try:
    if not self.matches(data):
     self.profile=old;self.note='Verification missed. Please repeat this final line.';return
    blob=win32crypt.CryptProtectData(json.dumps(dict(vectors=profile.tolist())).encode(),'JARVIS voice',None,None,None,1)
    tmp=self.file.with_suffix('.new');tmp.write_bytes(blob);os.replace(tmp,self.file)
   except Exception:
    self.profile=old;raise
   self.cancel();self.note='Voice verified. Your encrypted profile is saved.';self.done=True
