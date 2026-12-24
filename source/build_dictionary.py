"""Builds the dictionary files (d*.json, index.json, words.txt, pool.json).

Needs: pip install wordfreq, and these downloads inside source/downloads/
  dl/oewn2025/    English WordNet 2025 (github.com/globalwordnet/english-wordnet, 2025-edition, .zip)
  dl/oj/          the same release's -json.zip, for pronunciations
  wn/wordnet2022/ wordnet2022.zip from github.com/nltk/nltk_data
  ipa_us.txt, ipa_uk.txt   en_US.txt and en_UK.txt from github.com/open-dict-data/ipa-dict
  dl/wordset-dictionary-master/   github.com/wordset/wordset-dictionary
  dl/web.json     dictionary_compact.json from github.com/matthewreagan/WebstersEnglishDictionary
  dl/moby.txt     words.txt from github.com/words/moby
  dl/lg/          npm pack @langle/en-defs
  dl/tzh/         npm pack tatoeba-sentence-pairs-in-mandarin-chinese-english
  dl/Tatoeba-Rework/   github.com/TheSunphis/Tatoeba-Rework
  dl/french-english-translation-transformer/   github.com/franciscomendez114/french-english-translation-transformer
Results go to source/out/. Copy them over the files in the main folder.
"""
import re,json,os,random,shutil,bz2,glob
from collections import defaultdict,Counter
from functools import lru_cache
from wordfreq import zipf_frequency
zf=lru_cache(None)(lambda w:zipf_frequency(w,'en'))
HERE=os.path.dirname(os.path.abspath(__file__))+'/';R=HERE+'downloads/';O=HERE+'out/';os.makedirs(O,exist_ok=True)
for f in glob.glob(O+'*.json')+glob.glob(O+'words.txt'):os.remove(f)
FN={'n':'noun','v':'verb','a':'adj','r':'adv'}
STOP=re.compile(r"\b(sex\w*|rap(e|ed|ist)|porn\w*|nazi\w*|suicid\w*|fuck\w*|shit\w*|bitch\w*|whore\w*|nigg\w*|hitler|penis|vagina|masturbat\w*|kill(ed)? (him|her|my)self|bastards?|slut\w*|naked|prostitut\w*|faggots?|retards?|Tom)\b",re.I)
exc={};irr=defaultdict(set)
def load(D):
  syn={}
  for p,f in FN.items():
    for L in open(D+'data.'+f,encoding='utf8'):
      if L[0]==' ' or not L.strip():continue
      a,_,g=L.partition(' | ');t=a.split()
      if len(t)<4 or not t[0].isdigit():continue
      n=int(t[3],16);ws=[re.sub(r'\((a|p|ip)\)$','',t[4+2*i]).replace('_',' ') for i in range(n)]
      k=4+2*n;pt=[]
      for i in range(int(t[k])):
        s,o,q,st=t[k+1+4*i:k+5+4*i];q='a' if q=='s' else q
        if s in('!','&'):pt.append((s,q,o,int(st[:2],16),int(st[2:],16)))
      g=g.strip();ex=re.findall(r'"([^"]+)"',g);d=re.split(r';?\s*"',g)[0].strip().rstrip(';:, ')
      syn[p,t[0]]=(ws,pt,d,ex)
  for f in FN.values():
    for L in open(D+f+'.exc'):
      x=L.split()
      if len(x)>1 and x[0]!=x[1]:exc.setdefault(x[0].replace('_',' '),x[1].replace('_',' '))
  E=defaultdict(list)
  def anti(p,o):
    ws,pt,_,_=syn[p,o];r=[]
    for s,q,o2,a,b in pt:
      if s=='!' and (q,o2) in syn:r+=[syn[q,o2][0][b-1]] if b else syn[q,o2][0]
    return r
  for p,f in FN.items():
    for L in open(D+'index.'+f,encoding='utf8'):
      if L[0]==' ' or not L.strip():continue
      t=L.split();key=t[0].replace('_',' ');n=int(t[2])
      for off in t[-n:]:
        if (p,off) not in syn:continue
        ws,pt,d,ex=syn[p,off];me=[i for i,w in enumerate(ws) if w.lower()==key]
        if not me or not d:continue
        a=[]
        for s,q,o2,x,y in pt:
          if s=='!' and x-1 in me and (q,o2) in syn:a+=[syn[q,o2][0][y-1]]
        w2=anti(p,off)+[z for s,q,o2,x,y in pt if s=='&' and (q,o2) in syn for z in anti(q,o2)]
        E[key].append([p,ws[me[0]],d,ex,[w for w in ws if w.lower()!=key],list(dict.fromkeys(a)),list(dict.fromkeys(w2))])
  return E
