"""Count-aware gallop risk diagnostics using private authorized card histories."""
import collections as co, json, statistics as st, datetime as dt, sys, math
from pathlib import Path
import ranking_benchmark as rb
P=Path(__file__).parent
STRENGTH=4 # fixed illustrative pseudo-count, not fitted to outcomes
def prior_rate(counts):
 n,k=counts
 return (k+1)/(n+2) if n else None
def risk(rows,method,prior,method_prior=None):
 """Raw, pooled posterior and method-aware posterior. Unknown flags omitted."""
 if prior is None:return None
 rows=[(m,g) for m,g in rows if type(g) is bool]
 n=len(rows);k=sum(g for m,g in rows)
 pm=prior if method_prior is None else method_prior
 weights=[1 if m==method else .5 for m,g in rows]
 return dict(n=n,raw=k/n if n>=2 else prior,population=prior,
             pooled=(k+STRENGTH*prior)/(n+STRENGTH),
             method=(sum(w*g for w,(m,g) in zip(weights,rows))+STRENGTH*pm)/(sum(weights)+STRENGTH))
def key(s):return ' '.join(s.casefold().split())
def load_cards():
 # Retain exact printed name only inside private workspace. Same adapter otherwise.
 src=(P/'ranking_benchmark.py').read_text().replace("number=h['number'],horse_id", "name=h['name'],number=h['number'],horse_id").replace("number=num,horse_id", "name=ls[a-1].strip(),number=num,horse_id")
 ns={'__file__':str(P/'ranking_benchmark.py'),'__name__':'gait_adapter'};exec(src,ns)
 frozen=json.loads((P/'speed_variants_frozen.json').read_text())
 targets={(c['date'],c['track'],int(n)):h for c in frozen for n,h in c['races'].items()}
 raw=dict(ns['old_cards']());raw.update(dict(x for f in Path('upload').glob('26*.pdf') for x in ns['new_cards'](f,targets)))
 cards={k:raw[k] for k in targets};assert sum(len(c['entrants']) for c in cards.values())==850
 return cards
def histories(cards):
 # Each (name, historic date) may appear several times; discard conflicting flags/methods.
 obs=co.defaultdict(lambda:co.defaultdict(set)); allobs=co.defaultdict(set)
 for (day,track,rid),r in cards.items():
  for h in r['entrants']:
   name=key(h['name'])
   for x in h['history']:
    if type(x['gallop']) is bool:
     o=(x['method'],x['gallop']);obs[day][name,x['date']].add(o);allobs[name,x['date']].add(o)
 return obs,allobs
def pop(obs,cutoff,exclude):
 values=co.defaultdict(set)
 for day,rows in obs.items():
  if day>=cutoff:continue
  for (name,date),o in rows.items():
   if name!=exclude and date<cutoff: values[name,date].update(o)
 one=[next(iter(o)) for o in values.values() if len(o)==1]
 return prior_rate((len(one),sum(g for m,g in one))),{m:prior_rate((sum(a==m for a,g in one),sum(a==m and g for a,g in one))) for m in ['auto','volt']},len(one)
def recent(h,cutoff):
 c=dt.date.fromisoformat(cutoff)
 hist=co.defaultdict(set)
 for x in h['history']:
  if type(x['gallop']) is bool and 0<(c-dt.date.fromisoformat(x['date'])).days<=90:hist[x['date']].add((x['method'],x['gallop']))
 return [next(iter(v)) for v in hist.values() if len(v)==1]
