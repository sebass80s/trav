"""Extract text-layer Swedish Travsport landscape racecards (layout v1).
Reject unknown layouts; keep raw fields and unknown dates. No network access.
"""
import argparse, hashlib, json, re
from datetime import date
from pathlib import Path
import fitz

MONTHS='januari februari mars april maj juni juli augusti september oktober november december'.split()

def one(items, label, optional=False):
    if len(items)==1:return items[0]
    if not items and optional:return None
    raise ValueError(f'{label}: expected one value, got {items}')

def parse_date(raw, event):
    match=re.fullmatch(r'(\d{1,2})/(\d{1,2})-(\d+|k|p)(m?)',raw)
    if not match:raise ValueError(f'unknown date {raw}')
    a,b,_,tag=match.groups()
    # Explicit older month/year notation has no day.
    if int(b)>12:return None,tag
    d=date(event.year,int(b),int(a))
    # Older year cannot safely be inferred from a day/month notation.
    if d>event:return None,tag
    return d.isoformat(),tag

def lines(page):
    return [(l['bbox'][0],l['bbox'][1],''.join(s['text'] for s in l['spans']).strip()) for b in page.get_text('dict')['blocks'] for l in b.get('lines',[]) if ''.join(s['text'] for s in l['spans']).strip()]

def parse_page(page):
    if abs(page.rect.width-842)>2 or abs(page.rect.height-595)>2:raise ValueError('unsupported page dimensions')
    ls=lines(page)
    header=one([t for x,y,t in ls if y<5 and re.search(r'den \d+ \w+ \d{4}',t)],'date header')
    track,dd,month,year=re.fullmatch(r'(.+?) \w+ den (\d+) (\w+) (\d{4})\.',header).groups()
    event=date(int(year),MONTHS.index(month)+1,int(dd))
    rid=int(one([t for x,y,t in ls if x<35 and 5<y<25 and t.isdigit()],'race number'))
    dist,method=one([re.fullmatch(r'(\d+) m (Auto|Volt)',t).groups() for x,y,t in ls if y<70 and re.fullmatch(r'\d+ m (Auto|Volt)',t)],'race conditions')
    anchors=sorted((x,y,t) for x,y,t in ls if y>70 and re.fullmatch(r'\d{4}:\d{1,2}',t))
    entrants=[]
    for ax,ay,slot in anchors:
        shift=394.3 if ax>400 else 0
        local=[(x-shift,y,t) for x,y,t in ls if shift<=x<shift+400 and ay-1<=y<ay+57]
        def pick(x0,x1,y0,y1,label,optional=False):
            return one([t for x,y,t in local if x0<=x<x1 and y0<=y<y1],label,optional)
        name=pick(5,130,ay-1,ay+2,'name')
        num=int(one([t for x,y,t in local if 0<=x<25 and ay+17<y<ay+30 and t.isdigit()],'entrant number'))
        sd,spot=map(int,slot.split(':'))
        purse=pick(350,400,ay-1,ay+2,'earnings')
        driver_trainer_raw=' '.join(t for x,y,t in sorted(local) if 30<=x<160 and ay+45<=y<ay+49)
        if not driver_trainer_raw:raise ValueError('missing current driver label')
        history=[]
        for x,y,t in sorted(local,key=lambda a:a[1]):
            if not (235<=x<249 and re.fullmatch(r'\d{1,2}/',t) and y>ay+15):continue
            def col(a,b,label,opt=False):return pick(a,b,y-1,y+1,label,opt)
            raw=t+col(249,272,'date suffix'); d,mont=parse_date(raw,event)
            track_code=col(219,240,'track'); driver=col(160,218,'driver')
            distance=col(265,296,'distance'); finish=col(307,319,'finish',True); timing=col(319,341,'time',True)
            first=col(382,400,'first prize'); condition=col(296,307,'track condition',True)
            if not re.fullmatch(r'(?:\d+/)?\d{4}',distance):raise ValueError(f'unknown distance {distance}')
            if finish is not None and not re.fullmatch(r'\d+|[dkp]',finish):raise ValueError(f'unknown finish {finish}')
            if first and first!='-' and not re.fullmatch(r"\d+'",first):raise ValueError(f'unknown prize {first}')
            history.append(dict(raw_date=raw,date=d,track=track_code,driver=driver,raw_distance=distance,finish=finish,raw_time=timing,raw_condition=condition,raw_first_prize=first,discipline='qualifier' if finish in ('k','p') else 'monte' if mont else 'sulky'))
        if len(history)>5:raise ValueError('too many displayed history rows')
        entrants.append(dict(number=num,name=name,spot=spot,distance=sd,earnings_raw=purse,driver_trainer_raw=driver_trainer_raw,history=history))
    entrants.sort(key=lambda h:h['number'])
    if not entrants or [h['number'] for h in entrants]!=list(range(1,len(entrants)+1)):raise ValueError(f'nonconsecutive entrant numbers {rid}')
    date_rows=sum(y>95 and (235<=x<249 or 629.3<=x<643.3) and bool(re.fullmatch(r'\d{1,2}/',t)) for x,y,t in ls)
    if date_rows!=sum(len(h['history']) for h in entrants):raise ValueError('unassigned history rows')
    declared=one([int(re.search(r'(\d+) startande',t).group(1)) for x,y,t in ls if y<65 and re.search(r'\d+ startande',t)],'declared count',True)
    discipline='qualifier' if any(y<12 and ('Kvallopp' in t or 'Premielopp' in t) for x,y,t in ls) else 'monte' if any(y<70 and 'Monté' in t for x,y,t in ls) else 'sulky'
    return dict(discipline=discipline,number=rid,date=event.isoformat(),track=track,distance=int(dist),method=method.lower(),declared_entrants=declared,staircase=any(y<70 and 'Spårtrappa' in t for x,y,t in ls),warnings=['declared count differs from printed entrants'] if declared is not None and declared!=len(entrants) else [],entrants=entrants)

def parse(path):
    with fitz.open(path) as doc:races=[parse_page(p) for p in doc]
    if len({r['number'] for r in races})!=len(races):raise ValueError('duplicate race pages')
    return dict(pdf_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),races=races)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('pdf');p.add_argument('output',type=Path);a=p.parse_args();d=parse(a.pdf)
    with a.output.open('x',encoding='utf-8') as f:json.dump(d,f,ensure_ascii=False,indent=2)
    print([(r['number'],len(r['entrants']),sum(len(h['history']) for h in r['entrants'])) for r in d['races']])
