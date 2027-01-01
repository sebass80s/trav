"""Opt-in only for an isolated copy with camaro_reviewed_heats.patch applied."""
import json
from pathlib import Path
import runpy
import sys
import camaro_heat_days as heats

if __name__=='__main__':
    events=json.loads(Path(__file__).with_name('camaro_heat_days_2025.json').read_text())
    if len(events)!=14 or any(not e['source'].startswith('https://') for e in events):
        raise ValueError('Unverified events')
    for name in ['camaro_capacity','camaro_individual','camaro_longitudinal_research','iris_rank_replay']:
        if 'from camaro_heat_days import reviewed_heat' not in Path(__file__).with_name(name+'.py').read_text():
            raise ValueError('Missing research patch in isolated copy')
    heats.EVENTS.update({(e['date'],e['track']):e for e in events})
    if sys.argv[1] not in ('camaro_history_span','camaro_span_refit'):
        raise ValueError('Unknown experiment')
    runpy.run_module(sys.argv.pop(1),run_name='__main__')
