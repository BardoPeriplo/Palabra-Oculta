import time, secrets, random, re, unicodedata
# All state is volatile; the caller holds the main server lock.
ADMINS={}; ROOMS={}; TOKENS={}; ARCHIVE=[]
CATALOG={
'quiz':('aula','Gran concurso','quiz'),
'battle':('aula','Batalla de conocimientos','battle'),
'auction':('aula','La subasta','auction'),
'escape':('aula','Escape room digital','escape'),
'connections':('aula','Conexiones','connections'),
'impostor':('aula','El impostor','impostor'),
'bomb':('aula','La bomba','bomb'),
'infiltrado':('amigos','El infiltrado','impostor'),
'wolf':('amigos','El pueblo duerme','wolf'),
'author':('amigos','¿Quién ha escrito esto?','author'),
'absurd':('amigos','Respuestas absurdas','textvote'),
'trial':('amigos','El juicio','textvote'),
'betray':('amigos','Traición','betray'),
'mission':('amigos','Misión secreta','mission'),
'devil':('amigos','El plan del diablo','tournament'),
'likely':('fiesta','¿Quién es más probable que...?','social'),
'friends':('fiesta','¿Cuánto conoces a tus amigos?','friends'),
'forbidden':('fiesta','Palabras prohibidas','mission'),
'rank':('fiesta','Ranking de amigos','social'),
'roulette':('fiesta','Ruleta de la fiesta','roulette'),
'never':('fiesta','Yo nunca','never'),
'tournament':('torneo','Torneo personalizado','tournament')}
QUIZ=[
('¿Qué componente almacena datos sin corriente?',['RAM','SSD','CPU','Caché'],1),
('¿Cuál es la unidad de resistencia eléctrica?',['Voltio','Amperio','Ohmio','Vatio'],2),
('¿Cuánto es 3 + 4 × 2?',['14','11','10','18'],1),
('¿Qué dispositivo conecta redes diferentes?',['Router','Monitor','Teclado','Altavoz'],0),
('¿Cuál es la función principal de la RAM?',['Almacenamiento temporal','Refrigeración','Conversión de tensión','Impresión'],0),
('¿Qué planeta está más cerca del Sol?',['Venus','Marte','Mercurio','Tierra'],2),
('¿Cuántos lados tiene un hexágono?',['5','6','7','8'],1),
('¿Qué magnitud se mide en amperios?',['Tensión','Corriente','Potencia','Resistencia'],1),
('¿Qué protocolo se utiliza para navegar por páginas web?',['HTTP','SMTP','FTP','SSH'],0),
('¿Qué resultado da 12 ÷ 3 + 2?',['2','4','6','8'],2),
('¿Qué herramienta mide tensión y resistencia?',['Multímetro','Soldador','Crimpadora','Destornillador'],0),
('¿Cuál es el sistema binario de 5?',['100','110','101','111'],2)]
ESCAPE=[('Candado 1: 7 × 8 + 4. Introduce el código.','60'),('Candado 2: la mitad de 144.','72'),('Candado 3: un circuito tiene 12 V y 3 Ω. ¿Cuántos amperios?','4'),('Candado 4: convierte 1010 binario a decimal.','10'),('Candado 5: 3 resistencias en serie de 10 Ω. ¿Total?','30'),('Candado 6: 2 elevado a 8.','256')]
SETS=[
[['perro','gato','conejo','hámster'],['rojo','azul','verde','amarillo'],['teclado','ratón','monitor','impresora'],['manzana','pera','uva','naranja']],
[['voltio','amperio','ohmio','vatio'],['lunes','martes','jueves','viernes'],['tenis','fútbol','baloncesto','natación'],['violín','piano','guitarra','flauta']],
[['CPU','RAM','SSD','GPU'],['Madrid','Vigo','Lugo','Sevilla'],['primavera','verano','otoño','invierno'],['salmón','atún','merluza','sardina']]]
WORDS=[('playa','piscina'),('ordenador','tableta'),('perro','lobo'),('pizza','empanada'),('tren','metro'),('cine','teatro'),('montaña','colina'),('móvil','reloj'),('guitarra','bajo'),('bosque','selva')]
BOMBS=[('Animales','perro gato león tigre elefante jirafa mono caballo vaca oveja cabra cerdo conejo ratón lobo zorro oso cebra rinoceronte hipopótamo delfín ballena tiburón pulpo calamar águila búho pato gallina paloma serpiente tortuga cocodrilo rana pingüino'),('Frutas','manzana pera uva naranja plátano banana fresa kiwi sandía melón mango papaya cereza melocotón ciruela limón mandarina piña coco higo granada arándano frambuesa albaricoque'),('Informática','cpu ram gpu ssd teclado ratón monitor impresora router switch cable fuente placa procesador memoria ventilador disco usb ethernet wifi linux windows navegador'),('Deportes','fútbol tenis baloncesto natación atletismo voleibol balonmano rugby ciclismo boxeo golf pádel hockey béisbol esgrima remo surf esquí ajedrez')]
PROMPTS={
'author':['Inventad una excusa para llegar tarde.','Describe tu superpoder inútil.','¿Qué llevarías a una isla desierta?','Escribe un titular de periódico absurdo.'],
'absurd':['¿Qué no debería decir un piloto antes de despegar?','Inventa un nombre para un restaurante terrible.','¿Qué objeto sería el peor regalo de cumpleaños?','Escribe el lema de un villano incompetente.'],
'trial':['Se acusa a un personaje ficticio de robar la última croqueta. Presenta una defensa absurda.','Defiende a un robot acusado de quedarse dormido trabajando.','Argumenta por qué un dragón debería tener permiso de conducir.'],
'likely':['¿Quién sobreviviría mejor a una invasión de patos?','¿Quién improvisaría mejor un discurso?','¿Quién llegaría tarde a su propia fiesta?','¿Quién organizaría la mejor excursión?'],
'rank':['Vota al mejor improvisador.','Vota al mejor estratega.','Vota a quien mejor resolvería un misterio.','Vota a quien haría reír a todo el grupo.'],
'friends':['¿Cuál sería tu plan ideal para un sábado?','¿Qué comida elegirías para una cena?','¿Qué superpoder escogerías?','¿Qué juego llevarías a una isla?'],
'never':['Nunca he olvidado el nombre de alguien al saludar.','Nunca he enviado un mensaje al chat equivocado.','Nunca he cantado una canción inventándome la letra.','Nunca he perdido algo que tenía en la mano.','Nunca he llegado demasiado pronto a una cita.'],
'roulette':['Cuenta una anécdota graciosa, si te apetece.','Imita un sonido de animal.','Inventa una palabra y su definición.','Describe una película sin mencionar su título.','Haz un dibujo imaginario y que alguien lo adivine.'],
'mission':['Consigue que alguien diga «exactamente».','Haz que alguien mencione un animal.','Consigue que alguien diga un color.','Logra que alguien te pregunte la hora.','Introduce discretamente un refrán en la conversación.'],
'forbidden':['literalmente','vale','entonces','bueno','claro','pero','exactamente','ahora','cosa','sí','no','también']}
def require(ok,msg):
 if not ok: raise ValueError(msg)
