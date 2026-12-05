"""Juego de equipos inspirado en Código Secreto. El servidor conserva la clave."""
import random,re
from semantica import norm,same_word,obvious_derivative
COLORS=('red','blue')
NAMES={'red':'Rojo','blue':'Azul','neutral':'Neutral','assassin':'Asesina'}
def other(team):return 'blue' if team=='red' else 'red'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def start(r,words):
 players=list(r['players'])
 need(len(players)>=4,'Código Secreto necesita al menos cuatro jugadores.')
 need(len(words)==25 and len(set(map(norm,words)))==25,'El tablero necesita 25 palabras distintas.')
 random.shuffle(players)
 teams={p:COLORS[i%2] for i,p in enumerate(players)}
 # Preferir jefes que no hayan desempeñado el papel en la última partida.
 old=set(r.get('csPreviousChiefs',[]))
 chiefs={c:random.choice([p for p in players if teams[p]==c and p not in old] or [p for p in players if teams[p]==c]) for c in COLORS}
 first=random.choice(COLORS)
 marks=[first]*9+[other(first)]*8+['neutral']*7+['assassin']
 random.shuffle(marks)
 r['csPreviousChiefs']=list(chiefs.values())
 r['cs']=dict(teams=teams,chiefs=chiefs,turn=first,phase='clue',words=words,marks=marks,revealed=[],clue='',number=0,left=0,guessed=0,serial=1,log=[],winner=None)
 r.update(stage='codeplay',deadline=0,question='Código Secreto · El jefe del equipo activo da una pista.',result='',choices=[],private={})
def note(c,msg):
 c['log'].append(msg);del c['log'][:-60]
def remaining(c,team):
 return sum(i not in c['revealed'] and m==team for i,m in enumerate(c['marks']))
def finish(r,winner,msg):
 c=r['cs'];c['phase']='end';c['winner']=winner;note(c,msg)
 for p,team in c['teams'].items():
  if team==winner:r['players'][p]['points']+=3
 r.update(stage='finish',deadline=0,result=msg,question='Tablero final · '+NAMES[winner]+' gana.')
def next_turn(c):
 c.update(turn=other(c['turn']),phase='clue',clue='',number=0,left=0,guessed=0,serial=c['serial']+1)
def action(r,token,data):
 need(r['stage']=='codeplay','La partida no está activa.')
 c=r['cs'];team=c['teams'].get(token);op=data.get('op')
 need(team==c['turn'],'No es el turno de tu equipo.')
 need(data.get('serial')==c['serial'],'El turno ha cambiado. Revisa el tablero.')
 if op=='csClue':
  need(c['phase']=='clue' and c['chiefs'][team]==token,'Solo el jefe activo puede dar pistas.')
  w=str(data.get('clue','')).strip()
  need(0<len(w)<=50 and re.fullmatch(r'[^\W\d_]+',w,re.UNICODE),'Escribe una sola palabra sin números.')
  try:n=int(data.get('number'))
  except (ValueError,TypeError):raise ValueError('Número inválido.')
  need(1<=n<=remaining(c,team),'El número debe estar entre 1 y las palabras que os quedan.')
  need(not any(same_word(w,x) or obvious_derivative(w,x) or (len(norm(x))>=4 and norm(x) in norm(w)) for i,x in enumerate(c['words']) if i not in c['revealed']),'No puedes usar una palabra visible ni una variante evidente.')
  c.update(phase='guess',clue=w,number=n,left=n+1,guessed=0,serial=c['serial']+1)
  note(c,NAMES[team]+': '+w+' ('+str(n)+')')
 elif op in ('csGuess','csPass'):
  need(c['phase']=='guess' and c['chiefs'][team]!=token,'Solo los agentes del equipo activo pueden elegir.')
  if op=='csPass':
   need(c['guessed']>0,'Debéis intentar al menos una palabra.');note(c,NAMES[team]+' termina su turno.');next_turn(c);return
  i=data.get('index')
  need(type(i) is int and 0<=i<25 and i not in c['revealed'],'Carta no disponible.')
  c['revealed'].append(i);mark=c['marks'][i];c['guessed']+=1;c['left']-=1;c['serial']+=1
  note(c,NAMES[team]+' revela '+c['words'][i]+' ('+NAMES[mark]+')')
  if mark=='assassin':finish(r,other(team),'¡'+NAMES[team]+' encontró la palabra asesina! Gana '+NAMES[other(team)]+'.');return
  for color in COLORS:
   if remaining(c,color)==0:finish(r,color,'¡El equipo '+NAMES[color]+' encontró a todos sus agentes!');return
  if mark!=team or c['left']<=0:next_turn(c)
 else:raise ValueError('Acción no válida.')
def view(r,token):
 c=r['cs'];team=c['teams'].get(token);chief=team is not None and c['chiefs'][team]==token;end=c['phase']=='end'
 return dict(team=team,chief=chief,turn=c['turn'],phase=c['phase'],clue=c['clue'],number=c['number'],left=c['left'],guessed=c['guessed'],serial=c['serial'],winner=c['winner'],
  canClue=chief and team==c['turn'] and c['phase']=='clue',canGuess=team is not None and not chief and team==c['turn'] and c['phase']=='guess',
  remaining={x:remaining(c,x) for x in COLORS},log=c['log'][:],
  teams={x:[dict(name=r['players'][p]['name'],chief=c['chiefs'][x]==p) for p in c['teams'] if c['teams'][p]==x] for x in COLORS},
  cards=[dict(word=w,revealed=i in c['revealed'],color=c['marks'][i] if chief or end or i in c['revealed'] else None) for i,w in enumerate(c['words'])])
