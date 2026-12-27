"""Research replay over user-supplied historical programs, no market inputs."""
import datetime as dt, json, re, sys, collections, math, statistics as st
from pathlib import Path
import fitz
from parse_program import parse
sys.path.insert(0,str(Path(__file__).parent/'orebro_engine'))
from engine import calculate, combine, percentiles
P=Path(__file__).parent
DOMESTIC=set('Hd Å J Ax Kr S F Mp E Vg Ro Ö Ti Bs År G Åm Vi L B Rä'.split())
NATIONAL={'sprint':[10.4,11.2,11.4,14.1,15.0,10.1,8.2,6.4,6.1,6.3,6.2,3.7],
'medium':[9.9,11.3,11.0,13.2,13.7,10.2,8.8,7.0,6.7,7.2,6.8,4.9],
'long':[8.7,10.5,11.3,12.0,12.6,10.6,9.9,7.0,7.3,7.2,7.8,5.9]}
def convert(date,dist,place,time,track,prize,condition,ident,discipline='sulky'):
 if not date or discipline!='sulky' or not re.fullmatch(r'\d+|d',place or ''):return None
 t=re.sub(r'\s+','',time or '')
 raw=re.fullmatch(r'(\d{1,2}),(\d)(a?)(g?)',t)
 if raw: method='auto' if raw[3] else 'volt';km=60+float(raw[1]+'.'+raw[2]);g=bool(raw[4])
 elif 'a' in t:method='auto';km=None;g=True if 'g' in t else None
 elif 'g' in t:method='volt';km=None;g=True
 else:return None
 amt=int(prize[:-1])*1000 if prize and re.fullmatch(r"\d+'",prize) and track.rstrip('*') in DOMESTIC else None
 return dict(date=date,distance=int(dist),finish=int(place) if place.isdigit() else place,method=method,km_seconds=km,gallop=g,first_prize_sek=amt or None,comparable_track=False if condition else None,race_id=ident,discipline='sulky')
def old_cards():
 for name in ('616769.pdf','616788.pdf','616824.pdf','616862.pdf'):
  for r in parse(str(P/'Trav'/name))['races']:
   hs=[]
   for h in r['entrants']:
    hist=[]
    for x in h['history']:
     z=convert(x['date'],x['raw_distance'].split('/')[-1],x['finish'],x['raw_time'],x['track'],x['raw_first_prize'],x['raw_condition'],x['track']+':'+x['raw_date'],x['discipline'])
     if z and z['date']<r['date']:hist.append(z)
    hs.append(dict(number=h['number'],horse_id=str(h['number']),spot=h['spot'],handicap=h['distance']-r['distance'],history=hist))
   yield (r['date'],r['track'].upper(),r['number']),dict(id=str(r['number']),date=r['date'],distance=r['distance'],method=r['method'],staircase=r['staircase'],entrants=hs)
def new_cards(path,targets):
 date=dt.datetime.strptime(path.name[:6],'%y%m%d').date();day=str(date)
 with fitz.open(path) as doc:pages=[p.get_text() for p in doc]
 for i,t in enumerate(pages):
  m=re.search(r'(?m)^Lopp (\d+)\s*\n',t)
  if not m:continue
  tail=t[m.start():m.start()+1600]
  hd=re.search(r'(?m)^(\d{4}) M (Auto|Volt)start\s*\n([^\n]+?)\s+//\s*\d+',tail)
  if not hd:continue
  n=int(m[1]);track=hd[3].strip().upper()
  if (day,track,n) not in targets:continue
  hs=[];nom=int(hd[1]);method=hd[2].lower()
  for pg in pages[i:i+2]:
   ls=re.sub(r'(?m)^(.+?)\s+(\d{4}:\d+\b.*)$',r'\1\n\2',pg).splitlines()
   idx=[j for j,l in enumerate(ls) if re.match(r'^\d{4}:\d+\b',l)]
   for a,b in zip(idx,idx[1:]+[len(ls)]):
    block=ls[a:b-1];block=block[:next((j for j,l in enumerate(block) if l.startswith('Uppf:')),len(block))]
    dist,spot=map(int,re.match(r'(\d{4}):(\d+)',block[0]).groups());num=int(block[next(j for j,l in enumerate(block) if l.startswith('Total:'))+2]);hist=[]
    for j,l in enumerate(block):
     mt=re.fullmatch(r'(\d{1,2})/(\d{1,2})-(\w+)(?:\s+((?:\d+/)?\d{4}[a-z]?))?',l.strip())
     if not mt:continue
     a1,b1,rid,ds=mt.groups()
     if not rid.isdigit() or int(b1)>12:continue
     d=dt.date(date.year,int(b1),int(a1))
     if d>=date:continue
     off=1 if ds else 2;ds=ds or block[j+1];dm=re.fullmatch(r'(?:\d+/)?(\d{4})([a-z]?)',ds);assert dm
     place,time=block[j+off:j+off+2];tr=block[j-1].split()[-1].strip('*')
     amt=next((v for v in block[j+off+2:j+off+7] if re.fullmatch(r"\d+'",v)),None)
     z=convert(str(d),dm[1],place,time,tr,amt,dm[2],f'{tr}:{d}:{rid}')
     if z:hist.append(z)
    hs.append(dict(number=num,horse_id=str(num),spot=spot,handicap=dist-nom,history=hist))
  yield (day,track,n),dict(id=str(n),date=day,distance=nom,method=method,staircase='spårtrappa' in tail[:tail.index('START')].lower(),entrants=hs)