def norm(x):return ''.join(c for c in unicodedata.normalize('NFD',str(x).strip().lower()) if unicodedata.category(c)!='Mn')
def key():return secrets.token_urlsafe(24)
def now():return time.time()
def clean(x,n=160):return str(x).strip()[:n]
def admin(token):return token in ADMINS and ADMINS[token]>now()
def score(r,p,n):r['players'][p]['points']+=n
def people(r,alive=False):return [p for p,v in r['players'].items() if not alive or v.get('alive',True)]
def summary(r):return dict(code=r['code'],game=r['game'],category=r['category'],stage=r['stage'],round=r['round'],players=[dict(name=v['name'],points=v['points']) for v in r['players'].values()])
def catalog():return [dict(id=k,category=v[0],name=v[1],kind=v[2]) for k,v in CATALOG.items()]
def prune():
 for t,e in list(ADMINS.items()):
  if e<now():del ADMINS[t]
 for c,r in list(ROOMS.items()):
  if now()-r['last']>7200:close(r)
def close(r):
 ARCHIVE.append(summary(r));del ARCHIVE[:-60]
 for t,c in list(TOKENS.items()):
  if c==r['code']:del TOKENS[t]
 ROOMS.pop(r['code'],None)
def room(token):
 c=TOKENS.get(token);require(c in ROOMS,'Sala cerrada o sesión caducada.');r=ROOMS[c];r['last']=now();tick(r);return r
