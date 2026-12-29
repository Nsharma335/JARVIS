import os,sys,time,json,sqlite3,threading,ctypes,subprocess,re,winreg,logging,datetime,base64,io,zipfile,shutil,webbrowser
from pathlib import Path
from urllib.parse import quote_plus
import xml.etree.ElementTree as ET
os.environ.pop('SSLKEYLOGFILE',None)
import truststore
truststore.inject_into_ssl()
logging.getLogger('httpx').setLevel(logging.WARNING)
import psutil,clr
here=Path(__file__).resolve().parent
clr.AddReference(str(here/'Native.dll'))
from Bridge import Native
clr.AddReference('System.Windows.Forms')
clr.AddReference('System.Drawing')
import System.Windows.Forms as F
import System.Drawing as D
from System.IO import MemoryStream
from System import Array,Byte
u=ctypes.windll.user32
root=Path(os.getenv('JARVIS_TEST',os.environ['LOCALAPPDATA']))/'JarvisDesktop'
root.mkdir(exist_ok=True)
folder=root/'Files'
folder.mkdir(exist_ok=True)
logging.basicConfig(filename=str(root/'status.log'),format='%(asctime)s %(message)s',level=logging.INFO)
for logger in ('openai','groq','httpcore','edge_tts','webview','pypdf','aiohttp'):
 logging.getLogger(logger).setLevel(logging.CRITICAL)
def fail(e):
 logging.warning(type(e).__name__)
 return type(e).__name__
def run(f,*a):threading.Thread(target=f,args=a,daemon=True).start()
lock=threading.RLock()
db=sqlite3.connect(root/'assistant.db',check_same_thread=False,isolation_level=None)
def sql(q,*a):
 with lock:return db.execute(q,a).fetchall()
sql('create table if not exists events(id integer primary key, kind, body, stamp default CURRENT_TIMESTAMP)')
sql('create table if not exists costs(month,provider,model,tokens,usd)')
sql('create table if not exists alerts(id integer primary key, due real, label)')
def add(k,s):sql('insert into events(kind,body) values(?,?)',k,str(s)[:16000])
def recent(k,n=60):return sql("select id,body,datetime(stamp,'localtime') from events where kind=? order by id desc limit ?",k,n)
cfg=dict(provider='OpenAI',model='gpt-4o-mini',city='',name='User',voice='en-GB-RyanNeural',mic=-1,sensitivity=45,wake=False,continuous=True,startup=False,limit=5,rate=10,ready=False)
if recent('settings',1):cfg.update(json.loads(recent('settings',1)[0][1]))
def ask(s):return u.MessageBoxW(None,s,'JARVIS  /  Permission',0x40134)==6
def fetch(url):
 import httpx
 r=httpx.get(url,timeout=9,follow_redirects=True)
 r.raise_for_status()
 return r
def weather(city):
 a=fetch('https://geocoding-api.open-meteo.com/v1/search?count=1&name='+quote_plus(city)).json()['results'][0]
 b=fetch('https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s&current=temperature_2m,weather_code&daily=temperature_2m_max,temperature_2m_min&temperature_unit=fahrenheit&timezone=auto'%(a['latitude'],a['longitude'])).json()
 c=b['current'];d=b['daily'];w=c['weather_code']
 return "%s, %s   %d°F   %s   H %d°  L %d°"%(a['name'],a.get('admin1',''),c['temperature_2m'],'Clear' if w==0 else 'Clouds' if w<=3 else 'Fog' if w<=48 else 'Snow' if 71<=w<=77 else 'Storms' if w>=95 else 'Precipitation',d['temperature_2m_max'][0],d['temperature_2m_min'][0])
stats={}
def monitor():
 while True:
  try:
   stats.update(CPU=psutil.cpu_percent(interval=1),RAM=psutil.virtual_memory().percent,Disk=psutil.disk_usage(root.anchor).percent)
   smi=Path(os.environ['SystemRoot'])/'System32/nvidia-smi.exe'
   if smi.exists():
    a,b=subprocess.check_output([str(smi),'--query-gpu=utilization.gpu,temperature.gpu','--format=csv,noheader,nounits'],creationflags=0x8000000,timeout=4).decode().splitlines()[0].split(',')
    stats.update(GPU=int(a),GPU_C=int(b))
  except Exception as e:fail(e)
  time.sleep(3)
