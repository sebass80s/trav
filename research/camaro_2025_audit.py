"""Reconcile the nine official 2025 exports after iris_batch_ingest. No source edits."""
import json
import sys
from pathlib import Path
from collections import Counter
from travsport_results_import import parse_result, date_track, summary
from camaro_history_span import check

QUALIFY_ONLY={('2025-04-12','VISBY'),('2025-06-29','ÖSTERSUND'),('2025-10-18','SOLÄNGET')}
DUPLICATE=('2025-03-04','JÄGERSRO')


def reconcile(report,records):
    if (report['conflicts'] or report['byte_duplicates'] or report['semantic_duplicates']
        or report['input_files']!=843 or report['summary']['rows']!=len(records)):
        raise ValueError('Different archive or incomplete initial import')
    excluded=Counter(report['summary']['excluded'])
    seen=set()
    for file,kind,msg in report['errors']:
        path=Path(file)
        k=date_track(path)
        if k in seen or kind!='ValueError':
            raise ValueError('Unexpected import error')
        seen.add(k)
        if k in QUALIFY_ONLY and msg=='No ordinary results':
            rows,exc=parse_result(path)
            if rows or not exc['qualifier_sections'] or exc['cancelled_races']:
                raise ValueError('Unexpected ordinary race')
        elif k==DUPLICATE and msg=='Duplicate entrant key':
            rows,exc=parse_result(path,skip_races=(3,))
            if {r['race'] for r in rows}!=set(range(1,10))-{3}:
                raise ValueError('Missing unaffected race')
            records.extend(rows)
        else:
            raise ValueError('Unreviewed source error')
        excluded.update(exc)
    if seen!=QUALIFY_ONLY|{DUPLICATE}:
        raise ValueError('Changed exception set')
    check(2025,records)
    records.sort(key=lambda r:(r['date'],r['track'],r['race'],r['number']))
    stats=summary(records,excluded)
    if stats['days']+len(report['cancelled_days'])+len(QUALIFY_ONLY)!=report['input_files']:
        raise ValueError('Day reconciliation failed')
    return stats


if __name__=='__main__':
    report,initial,out=map(Path,sys.argv[1:])
    with initial.open() as stream:
        data=list(map(json.loads,stream))
    stats=reconcile(json.loads(report.read_text()),data)
    with out.open('x') as stream:
        for record in data:
            print(json.dumps(record,ensure_ascii=False),file=stream)
    print(json.dumps(stats))
