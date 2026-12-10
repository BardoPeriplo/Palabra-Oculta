"""Contexto v5: fastText ES + coocurrencias reales de Universal Dependencies.
Fuentes: https://fasttext.cc/docs/en/pretrained-vectors.html (CC BY-SA 3.0).
UD Spanish-AnCora (CC BY 4.0), UD Spanish-GSD (CC BY-SA 4.0), release r2.16.
Solo se descargan recursos públicos, nunca se envían las palabras de una partida.
"""
from pathlib import Path
from array import array
from collections import Counter
from functools import lru_cache
import gzip,json,math,random,statistics,threading,time,unicodedata,re
from urllib.request import Request,urlopen
ROOT=Path(__file__).resolve().parent
FAST_URL='https://dl.fbaipublicfiles.com/fasttext/vectors-wiki/wiki.es.vec'
UD_SOURCES=(
 ('AnCora','https://raw.githubusercontent.com/UniversalDependencies/UD_Spanish-AnCora/r2.16/es_ancora-ud-train.conllu'),
 ('GSD','https://raw.githubusercontent.com/UniversalDependencies/UD_Spanish-GSD/r2.16/es_gsd-ud-train.conllu'))
LIMIT=20000
FAST_CACHE=ROOT/'contexto_fasttext.vec.gz'
CORPUS_CACHE=ROOT/'contexto_ud.json.gz'
VECTORS={}
REFERENCES=()
CORPUS=None
STATUS={'fasttext':'pendiente','corpus':'pendiente','vectors':0,'sentences':0,'pairs':0}
STARTED=False
def norm(w):
    s=unicodedata.normalize('NFD',str(w).strip().lower())
    return unicodedata.normalize('NFC',''.join(c for c in s if c not in ('\u0301','\u0308','\u0300','\u0302')))
def key(a,b):return '\t'.join(sorted((a,b)))
def clamp(x):return max(0.,min(1.,x))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def lines(url,limit_bytes,limit_seconds):
    start=time.monotonic();total=0
    with urlopen(Request(url,headers={'User-Agent':'PeriploGames/5 contextual-model'}),timeout=15) as response:
        while True:
            if time.monotonic()-start>limit_seconds:raise TimeoutError('Tiempo máximo de descarga')
            line=response.readline(65537)
            if not line:break
            total+=len(line)
            if len(line)>65536 or total>limit_bytes:raise ValueError('Límite de descarga')
            yield line
def parse_vectors(source,save=None):
    rows=iter(source);header=next(rows).decode('utf-8').split()
    if len(header)!=2 or int(header[1])!=300:raise ValueError('Formato fastText inesperado')
    if save:save.write(('{} 300\n'.format(LIMIT)).encode())
    out={}
    for i,raw in enumerate(rows):
        if i>=LIMIT:break
        parts=raw.decode('utf-8',errors='strict').split()
        if len(parts)!=301:continue
        w=norm(parts[0])
        if not w.isalpha() or w in out:continue
        v=array('f',map(float,parts[1:]))
        n=math.sqrt(dot(v,v))
        if not math.isfinite(n) or n<1e-8:continue
        out[w]=array('f',(x/n for x in v))
        if save:save.write(raw)
    if len(out)<5000:raise ValueError('Vocabulario contextual incompleto')
    return out
def load_fasttext():
    if FAST_CACHE.exists():
        try:
            with gzip.open(FAST_CACHE,'rb') as stream:return parse_vectors(stream)
        except Exception:FAST_CACHE.unlink(missing_ok=True)
    tmp=FAST_CACHE.with_suffix('.tmp')
    try:
        with gzip.open(tmp,'wb',compresslevel=3) as save:
            out=parse_vectors(lines(FAST_URL,100_000_000,150),save)
        tmp.replace(FAST_CACHE)
        return out
    finally:tmp.unlink(missing_ok=True)
def sentences(source):
    seq=[]
    for raw in source:
        line=raw.decode('utf-8',errors='replace').strip()
        if not line:
            if seq:yield seq;seq=[]
            continue
        if line.startswith('#'):continue
        cols=line.split('\t')
        if len(cols)>=4 and cols[0].isdigit():
            lemma=norm(cols[2] if cols[2]!='_' else cols[1])
            seq.append(lemma if cols[3] in ('NOUN','VERB','ADJ','ADV','PROPN') and lemma.isalpha() and len(lemma)>1 else None)
    if seq:yield seq
def count_corpus(sources,targets):
    frequency=Counter();pairs=Counter();n=0;used=[]
    for name,source in sources:
        local_f=Counter();local_p=Counter();local_n=0
        try:
            for seq in sentences(source):
                local_n+=1
                local_f.update({w for w in seq if w})
                found=set()
                for i,a in enumerate(seq):
                    if not a:continue
                    for b in seq[i+1:i+9]:
                        if b and a!=b and (a in targets or b in targets):found.add(key(a,b))
                local_p.update(found)
        except Exception as exc:
            print('Contexto UD '+name+': '+str(exc),flush=True);continue
        if local_n:
            frequency.update(local_f);pairs.update(local_p);n+=local_n;used.append(name)
    if n<1000:raise ValueError('Corpus no disponible o incompleto')
    return {'n':n,'sources':used,'freq':dict(frequency),'pairs':{k:v for k,v in pairs.items() if v>=2}}
