from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import json, random, secrets, time, threading, unicodedata, re, math, os
import periplo
import semantica
import calibracion
import contexto
import lexico
import qrcode
ROOT=Path(__file__).resolve().parent
BANK=json.loads((ROOT/'palabras.json').read_text(encoding='utf-8'))
LOCK=threading.RLock(); ROOMS={}; TOKENS={}; HOST=None; PRACTICE={}; S=None
ADMIN_PASSWORD=os.environ.get('ADMIN_PASSWORD','')
ADMIN_FAILURES=[]
GLOBAL_WORDS=[]
SEMANTIC_CORRECTIONS={}
def check_admin(password):
 require(len(ADMIN_PASSWORD)>=12,'El administrador debe configurar ADMIN_PASSWORD en Render (mínimo 12 caracteres).')
 now=time.monotonic()
 ADMIN_FAILURES[:]=[t for t in ADMIN_FAILURES if now-t<60]
 require(len(ADMIN_FAILURES)<8,'Demasiados intentos. Prueba de nuevo en un minuto.')
 if not isinstance(password,str) or not secrets.compare_digest(password.encode('utf-8'),ADMIN_PASSWORD.encode('utf-8')):
  ADMIN_FAILURES.append(now)
  raise ValueError('Contraseña de administrador incorrecta.')
 ADMIN_FAILURES.clear()
def new_state(): return dict(players=[],stage='lobby',turn=0,phase=1,history=[],answers={},attempts=[],pending=None,deadline=0,used=[],offered=[],result='',cont=False,mode='manual',aiReady=False,rounds=1,seconds=180,guessSeconds=30,threshold=.52,maxClues=10,category='mix',secret=None,choices=[],qualified=False,auto=True,resultSeconds=8,selectSeconds=30,contextMode=None)
def scale(c,t):
 c=max(0,min(1,c));return min(94.9,round(95*(c/t)**1.2,1)) if c<t else round(95+5*(c-t)/(1-t),1)
def model_measurement(data):
 require(data.get('calibrationVersion')==calibracion.VERSION,'Recarga la página con Ctrl+F5 y vuelve a cargar la IA.')
 values=[float(data[k]) for k in ('raw','centered','backgroundA','backgroundB')]
 return values[0],calibracion.evidence(*values)
def norm(x):return semantica.norm(x)
def require(ok,msg):
 if not ok: raise ValueError(msg)
def active(): return S['players'][S['turn']%len(S['players'])] if S['players'] else None
def prepare():
 if S['turn']>=len(S['players'])*S['rounds']:
  S.update(stage='finish',secret=None,choices=[],deadline=0,pending=None); return
 rawpool=sum(BANK.values(),[]) if S['category']=='mix' else BANK[S['category']]
 pool=list({norm(w):w for w in rawpool}.values())
 choices=[]
 for _ in range(5):
  avail=[w for w in pool if w not in choices];seen={norm(w) for w in S['offered']};shared=set(GLOBAL_WORDS)
  fresh=[w for w in avail if norm(w) not in seen and norm(w) not in shared]
  if not fresh:fresh=[w for w in avail if norm(w) not in shared]
  if not fresh:
   keys={norm(w) for w in avail};GLOBAL_WORDS[:]=[w for w in GLOBAL_WORDS if w not in keys]
   fresh=[w for w in avail if norm(w) not in seen] or avail
  word=random.choice(fresh);choices.append(word);GLOBAL_WORDS.append(norm(word));S['offered'].append(word)
 del S['offered'][:-3000]
 S.update(stage='select',phase=1,secret=None,choices=choices,history=[],answers={},attempts=[],pending=None,deadline=time.time()+S['selectSeconds'] if S['auto'] else 0,result='',cont=False,qualified=False)
def previous_attempt(word):
 return any(semantica.same_word(word,a['word']) for a in S['attempts'] if not a['correct'])
def start_phase(): S.update(stage='clue',deadline=time.time()+S['seconds'],answers={},pending=None,qualified=False,result='')
def guess(qualified): S.update(stage='guess',deadline=time.time()+S['guessSeconds'],qualified=qualified,pending=None,answers={})
def resolve():
 winners=[p for p in S['players'] if p is not active() and semantica.same_word(S['answers'].get(p['id'],''),S['secret'])]
 cont=False
 if winners:
  for p in winners:p['points']+=1
  first=next(p for t in S['answers'] for p in winners if p['id']==t);first['points']+=1
  msg=', '.join(p['name'] for p in winners)+' acierta(n): +1 punto cada uno. Más rápido: '+first['name']+' (+1 extra).'
 elif S['qualified']:
  active()['points']+=S['phase'];msg=f"Nadie acierta. {active()['name']} gana {S['phase']} punto(s).";cont=S['phase']<3
 else:msg='Nadie acierta. No se alcanzó el 95 %: no hay puntos.'
 S.update(stage='result',deadline=time.time()+S['resultSeconds'] if S['auto'] else 0,cont=cont,result=msg,pending=None)