def ishost(r,t):return t==r['host'] or admin(t)
def create(data,reserved=None):
 g=data.get('game');require(g in CATALOG,'Juego no válido.')
 c,n,k=CATALOG[g];plan=data.get('plan',[])
 if k=='tournament':
  if g=='devil':plan=['quiz','impostor','connections','betray','bomb']
  require(isinstance(plan,list) and 1<=len(plan)<=12 and all(x in CATALOG and CATALOG[x][2] not in ('tournament','wolf') for x in plan),'Selecciona de 1 a 12 pruebas.')
  if any(CATALOG[x][0]=='fiesta' for x in plan):c='fiesta'
 else:plan=[g]
 code=''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(6))
 while code in ROOMS or code in (reserved or {}):code=''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(6))
 host=key();pin=''.join(secrets.choice('0123456789') for _ in range(6)) if c=='fiesta' else ''
 rounds=max(1,min(12,int(data.get('rounds',5))))
 custom=clean(data.get('custom',''),3000).splitlines()
 r=dict(code=code,host=host,game=g,category=c,plan=plan,rounds=rounds if k!='tournament' else len(plan),players={},stage='lobby',round=0,last=now(),locked=False,pin=pin,seconds=max(15,min(120,int(data.get('seconds',40)))),auto=data.get('auto',True) is not False,resultSeconds=8,custom=[clean(x) for x in custom if x.strip()],result='',deadline=0,sub={},choices=[],question='',private={},votes={},solved={},used=[],current=g)
 ROOMS[code]=r;TOKENS[host]=code;return dict(code=code,token=host)
def reset_phase(r,stage,seconds=None):
 r.update(stage=stage,sub={},deadline=now()+(seconds or r['seconds']),result='')
