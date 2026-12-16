"""Research-only class exposure and form sensitivity.
Run with: python research/class_features.py PATH_TO_INPUTS
Input format is shared with pilot_features.py; prizes.txt has first prize in
SEK thousands or "-" for missing values, oldest first. No outcome prediction.
"""
from pathlib import Path
from statistics import median
import csv, json, sys
from pilot_features import read_groups, age_days, AS_OF

CURRENT = {1:125,2:125,3:135,4:75,5:125,6:150,7:135}
POINTS = {'1':100,'2':75,'3':60,'4':40,'5':25}

def summarize(tokens, dates, prizes, current):
    if not len(tokens)==len(dates)==len(prizes)==3:
        raise ValueError('unaligned rows')
    known=[]; eligible=0; recent=[]
    for token,d,p in zip(tokens,dates,prizes):
        age=age_days(d,AS_OF)
        if age is None or age>90 or token=='k' or token.endswith('m'): continue
        eligible+=1
        recent.append((age,POINTS.get(token.rstrip('g'),0),'g' in token))
        if p=='-': continue
        prize=int(p)
        if prize<=0: raise ValueError('invalid prize')
        known.append((prize,token.rstrip('g')))
    same=[t for p,t in known if p>=current]
    vals=[]
    if len(recent)>=2:
        for h in (15,30,60):
            weights=[2**(-a/h) for a,_,_ in recent]
            vals.append(sum(w*x[1] for w,x in zip(weights,recent))/sum(weights))
    return {'eligible_starts':eligible,'known_prizes':len(known),
            'median_first_prize_ksek':median(p for p,t in known) if known else None,
            'at_least_current_prize_starts':len(same),
            'top3_at_least_current_prize':sum(t in ('1','2','3') for t in same),
            'form_range_15_60':max(vals)-min(vals) if vals else None,
            'gallops':sum(x[2] for x in recent)}

def run(root):
    form,dates,prizes=[read_groups(root/f) for f in ('form.txt','dates.txt','prizes.txt')]
    if set(form)!=set(dates) or set(form)!=set(prizes) or set(form)!=set(CURRENT):
        raise ValueError('race mismatch')
    result=[]
    for r in sorted(form):
        if not len(form[r])==len(dates[r])==len(prizes[r]):
            raise ValueError('horse mismatch')
        for n,args in enumerate(zip(form[r],dates[r],prizes[r]),1):
            result.append({'race':r,'horse_number':n,**summarize(*args,CURRENT[r])})
    return result

def tests():
    a=summarize(['1','dg','3m'],['1/12','1/11','1/10'],['125','-','200'],125)
    assert a['eligible_starts']==2 and a['known_prizes']==1
    assert a['median_first_prize_ksek']==125 and a['top3_at_least_current_prize']==1
    assert summarize(['1','2','3'],['1/1','2/1','3/1'],['50']*3,40)['known_prizes']==0
    assert summarize(['1','2','3'],['1/12','2/12','3/12'],['50','40','30'],50)['at_least_current_prize_starts']==1
    assert summarize(['d','0','1'],['1/12','2/12','3/12'],['50']*3,50)['top3_at_least_current_prize']==1
    try: summarize(['1']*3,['1/12']*3,['0']*3,50)
    except ValueError: pass
    else: raise AssertionError('zero prize accepted')

if __name__=='__main__':
    tests()
    root=Path(sys.argv[1]); rows=run(root)
    with (root/'class_features.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    def totals(rr):
        return [len(rr),sum(x['eligible_starts'] for x in rr),sum(x['known_prizes'] for x in rr),sum(x['known_prizes']>=2 for x in rr),sum(x['at_least_current_prize_starts']>0 for x in rr),sum(x['top3_at_least_current_prize']>0 for x in rr)]
    for r in sorted(CURRENT):print(r,totals([x for x in rows if x['race']==r]))
    print('TOTAL',totals(rows))
    changes=[x['form_range_15_60'] for x in rows if x['form_range_15_60'] is not None]
    print('Sensitivity',len(changes),median(changes),max(changes),sum(x>10 for x in changes),sum(x>20 for x in changes))