def advance():
 if S['cont']:S['phase']+=1;start_phase()
 else:S['turn']+=1;prepare()
def tick():
 for j in PRACTICE.values():
  if j['status']=='pending' and time.time()-j['created']>120:j['status']='error'
 if S['deadline'] and time.time()>=S['deadline']:
  if S['stage']=='clue':
   if not S['pending']:guess(False)
   elif time.time()>S['deadline']+45:guess(False)
  elif S['stage']=='guess':resolve()
  elif S['stage']=='result' and S['auto']:advance()
  elif S['stage']=='select' and S['auto']:
   S['secret']=random.choice(S['choices']);S['used'].append(S['secret']);start_phase()
def view(token):
 teacher=token==HOST; me=next((p for p in S['players'] if p['id']==token),None); a=active(); own=me is not None and me is a and S['stage'] not in ('lobby','finish'); authorized=teacher or me is not None
 d={k:S[k] for k in ('stage','turn','phase','history','deadline','result','cont','qualified','mode','threshold','rounds','aiReady','auto')};d.update(teacher=teacher,joined=me is not None,me=me['name'] if me else '',own=own,active=a['name'] if a and S['stage'] not in ('lobby','finish') else '',players=[dict(name=p['name'],points=p['points'],active=p is a and S['stage'] not in ('lobby','finish')) for p in S['players']],total=len(S['players'])*S['rounds'],answered=me is not None and token in S['answers'],answerCount=len(S['answers']),serverTime=time.time())
 if not authorized:return dict(stage=S['stage'],joined=False,teacher=False,players=[])
 if own and S['stage']=='select':d['choices']=S['choices']
 if S['stage'] in ('clue','guess','result'):
  # Correct guesses stay private until the word is revealed; wrong guesses remain visible across phases.
  reveal=S['stage']=='result' and not S['cont']
  d['attempts']=[dict(name=a['name'],word=a['word'],phase=a['phase'],correct=a['correct']) for a in S['attempts'] if not a['correct'] or reveal or teacher or own]
 if (own or teacher) and S['secret']:d['secret']=S['secret']
 if S['stage']=='result' and not S['cont']:d['secret']=S['secret']
 d['contextStatus']={**contexto.status(),**lexico.STATUS}
 if teacher:
  d['correctionsCount']=len(SEMANTIC_CORRECTIONS)
  if S['stage'] in ('lobby','finish'):d['corrections']=[dict(target=k[0],word=k[1],score=v) for k,v in sorted(SEMANTIC_CORRECTIONS.items())]
  d['pending']=S['pending'];d['practiceJobs']=[dict(id=j['id'],target=j['target'],word=j['word'],threshold=j['threshold']) for j in PRACTICE.values() if j['status']=='pending'][:1]
 d['practice']=[{k:v for k,v in j.items() if k!='owner'} for j in PRACTICE.values() if j['owner']==token] if authorized else []
 if not teacher:d['waitingScore']=bool(S['pending'])
 return d
def spelling_warnings(data,fields):
 accepted=data.get('spellingAccepted',{})
 if not isinstance(accepted,dict):accepted={}
 warnings=[];unverified=False
 for field,word in fields.items():
  result=semantica.spelling(word)
  if result:
   unverified=True
   if accepted.get(field)!=word:warnings.append(dict(field=field,**result))
 return warnings,unverified
