"""Reviewed events only. Not imported by frozen feature builders."""
import json
from pathlib import Path

EVENTS={(e['date'],e['track']):e for e in json.loads(
    Path(__file__).with_name('camaro_heat_days.json').read_text())}


def reviewed_heat(day, name):
    runs=sorted((r for r in day if r['horse_name_raw']==name and not r['scratched']),
                key=lambda r:r['race'])
    if len(runs)!=2:
        return False
    a,b=runs
    event=EVENTS.get((a['date'],a['track']))
    if not event or (b['date'],b['track'])!=(a['date'],a['track']):
        return False
    if a['race'] not in event['heats'] or b['race']!=event['final']:
        return False
    if not a.get('actual_start_local') or not b.get('actual_start_local'):
        return False
    if a['actual_start_local']>=b['actual_start_local']:
        return False
    if a.get('trainer') and b.get('trainer') and a['trainer']!=b['trainer']:
        return False
    if a.get('horse_id') and b.get('horse_id') and a['horse_id']!=b['horse_id']:
        return False
    return True