def start_round(r):
 r['round']+=1
 if r['round']>r['rounds']:
  r.update(stage='finish',deadline=0,result='Torneo o partida finalizada.',round=r['rounds'],private={},claims=[]);return
 g=r['plan'][(r['round']-1)%len(r['plan'])];k=CATALOG[g][2];r.update(current=g,kind=k,private={},choices=[],question='',sub={},votes={},result='',solved={},used=[],claims=[])
 reset_phase(r,'play')
 i=r['round']-1;ps=people(r)
 custom=r['custom']
 if k in ('quiz','battle','auction'):
  q,opts,answer=QUIZ[i%len(QUIZ)]
  if custom:
   line=custom[i%len(custom)].split('|')
   if len(line)==6 and line[-1].strip() in ('1','2','3','4'):q,opts,answer=line[0],line[1:5],int(line[-1])-1
  r.update(question=q,choices=opts,answer=answer)
 elif k=='escape':
  q,a=ESCAPE[i%len(ESCAPE)];r.update(question=q,answer=a)
 elif k=='connections':
  groups=SETS[i%len(SETS)];words=sum(groups,[]);random.shuffle(words);r.update(question='Selecciona cuatro palabras que pertenezcan al mismo grupo. Resuelve los cuatro grupos.',choices=words,groups=groups,deadline=now()+max(60,r['seconds']))
  r['solved']={p:[] for p in ps}
 elif k=='impostor':
  a,b=WORDS[i%len(WORDS)];spy=random.choice(ps);r['spy']=spy;r['question']='Da una pista de una sola palabra sin revelar directamente tu concepto.'
  r['private']={p:('Eres el impostor. No tienes palabra.' if g=='impostor' else 'Tu palabra: '+b) if p==spy else 'Tu palabra: '+a for p in ps}
 elif k=='bomb':
  q,words=BOMBS[i%len(BOMBS)];r.update(question='Categoría: '+q,valid=words.split(),active=random.choice(ps),deadline=now()+min(12,r['seconds']),passed=0)
 elif k=='wolf':
  if i==0:
   for v in r['players'].values():v['alive']=True
   wolf=random.choice(ps);r['wolf']=wolf
  r['private']={p:('Eres el lobo' if p==r['wolf'] else 'Eres aldeano') for p in ps}
  r.update(stage='night',question='Noche: el lobo elige una víctima.',deadline=now()+r['seconds'])
 elif k=='betray':
  r.update(question='Decide en secreto: cooperar o traicionar. Cooperar da 2 puntos si todos cooperan; traicionar da 3 si hay cooperadores, 0 si todos traicionan. Cooperar frente a una traición da 0.',choices=['Cooperar','Traicionar'])
 elif k=='mission':
  tasks=PROMPTS[g];tasks=random.sample(tasks,len(tasks))
  r['private']={p:tasks[j%len(tasks)] for j,p in enumerate(ps)}
  r.update(question='Cumple tu misión en la conversación. Marca cumplida o pasa. El organizador valida después.',choices=['Cumplida','Paso'],deadline=now()+max(60,r['seconds']))
 elif k=='roulette':
  r.update(question=random.choice(PROMPTS[g]),active=ps[i%len(ps)],choices=['Hecho','Paso'])
 elif k=='social':
  r.update(question=(custom or PROMPTS[g])[i%len(custom or PROMPTS[g])],choices=[])
 elif k=='never':
  r.update(question=(custom or PROMPTS[g])[i%len(custom or PROMPTS[g])],choices=['Me ha pasado','No me ha pasado','Prefiero no responder'])
 elif k=='friends':
  target=ps[i%len(ps)];r.update(question='Predice la respuesta de '+r['players'][target]['name']+': '+(custom or PROMPTS[g])[i%len(custom or PROMPTS[g])],target=target)
 else:r['question']=(custom or PROMPTS[g])[i%len(custom or PROMPTS[g])]
def finish(r,msg):
 delay=20 if r.get('kind')=='mission' and r.get('claims') else r['resultSeconds']
 r.update(stage='result',deadline=now()+delay if r['auto'] else 0,result=msg)
def label(r,p):return r['players'].get(p,{}).get('name','?')
def pub(r,p):return r['players'][p]['public']
def internal(r,p):return next((t for t,v in r['players'].items() if v['public']==p),None)
def options(r,token):
 k=r.get('kind');stage=r['stage'];ps=people(r,k=='wolf')
 if stage=='vote':
  if k in ('impostor','wolf','social'):return [{'v':pub(r,p),'label':label(r,p)} for p in ps if p!=token]
  if k=='author':return [{'v':pub(r,p),'label':label(r,p)} for p in ps if p!=token]
  if k=='textvote':return [{'v':pub(r,p),'label':v} for p,v in r['texts'].items() if p!=token]
 if stage=='night' and token==r.get('wolf'):return [{'v':pub(r,p),'label':label(r,p)} for p in ps if p!=token]
 if k=='social' and stage=='play':return [{'v':pub(r,p),'label':label(r,p)} for p in ps if p!=token]
 if k=='connections':return [{'v':w,'label':w} for w in r['choices'] if not any(w in r['groups'][j] for j in r['solved'].get(token,[]))]
 return [{'v':str(i),'label':x} for i,x in enumerate(r.get('choices',[]))]
def expected(r):
 ps=people(r,r.get('kind')=='wolf')
 k=r.get('kind')
 if r['stage']=='night':return [r['wolf']]
 if k in ('bomb','roulette'):return [r['active']]
 if k=='author' and r['stage']=='vote':return [p for p in ps if p!=r['author']]
 if k=='textvote' and r['stage']=='vote':return [p for p in ps if any(x!=p for x in r['texts'])]
 if k=='connections':return ps
 return ps
