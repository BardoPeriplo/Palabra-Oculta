"""Relaciones léxicas entre acepciones de OMW/MCR y WordNet 3.0.
No se envía ningún dato de juego a servicios externos. Solo se descargan diccionarios.
"""
from collections import defaultdict, Counter
from functools import lru_cache
from io import BytesIO
from urllib.request import urlopen, Request
from zipfile import ZipFile
from pathlib import Path
import threading, time, re
from contexto import norm
import expresiones
ROOT=Path(__file__).resolve().parent
MCR='https://raw.githubusercontent.com/omwn/omw-data/main/wns/mcr/wn-data-spa.tab'
WN='https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip'
WORDS={}
GRAPH={}
PARENTS={}
CHILDREN={}
STATUS={'wordnet':'pendiente','lemmas':0,'synsets':0}
STARTED=False
def fetch(url,filename,limit):
    path=ROOT/filename
    if path.exists() and path.stat().st_size<=limit:return path.read_bytes()
    buf=bytearray();start=time.monotonic()
    with urlopen(Request(url,headers={'User-Agent':'PeriploGames/6'}),timeout=15) as response:
        while True:
            if time.monotonic()-start>120:raise TimeoutError('Límite de tiempo')
            b=response.read(65536)
            if not b:break
            buf.extend(b)
            if len(buf)>limit:raise ValueError('Límite de descarga')
    return bytes(buf)
def sid(offset,pos):return offset+'-'+('a' if pos=='s' else pos)
def parse_lemmas(lines,phrases=None):
    words=defaultdict(set)
    for line in lines:
        if isinstance(line,bytes):line=line.decode('utf-8',errors='replace')
        if line.startswith('#'):continue
        row=line.strip().split('\t')
        if len(row)<3 or row[1] not in ('spa:lemma','lemma'):continue
        if not re.fullmatch(r'\d{8}-[nvars]',row[0]):continue
        w=norm(row[2].replace('_',' '))
        if w.isalpha():words[w].add(sid(row[0][:8],row[0][-1]))
        elif phrases is not None and ' ' in w:phrases.add(w)
    return dict(words)
def parse_graph(archive):
    edges=defaultdict(dict);parents=defaultdict(set);children=Counter()
    # English synset offsets coincide with OMW 1.4 / Princeton WordNet 3.0.
    weights={'#p':96.,'%p':96.,'#s':92.,'%s':92.,'#m':92.,'%m':92.,'@':92.,'~':92.,'@i':90.,'~i':90.,'*':93.,'>':91.,'&':92.,'=':88.,'^':86.}
    with ZipFile(BytesIO(archive)) as z:
        for pos,name in [('n','noun'),('v','verb'),('a','adj'),('r','adv')]:
            with z.open('wordnet/data.'+name) as stream:
                for raw in stream:
                    line=raw.decode('ascii',errors='replace').split('|',1)[0].split()
                    if len(line)<5 or not re.fullmatch(r'\d{8}',line[0]):continue
                    try:
                        a=sid(line[0],pos);j=4+2*int(line[3],16);count=int(line[j]);j+=1
                        for _ in range(count):
                            symbol,offset,other,lex=line[j:j+4];j+=4
                            if lex!='0000' or symbol not in weights:continue
                            b=sid(offset,other);v=weights[symbol]
                            edges[a][b]=max(edges[a].get(b,0.),v)
                            edges[b][a]=max(edges[b].get(a,0.),v)
                            if symbol in ('@','@i'):parents[a].add(b)
                            if symbol in ('~','~i'):parents[b].add(a)
                    except (ValueError,IndexError):continue
    for ps in parents.values():children.update(ps)
    return dict(edges),dict(parents),dict(children)
def initialize():
    global WORDS,GRAPH,PARENTS,CHILDREN
    STATUS['wordnet']='cargando'
    try:
        phrases=set()
        words=parse_lemmas(fetch(MCR,'mcr-spa.tab',30_000_000).splitlines(),phrases)
        if len(words)<10000:raise ValueError('Diccionario español incompleto')
        graph,parents,children=parse_graph(fetch(WN,'wordnet-3.0.zip',25_000_000))
        if len(graph)<30000:raise ValueError('Grafo WordNet incompleto')
        WORDS,GRAPH,PARENTS,CHILDREN=words,graph,parents,children
        expresiones.EXPRESSIONS=expresiones.index_phrases(phrases)
        STATUS.update(wordnet='activo',lemmas=len(words),synsets=len(graph),expressions=len(expresiones.EXPRESSIONS))
        print('WordNet ES activo: '+str(len(words))+' lemas',flush=True)
    except Exception as exc:
        STATUS['wordnet']='no disponible';print('WordNet ES: '+str(exc),flush=True)
def start():
    global STARTED
    if not STARTED:
        STARTED=True
        threading.Thread(target=initialize,daemon=True,name='lexico-es').start()
def active():return STATUS['wordnet']=='activo'
@lru_cache(maxsize=6000)
def relation(a,b):
    if not active() or a==b:return 0.,None
    xs=WORDS.get(a,());ys=WORDS.get(b,())
    if not xs or not ys:return 0.,None
    if set(xs)&set(ys):return 98.,'WordNet · misma acepción'
    best=0.;source=None
    for x in xs:
        for y in ys:
            direct=GRAPH.get(x,{}).get(y,0.)
            if direct>best:best,source=direct,'WordNet · relación léxica directa'
            common=PARENTS.get(x,set())&PARENTS.get(y,set())
            for p in common:
                n=CHILDREN.get(p,0)
                if 2<=n<=12:
                    v=91.-.65*(n-2)
                    if v>best:best,source=v,'WordNet · categoría específica compartida'
            # Solo dos pasos por un nodo de grado pequeño; evitar puentes genéricos.
            nx=GRAPH.get(x,{});ny=GRAPH.get(y,{})
            for p in nx.keys()&ny.keys():
                if len(GRAPH.get(p,{}))<=12 and nx[p]>=92 and ny[p]>=92:
                    v=86.
                    if v>best:best,source=v,'WordNet · relación conceptual indirecta'
    return best,source
def association(forms_a,forms_b,threshold):
    best=0.;source=None
    for a in forms_a:
        for b in forms_b:
            v,kind=relation(*sorted((a,b)))
            if v>best:best,source=v,kind
    if not best:return 0.,None
    return min(98.,round(best+max(0.,.52-threshold)*35-max(0.,threshold-.52)*25,1)),source