def post(r):
 if r['method']!='auto' or r['staircase']:return {}
 hs=r['entrants'];slots={}
 for a,b in [(1,8),(9,12)]:
  for i,h in enumerate(sorted((h for h in hs if not h.get('scratched') and a<=h['spot']<=b),key=lambda h:h['spot'])):slots[h['number']]=a+i
 if len(slots)!=sum(not h.get('scratched') for h in hs):return {}
 rates=NATIONAL['sprint' if r['distance']<1800 else 'medium' if r['distance']<2400 else 'long']
 return percentiles({n:rates[s-1] for n,s in slots.items()})
def build():
 frozen=json.loads((P/'speed_variants_frozen.json').read_text())
 targets={(c['date'],c['track'],int(n)):h for c in frozen for n,h in c['races'].items()}
 raw=dict(old_cards());raw.update(dict(x for f in Path('upload').glob('26*.pdf') for x in new_cards(f,targets)))
 assert set(targets)<=set(raw),set(targets)-set(raw)
 # Final scratch list from previously audited historical results; no winner passed to engine.
 src=(P/'speed_variants_eval.py').read_text();ns={};exec(src[src.index('def mk'):src.index('stats=')],ns);outcomes=ns['outcomes']
 results=[]
 for (day,track,rid),f in targets.items():
  r=raw[day,track,rid]; assert set(f)=={str(h['number']) for h in r['entrants']},(day,track,rid)
  assert len(r['entrants'])==len(f)
  for h in r['entrants']:h['scratched']=h['number'] in outcomes[day,track][1].get(rid,[])
  rows=calculate(dict(as_of=day,races=[r]))['rows']; nset={x['horse_number'] for x in rows}
  speed={m:percentiles({n:-f[str(n)]['C'][m] for n in nset if f[str(n)]['C'][m] is not None}) for m in ['best','median']}
  start=post(r); allrows=[]
  for x in rows:
   n=x['horse_number'];base=x['features']; variants={}
   for label,changes in [('baseline',{}),('start',{'start':start.get(n)}),('median',{'speed':speed['median'].get(n)}),('median_start',{'speed':speed['median'].get(n),'start':start.get(n)}),('best',{'speed':speed['best'].get(n)}),('best_start',{'speed':speed['best'].get(n),'start':start.get(n)})]:
    variants[label]=combine(dict(base,**changes))
   allrows.append(dict(number=n,variants=variants))
  results.append(dict(date=day,track=track,race=rid,rows=allrows))
 (P/'ranking_benchmark_frozen.json').write_text(json.dumps(results,sort_keys=True));return results,outcomes
def metrics(rows,winners):
 # Rank highest finishing winner, ties randomly ordered; exact tie-block probabilities.
 s=sorted((x for x in rows if x['number'] in winners),key=lambda x:-x['score'])[0]['score']
 greater=sum(x['score']>s for x in rows); tied=[x for x in rows if x['score']==s]; win=sum(x['number'] in winners for x in tied)
 N=len(rows);W=len(winners);T=len(tied)
 dist=[(greater+j,math.comb(T-j,win-1)/math.comb(T,win)) for j in range(1,T-win+2)]
 return [sum(p for r,p in dist if r==1),sum(p for r,p in dist if r<=3),sum(r*p for r,p in dist),sum(p/r for r,p in dist),W/N,1-math.comb(N-W,min(3,N))/math.comb(N,min(3,N)) if N-W>=min(3,N) else 1,sum(x['coverage'] for x in rows)/N]
def evaluate(results,outcomes):
 acc=collections.defaultdict(list)
 for r in results:
  w=outcomes[r['date'],r['track']][0][r['race']]
  for label in r['rows'][0]['variants']:
   rows=[dict(number=x['number'],score=round(x['variants'][label]['partial_score'],9),coverage=x['variants'][label]['coverage_pct']) for x in r['rows']]
   for subset in ('ALL',r['track']):acc[label,subset].append(metrics(rows,w))
 for (label,subset),v in acc.items():
  print(label,subset,len(v),*(round(st.mean(a),4) for a in zip(*v)))
if __name__=='__main__':evaluate(*build())