def settle(r):
 k=r['kind'];sub=r['sub'];ps=people(r);stage=r['stage']
 if k in ('quiz','battle','auction','escape'):
  winners=[]
  for p,v in sub.items():
   correct=norm(v['value'])==norm(r['answer'])
   if correct:winners.append(label(r,p))
   n=(v['bid'] if correct else -v['bid']) if k=='auction' else (3 if correct else -1) if k=='battle' else (2 if correct else 0)
   score(r,p,n)
  a=r['choices'][r['answer']] if isinstance(r['answer'],int) else r['answer']
  finish(r,'Respuesta: '+a+'. Aciertos: '+(', '.join(winners) or 'ninguno'))
 elif k=='connections':finish(r,'Grupos: '+' / '.join(', '.join(g) for g in r['groups']))
 elif k=='impostor':
  if stage=='play':
   r['texts']={p:v['value'] for p,v in sub.items()};reset_phase(r,'vote');r['question']='¿Quién es el impostor?';return
  spy=r['spy'];hits=[p for p,v in sub.items() if v['value']==spy and p!=spy]
  for p in hits:score(r,p,2)
  if not hits:score(r,spy,3)
  finish(r,'El impostor era '+label(r,spy)+'. '+str(len(hits))+' aciertos.')
 elif k=='bomb':finish(r,'Se agotó el tiempo de '+label(r,r['active'])+'. Palabras aceptadas: '+', '.join(r['used']))
 elif k=='wolf':
  if stage=='night':
   v=sub.get(r['wolf'],{}).get('value')
   if v in r['players'] and v!=r['wolf']:r['players'][v]['alive']=False
   if len(people(r,True))<=2:score(r,r['wolf'],5);r['rounds']=r['round'];finish(r,'El lobo gana. Era '+label(r,r['wolf']));return
   reset_phase(r,'vote');r['question']='Amanece. '+(label(r,v)+' ha sido eliminado. ' if v else 'Nadie ha sido eliminado. ')+'Votad al sospechoso.';return
  counts={}
  for v in sub.values():counts[v['value']]=counts.get(v['value'],0)+1
  leaders=[p for p,n in counts.items() if n==max(counts.values())] if counts else []
  if len(leaders)==1:
   p=leaders[0];r['players'][p]['alive']=False
   if p==r['wolf']:
    for a in people(r):
     if a!=p:score(r,a,3)
    r['rounds']=r['round'];finish(r,'Los aldeanos ganan. El lobo era '+label(r,p));return
  if len(people(r,True))<=2:score(r,r['wolf'],5);r['rounds']=r['round'];finish(r,'El lobo gana. Era '+label(r,r['wolf']));return
  finish(r,'Eliminado: '+label(r,leaders[0]) if len(leaders)==1 else 'Empate: nadie eliminado.')
 elif k in ('textvote','author'):
  if stage=='play':
   r['texts']={p:v['value'] for p,v in sub.items()}
   if not r['texts']:finish(r,'No se recibieron respuestas.');return
   if k=='author':
    r['author']=random.choice(list(r['texts']));q='¿Quién escribió: «'+r['texts'][r['author']]+'»?'
   else:q='Vota la respuesta más divertida. No puedes votarte.'
   reset_phase(r,'vote');r['question']=q
   if not expected(r):finish(r,'No hay suficientes respuestas para votar.')
   return
  if k=='author':
   hits=[p for p,v in sub.items() if v['value']==r['author']]
   for p in hits:score(r,p,2)
   finish(r,'Autor: '+label(r,r['author'])+'. '+str(len(hits))+' aciertos.')
  else:
   counts={}
   for v in sub.values():counts[v['value']]=counts.get(v['value'],0)+1
   for p,n in counts.items():score(r,p,n)
   finish(r,'Votos: '+(', '.join(label(r,p)+': '+str(n) for p,n in counts.items()) or 'ninguno'))
 elif k=='social':
  counts={}
  for v in sub.values():counts[v['value']]=counts.get(v['value'],0)+1
  for p,n in counts.items():score(r,p,n)
  finish(r,'Votos: '+(', '.join(label(r,p)+': '+str(n) for p,n in sorted(counts.items(),key=lambda x:-x[1])) or 'ninguno'))
 elif k=='friends':
  target=r['target'];answer=sub.get(target,{}).get('value','')
  hits=[p for p,v in sub.items() if p!=target and answer and norm(v['value'])==norm(answer)]
  for p in hits:score(r,p,2)
  finish(r,'Respuesta de '+label(r,target)+': '+(answer or 'sin respuesta')+'. Aciertos: '+str(len(hits)))
 elif k=='betray':
  cooperate=sum(v['value']=='0' for v in sub.values());allc=cooperate==len(ps)
  for p,v in sub.items():score(r,p,2 if allc else 3 if v['value']=='1' and cooperate else 0)
  finish(r,str(cooperate)+' cooperaron; '+str(sum(v['value']=='1' for v in sub.values()))+' traicionaron.')
 elif k=='mission':
  r['claims']=[p for p,v in sub.items() if v['value']=='0'];finish(r,'Misiones declaradas cumplidas: '+(', '.join(label(r,p) for p in r['claims']) or 'ninguna')+'. El organizador puede validarlas.')
 elif k=='roulette':finish(r,'Reto '+('completado' if any(v['value']=='0' for v in sub.values()) else 'omitido')+'.')
 elif k=='never':
  finish(r,'Me ha pasado: '+str(sum(v['value']=='0' for v in sub.values()))+' · No: '+str(sum(v['value']=='1' for v in sub.values()))+' · Sin respuesta o paso: '+str(len(ps)-sum(v['value'] in ('0','1') for v in sub.values())))
