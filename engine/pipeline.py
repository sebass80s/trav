"""One-command offline research pipeline; partial data is audit-only by default."""
import argparse
import json
from pathlib import Path
from ingest import normalize
from engine import calculate, WEIGHTS
from snapshot import freeze


def run(manifest, output_dir, allow_partial=False):
    doc = normalize(manifest)
    result = calculate(doc)
    scope = doc['provenance']['history_scope']
    report = dict(version=result['version'], as_of=result['as_of'],
        history_scope=scope, races=len(doc['races']), active_entrants=len(result['rows']),
        history_rows=sum(len(h['history']) for r in doc['races'] for h in r['entrants']),
        mean_coverage_pct=result['mean_coverage_pct'],
        observed_by_feature={k:sum(r['features'][k] is not None for r in result['rows']) for k in WEIGHTS},
        zero_coverage=sum(r['coverage_pct']==0 for r in result['rows']),
        validated_prediction=False, snapshot_written=False)
    if scope=='partial' and not allow_partial:
        report['status']='audit_only_partial_history'
        return report
    out=Path(output_dir);out.mkdir(parents=True,exist_ok=False)
    source=out/'input.json'
    with source.open('x',encoding='utf-8') as f:json.dump(doc,f,indent=2,ensure_ascii=False,allow_nan=False)
    report['snapshot']=freeze(source,out/'snapshot.csv')
    report['snapshot_written']=True
    report['status']='experimental_snapshot_not_validated'
    with (out/'report.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2,allow_nan=False)
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest');p.add_argument('output_dir');p.add_argument('--allow-partial',action='store_true',help='Export explicitly incomplete research snapshot only');a=p.parse_args()
    print(json.dumps(run(a.manifest,a.output_dir,a.allow_partial),indent=2,allow_nan=False))
