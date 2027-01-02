"""Research only. Separate race ranking from selection and scoring."""
from collections import defaultdict
import json
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from camaro_gait2y import (events, rows, check, features, IDX, fit, predict, racekey,
                           enrich, binary, design)
from camaro_windows import paired


def forecasts(records,games):
    events()
    enrich(records,games)
    out={}
    for m in range(7,13):
        train=[g for g in games if m-6<=g['month']<m]
        test=[g for g in games if g['month']==m]
        if len(set(g['month'] for g in train))!=6 or max(g['date'] for g in train)>=min(g['date'] for g in test):
            raise ValueError('Bad chronology')
        b=fit(train,IDX)
        z=np.concatenate([g['status'] for g in train])
        known=np.isfinite(z)
        r,s=[np.vstack([design(g)[0] for g in part]) for part in (train,test)]
        q=binary(r[known],z[known],s)
        pos=0
        for g in test:
            p=predict(g,b,IDX)
            i,j=np.argsort(-p)[:2]
            if p[i]-p[j]<=1e-12 or racekey(g) in out:
                raise ValueError('Ambiguous leader or duplicate')
            out[racekey(g)]=((float(p[i]),float(q[pos+i]),float(p[i]-p[j])),
                             (int(g['y'][i]>0),float(g['status'][i])),g['y'])
            pos+=len(p)
    ref=json.loads(Path(__file__).with_name('camaro_gait2y_metrics_20270102.json').read_text())
    for m in range(7,13):
        bins=np.zeros((4,5))
        for (date,_,_),((p,q,gap),(_,status),y) in out.items():
            if int(date[5:7])==m:
                k=np.searchsorted([.1,.2,.3],q,side='right')
                bins[k,0]+=1
                if np.isfinite(status):
                    bins[k,2:]+=[1,status,q]
        cols=[0,2,3,4]
        np.testing.assert_allclose(bins[:,cols],np.array(ref['monthly'][str(m)]['leader'])[:,cols],atol=1e-9,rtol=0)
    return out


def choose(leaders,width=.03,rule='risk'):
    order=sorted(range(len(leaders)),key=lambda i:-leaders[i][0])
    second=leaders[order[1]][0]
    eligible=[i for i in order[1:] if second-leaders[i][0]<=width+1e-12]
    if rule=='risk':
        return order[0],min(eligible,key=lambda i:leaders[i][1])
    if rule=='margin':
        return order[0],max(eligible,key=lambda i:leaders[i][2])
    if rule=='base':
        return order[0],order[1]
    raise ValueError(rule)


def report(cards):
    result={}
    for name,w,rule in [('base',0,'base'),('risk1',.01,'risk'),('risk3',.03,'risk'),
                        ('risk5',.05,'risk'),('margin3',.03,'margin')]:
        data=[]
        dates=[]
        for date,card in cards:
            leaders=[a for a,b,y in card]
            first,old=choose(leaders,rule='base')
            _,new=choose(leaders,w,rule)
            a=card[first][1][0]
            b=card[old][1][0]
            c,z=card[new][1]
            data.append([c,a*c,int(new!=old),int(c>b),int(c<b),int(np.isfinite(z)),
                         int(z==1),c-b,a*(c-b),a])
            dates.append(date)
        x=np.array(data)
        result[name]=dict(zip(['second','both','changed','gain','loss','known','gallop',
                                'delta','delta_both','first'],x.sum(0).tolist()))
        if len(cards)>30:
            result[name]['ci']=paired(x[:,7:9],dates)
    return dict(n=len(cards),rules=result)


def evaluate(records,out):
    active=defaultdict(list)
    for r in records:
        if not r['scratched']:
            active[racekey(r)].append(r)
    used=set()
    groups=defaultdict(list)
    for pool,n in [('v75',7),('v85',8)]:
        cards=json.loads(Path(__file__).with_name('camaro_'+pool+'_cards_20261229.json').read_text())
        for card in cards:
            day=card['date'],card['track']
            if day in used or len(set(card['races']))!=n or len(card['races'])!=n:
                raise ValueError('Bad round')
            used.add(day)
            field=[]
            for rid,w in zip(card['races'],card['winners'],strict=True):
                key=(*day,rid)
                starters=sorted(active[key],key=lambda r:r['number'])
                if [r['number'] for r in starters if r['place']==1]!=([w] if n==7 else w):
                    raise ValueError('Winner mismatch')
                np.testing.assert_array_equal(out[key][2]>0,[r['place']==1 for r in starters])
                field.append(out[key])
            groups[pool].append((day[0],field))
    days=defaultdict(list)
    for key in sorted(out):
        if key[:2] not in used:
            days[key[:2]].append(out[key])
    for (date,track),field in days.items():
        if len(field)>=7:
            groups['dec' if date.startswith('2026-12') else 'dev'].append((date,field[:7]))
    return {k:report(v) for k,v in groups.items()}


if __name__=='__main__':
    if 'from camaro_heat_days import reviewed_heat' not in Path(__file__).with_name('camaro_individual.py').read_text():
        raise ValueError('Apply reviewed heat patch in an isolated research copy first')
    events()
    a,b=map(rows,sys.argv[1:])
    check(2025,a)
    check(2026,b)
    with threadpool_limits(limits=1):
        games=[g for g in features(a+b) if g['date'].startswith('2026-')]
        print(json.dumps(evaluate(a+b,forecasts(a+b,games)),indent=2))
