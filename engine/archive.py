"""Build calibration archive from verified offline snapshots and outcome files."""
import argparse
import csv
import hashlib
import json
from datetime import date
from pathlib import Path
from evaluate import load_snapshot
from calibrate import validate, require


def checked_table(root, spec):
    p=root/spec['file']; raw=p.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==spec['sha256'],'table checksum mismatch')
    return list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))


def build(manifest):
    path=Path(manifest); root=path.parent; m=json.loads(path.read_text(encoding='utf-8'))
    races=[]; seen=set()
    for event in m['events']:
        require(event['version']==m['version'],'mixed model versions')
        cutoff=date.fromisoformat(event['as_of']); day=date.fromisoformat(event['date'])
        require(cutoff<day,'snapshot must precede event date')
        require(event.get('id') and event['id'] not in seen,'duplicate event');seen.add(event['id'])
        s=event['snapshot']; field=load_snapshot(root/s['file'],s['sha256'],s.get('race_column','race'))
        outcomes={}
        for r in checked_table(root,event['outcomes']):
            require(r['race'] not in outcomes,'multiple winners or duplicate outcome')
            outcomes[r['race']]=int(r['winner'])
        scratches=set()
        if 'scratches' in event:
            for r in checked_table(root,event['scratches']):
                k=(r['race'],int(r['horse_number']));require(k in field and k not in scratches,'invalid scratch');scratches.add(k)
        require(set(outcomes)=={r for r,n in field},'outcome race mismatch')
        require(all((r,n) in field and (r,n) not in scratches for r,n in outcomes.items()),'winner not active')
        for r in sorted(outcomes):
            entries=[{'number':n,'score':v[0]} for (rid,n),v in sorted(field.items()) if rid==r and (rid,n) not in scratches]
            races.append(dict(id=event['id']+':'+r,date=day.isoformat(),as_of=cutoff.isoformat(),winner=outcomes[r],entries=entries,snapshot_source=s['sha256'],outcome_source=event['outcomes']['sha256']))
    doc=dict(version=m['version'],kind=m['kind'],races=races)
    validate(doc)
    return doc


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest');p.add_argument('output',type=Path);a=p.parse_args()
    doc=build(a.manifest)
    with a.output.open('x',encoding='utf-8') as f:json.dump(doc,f,indent=2,allow_nan=False)
    print(json.dumps({'version':doc['version'],'races':len(doc['races']),'kind':doc['kind']}))
