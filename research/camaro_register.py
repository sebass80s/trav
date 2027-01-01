"""Private, additive registry. Identity observations are never racing results."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sqlite3
import uuid
from camaro_heat_days import reviewed_heat
from camaro_identity import key
from travsport_results_import import MONTHS, WEEKDAYS
from datetime import date

DDL="""
CREATE TABLE IF NOT EXISTS horse(
 uid TEXT PRIMARY KEY, seed TEXT UNIQUE NOT NULL, official_id TEXT UNIQUE,
 birth_year INTEGER, sex TEXT, sire TEXT, dam TEXT, evidence TEXT,
 CHECK(official_id IS NULL OR length(trim(evidence))>0 AND evidence IS NOT NULL));
CREATE TABLE IF NOT EXISTS alias(
 name TEXT PRIMARY KEY, uid TEXT NOT NULL REFERENCES horse, evidence TEXT NOT NULL,
 verified_on TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS start(
 day TEXT, track TEXT, race INTEGER, number INTEGER, raw TEXT NOT NULL, uid TEXT NOT NULL REFERENCES horse,
 source TEXT NOT NULL, PRIMARY KEY(day,track,race,number));
CREATE INDEX IF NOT EXISTS horse_starts ON start(uid,day);
CREATE TABLE IF NOT EXISTS heat(
 day TEXT, track TEXT, raw TEXT, first INTEGER, second INTEGER, reviewed INTEGER,
 trainer_missing INTEGER, PRIMARY KEY(day,track,raw));
CREATE TABLE IF NOT EXISTS observation(
 day TEXT,track TEXT,race INTEGER,number INTEGER,raw TEXT,birth_year INTEGER,sex TEXT,
 sire TEXT,dam TEXT,source TEXT, PRIMARY KEY(day,track,race,number));
CREATE TABLE IF NOT EXISTS candidate(
 raw TEXT, uid TEXT REFERENCES horse, reason TEXT, PRIMARY KEY(raw,uid));
CREATE VIEW IF NOT EXISTS review AS SELECT o.*,c.uid,c.reason FROM observation o
 LEFT JOIN candidate c ON o.raw=c.raw;
"""


def connect(path):
    db=sqlite3.connect(path)
    db.execute('PRAGMA foreign_keys=ON')
    db.executescript(DDL)
    return db


def insert(db,table,values,keys):
    q=','.join('?'*len(values))
    db.execute(f'INSERT INTO {table} VALUES ({q}) ON CONFLICT DO NOTHING',values)
    found=db.execute(f'SELECT * FROM {table} WHERE ({keys})=({",".join("?"*len(keys.split(",")))})',
                     values[:len(keys.split(','))]).fetchone()
    if found!=values:
        raise ValueError(f'Conflicting {table} record')


def ingest(db,rows):
    groups=defaultdict(list)
    ids=dict(db.execute('SELECT seed,uid FROM horse'))
    for r in rows:
        if r['scratched']:
            continue
        name=r['horse_name_raw']
        if not name.strip():
            raise ValueError('Blank identity')
        # Keep raw identity stable. Resolve only in a separate as-of view.
        if name not in ids:
            ids[name]=str(uuid.uuid5(uuid.NAMESPACE_URL,'camaro:provisional:'+name))
            db.execute('INSERT INTO horse(uid,seed) VALUES (?,?)',(ids[name],name))
        insert(db,'start',(r['date'],r['track'],r['race'],r['number'],name,ids[name],
                           r['source_sha256']),'day,track,race,number')
        groups[r['date'],name].append(r)
    for (day,name),runs in groups.items():
        if len(runs)>1:
            races=sorted(r['race'] for r in runs)
            insert(db,'heat',(day,runs[0]['track'],name,races[0],races[-1],
                 int(reviewed_heat(runs,name)),int(any(not r.get('trainer') for r in runs))),
                 'day,track,raw')


def parse_program(doc):
    # Text in reading order, one list per page after removing the day header.
    track,weekday,_,d,month,y=doc['dt'].rstrip('.').rsplit(' ',5)
    stamp=date(int(y),MONTHS.index(month.lower())+1,int(d))
    if WEEKDAYS[stamp.weekday()]!=weekday.lower():
        raise ValueError('Wrong weekday')
    source=f"https://cdn.travsport.se/startlists/trot/sport/{int(doc['id'])}.pdf"
    for p in doc['pages']:
        p=[piece for line in p for piece in re.split(r'-(?=\d{1,2}, [^ ]+ [hsv] e )',line)]
        race=int(p[0])
        n=0
        while n+2<len(p) and p[n+2]==str(n+1):
            n+=1
        if not n or len(p)<2+4*n:
            raise ValueError(f'Incomplete race {race}')
        for i in range(n):
            raw=p[2+n+i].strip()
            m=re.fullmatch(r'(\d+),.*? ([hsv]) e (.+)',p[2+2*n+i])
            dam,sep,_=p[2+3*n+i].partition(' e ')
            if not m or not sep or not raw or not dam or not 1<=int(m[1])<=20:
                raise ValueError((doc['id'],race,i+1,p[2+2*n+i],p[2+3*n+i]))
            yield (stamp.isoformat(),track.upper(),race,i+1,raw,stamp.year-int(m[1]),
                   m[2],m[3].rstrip('- '),dam,source)


def candidates(db):
    lookup=defaultdict(list)
    for name,uid in db.execute('SELECT seed,uid FROM horse'):
        lookup[key(name)].append((name,uid))
    db.execute('DELETE FROM candidate')
    for raw, in db.execute('SELECT DISTINCT raw FROM observation'):
        for name,uid in lookup[key(raw)]:
            reason='exact_name' if raw.upper()==name.upper() else 'review_format'
            db.execute('INSERT INTO candidate VALUES (?,?,?)',(raw,uid,reason))


def attest(db,uid,official_id,evidence,asof,aliases=()):
    """Explicit, evidence-backed links only. Original start rows remain unchanged."""
    date.fromisoformat(asof)
    if not official_id.strip() or not evidence.strip():
        raise ValueError('Missing source or identifier')
    row=db.execute('SELECT seed,official_id FROM horse WHERE uid=?',(uid,)).fetchone()
    if not row or row[1] not in (None,official_id):
        raise ValueError('Conflicting identity')
    with db:
        db.execute('UPDATE horse SET official_id=?,evidence=? WHERE uid=?',(official_id,evidence,uid))
        for name in set(aliases)|{row[0]}:
            if not name.strip():
                raise ValueError('Blank alias')
            conflict=db.execute('SELECT official_id FROM horse WHERE seed=?',(name,)).fetchone()
            if conflict and conflict[0] not in (None,official_id):
                raise ValueError('Alias has another official ID')
            insert(db,'alias',(name,uid,evidence,asof),'name')


def resolve(db,raw,asof):
    date.fromisoformat(asof)
    match=db.execute('SELECT uid FROM alias WHERE name=? AND verified_on<=?',(raw,asof)).fetchone()
    if not match:
        match=db.execute('SELECT uid FROM horse WHERE seed=?',(raw,)).fetchone()
    return match[0] if match else None


def main():
    p=argparse.ArgumentParser()
    p.add_argument('database')
    p.add_argument('history')
    p.add_argument('programs',nargs='*')
    args=p.parse_args()
    db=connect(args.database)
    with db,open(args.history) as f:
        ingest(db,map(json.loads,f))
        for path in args.programs:
            for obs in parse_program(json.loads(Path(path).read_text())):
                insert(db,'observation',obs,'day,track,race,number')
        candidates(db)
        db.execute("""CREATE VIEW IF NOT EXISTS profiles AS
        SELECT uid, min(birth_year) birth_year, min(sire) sire, min(dam) dam,
        count(distinct source) sources, max(day) last_program
        FROM review WHERE uid IS NOT NULL AND reason='exact_name'
        AND raw IN (SELECT raw FROM candidate GROUP BY raw HAVING count(*)=1)
        GROUP BY uid HAVING count(distinct birth_year)=1 AND count(distinct sire)=1
        AND count(distinct dam)=1""")
    for t in ('horse','start','heat','observation','candidate'):
        print(t,db.execute(f'SELECT count(*) FROM {t}').fetchone()[0])
    db.close()


if __name__=='__main__':
    main()