def main():
 cards=load_cards();obs,allobs=histories(cards);print('UNIQUE OBS',len(allobs),'conflict',sum(len(v)!=1 for v in allobs.values()))
 # Pseudo next-start target: last known historical observation on each card, dedup name/date;
 # own previous starts only, population from cards strictly before target's race date, exclude target name.
 seen=set();evals=[]
 for (day,track,rid),r in sorted(cards.items()):
  for h in r['entrants']:
   name=key(h['name']); by=co.defaultdict(set)
   for x in h['history']:
    if type(x['gallop']) is bool:by[x['date']].add((x['method'],x['gallop']))
   if not by:continue
   target=max(by);ident=(name,target)
   if ident in seen or len(by[target])!=1 or len(allobs[ident])!=1:continue
   seen.add(ident);m,g=next(iter(by[target]));p,pm,N=pop(obs,target,name)
   if p is None:continue
   q=risk(recent(h,target),m,p,pm[m])
   evals.append(dict(**q,g=g,date=target,method_type=m,prior_n=N))
 def summary(label,rr):
  if not rr:return
  print('PSEUDO',label,len(rr),sum(x['g'] for x in rr),round(st.mean(x['prior_n'] for x in rr),1))
  for m in ('population','raw','pooled','method'):
   print(m,'brier',round(st.mean((x[m]-x['g'])**2 for x in rr),6),'predicted',round(st.mean(x[m] for x in rr),5))
 summary('all',evals);summary('n>=2',[x for x in evals if x['n']>=2]);summary('auto',[x for x in evals if x['method_type']=='auto']);summary('volt',[x for x in evals if x['method_type']=='volt'])
 # Rank-only impact: use prior cards strictly earlier than program date (exclude target horse).
 # Replace only gait feature's existing 5% weight; leave missing if no known history or prior.
 frozen=json.loads((P/'ranking_benchmark_frozen.json').read_text());src=(P/'speed_variants_eval.py').read_text();ns={};exec(src[src.index('def mk'):src.index('stats=')],ns);outcomes=ns['outcomes']
 acc=co.defaultdict(list);counts=co.Counter(); actual=[]
 for race in frozen:
  day,track,rid=race['date'],race['track'],race['race'];r=cards[day,track,rid];hs={h['number']:h for h in r['entrants']}; w=outcomes[day,track][0][rid]
  variants=co.defaultdict(list)
  for x in race['rows']:
   n=x['number'];h=hs[n];name=key(h['name']);m=r['method'];p,pm,N=pop(obs,day,name)
   history=recent(h,day);q=risk(history,m,p,pm[m]);g=[v for _,v in history]
   old=100*(1-sum(g)/len(g)) if len(g)>=2 else None
   counts['active']+=1;counts['known_2']+=len(g)>=2;counts['known_1']+=len(g)==1;counts['known_0']+=not g
   counts['prior_available']+=q is not None
   # Observed target label later, same exact name/date and same method; not guaranteed same race identity.
   label=allobs.get((name,day),set())
   if q and len(label)==1 and next(iter(label))[0]==m:
    actual.append(dict(**q,g=next(iter(label))[1],date=day,method_type=m,prior_n=N))
   for base in ('baseline','median_start'):
    oldv=x['variants'][base];baseval=old if old is not None else 50
    for extra in ('raw','pooled','method'):
     new=100*(1-q[extra]) if extra!='raw' and q is not None and g else old
     score=oldv['partial_score']+.05*((new if new is not None else 50)-baseval)
     cov=oldv['coverage_pct']+5*(int(new is not None)-int(old is not None))
     variants[base+'_'+extra].append(dict(number=n,score=round(score,9),coverage=cov))
  for label,rows in variants.items():
   for sub in ('ALL', 'nonSolvalla' if track!='SOLVALLA' else 'Solvalla'):acc[label,sub].append(rb.metrics(rows,w))
 print('RANK COUNTS',counts)
 for (label,sub),v in acc.items():print('RANK',label,sub,len(v),*(round(st.mean(a),5) for a in zip(*v)))
 summary('actual later card label (provisional match)',actual)
 (P/'gait_research_summary.json').write_text(json.dumps({'counts':dict(counts),'rank':{str(k):[st.mean(a) for a in zip(*v)] for k,v in acc.items()},'pseudo':{m:st.mean((x[m]-x['g'])**2 for x in evals) for m in ('population','raw','pooled','method')}},indent=2))
if __name__=='__main__':main()