apps={'notepad':'notepad.exe','calculator':'calc.exe','paint':'mspaint.exe','file explorer':'explorer.exe','steam':'steam://open/main','spotify':'spotify:','roblox':'roblox:','fortnite':'com.epicgames.launcher://apps/Fortnite?action=launch&silent=true'}
def index():
 for base in ['PROGRAMDATA','APPDATA']:
  for p in (Path(os.environ[base])/'Microsoft/Windows/Start Menu/Programs').rglob('*.lnk'):
   n=p.stem.lower()
   if not re.search('uninstall|remove|setup|install|command prompt|powershell|terminal|registry editor|shutdown|restart',n) and n not in ('fortnite','notepad','calculator','paint','file explorer'):apps[n]=str(p)
 for p in (Path(os.environ['PROGRAMDATA'])/'Epic/EpicGamesLauncher/Data/Manifests').glob('*.item'):
  try:
   x=json.loads(p.read_text('utf-8-sig'))
   if x['AppName']=='Fortnite':apps['fortnite']='com.epicgames.launcher://apps/'+ '%3A'.join(x[k] for k in ['CatalogNamespace','CatalogItemId','AppName'])+'?action=launch&silent=true'
  except Exception:pass
 discover_games()
games={}
def game_key(name):
 return re.sub('[^a-z0-9]','',name.lower())
def discover_games():
 found={}
 def register(name,target,*aliases):
  for alias in (name,*aliases):found[game_key(alias)]=(name,target)
 try:
  with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam') as h:
   base=Path(winreg.QueryValueEx(h,'SteamPath')[0])/'steamapps'
  paths={base}
  if (base/'libraryfolders.vdf').exists():
   for item in re.findall(r'"path"\s+"([^"]+)"',(base/'libraryfolders.vdf').read_text('utf8')):
    if re.match(r'^[a-zA-Z]:[\\/]',item):paths.add(Path(item.replace('\\\\','\\'))/'steamapps')
  for lib in paths:
   for file in lib.glob('appmanifest_*.acf'):
    meta=dict(re.findall(r'"(\w+)"\s+"([^"]+)"',file.read_text('utf8',errors='replace')))
    a=meta.get('appid','')
    if not re.fullmatch('[0-9]{1,10}',a) or file.stem!='appmanifest_'+a or a in ('228980','2250040'):continue
    if not int(meta.get('StateFlags','0'))&4 or not meta.get('name'):continue
    aliases={'1248130':['farming simulator','farming simulator twenty two','farm sim','fs22','farm sim twenty two'],
     '518790':['call of the wild','hunter call of the wild','the hunter','hunter','call of wild'],
     '2772560':['supermarket simulator']}.get(a,[])
    register(meta['name'],'steam://rungameid/'+a,*aliases)
 except (OSError,ValueError):pass
 for file in (Path.home()/'Desktop').glob('*.url'):
  try:
   url=next((s[4:] for s in file.read_text('utf-8-sig',errors='ignore').splitlines() if s.startswith('URL=')),'')
   if re.fullmatch(r'com\.epicgames\.launcher://apps/[\w.-]+%3A[\w.-]+%3A[\w.-]+\?action=launch&silent=true',url):
    register(file.stem,url)
  except OSError:pass
 for file in (Path(os.environ['PROGRAMDATA'])/'Epic/EpicGamesLauncher/Data/Manifests').glob('*.item'):
  try:
   data=json.loads(file.read_text('utf-8-sig'))
   ids=[data[k] for k in ('CatalogNamespace','CatalogItemId','AppName')]
   if data.get('LaunchExecutable') and all(re.fullmatch(r'[\w.-]+',x) for x in ids):
    register(data['DisplayName'],'com.epicgames.launcher://apps/'+'%3A'.join(ids)+'?action=launch&silent=true')
  except (OSError,ValueError,KeyError,TypeError):pass
 if 'fortnite' in found or (Path(os.environ['ProgramFiles'])/'Epic Games/Fortnite/FortniteGame/Binaries/Win64/FortniteLauncher.exe').is_file():
  register('Fortnite',found.get('fortnite',('',apps['fortnite']))[1],'fortnight','four night','fort night','fort nite','fort knight')
 local=Path(os.environ['LOCALAPPDATA'])
 if any((local/'Roblox/Versions').glob('version-*/RobloxPlayerBeta.exe')):
  register('Roblox',apps.get('roblox player','roblox:'),'roblox player','road blocks','row blocks','rob locks','ro blocks','roadblocks','rob blocks','row box')
 for package,entry,name,aliases in [('Microsoft.MinecraftUWP_8wekyb3d8bbwe','Game','Minecraft',['minecraft bedrock','minecraft for windows','mine craft']),('Microsoft.4297127D64EC6_8wekyb3d8bbwe','Minecraft','Minecraft Launcher',['minecraft java','java edition'])]:
  if (local/'Packages'/package).is_dir():register(name,'shell:AppsFolder\\'+package+'!'+entry,*aliases)
 global games
 games=found

