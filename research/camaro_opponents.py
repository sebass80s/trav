"""Experimental strength of leading opposition. No verified class labels."""
from collections import Counter, defaultdict
from datetime import date
from itertools import groupby

import numpy as np
from scipy.special import expit
from camaro_capacity import ELO
from camaro_individual import BASE, PROFILE
from camaro_longitudinal_research import _group_dates
from camaro_windows import paired, split
from iris_rank_replay import fit, predict, racekey, topk

NAMES = ['opposition_shift', 'beat_leaders', 'leader_residual', 'leader_support']


def opponents(games, rows):
    fields = defaultdict(list)
    for r in sorted(rows, key=lambda x: (*racekey(x), x['number'])):
        if not r['scratched']:
            fields[racekey(r)].append(r)
    hist = defaultdict(list)
    ambiguous = set()
    for stamp, day_games in groupby(games, key=lambda g: g['date']):
        day = date.fromisoformat(stamp).toordinal()
        fixtures = [(g, fields[stamp,g['track'],g['race']]) for g in day_games]
        counts = Counter(r['horse_name_raw'] for g, rr in fixtures for r in rr)
        ambiguous.update(k for k,n in counts.items() if n>1)
        updates = []
        for g, rr in fixtures:
            elo = g['x'][:, ELO]
            if len(rr) != len(elo):
                raise ValueError('Field alignment')
            pos = np.array([r['place'] if type(r['place']) is int and r['place']>0
                            else len(rr)+1 for r in rr])
            extra = []
            for i, r in enumerate(rr):
                name = r['horse_name_raw']
                # Include tied opponents fractionally at the third-highest Elo.
                others = np.delete(elo, i)
                threshold = np.sort(others)[-min(len(others),3)]
                w = (elo>threshold).astype(float)
                w[i] = 0
                tied = elo==threshold
                tied[i] = False
                w[tied] = (min(3,len(others))-w.sum())/tied.sum()
                w /= w.sum()
                strength = float(w@elo)
                total = 0.
                sums = np.zeros(3)
                for past, level, actual, residual in ([] if name in ambiguous else hist[name][-6:]):
                    age = day-past
                    if not 0 < age <= 180:
                        continue
                    weight = 2**(-age/60)
                    sums += weight*np.array([level-strength,actual-.5,residual])
                    total += weight
                extra.append([*list(sums/(total+2)),total/(total+2)])
                if name not in ambiguous:
                    actual = float(w@((pos[i]<pos)+.5*(pos[i]==pos)))
                    updates.append((name,(day,strength,actual,actual-float(w@expit(elo[i]-elo)))))
            g['x'] = np.column_stack((g['x'], extra))
        for name, record in updates:
            hist[name].append(record)


def forecast(games, stop):
    idx = BASE+PROFILE+list(range(games[0]['x'].shape[1]-len(NAMES), games[0]['x'].shape[1]))
    out = []
    for m in range(7, stop+1):
        train, test = split(games,m,6)
        b = fit(train,idx)
        out.extend((g,predict(g,b,idx)) for g in test)
    return out


def comparison(original, new):
    change, dates = [], []
    def stats(p,y):
        return [topk(p,y,1), topk(p,y,3), 1-topk(p,y,5), -y@np.log(p)]
    for (g,p),(h,q) in zip(original,new,strict=True):
        if (g['date'],g['track'],g['race']) != (h['date'],h['track'],h['race']):
            raise ValueError('Race alignment')
        dates.append(g['date'])
        y = g['y']
        if min(np.diff(np.sort(p))) <= 1e-12 or min(np.diff(np.sort(q))) <= 1e-12:
            raise ValueError('Review tied predictions')
        a,b = np.argsort(np.argsort(-p)),np.argsort(np.argsort(-q))
        change.append([*stats(p,y), *stats(q,y),y@((a>=5)&(b<3)),y@((b>=5)&(a<3))])
    data = np.array(change)
    return dict(n=len(data), before=data[:,:4].mean(0).tolist(), after=data[:,4:8].mean(0).tolist(),
                delta_ci=paired(data[:,4:8]-data[:,:4],dates),
                rescued=float(data[:,8].sum()), dropped=float(data[:,9].sum()))