def act(token,data):
 op=data.get('op'); teacher=token==HOST;me=next((p for p in S['players'] if p['id']==token),None);own=me is not None and me is active(); stage=S['stage']
 if op=='join':
  require(stage=='lobby','La partida ya ha empezado.');require(len(S['players'])<12,'Sala llena.');name=str(data.get('name','')).strip()[:40];require(name and not any(norm(p['name'])==norm(name) for p in S['players']),'Elige un nombre distinto.');t=secrets.token_urlsafe(24);S['players'].append(dict(id=t,name=name,points=0));return {'token':t}
 if op in ('start','score','next','force','reset','kick','manual','ready','practiceScore','practiceError','threshold','semanticCorrection','semanticImport','semanticDelete'):require(teacher,'Solo el profesor puede realizar esta acción.')
 if op=='ready':S['aiReady']=bool(data.get('ready'))
 elif op=='threshold':
  require(stage in ('lobby','finish'),'Solo antes o después de una partida.');S['threshold']=max(.35,min(.9,float(data.get('threshold',.52))))
 elif op in ('semanticCorrection','semanticImport','semanticDelete'):
  require(stage in ('lobby','finish'),'Corrige el motor antes o después de jugar.')
  if op=='semanticDelete':
   k,_=semantica.correction(data.get('target'),data.get('word'),0);SEMANTIC_CORRECTIONS.pop(k,None)
  else:
   items=data.get('items') if op=='semanticImport' else [data]
   require(isinstance(items,list) and 1<=len(items)<=10,'Importa un máximo de 10 relaciones por petición.')
   updates={}
   for item in items:
    require(isinstance(item,dict),'Relación no válida.')
    k,v=semantica.correction(item.get('target'),item.get('word'),item.get('score'));updates[k]=v
   require(len(set(SEMANTIC_CORRECTIONS)|set(updates))<=1000,'Límite de 1000 correcciones.')
   SEMANTIC_CORRECTIONS.update(updates)
 elif op=='practice':
  require(teacher or me,'Entra en la sala primero.');require(stage in ('lobby','finish'),'La práctica está disponible antes y después de la partida.');require(S['aiReady'],'El profesor debe cargar la IA.');require(not any(j['owner']==token and j['status']=='pending' for j in PRACTICE.values()),'Espera al resultado anterior.');target=str(data.get('target','')).strip();word=str(data.get('word','')).strip();require(all(semantica.valid_word(w) for w in (target,word)),'Introduce una palabra o un número válido en cada campo.');warnings,unverified=spelling_warnings(data,{'target':target,'word':word});
  if warnings:return {'spelling':warnings}
  require(len(PRACTICE)<500,'Se ha alcanzado el límite de pruebas. Borra el historial.');ident=secrets.token_hex(8);PRACTICE[ident]=dict(id=ident,owner=token,target=target,word=word,threshold=S['threshold'],status='pending',created=time.time(),contextMode=(*contexto.snapshot(),lexico.active()),unverified=unverified)
 elif op in ('practiceScore','practiceError'):
  j=PRACTICE.get(data.get('id'));require(j and j['status']=='pending','Prueba no disponible.');
  if op=='practiceError':j.update(status='error')
  else:
   raw,strength=model_measurement(data);v,source=semantica.evaluate(j['target'],j['word'],raw,j['threshold'],SEMANTIC_CORRECTIONS,strength=strength,context_mode=j['contextMode'],unverified=j.get('unverified',False));j.update(status='done',raw=round(raw,5),strength=round(strength,5),score=v,source=source)
 elif op=='clearPractice':
  require(teacher or me,'Entra en la sala primero.');
  for ident in list(PRACTICE):
   if PRACTICE[ident]['owner']==token:del PRACTICE[ident]
 elif op=='start':
  require(stage=='lobby' and len(S['players'])>=2,'Se necesitan al menos dos alumnos.');cat=data.get('category','mix');require(cat=='mix' or cat in BANK,'Categoría incorrecta.');mode=data.get('mode');require(mode in ('ai','manual'),'Selecciona el modo.');require(mode!='ai' or S['aiReady'],'Carga primero la IA.');require(not any(j['status']=='pending' for j in PRACTICE.values()),'Hay una práctica pendiente.');S.update(category=cat,mode=mode,contextMode=(*contexto.snapshot(),lexico.active()),rounds=max(1,min(5,int(data.get('rounds',1)))),seconds=max(15,min(600,int(data.get('seconds',180)))),guessSeconds=max(10,min(120,int(data.get('guessSeconds',30)))),threshold=max(.35,min(.9,float(data.get('threshold',.52)))),maxClues=10,auto=data.get('auto',True) is not False,turn=0,used=[]);prepare()
 elif op=='select':
  require(own and stage=='select','No es tu turno.');w=data.get('word');require(w in S['choices'],'Palabra no válida.');S['secret']=w;S['used'].append(w);start_phase()
 elif op=='clue':
  require(own and stage=='clue' and not S['pending'] and time.time()<S['deadline'],'No puedes enviar una pista ahora.');w=str(data.get('word','')).strip();require(semantica.valid_word(w),'Escribe una sola palabra o un número.');warnings,unverified=spelling_warnings(data,{'word':w});
  if warnings:return {'spelling':warnings}
  require(not semantica.same_word(w,S['secret']),'No puedes escribir la palabra secreta ni su plural.');require(not semantica.obvious_derivative(w,S['secret']),'No uses diminutivos o derivados demasiado evidentes.');require(all(not semantica.same_word(w,c['word']) for c in S['history']),'Pista repetida o variante de una anterior.');S['pending']=dict(id=secrets.token_hex(8),word=w,unverified=unverified)
 elif op=='score':
  p=S['pending'];require(stage=='clue' and p and p['id']==data.get('id'),'Pista ya procesada.');raw=None;source='manual'
  if S['mode']=='ai':
   raw,strength=model_measurement(data);v,source=semantica.evaluate(S['secret'],p['word'],raw,S['threshold'],SEMANTIC_CORRECTIONS,strength=strength,context_mode=S['contextMode'],unverified=p.get('unverified',False))
  else:v=float(data.get('score'))
  require(math.isfinite(v) and 0<=v<=100,'Porcentaje no válido.');S['history'].append(dict(word=p['word'],score=round(v,1),phase=S['phase'],raw=round(raw,5) if raw is not None else None,source='motor híbrido' if raw is not None else source));S['pending']=None
  if v>=95:guess(True)
  elif time.time()>=S['deadline'] or sum(c['phase']==S['phase'] for c in S['history'])>=S['maxClues']:guess(False)
 elif op=='answer':
  require(me and not own and stage=='guess' and token not in S['answers'],'No puedes responder ahora.')
  w=str(data.get('word','')).strip();require(semantica.valid_word(w),'Escribe una palabra o un número válido.')
  warnings,_=spelling_warnings(data,{'word':w})
  if warnings:return {'spelling':warnings}
  require(not previous_attempt(w),'Esa palabra ya se ha probado. Elige otra; conservas tu intento.')
  correct=semantica.same_word(w,S['secret'])
  S['answers'][token]=w
  S['attempts'].append(dict(name=me['name'],word=w,phase=S['phase'],correct=correct))
  if len(S['answers'])==len(S['players'])-1:resolve()
 elif op=='force':
  require(stage in ('clue','guess'),'No disponible.');guess(False) if stage=='clue' else resolve()
 elif op=='next':
  require(stage=='result','Aún no hay resultado.');
  require(data.get('turn',S['turn'])==S['turn'] and data.get('phase',S['phase'])==S['phase'],'El turno ya ha cambiado.');advance()
 elif op=='manual':S['mode']='manual';S['aiReady']=False
 elif op=='kick':
  require(stage=='lobby','Solo en la sala de espera.');S['players'][:]=[p for p in S['players'] if p['name']!=data.get('name')]
 elif op=='reset':
  S.update(stage='lobby',turn=0,phase=1,secret=None,choices=[],history=[],answers={},attempts=[],pending=None,deadline=0,result='',used=[]);[p.update(points=0) for p in S['players']]
 else:raise ValueError('Acción desconocida.')
 return {'ok':True}