def load_corpus():
    if CORPUS_CACHE.exists():
        try:
            with gzip.open(CORPUS_CACHE,'rt',encoding='utf-8') as src:
                data=json.load(src)
                if data['n']>=1000:return data
        except Exception:pass
    bank=json.loads((ROOT/'palabras.json').read_text(encoding='utf-8'))
    targets={norm(w) for words in bank.values() for w in words}
    data=count_corpus(((name,lines(url,40_000_000,75)) for name,url in UD_SOURCES),targets)
    tmp=CORPUS_CACHE.with_suffix('.tmp')
    try:
        with gzip.open(tmp,'wt',encoding='utf-8',compresslevel=3) as out:json.dump(data,out,ensure_ascii=False,separators=(',',':'))
        tmp.replace(CORPUS_CACHE)
    finally:tmp.unlink(missing_ok=True)
    return data
def initialize():
    global VECTORS,REFERENCES,CORPUS
    STATUS['fasttext']='cargando';STATUS['corpus']='cargando'
    try:
        data=load_fasttext()
        refs=random.Random(27).sample(list(data),min(96,len(data)))
        REFERENCES=tuple(data[w] for w in refs)
        VECTORS=data
        STATUS.update(fasttext='activo',vectors=len(data))
        print('Contexto fastText activo: '+str(len(data))+' vectores',flush=True)
    except Exception as exc:
        STATUS['fasttext']='no disponible';print('Contexto fastText: '+str(exc),flush=True)
    try:
        data=load_corpus();CORPUS=data
        STATUS.update(corpus='activo',sentences=data['n'],pairs=len(data['pairs']))
        print('Contexto UD activo: '+str(data['n'])+' frases; '+str(len(data['pairs']))+' pares',flush=True)
    except Exception as exc:
        STATUS['corpus']='no disponible';print('Contexto UD: '+str(exc),flush=True)
def start():
    global STARTED
    if not STARTED:
        STARTED=True
        threading.Thread(target=initialize,daemon=True,name='contexto-modelos').start()
def snapshot():
    return (STATUS['fasttext']=='activo',STATUS['corpus']=='activo')
def status():
    return dict(STATUS)
@lru_cache(maxsize=4000)
def background(w):
    return statistics.median(dot(VECTORS[w],ref) for ref in REFERENCES)
def curve(x,points):
    for (a,y),(b,z) in zip(points,points[1:]):
        if x<=b:return y+(z-y)*clamp((x-a)/(b-a))
    return points[-1][1]
def vector_signal(a,b):
    if a==b or a not in VECTORS or b not in VECTORS:return None
    raw=dot(VECTORS[a],VECTORS[b])
    bg=max(0.,background(a),background(b))
    excess=clamp((raw-bg)/max(.15,1-bg))
    evidence=.55*clamp(raw)+.45*excess
    return curve(evidence,((0.,0.),(.20,18.),(.35,45.),(.48,72.),(.60,90.),(.72,97.),(1.,99.)))
def corpus_signal(a,b):
    if a==b or not CORPUS:return None
    c=CORPUS['pairs'].get(key(a,b),0)
    if c<2:return None
    da=CORPUS['freq'].get(a,0);db=CORPUS['freq'].get(b,0)
    if not da or not db:return None
    lift=c*CORPUS['n']/(da*db)
    if lift<=1:return None
    # Frecuencia relativa, especificidad y soporte: no basta con compartir una frase.
    conditional=max(c/da,c/db)
    pmi=clamp(math.log2(lift)/8)
    support=clamp(math.log2(c)/4)
    return min(98.,45+25*math.sqrt(conditional)+17*pmi+11*support)
def association(forms_a,forms_b,base,threshold,mode=None):
    mode=snapshot() if mode is None else mode
    best=base;source=None
    for a in forms_a:
        for b in forms_b:
            if a==b:continue
            if mode[0]:
                v=vector_signal(a,b)
                if v is not None:
                    # No convertir un contexto aislado en 95 por sí solo.
                    mixed=max(.80*v+.20*base,v-7.)
                    if v>=94 and base>=65:mixed=max(mixed,95.)
                    mixed=min(98.,mixed+max(0.,.52-threshold)*20-max(0.,threshold-.52)*25)
                    if mixed>best:best,source=mixed,'fastText ES + MiniLM'
            if mode[1]:
                v=corpus_signal(a,b)
                if v is not None:
                    candidate=min(98.,max(.85*v+.15*base,v-5.)+max(0.,.52-threshold)*20-max(0.,threshold-.52)*25)
                    if v>=95 and base>=55:candidate=max(candidate,95.-max(0.,threshold-.52)*25)
                    if candidate>best:best,source=candidate,'coocurrencia en corpus español'
    return round(best,1),source
if __name__=='__main__':initialize();print(status())