E=load(R+'dl/oewn2025/');n1=len(E);SRC={}
for k,v in load(R+'wn/wordnet2022/').items():
  if k not in E:E[k]=v
n2=len(E)
for a,b in exc.items():irr[b].add(a)
def base(w):
  o=[exc[w]] if w in exc else []
  for x,ys in (('ies',['y']),('ied',['y']),('es',['']),('s',['']),('ed',['','e']),('ing',['','e'])):
    if w.endswith(x) and len(w)-len(x)>2:
      s=w[:-len(x)];o+=[s+y for y in ys]
      if len(s)>3 and s[-1]==s[-2]:o.append(s[:-1])
  if w.endswith('men') and len(w)>4:o.append(w[:-3]+'man')
  return o
EXTRA=[]  # good example sentences from the dictionaries
for v in E.values():
  for s in v:EXTRA+=s[3]
PM={'noun':'n','verb':'v','adjective':'a','adverb':'r'}
for f in glob.glob(R+'dl/wordset-dictionary-master/data/*.json'):
  for k,v in json.load(open(f)).items():
    k2=k.lower().strip();S=[]
    for m in v.get('meanings') or []:
      if m.get('example'):EXTRA.append(m['example'])
      if m.get('def') and m.get('speech_part') in PM:S.append([PM[m['speech_part']],k,m['def'].strip().rstrip('.'),[m['example']] if m.get('example') else [],[y for y in m.get('synonyms') or [] if y],[],[]])
    if S and k2 not in E and re.fullmatch(r"[a-z0-9][a-z0-9 .'\-]*",k2) and not any(b in E for b in base(k2)):E[k2]=S
n3=len(E)
WK={}
for f in sorted(glob.glob(R+'dl/lg/package/dict-*.json')):WK.update(json.load(open(f)))
CR=re.compile(r"\b(fuck\w*|shit\w*|cunt\w*|nigg\w*|cock\w*suck\w*|piss\w*|arse\w*|wank\w*|syphilis|faggot\w*|motherf\w*|kike|spic|chink|coon|porn\w*|cum|jizz|dildo\w*|blowjob\w*|tranny|retard|yuck fou)\b",re.I)
PW={'noun':'n','verb':'v','adjective':'a','adverb':'r'};nw=0;na=0
def clean(x):
  x=re.sub(r'\s*\((?:See|see) [^)]*\)','',x).strip().rstrip('.').strip()
  return x if len(x)<260 else x[:260].rsplit(' ',1)[0]+'…'
for k,v in WK.items():
  k2=k.lower().strip()
  if CR.search(k2) or len(k2)>60:continue
  r=[];seen=set()
  for p,d,*_ in v:
    d=clean(d);t=re.sub(r'\W','',d.lower())
    if len(d)<3 or t in seen:continue
    seen.add(t);r.append([PW.get(p,p),k,d,[],[],[],[]])
  if not r:continue
  if k2 in E:
    have={s[0] for s in E[k2]};r=[s for s in r if s[0] not in have and s[0]!='proper noun'][:4]
    if r:E[k2]+=r;na+=1
  else:E[k2]=r[:5];nw+=1
