from core import *
from speaker import Speaker
import pyaudio,audioop,wave,tempfile,collections
clr.AddReference('System.Speech, Version=4.0.0.0, Culture=neutral, PublicKeyToken=31bf3856ad364e35')
from System.Speech.Recognition import SpeechRecognitionEngine,DictationGrammar,Grammar,GrammarBuilder,Choices
from System.Speech.Synthesis import SpeechSynthesizer
devices=[]
def inputs():
 return list(devices)
def enumerate_inputs(p):
 global devices
 devices=[(i,d['name']) for i in range(p.get_device_count()) if (d:=p.get_device_info_by_index(i))['maxInputChannels'] and d['hostApi']==0]
model=None
def engine():
 global model
 import vosk
 vosk.SetLogLevel(-1)
 if model is None:model=vosk.Model(str(here/'vosk-model-small-en-us-0.15'))
 return vosk.KaldiRecognizer(model,16000)
def normalize(data):
 # Ignore isolated peaks when setting gain. Keep native 16 kHz PCM in RAM only.
 levels=sorted(audioop.rms(data[i:i+640],2) for i in range(0,len(data),640))
 rms=levels[int(.94*len(levels))] if levels else 0
 return audioop.mul(data,2,min(140,3000/max(1,rms)))

def decode(rec,pcm):
 rec.Reset()
 rec.AcceptWaveform(pcm+bytes(9600))
 return json.loads(rec.FinalResult())

def recognize(r,data):
 return decode(r,normalize(data))['text']

class Listener:
 def __init__(self):
  import vosk
  self.full=engine()
  self.commands=vosk.KaldiRecognizer(model,16000,'["show yourself","wake up","diagnostics","[unk]"]')
  self.commands.SetWords(True)
 def local_command(self,pcm,text):
  if len(text.split())>4:return text
  result=decode(self.commands,pcm)
  candidate=result['text']
  if candidate not in ('show yourself','wake up','diagnostics'):return text
  if all(w['conf']>.90 for w in result.get('result',[])) and (not text or set(candidate.split())&set(text.split()) or text.startswith('diag')):
   return candidate
  return text
 def scan(self,frames):
  # In a noisy room the silence gate may never close. Inspect overlapping
  # windows and keep only the audio starting at the most recent keyword.
  import vosk
  chunk=frames[-48:]
  k=vosk.KaldiRecognizer(model,16000,'["jarvis","[unk]"]')
  k.SetWords(True)
  result=decode(k,normalize(b''.join(chunk)))
  for w in reversed(result.get('result',[])):
   if w['word']=='jarvis' and w['conf']>=.93 and .32<=w['end']-w['start']<=1.15:
    if len(chunk)*.04-w['end']>.84:continue
    return chunk[max(0,int(w['start']/.04)-2):],int((len(chunk)*.04-w['end'])/.04)
  return None
 def transcribe(self,data,armed):
  import vosk
  self.key=vosk.KaldiRecognizer(model,16000,'["jarvis","hey jarvis","okay jarvis","[unk]"]')
  self.key.SetWords(True)
  pcm=normalize(data)
  key=decode(self.key,pcm)
  words=key.get('result',[])
  match=None
  for i,w in enumerate(words[:2]):
   if w['word']=='jarvis' and w['conf']>=.82 and .24<=w['end']-w['start']<=1.25 and (not i or words[0]['word'] in ('hey','okay')):
    match=i
    break
  if match is not None:
   cut=int(words[match]['end']*16000)*2
   after=pcm[cut:]
   voiced=sum(audioop.rms(after[i:i+640],2)>320 for i in range(0,len(after),640))
   if voiced<10:return True,''
  text=decode(self.full,pcm)['text'].strip()
  prefix=re.match(r'^(?:(?:hey|okay|ok|hi) )?(?:jarvis|jar ves|jar vis|jervis|jarvus|jarvice)\b[\s,.!]*',text)
  if prefix:
   command=text[prefix.end():].strip()
   if match is not None and command:command=self.local_command(pcm[max(0,cut-2560):],command)
   return True,command
  if match is not None:
   if len(words)==match+1 and len(text.split())<=2:return True,''
   # Re-decode the command without the name if dictation misheard it.
   tail=pcm[max(0,cut-2560):]
   return True,self.local_command(tail,decode(self.full,tail)['text'].strip()) if len(tail)>9000 else ''
  return False,self.local_command(pcm,text) if armed and text else ''