def game_request(n):
 if re.fullmatch(r'(?:list|show|show me|what are|what games can you launch|what games do i have)(?: (?:my |the )?(?:installed )?games)?\??',n) and 'games' in n:
  discover_games()
  return 'Games I found: '+(', '.join(sorted({v[0] for v in games.values()})) or 'none')
 m=re.fullmatch(r'(?:(?:can|could|would) you |i (?:want to|wanna) |let s |lets |let[’\x27]s )?(?:please )?(?:launch|open|play|start|load|boot|fire up|hop on)(?: up)? (?:the game )?(.+?)(?: for me)?(?: please)?[.!?]*',n)
 if not m:return
 matches=[games.get(game_key(t)) for t in m[1].split(' and ')]
 if all(matches):return [v[0] for v in matches]

def play_game(name,target):
 labels={'Minecraft':'minecraft.windows.exe','Fortnite':'fortniteclient-win64-shipping.exe','Roblox':'robloxplayerbeta.exe','Farming Simulator 22':'farmingsimulator2022game.exe','theHunter: Call of the Wild™':'thehuntercotw_f.exe'}
 def match(v):
  return v[1]==labels.get(name) or (game_key(v[0])==game_key(name) and not (name=='Roblox' and 'studio' in v[1]))
 before=windows()
 for h,v in before.items():
  if match(v):
   u.ShowWindow(h,9);u.SetForegroundWindow(h)
   return name+' is already open.'
 os.startfile(target)
 for _ in range(32):
  time.sleep(.25)
  for h,v in windows().items():
   if h not in before and match(v):
    opened[h]=v[1:];return name+' opened.'
 return 'Launch request sent for '+name+'. I haven’t verified the game window yet.'


def windows():
 result={}
 @ctypes.WINFUNCTYPE(ctypes.c_bool,ctypes.c_void_p,ctypes.c_void_p)
 def each(h,l):
  if u.IsWindowVisible(h):
   buf=ctypes.create_unicode_buffer(512);u.GetWindowTextW(h,buf,512)
   pid=ctypes.c_ulong();u.GetWindowThreadProcessId(h,ctypes.byref(pid))
   if buf.value and pid.value!=os.getpid():
    try:result[h]=(buf.value,psutil.Process(pid.value).name().lower(),pid.value)
    except psutil.Error:pass
  return True
 u.EnumWindows(each,0);return result
opened={}
def launch(n):
 n=n.lower().strip()
 if game_key(n) in games:return play_game(*games[game_key(n)])
 if n=='roblox player':n='roblox'
 if n not in apps:return 'No exact match. Candidates '+str([a for a in apps if n in a][:12])
 if n not in ('notepad','calculator','paint','file explorer','steam','spotify','roblox','fortnite','discord','roblox studio','epic games launcher','google chrome','microsoft edge') and not ask('Launch '+apps[n]+'?'):return 'Declined'
 before=windows()
 os.startfile(apps[n])
 for _ in range(12):
  time.sleep(.25)
  for h,v in windows().items():
   if h not in before and n.replace(' ','') in ''.join(v[:2]).lower().replace(' ',''):
    opened[h]=v[1:];return 'New window verified: '+v[0]
 return 'Windows accepted launch request for '+n+'. App startup unverified.'
def screenshot(send):
 if send and not ask('Send a screenshot of your primary screen to '+cfg['provider']+'? Switch to the target within 3 seconds after Yes.'):return 'Declined'
 time.sleep(3)
 b=F.Screen.PrimaryScreen.Bounds;img=D.Bitmap(b.Width,b.Height);g=D.Graphics.FromImage(img)
 try:
  g.CopyFromScreen(b.Location,D.Point.Empty,b.Size)
  if send:
   m=MemoryStream();img.Save(m,D.Imaging.ImageFormat.Jpeg)
   return ('image',base64.b64encode(bytes(m.ToArray())).decode())
  p=folder/time.strftime('%Y%m%d-%H%M%S.png');img.Save(str(p),D.Imaging.ImageFormat.Png);return str(p)
 finally:g.Dispose();img.Dispose()