def bind_room(code):
 global S, HOST, PRACTICE
 room=ROOMS[code]; S=room['state']; HOST=room['host']; PRACTICE=room['practice']; room['last']=time.time()
def prune():
 for code, room in list(ROOMS.items()):
  if time.time()-room['last']>7200:
   del ROOMS[code]
   for token in list(TOKENS):
    if TOKENS[token]==code: del TOKENS[token]
def dispatch(token,data,verified_admin=False):
 op=data.get('op');prune()
 if op=='create':
  if not verified_admin:check_admin(data.get('password'))
  require(len(ROOMS)<30,'Servidor ocupado. Inténtalo más tarde.')
  alphabet='ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
  code=''.join(secrets.choice(alphabet) for _ in range(6))
  while code in ROOMS or code in periplo.ROOMS:code=''.join(secrets.choice(alphabet) for _ in range(6))
  host=secrets.token_urlsafe(32);ROOMS[code]=dict(state=new_state(),host=host,practice={},last=time.time(),locked=False);TOKENS[host]=code
  return dict(token=host,code=code)
 if op=='join':
  code=str(data.get('code','')).strip().upper();require(code in ROOMS,'Código de sala incorrecto.');require(not ROOMS[code]['locked'],'El administrador ha cerrado el acceso a esta sala.');bind_room(code);tick();out=act('',data);TOKENS[out['token']]=code;out['code']=code;return out
 code=TOKENS.get(token);require(code in ROOMS,'Entra en una sala primero.');bind_room(code);tick()
 if op in ('lockRoom','closeRoom'):
  require(token==HOST,'Solo el administrador puede realizar esta acción.')
  if op=='lockRoom':ROOMS[code]['locked']=not ROOMS[code]['locked']
  else:
   del ROOMS[code]
   for t in list(TOKENS):
    if TOKENS[t]==code:del TOKENS[t]
  return {'ok':True}
 if op=='kick' and token==HOST:
  kicked=[p['id'] for p in S['players'] if p['name']==data.get('name')]
  out=act(token,data)
  for t in kicked:TOKENS.pop(t,None)
  return out
 return act(token,data)
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def send(self,obj,status=200,typ='application/json; charset=utf-8'):
  b=json.dumps(obj,ensure_ascii=False).encode() if isinstance(obj,dict) else obj;self.send_response(status);self.send_header('Content-Type',typ);self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def token(self):return self.headers.get('X-Player-Token','')
 def do_GET(self):
  parsed=urlparse(self.path);path=parsed.path
  if path=='/hub-state':
   with LOCK:
    try:out=periplo.state(self.token())
    except (ValueError,TypeError,KeyError):out={'guest':True}
   self.send(out)
  elif path=='/state':
   with LOCK:
    prune();code=TOKENS.get(self.token());out=dict(stage='lobby',joined=False,teacher=False,players=[])
    if code in ROOMS:
     bind_room(code);tick();out=view(self.token());out['code']=code
     if out.get('teacher'):out['locked']=ROOMS[code]['locked']
   self.send(out)
  elif path=='/invite-qr':
   code=parse_qs(parsed.query).get('code',[''])[0].upper()
   if not re.fullmatch(r'[A-HJ-NP-Z2-9]{6}',code):self.send({'error':'Código inválido'},400);return
   url='https://palabra-oculta.onrender.com/?g='+code
   qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,border=4)
   qr.add_data(url);qr.make(fit=True);matrix=qr.get_matrix();n=len(matrix)
   pixels=''.join(f'M{x},{y}h1v1h-1z' for y,row in enumerate(matrix) for x,black in enumerate(row) if black)
   svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}" shape-rendering="crispEdges"><rect width="{n}" height="{n}" fill="white"/><path d="{pixels}" fill="black"/></svg>'
   self.send(svg.encode(),typ='image/svg+xml')
  elif path=='/health':self.send({'ok':True})
  elif path in ('/','/palabra','/estilo.css'):
   f=ROOT/('estilo.css' if path=='/estilo.css' else 'index.html' if path=='/palabra' or 'room' in parse_qs(parsed.query) else 'periplo.html')
   self.send(f.read_bytes(),typ='text/css; charset=utf-8' if path=='/estilo.css' else 'text/html; charset=utf-8')
  else:self.send({'error':'No encontrado'},404)
 def do_POST(self):
  if self.path not in ('/action','/hub-action'):self.send({'error':'No encontrado'},404);return
  try:
   n=int(self.headers.get('Content-Length','0'));require(0<n<=8192,'Petición inválida.');data=json.loads(self.rfile.read(n));require(isinstance(data,dict),'Petición inválida.')
   with LOCK:
    if self.path=='/hub-action':
     op=data.get('op')
     if op=='createWord':
      require(periplo.admin(self.token()),'Acceso de administrador necesario.')
      out=dispatch('',{'op':'create'},verified_admin=True);out['wordRoom']=True
     elif op=='join' and str(data.get('code','')).strip().upper() in ROOMS:
      out=dispatch('',data);out['wordRoom']=True
     else:out=periplo.action(self.token(),data,check_admin,reserved=ROOMS)
    else:out=dispatch(self.token(),data)
   self.send(out)
  except (ValueError,TypeError,KeyError,AttributeError) as e:self.send({'error':str(e)},400)
if __name__=='__main__':
 contexto.start()
 lexico.start()
 port=int(os.environ.get('PORT','8765'));print(f'Palabra oculta · Puerto {port}',flush=True);ThreadingHTTPServer(('0.0.0.0',port),Handler).serve_forever()