def tick(r):
 if r['stage'] in ('play','vote','night') and r['deadline']<=now():settle(r)
 elif r['stage']=='result' and r['auto'] and r['deadline'] and r['deadline']<=now():start_round(r)
def submit(r,t,data):
 require(r['stage'] in ('play','vote','night') and t in expected(r),'No es tu turno.')
 k=r['kind'];v=clean(data.get('value',''),300);require(v,'Introduce una respuesta.')
 if k=='connections':
  words=[norm(x) for x in v.split(',')];require(len(words)==4 and len(set(words))==4,'Selecciona cuatro palabras distintas.')
  match=next((i for i,g in enumerate(r['groups']) if set(words)==set(map(norm,g))),None)
  require(match is not None,'No forman un grupo. Prueba otra combinación.')
  require(match not in r['solved'][t],'Ya resolviste ese grupo.');r['solved'][t].append(match);score(r,t,2)
  if all(len(x)==4 for x in r['solved'].values()):settle(r)
  return
 if k=='bomb':
  w=norm(v);require(w in list(map(norm,r['valid'])) and w not in r['used'],'Palabra no incluida en el banco o repetida.')
  r['used'].append(w);score(r,t,1);ps=people(r);r['active']=ps[(ps.index(t)+1)%len(ps)];r['deadline']=now()+min(12,r['seconds']);return
 require(t not in r['sub'],'Ya has respondido.')
 opts=options(r,t)
 if opts:require(v in [x['v'] for x in opts],'Opción no válida.')
 if (r['stage']=='vote' and k in ('impostor','wolf','author','textvote','social')) or (r['stage']=='night' and k=='wolf') or (r['stage']=='play' and k=='social'):
  v=internal(r,v);require(v is not None,'Voto no válido.')
 if k=='impostor' and r['stage']=='play':require(re.fullmatch(r'[^\W\d_]+(?:-[^\W\d_]+)*',v,re.UNICODE),'Escribe una sola palabra.')
 bid=max(1,min(5,int(data.get('bid',1)))) if k=='auction' else 0
 r['sub'][t]=dict(value=v,bid=bid)
 if all(p in r['sub'] for p in expected(r)):settle(r)