class Gate:
 def __init__(self):
  self.history=collections.deque(maxlen=100)
  self.pre=collections.deque(maxlen=12)
  self.frames=[];self.quiet=0;self.voiced=0
 def push(self,data,sensitivity,armed=False):
  rms=audioop.rms(data,2)
  self.history.append(rms)
  floor=sorted(self.history)[len(self.history)//6] if len(self.history)>16 else 5
  threshold=max(5,160*10**(-sensitivity/58),min(700,floor*2.25))
  if self.frames:
   recent=sorted(list(self.history)[-22:])
   threshold=max(threshold,recent[int(len(recent)*.8)]*.095)
  loud=rms>threshold
  if not self.frames:
   self.pre.append(data)
   if not loud:return
   self.frames=list(self.pre);self.pre.clear()
  else:self.frames.append(data)
  self.voiced+=int(loud)
  self.quiet=0 if loud else self.quiet+1
  if self.quiet<(14 if armed else 10) and len(self.frames)<400:return
  result=b''.join(self.frames) if self.voiced>=3 else None
  self.frames=[];self.quiet=0;self.voiced=0
  return result

class Voice:
 muted=False;until=0;test=False;level=0;live=False;speaking=False;seq=0;status='Mic off';generation=0
 def __init__(self,heard):
  self.owner=Speaker();self.paused=False
  self.heard=heard;run(self.loop)
 def calibration(self,op):
  self.generation+=1;self.until=0;self.test=False;self.stop()
  self.paused=True
  if op in ('enroll','check'):
   self.muted=False;self.owner.begin(op=='check')
  elif op=='erase':self.owner.erase()
  else:
   self.owner.cancel();self.paused=op=='pause'
  self.generation+=1
 def stop(self):
  self.seq+=1;self.speaking=False;self.level=0
  ctypes.windll.winmm.mciSendStringW('close jarvisclip',None,0,None)
  import winsound
  winsound.PlaySound(None,0)
 def listen(self,test=False):
  self.stop();self.muted=False;self.test=test;self.until=time.time()+12;self.generation+=1
 def say(self,text,voice=None):
  self.stop();v=voice or cfg['voice']
  if v!='Silent':run(self.play,text[:1000],v,self.seq)
 def play(self,text,v,seq):
  import winsound
  with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
   try:
    if v.startswith('en-'):
     import edge_tts
     f=tmp+'/voice.mp3'
     import miniaudio
     edge_tts.Communicate(text,v,rate="-4%",pitch="-5Hz",connect_timeout=5,receive_timeout=10).save_sync(f)
     pcm=miniaudio.decode_file(f,nchannels=1,sample_rate=24000).samples.tobytes()
     f=tmp+'/voice.wav'
     with wave.open(f,'wb') as w:
      w.setparams((1,2,24000,0,'NONE','NONE'));w.writeframes(pcm)
     self.status='Neural voice ready'
    else:
     f=tmp+'/voice.wav';s=SpeechSynthesizer();s.SetOutputToWaveFile(f)
     try:s.Speak(text)
     finally:s.Dispose()
    if seq!=self.seq:return
    self.generation+=1
    with wave.open(f) as w:
      self.speaking=True;winsound.PlaySound(f,winsound.SND_FILENAME|winsound.SND_ASYNC)
      t=time.monotonic()
      while seq==self.seq and (data:=w.readframes(w.getframerate()//25)):
       self.level=min(1,audioop.rms(data,w.getsampwidth())/4500)
       time.sleep(max(0,t+w.tell()/w.getframerate()-time.monotonic()))
   except Exception as e:
    if seq==self.seq:
     self.status='Voice unavailable • '+fail(e)
     if v.startswith('en-'):self.play(text,'Windows',seq)
   finally:
    if seq==self.seq:
     self.speaking=False;self.level=0
     if cfg['wake'] and cfg['continuous'] and not self.test and not self.muted:self.until=time.time()+10
 def active(self):
  if self.muted or self.speaking:return False
  if self.owner.mode:return True
  return not self.paused and (self.test or self.owner.profile is not None) and (cfg['wake'] or self.until>time.time())
 def loop(self):
  # The capture worker owns all PortAudio initialization and enumeration.
  self.audio=None
  while True:
   if self.audio is None:
    try:
     self.audio=pyaudio.PyAudio()
     enumerate_inputs(self.audio)
    except Exception as e:
     self.status='Microphone initialization failed • '+fail(e)
     if self.audio:self.audio.terminate()
     self.audio=None;time.sleep(3);continue
   if self.owner.mode and time.time()>self.owner.deadline:
    self.owner.cancel();self.owner.note='Calibration timed out. Start again when ready.'
   if not self.active():
    if not self.owner.mode and self.owner.profile is None:self.status='Calibrate your voice to enable hands-free commands'
    if self.test and time.time()>self.until:self.test=False;self.status='Test expired'
    elif self.status=='Listening' and not self.speaking:self.status='Mic off'
    time.sleep(.16);continue
   try:
    if self.test and time.time()>self.until:self.test=False;self.status='Test expired'
    self.capture()
   except Exception as e:
    self.status='Check mic access and input format • '+fail(e);self.live=False;self.level=0;self.audio.terminate();self.audio=None;time.sleep(3)
 def capture(self):
  gen=self.generation
  if not hasattr(self,'listener'):
   self.status='Starting local wake detector'
   self.listener=Listener()
  p=self.audio;mic=None
  try:
   device=cfg['mic']
   if device==-1:device=p.get_default_input_device_info()['index']
   info=p.get_device_info_by_index(device)
   rate=int(info['defaultSampleRate'])
   size=rate//25
   mic=p.open(format=8,channels=1,rate=rate,input=True,input_device_index=device,frames_per_buffer=size)
   self.live=True
   idle='Say “Jarvis”  ·  '+info['name'].split('(')[-1].rstrip(')')
   self.status='Listening' if self.until>time.time() else idle
   gate=Gate();converter=None;spotted=False
   while self.active() and gen==self.generation:
    data=mic.read(size,exception_on_overflow=False)
    if not self.active() or gen!=self.generation:break
    if rate!=16000:data,converter=audioop.ratecv(data,2,1,rate,16000,converter)
    self.level=min(1,(audioop.rms(data,2)/1200)**.5)
    if self.owner.mode:
     if time.time()>self.owner.deadline:break
     speech=gate.push(data,cfg['sensitivity'],True)
     if speech:
      self.status='Checking voice locally'
      text=recognize(self.listener.full,speech)
      if gen!=self.generation:break
      try:self.owner.sample(speech,text)
      except Exception as e:
       fail(e);self.owner.cancel();self.owner.note='Voice engine failed. Restart JARVIS and try again.'
      self.status='Listening';gate=Gate()
     continue
    if self.until and time.time()>self.until and not gate.frames:
     self.until=0
     if self.test:self.test=False;self.status='Test expired'
     else:self.status=idle
    if not gate.frames:armed=self.until>time.time()
    speech=gate.push(data,cfg['sensitivity'],armed or spotted)
    if not speech and not spotted and not armed and len(gate.frames)>=32 and len(gate.frames)%12==8:
     hit=self.listener.scan(gate.frames)
     if hit:
      gate.frames,elapsed=hit
      spotted=True
      if elapsed>=8 and gate.quiet>=8 and elapsed<=14:
       speech=b''.join(gate.frames);gate=Gate()
    if not speech:
     if not gate.frames:spotted=False
     continue
    if armed and time.time()>self.until+2 and not self.test:armed=False
    woke,s=self.listener.transcribe(speech,armed)
    if spotted and not woke:woke=True;s=''
    spotted=False
    if not self.active() or gen!=self.generation:break
    if self.test:
     if not (woke or s):self.status='Speech unclear';continue
     self.status='Heard • '+('Jarvis ' if woke else '')+s
     self.test=False;self.until=0
     if cfg['wake']:continue
     break
    if not woke and not s:continue
    # Exclude room noise outside recognized speech from speaker checks.
    import vosk
    align=vosk.KaldiRecognizer(model,16000)
    align.SetWords(True)
    words=decode(align,normalize(speech)).get('result',[])
    if words and s:
     start=max(0,int(words[0]['start']*16000)-1600)
     end=int(words[-1]['end']*16000)+1600
     if end-start>=7200:speech=speech[2*start:2*end]
    if not self.owner.matches(speech,short=woke and not s):
     self.status='Voice not verified  ·  Ignored locally'
     self.until=0;gate=Gate();continue
    if gen!=self.generation or not self.active():break
    if woke and not s:
     gate=Gate();self.until=time.time()+12;self.status='Wake word heard  ·  Listening for your command'
     if cfg['voice']!='Silent':
      import winsound
      try:winsound.Beep(880,85)
      except RuntimeError:pass
     continue
    if not s:continue
    if not woke and s in ('the','a','uh','oh','um','huh'):continue
    self.until=0
    self.live=False
    mic.close();mic=None
    self.heard(s);break
  finally:
   self.live=False
   if not self.speaking:self.level=0
   if mic:mic.close()