def safe(n):
 if not re.fullmatch(r'[\w -]{1,80}(?:\.(?:txt|md))?',n) or re.fullmatch(r'(?i)(con|prn|aux|nul|com\d|lpt\d)(\..*)?',n):raise ValueError()
 p=folder/n
 if p.resolve().parent!=folder.resolve() or p.is_symlink() or p.is_junction():raise ValueError()
 return p
def action(op,a='',b=''):
 n=a.strip().lower()
 if op=='open':return launch(n)
 if op=='apps':return ', '.join(sorted(x for x in set(apps)|{v[0].lower() for v in games.values()} if n in x))[:3000]
 if op in ('close','switch','close_opened'):
  hits=[(h,v) for h,v in windows().items() if (opened.get(h)==v[1:] if op=='close_opened' else n and (n==v[1].removesuffix('.exe') or n in v[0].lower()))]
  if not hits:return 'No matching window'
  if op=='switch':
   h=hits[0][0];u.ShowWindow(h,9);u.SetForegroundWindow(h);return 'Focused' if u.GetForegroundWindow()==h else 'Focus blocked'
  if not ask('Request close for these windows?\n'+'\n'.join(v[0] for h,v in hits)):return 'Declined'
  for h,v in hits:
   if windows().get(h)==v:u.PostMessageW(h,16,0,0)
  time.sleep(.4);return 'Windows still open: '+str(sum(h in windows() for h,v in hits))
 if op in ('google','youtube'):
  os.startfile(('https://www.google.com/search?q=' if op=='google' else 'https://www.youtube.com/results?search_query=')+quote_plus(a));return 'Browser request dispatched'
 if op=='volume' and a and int(a)>70 and not ask('Raise system volume to '+str(min(100,int(a)))+'%?'):return 'Declined'
 if op=='volume':return 'Measured volume %d%%'%Native.Level(max(0,min(100,int(a))) if a else -1)
 if op in ('play_pause','next','previous','mute_audio'):
  k=dict(play_pause=179,next=176,previous=177,mute_audio=173)[op];u.keybd_event(k,0,0,0);u.keybd_event(k,0,2,0);return 'Media key sent. Playback unverified.'
 if op=='diagnostics':
  return '   •   '.join(k+' '+str(v)+'%' for k,v in stats.copy().items() if k!='GPU_C')+'   •   GPU temperature '+(str(stats['GPU_C'])+' °C' if 'GPU_C' in stats else 'unavailable')
 if op=='weather':return weather(a or cfg['city']) if a or cfg['city'] else 'Set a weather city in Settings.'
 if op=='news':
  items=ET.fromstring(fetch('https://news.google.com/rss'+('/search?q='+quote_plus(a) if a else '')).content)
  return '\n'.join(i.findtext('title')+' '+i.findtext('pubDate') for i in items.findall('.//item')[:7])
 if op in ('screenshot','screen_summary'):return screenshot(op=='screen_summary')
 if op in ('timer','alarm'):
  due=time.time()+float(a) if op=='timer' else datetime.datetime.fromisoformat(a).timestamp()
  if not time.time()<due<time.time()+315360000:raise ValueError()
  sql('insert into alerts(due,label) values(?,?)',due,b or 'Timer');return 'Scheduled '+str(datetime.datetime.fromtimestamp(due))
 if op=='remember':
  if not ask('Save as memory and include in future AI requests?\n'+a):return 'Declined'
  add('memory',a);return 'Saved memory'
 if op=='history':return str(sql("select role.kind,substr(body,1,400) from events role where kind in ('user','assistant') and date(stamp,'localtime')=? order by id desc limit 14",a))
 if op=='files':return str([p.name for p in folder.iterdir()][:80])
 if op=='create':
  p=safe(a)
  if p.suffix not in ('.txt','.md') or not ask('Create '+str(p)+'?\n'+b[:400]):return 'Declined or invalid extension'
  with p.open('x',encoding='utf8') as f:f.write(b)
  return 'Created '+str(p)
 if op=='recycle':
  from send2trash import send2trash
  p=safe(a)
  if not p.is_file() or not ask('Move this file to the Recycle Bin?\n'+str(p)):return 'Declined or missing'
  send2trash(str(p))
  return 'Moved to Recycle Bin' if not p.exists() else 'Could not verify'
 if op=='organize':
  p=safe(a);d=safe(b)
  if not p.is_file() or d.suffix or not ask('Move '+str(p)+' into '+str(d)+'?'):return 'Declined or invalid'
  d.mkdir(exist_ok=True);p.rename(d/p.name);return str(d/p.name)
 return 'Unsupported action'

