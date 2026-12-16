"""Research-only rolling counts on a selected ATG outcome archive.

These are selected-sample observations, NOT population win rates.
No engine feature attachment, inferred coverage or actual-slot assumptions.
"""
from collections import Counter
from datetime import timedelta
from atg_result_archive import day

WINDOWS={"horse":90,"driver":365,"trainer":30}
FIELDS={"horse":"horse_id","driver":"driver_id","trainer":"trainer_id"}

def _validated(archive):
    if archive.get("kind")!="retrospective_result_archive":
        raise ValueError("wrong archive kind")
    seen=set()
    rows=[]
    for item in archive["races"]:
        r=item["race"]
        d=day(r["date"])
        rid=r["source_race_id"]
        if rid in seen: raise ValueError("duplicate race")
        seen.add(rid)
        entries=r["entries"]
        if (len(entries)<2 or len(entries)!=r["actual_starters"]
            or len({e["horse_id"] for e in entries})!=len(entries)
            or any(type(e["winner"]) is not bool for e in entries)
            or sum(e["winner"] for e in entries)!=1):
            raise ValueError("invalid outcome field")
        for e in entries:
            for field in FIELDS.values():
                if not isinstance(e[field],str) or not e[field].startswith("atg:") or len(e[field])<=4:
                    raise ValueError("invalid source identity")
        rows.append((d,r))
    return rows

def _counts(rows, cutoff):
    result={}
    for kind,window in WINDOWS.items():
        starts,wins=Counter(),Counter()
        dates=set()
        for d,r in rows:
            if not cutoff-timedelta(days=window)<=d<cutoff: continue
            dates.add(d)
            for e in r["entries"]:
                k=e[FIELDS[kind]]
                starts[k]+=1
                wins[k]+=int(e["winner"])
        result[kind]=dict(window_days=window,observed_dates=len(dates),
            complete=False,rows={k:dict(observed_starts=n,observed_wins=wins[k])
                                 for k,n in sorted(starts.items())})
    return result

def counts(archive,as_of):
    cutoff=day(as_of)
    return dict(kind="selected_sample_counts",as_of=as_of,eligible_for_engine=False,
                national_coverage_verified=False,rows=_counts(_validated(archive),cutoff))

def walk_forward_audit(archive):
    rows=_validated(archive)
    dates=sorted({d for d,r in rows})
    report=[]
    for d in dates:
        earlier=_counts(rows,d)
        entrants=[e for date,r in rows if date==d for e in r["entries"]]
        summary={}
        for kind in WINDOWS:
            lookup=earlier[kind]["rows"]
            n=[lookup.get(e[FIELDS[kind]],{}).get("observed_starts",0) for e in entrants]
            summary[kind]=dict(with_prior_observation=sum(v>0 for v in n),
                with_20_prior_observations=sum(v>=20 for v in n),
                max_prior_observations=max(n,default=0),
                observed_history_dates=earlier[kind]["observed_dates"])
        report.append(dict(date=d.isoformat(),actual_starts=len(entrants),coverage=summary))
    return dict(kind="selected_sample_walk_forward_audit",eligible_for_engine=False,
                same_day_excluded=True,pre_race_identity_verified=False,dates=report)
