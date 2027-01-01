"""Extend a private register without changing original files or model defaults."""
import json
from pathlib import Path
import sqlite3
import sys
import camaro_heat_days as heats
from camaro_register import connect, ingest, candidates
from camaro_history_span import check, rows


def extend(base,history,target):
    data=rows(history)
    check(2025,data)
    if not Path(base).is_file() or Path(target).exists():
        raise ValueError('Need existing base and unused destination')
    events=json.loads(Path(__file__).with_name('camaro_heat_days_2025.json').read_text())
    additional={(r['date'],r['track']):r for r in events}
    src=sqlite3.connect(base)
    db=connect(target)
    try:
        src.backup(db)
        original=heats.EVENTS
        try:
            heats.EVENTS={**original,**additional}
            with db:
                ingest(db,data)
                candidates(db)
                if db.execute('SELECT count(*) FROM start').fetchone()[0]!=159070:
                    raise ValueError('Unexpected active starts')
                if db.execute("SELECT count(*) FROM heat WHERE day LIKE '2025-%' AND reviewed").fetchone()[0]!=161:
                    raise ValueError('Heat verification failed')
                if db.execute('PRAGMA foreign_key_check').fetchall() or db.execute('PRAGMA integrity_check').fetchone()!=('ok',):
                    raise ValueError('Register integrity failed')
        finally:
            heats.EVENTS=original
    finally:
        src.close()
        db.close()


if __name__=='__main__':
    extend(*sys.argv[1:])
