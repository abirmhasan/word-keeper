"""Builds bn.json, the Bengali meanings.
Needs: pip install wordfreq, and the npm package @langle/en-bn unpacked in ./langle
Run in this folder: python3 build_bengali.py <app folder> <langle/package folder>"""
import json,re,sys,unicodedata,collections
from wordfreq import zipf_frequency as z
APP,PK=[p.rstrip('/')+'/' for p in sys.argv[1:3]]
POS={'noun':'n','proper noun':'n','verb':'v','adjective':'a','adverb':'r'}
SH={'pron':'pronoun','prep':'preposition','conj':'conjunction','det':'determiner','inte':'interjection','num':'numeral'}
RARE=set('আখেরী পহেলা সওয়াল হাসিন মরদ জাহান আলম দিদার দীদার এলান ইন্তেখাব গালিব খাস্তগীর রওশন নূর রৌশনী আঞ্জুমান খোদ মাগার কুল হর দৌলত জামেয়া মজনু জর উমেদ তেসরা রোজানা মাহ নয়া জিন্দেগি আজাদী জমানা সফেদ ওয়াক্ত আব্রু মকান জমিন শাদি দ্বীন কওম উম্মত আদল ইনসাফ কতল আরজু আরমান তামান্না সুলুক গর্দান সালতানাত ফৌজ খোয়াব শরাব জবান মদত ইন্তেকাল রেওয়াজ তালিম সওদা ইজতেমা আলামত ইশারা দাওয়া মজলিস কামিজ আখবার আফতাব শাম জিঞ্জিরা কুদরত দেওয়ানা জামাল নফল তালিব'.split())
nf=lambda s:unicodedata.normalize('NFC',s.replace('ত্তয়','ওয়').replace('ত্তয়','ওয়').replace('ত্তড়','ওড়').replace('ৰ','র').replace('জ়','জ')).strip()
RARE={nf(x) for x in RARE}
def terms(s):
  o=[];dep=0;c=''
  for ch in nf(s):
    dep+=(ch=='(')-(ch==')')
    if ch==',' and dep==0:o.append(c.strip());c=''
    else:c+=ch
  return [t for t in o+[c.strip()] if t]
def fr(t):
  w=[x for x in re.split(r'[ \-]+',re.sub(r'\(.*?\)','',t)) if x]
  return min((z(x,'bn') for x in w),default=9)
def clean(senses,flag):
  S=[[POS.get(s[0],s[0]),[(t,fr(t)) for t in terms(s[1])],s[2] if len(s)>2 else ''] for s in senses]
  if flag==3:return [[p,[t for t,_ in ts],h] for p,ts,h in S]
  best={};out=[]
  for p,ts,h in S:best[p]=max(best.get(p,0),max(0 if t in RARE else f for t,f in ts))
  for p,ts,h in S:
    k=[t for t,f in ts if not(t in RARE and best[p]>=2) and (f>=2 or best[p]<2.5)][:3]
    if k:out.append([p,k,h])
  return out or [[p,[t for t,_ in ts][:2],h] for p,ts,h in S][:2]
ix=json.load(open(APP+'index.json'));E={}
for i in range(len(ix['b'])):E.update(json.load(open(APP+f'd{i}.json')))
AD=json.load(open(APP+'add.json'));E.update(AD);words=set(open(APP+'words.txt').read().split('\n'))|set(AD)
d={}
for f in('dict-1.json','dict-2.json'):d.update(json.load(open(PK+f)))
cap=json.load(open(PK+'capital.json'));gen=collections.Counter(s[1] for v in cap.values() for s in v[0])
R={}
for k,v in cap.items():
  if k.lower() not in words or k.lower() in d:continue
  if k.isupper() and len(k)>1 and (gen[v[0][0][1]]>2 or z(k,'en')<3):continue
  R.setdefault(k.lower(),clean(v[0],3 if v[1]==2 else v[1]))
for k,v in d.items():
  if k in words:R[k]=clean(v[0],v[1])
for l in open('everyday-bengali.txt',encoding='utf8'):
  k,b=l.strip().split('|')
  if k in words:R[k]=[[SH.get(x.split(':',1)[0],x.split(':',1)[0]),terms(x.split(':',1)[1]),''] for x in b.split(';')]
les=[(w[0],w[2]) for c in json.load(open(APP+'course.json')) for w in c[1]]+[(w[0],w[2]) for g in json.load(open(APP+'word-smart-pack.json'))['groups'] for l in g[1] for w in l]
lp=dict(les);L={}
for l in open('lessons-bengali.txt',encoding='utf8'):
  k,b=l.strip().split('|');full=k.endswith('!');k=k.rstrip('!');p=POS.get(lp[k],lp[k]);t=terms(b);L[k]=', '.join(t);r=R.get(k,[])
  if full:r=[[p,t,'']]+[x for x in r if x[0]!=p]
  elif not any(set(t)&set(x[1]) for x in r):r=r+[[p,t,'']]
  R[k]=r
out={}
for k,r in R.items():
  order=[]
  for s in E.get(k,['','','',[]])[3]:
    if s[0] not in order:order.append(s[0])
  ps=[]
  for p,_,_ in r:
    if p not in ps:ps.append(p)
  ps.sort(key=lambda p:order.index(p) if p in order else 99);o=[]
  for p in ps:
    seen=set();x=[]
    for q,t,h in r:
      if q!=p:continue
      t=[y for y in t if y not in seen];seen|=set(t)
      if t:x.append([p,', '.join(t),h if 0<len(h)<=48 else ''])
    if len(x)==1:x[0][2]=''
    o+=[y if y[2] else y[:2] for y in x[:4]]
  out[k]=o
miss=[k for k,p in les if k not in out];print(len(out),'words; lesson words without Bengali:',miss)
json.dump({'v':1,'d':dict(sorted(out.items())),'l':L},open(APP+'bn.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
