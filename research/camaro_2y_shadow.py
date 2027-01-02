"""Private, paired 2Y rank-only shadow. Apply reviewed heat patch in an isolated copy."""
from datetime import datetime, timezone
from pathlib import Path
import json
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from camaro_2y import EXPERIMENTS, NAMES, enrich, events, features, fit, predict, rows
from iris_rank_replay import metrics
from camaro_capacity_shadow import verify
from camaro_shadow import load, digest, validate, require

FROZEN='a7b7dad2485c0fd289ab30b867add502359d49712272ad0ca8f87f45dd077748'
ARCHIVE='1b450f85f7acf681cf34dd61b0300cbea8fe288cd8f2832226fa3591b4a147b6'
MODELS=('base','track')
COLUMNS=dict(base=NAMES,track=NAMES+['track_support','track_finish','track_win','track_speed'])


def freeze(games):
    train=[g for g in games if '2026-06-01'<=g['date']<'2026-12-01']
    require(len(train)==4243,'Unexpected training set')
    return dict(training=['2026-06-01','2026-11-30'],history_start='2025-01-01',
        races=len(train),columns=COLUMNS,weights={k:fit(train,EXPERIMENTS[k]).tolist() for k in MODELS})


def lock(history,card,weights,clock=lambda:datetime.now(timezone.utc)):
    fixtures=validate(card)
    captured=datetime.fromisoformat(card['captured_at'])
    start=datetime.fromisoformat(card['first_start_at'])
    require('2027-01-02'<=card['date'] and captured<=clock()<start,'Outside forward window')
    require(digest(weights)==FROZEN and weights['columns']==COLUMNS,'Column mismatch')
    past=[r for r in history if '2025-01-01'<=r['date']<card['date']]
    require(digest([r for r in past if r['date']<='2026-12-27'])==ARCHIVE,'History revision')
    require(len({(r['date'],r['track'],r['race'],r['number']) for r in past})==len(past),
            'Duplicate historical starter')
    combined=past+fixtures
    games=[g for g in features(combined) if g['date']>='2026-01-01']
    test=[g for g in enrich(combined,games) if g['date']==card['date']]
    out=[]
    for rid,g in zip(sorted({r['race'] for r in fixtures}),test,strict=True):
        field=[r for r in fixtures if r['race']==rid]
        require(g['race']==rid and len(g['x'])==len(field),'Field mismatch')
        values={k:predict(g,np.array(weights['weights'][k]),EXPERIMENTS[k]) for k in MODELS}
        out.append(dict(race=rid,field=[dict(number=r['number'],name=r['horse_name_raw'],
            **{k:float(values[k][i]) for k in MODELS}) for i,r in enumerate(field)]))
    now=clock()
    require(captured<=now<start,'Too late')
    doc=dict(kind='camaro_2y_shadow',card=card,history_sha256=digest(past),
             through=max(r['date'] for r in past),model_sha256=digest(weights),
             locked_at=now.isoformat(),races=out,validated_for_play=False)
    return dict(doc,lock_sha256=digest(doc))


def evaluate(doc,results,clock=lambda:datetime.now(timezone.utc)):
    key=verify(doc)
    card=doc['card']
    require(doc['kind']=='camaro_2y_shadow' and doc['model_sha256']==FROZEN and
            datetime.fromisoformat(card['captured_at'])<=datetime.fromisoformat(doc['locked_at'])
            <datetime.fromisoformat(card['first_start_at'])<clock(),'Invalid lock or premature evaluation')
    scored,excluded=[],[]
    for race in doc['races']:
        rid=race['race']
        actual=[r for r in results if not r['scratched'] and (r['date'],r['track'],r['race'])==
                (card['date'],card['track'],rid)]
        f=race['field']
        winners={r['number'] for r in actual if r['place']==1}
        if not winners or len(actual)!=len(f) or {(r['number'],r['horse_name_raw']) for r in actual}!={
                (e['number'],e['name']) for e in f}:
            excluded.append(rid)
            continue
        y=np.array([float(e['number'] in winners)/len(winners) for e in f])
        scored.append(dict(race=rid,models={k:metrics(np.array([e[k] for e in f]),y) for k in MODELS}))
    return dict(source=key,matched=scored,excluded=excluded)


if __name__=='__main__':
    if 'from camaro_heat_days import reviewed_heat' not in Path(__file__).with_name('camaro_individual.py').read_text():
        raise ValueError('Missing research patch')
    events()
    with threadpool_limits(limits=1):
        if sys.argv[1]=='freeze':
            h=[r for r in rows(sys.argv[2]) if '2025-01-01'<=r['date']<'2026-12-01']
            doc=freeze(enrich(h,[g for g in features(h) if g['date']>='2026-01-01']))
        elif sys.argv[1]=='evaluate':
            doc=evaluate(load(sys.argv[2]),rows(sys.argv[3]))
        elif sys.argv[1]=='lock':
            doc=lock(rows(sys.argv[2]),load(sys.argv[3]),load(Path(__file__).with_name('camaro_2y_frozen_20270102.json')))
        else:
            raise ValueError('Expected freeze, lock or evaluate')
    with open(sys.argv[-1],'x') as stream:
        json.dump(doc,stream,indent=2,ensure_ascii=False,allow_nan=False)
