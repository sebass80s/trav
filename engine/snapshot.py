"""Export engine results to a reusable evaluation snapshot, without overwriting files."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from engine import calculate, WEIGHTS

FIELDS=['race_id','horse_number','horse_id',*WEIGHTS,'coverage_pct','partial_score','missing_lower','missing_upper']

def freeze(source, target):
    source,target=Path(source),Path(target)
    raw=source.read_bytes()
    result=calculate(json.loads(raw))
    meta=target.with_suffix(target.suffix+'.json')
    if target.exists() or meta.exists():raise FileExistsError('snapshot or metadata exists')
    with target.open('x',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader()
        for r in result['rows']:
            writer.writerow({k:r['features'][k] if k in WEIGHTS else r[k] for k in FIELDS})
    info={'file':target.name,'race_column':'race_id','sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'input_sha256':hashlib.sha256(raw).hexdigest(),'version':result['version'],'as_of':result['as_of'],'entrants':len(result['rows'])}
    with meta.open('x',encoding='utf-8') as f:json.dump(info,f,indent=2)
    return info

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input');p.add_argument('output');a=p.parse_args()
    print(json.dumps(freeze(a.input,a.output),indent=2))