no=0
for L in open(HERE+'extra-words.txt',encoding='utf8'):
  w,p,d,x=L.strip().split('|');k=w.lower();EXTRA.append(x)
  row=[p,w,d,[x],[],[],[]]
  if k in E:E[k]=[row]+[s for s in E[k] if s[2][:25].lower()!=d[:25].lower()]
  else:E[k]=[row]
  no+=1
print('wiktionary new',nw,'extra senses for',na,'own',no)
for k,d in json.load(open(R+'dl/web.json')).items():
  k=k.lower().strip()
  if k in E or not re.fullmatch(r"[a-z][a-z' ]{2,24}",k) or any(b in E for b in base(k)) or re.match(r'(See|Obs|Same as|imp\.|p\. ?p)',d) or len(d)<12:continue
  parts=[x.strip(' ;:') for x in re.split(r'(?:^|\s)\d+\.\s',d) if len(x.strip())>8][:2]
  parts=[re.split(r'\s(?:--|Shak\.|Milton\.)',x)[0] for x in parts]
  parts=[x if len(x)<200 else x[:200].rsplit(' ',1)[0]+'…' for x in parts]
  if parts:E[k]=[['',k,x,[],[],[],[]] for x in parts];SRC[k]=1
print('OEWN 2025',n1,'+2022',n2,'+wordset',n3,'+webster',len(E))
# pronunciation
ipa=[{},{}]
for i,f in enumerate(['ipa_us.txt','ipa_uk.txt']):
  for L in open(R+f,encoding='utf8'):
    w,_,v=L.strip().partition('\t');ipa[i][w.lower()]=v.split(',')[0].strip().replace('ɫ','l').strip('/')
got=0
for f in glob.glob(R+'dl/oj/entries-*.json'):
  for k,v in json.load(open(f)).items():
    k=k.lower()
    for q in v.values():
      for pr in q.get('pronunciation') or []:
        val=(pr.get('value') or '').strip('/[]')
        if not val:continue
        va=pr.get('variety','')
        if va.startswith('US') and k not in ipa[0]:ipa[0][k]=val;got+=1
        elif va.startswith('GB'):ipa[1][k]=val;got+=1
        elif not va and k not in ipa[0]:ipa[0][k]=val;got+=1
print('extra ipa',got)
def pron(k,i):
  if k in ipa[i]:return ipa[i][k]
  if ' ' in k or '-' in k:
    x=[ipa[i].get(t) for t in re.split('[ -]',k)]
    if len(x)<5 and all(x):return ' '.join(x)
  return ''
# sentences
T=set()
for L in open(R+'dl/french-english-translation-transformer/data/fra.txt',encoding='utf8'):T.add(L.split('\t')[0].strip())
J=json.loads(bz2.open(R+'dl/Tatoeba-Rework/Japanese/tatoeba_all_pairs_sorted.json.bz2').read())
def walk(o):
  if isinstance(o,str):
    if o.isascii() and ' ' in o and o[0].isupper() and o[-1] in '.!?':T.add(o)
  elif isinstance(o,dict):
    for v in o.values():walk(v)
  elif isinstance(o,list):
    for v in o:walk(v)
walk(J);walk(json.load(open(R+'dl/tzh/package/sentences.json')))
NM='Anna Omar Maya Daniel Sara Amir Leila James Nadia Peter'.split()
def fix(s,i):  # Tatoeba repeats the same two names endlessly
  a,b=NM[i%10],NM[(i*7+3)%10];b=b if a!=b else NM[(i+1)%10]
  return re.sub(r'\bMary\b','Nadia',re.sub(r'\bTom\b',['James','Omar','Daniel','Peter','Amir'][i%5],s))
S=[]
for i,s in enumerate(sorted(T)):
  s=fix(s.replace('’',"'"),i);n=len(s.split())
  if 5<=n<=20 and not STOP.search(s) and s[-1] in '.!?' and s.count('"')%2==0:S.append((s,0))