def action(token,data,check_password,reserved=None):
 prune();op=data.get('op')
 if op=='login':
  check_password(data.get('password'));require(len(ADMINS)<50,'Demasiadas sesiones administrativas.');t=key();ADMINS[t]=now()+28800;return dict(admin=t)
 if op=='logout':ADMINS.pop(token,None);return {'ok':True}
 if op=='create':
  require(admin(token),'Acceso de administrador necesario.');require(len(ROOMS)<30,'Servidor ocupado.');return create(data,reserved)
 if op=='resume':
  require(admin(token),'Acceso de administrador necesario.');r=ROOMS.get(data.get('code'));require(r,'Sala no disponible.');return dict(token=r['host'],code=r['code'])
 if op=='join':
  code=clean(data.get('code'),6).upper();r=ROOMS.get(code);require(r and r['stage']=='lobby' and not r['locked'],'Sala no disponible o cerrada.')
  require(not r['pin'] or secrets.compare_digest(r['pin'],clean(data.get('pin',''),6)),'PIN incorrecto.')
  require(len(r['players'])<12,'Sala llena.');name=clean(data.get('name',''),40)
  require(name and norm(name) not in [norm(x['name']) for x in r['players'].values()],'Elige otro apodo.')
  t=key();TOKENS[t]=code;r['players'][t]=dict(name=name,points=0,alive=True,public=secrets.token_hex(8));return dict(token=t,code=code)
 r=room(token)
 if op=='submit':require(token in r['players'],'Solo jugadores.');submit(r,token,data)
 else:
  require(ishost(r,token),'Solo el administrador.')
  if op=='start':
   require(r['stage']=='lobby','Partida ya iniciada.');minimum=4 if 'wolf' in r['plan'] else 3 if any(CATALOG[g][2]=='impostor' for g in r['plan']) else 2
   require(len(r['players'])>=minimum,'Se necesitan '+str(minimum)+' jugadores.');start_round(r)
  elif op=='next':require(r['stage']=='result' and data.get('round',r['round'])==r['round'],'La ronda ya ha cambiado o aún no ha terminado.');start_round(r)
  elif op=='force':require(r['stage'] in ('play','vote','night'),'No hay fase activa.');settle(r)
  elif op=='lock':r['locked']=not r['locked']
  elif op=='close':close(r)
  elif op=='kick':
   require(r['stage']=='lobby','Solo en sala de espera.');p=internal(r,data.get('player'));require(p in r['players'],'Jugador no válido.');del r['players'][p];TOKENS.pop(p,None)
  elif op=='validate':
   require(r['stage']=='result' and r.get('kind')=='mission','No disponible.');p=internal(r,data.get('player'));require(p in r.get('claims',[]),'Misión no declarada.');r['claims'].remove(p);score(r,p,2)
  else:raise ValueError('Acción no válida.')
 return {'ok':True}
def state(token):
 prune()
 if admin(token):return dict(admin=True,catalog=catalog(),rooms=[summary(r) for r in ROOMS.values()],archive=ARCHIVE)
 if token not in TOKENS:return {'guest':True}
 r=room(token);host=ishost(r,token);k=r.get('kind');stage=r['stage'];player=token in r['players']
 out=summary(r);out.update(host=host,player=player,auto=r['auto'],current=CATALOG[r['current']][1],kind=k,question=r['question'],deadline=r['deadline'],result=r['result'],total=r['rounds'],answered=token in r['sub'],responseCount=len(r['sub']),eligible=player and stage in ('play','vote','night') and token in expected(r) and (k!='connections' or len(r['solved'].get(token,[]))<4),me=label(r,token) if player else '',private=r['private'].get(token,''),options=options(r,token) if player and stage in ('play','vote','night') and token in expected(r) else [],serverTime=now())
 if k=='impostor' and stage=='vote':out['clues']=[dict(name=label(r,p),text=v) for p,v in r['texts'].items()]
 if k=='bomb' and stage=='play':out.update(active=label(r,r['active']),used=r['used'])
 if k=='connections':out['solved']=len(r['solved'].get(token,[]))
 if k=='wolf':out['alive']=[label(r,p) for p in people(r,True)]
 if host:
  out.update(pin=r['pin'],locked=r['locked'],playerIds=[dict(id=pub(r,p),name=label(r,p)) for p in people(r)],claims=[dict(id=pub(r,p),name=label(r,p),mission=r['private'].get(p,'')) for p in r.get('claims',[]) if stage=='result'])
 return out