nt=len(S)
for s in sorted(set(EXTRA)):
  s=s.strip().replace('’',"'");n=len(s.split())
  if 3<=n<=24 and not STOP.search(s):S.append((s,1 if n>4 else 2))
print('Tatoeba sentences',nt,'all',len(S))
KS=set(E);cand=defaultdict(list);tok=re.compile(r"[A-Za-z]+(?:['\-][A-Za-z]+)*")
two=defaultdict(set)
for k in KS:
  if ' ' in k:two[k.split()[0]].add(k)
for i,(s,q) in enumerate(S):
  m=list(tok.finditer(s));low=[x.group().lower() for x in m];zs=[zf(w) for w in low]
  hard=min(sorted(zs)[1:2] or [5]);L=len(low)
  for j,w in enumerate(low):
    if j and m[j].group()[0].isupper() and w not in('i',):continue
    ks={w} if w in KS else set()
    if not(w.endswith('ing') and zs[j]>4.9) and len(w)>3 or w in exc:
      ks|={b for b in base(w)[:3] if b in KS and len(b)>2 and zf(b)>zs[j]-1.5}
    for k in ks:cand[k].append((abs(L-11)*.12+q*.7+max(0,3.6-hard)*.4+(0 if w==k else .25),i,m[j].start(),m[j].end()))
    for b in {w,*base(w)}:
      for ph in two.get(b,()):
        p=ph.split()
        if low[j+1:j+len(p)]==p[1:]:cand[ph].append((abs(L-10)*.1+q*.5,i,m[j].start(),m[j+len(p)-1].end()))
def pick(k,used,n):
  o=[];seen=[]
  for sc,i,a,b in sorted(cand.get(k,()))[:80]:
    s=S[i][0]
    if s in used:continue
    ws=set(s.lower().split())
    if any(len(ws&x)>.55*min(len(ws),len(x)) for x in seen):continue
    seen.append(ws);o.append(s[:a]+'¦'+s[a:b]+'¦'+s[b:])
    if len(o)==n:break
  return o
# Moby thesaurus: keep links that go both ways and share neighbours
M={}
for L in open(R+'dl/moby.txt',encoding='utf8',errors='ignore'):
  w=L.strip().split(',');M[w[0].lower()]=set(x.lower() for x in w[1:])
print('moby',len(M))
def rel(k,have):
  if k not in M:return[]
  A=M[k];r=[];V=[M[h]|{h} for h in have if h in M]
  for x in A:
    if x in M and k in M[x] and x in KS and x not in have and x!=k and not STOP.search(x):
      B=M[x];r.append((len(A&B)/(len(A|B)**.5*8)+min(zf(x),4.5)*.05-(0.3 if ' ' in x else 0)+(.9*sum(x in v for v in V)/len(V) if V else 0),x))
  return [x for _,x in sorted(r,reverse=True)[:9]]
tag=defaultdict(int)
for L in open(R+'wn/wordnet2022/cntlist.rev'):
  s,_,c=L.split();l,q=s.split('%');tag[l.replace('_',' '),{'1':'n','2':'v','3':'a','4':'r','5':'a'}[q[0]]]+=int(c)
def mark(k,x):
  fs={k,k+'s',k+'es',k+'ed',k+'d',k+'ing',k+k[-1]+'ed',k+k[-1]+'ing'}|irr[k]
  if k[-1]=='e':fs|={k[:-1]+'ing'}
  if k[-1]=='y':fs|={k[:-1]+'ies',k[:-1]+'ied'}
  m=re.search(r'\b('+'|'.join(map(re.escape,sorted(fs,key=len,reverse=True)))+r')\b',x,re.I)
  return x[:m.start()]+'¦'+m.group()+'¦'+x[m.end():] if m else None
keys=sorted(E);out={};stat=Counter()
for k in keys:
  po=sorted(dict.fromkeys(s[0] for s in E[k]),key=lambda p:-tag[k,p]);rows=[];used=set();op=[];have=set()
  for p in po:
    for s in [s for s in E[k] if s[0]==p][:9]:
      ex=[]
      for x in s[3]:
        y=mark(k,x)
        if y:ex.append(y);used.add(x)
      op+=[a for a in s[6] if a not in s[5]];have|={x.lower() for x in s[4]}
      rows.append([p,s[2],ex[:4],s[4][:10],s[5][:6]])
  da={a for r in rows for a in r[4]};op=[a for a in dict.fromkeys(op) if a not in da and a.lower()!=k][:8]
  more=pick(k,used,5 if zf(k)>3 else 4);rl=rel(k,have)
  e=[E[k][0][1] if k in SRC else next(s[1] for s in E[k] if s[0]==po[0]),pron(k,0),'' if ' ' in k and pron(k,0) else pron(k,1),rows,more,rl,op]
  out[k]=e
  stat['ipa']+=bool(e[1] or e[2]);stat['sent']+=bool(more or any(r[2] for r in rows));stat['syn']+=bool(rl or have);stat['ant']+=bool(da or op)
fr=sorted(keys,key=lambda k:(-round(zf(k)-(1.2 if ' ' in k else 0)-(2 if k in SRC else 0)-(1.5 if E[k][0][0] in ('proper noun','symbol') else 0),2),k))
common=[k for k in fr if ' ' not in k][:20000]
for nm,t in (('ipa',lambda e:e[1] or e[2]),('sentence',lambda e:e[4] or any(r[2] for r in e[3])),('syn',lambda e:e[5] or any(r[3] for r in e[3])),('ant',lambda e:e[6] or any(r[4] for r in e[3]))):print(nm,'in top 20k',sum(1 for k in common if t(out[k])))
def trim(e):
  e=list(e);e[3]=[list(r) for r in e[3]]
  for r in e[3]+[e]:
    while len(r)>2 and not r[-1]:r.pop()
  return e
b=[];cur=[];sz=0;tot=0
def flush():
  global cur,sz,tot
  if cur:
    x='{'+',\n'.join(cur)+'}';open(f'{O}d{len(b)-1}.json','w',encoding='utf8').write(x);tot+=len(x.encode());cur=[];sz=0
for k in keys:
  l=json.dumps(k,ensure_ascii=False)+':'+json.dumps(trim(out[k]),ensure_ascii=False,separators=(',',':'))
  if not cur:b.append(k)
  cur.append(l);sz+=len(l)
  if sz>1400000:flush()
flush()
json.dump({'v':3,'n':len(keys),'b':b,'exc':exc},open(O+'index.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
open(O+'words.txt','w',encoding='utf8').write('\n'.join(fr))
pool=[k for k in common if k.isalpha() and 2.6<zf(k)<4 and 4<len(k)<12 and out[k][0]==k and out[k][3][0][0] and 20<len(out[k][3][0][1])<95 and not STOP.search(out[k][3][0][1]) and not re.search(r'kill|death|race|slur|offens|vulgar|genital|relig|drug|jew|muslim|christ|black',out[k][3][0][1],re.I) and not any(k.endswith(x) for x in('s','ed','ing'))]
random.seed(5);r=[]
for p,n in ('a',220),('v',200),('n',220),('r',50):
  q=[k for k in pool if out[k][3][0][0]==p];r+=[[k,p,out[k][3][0][1]] for k in random.sample(q,min(n,len(q)))]
json.dump(r,open(O+'pool.json','w'),separators=(',',':'))
print(len(keys),dict(stat),len(b),'files',tot/1e6,'MB','pool',len(r))
for w in ['candid','ephemeral','abandon','because','against','run into']:print(json.dumps([out[w][0:3],out[w][3][0],out[w][4:]],ensure_ascii=False))
