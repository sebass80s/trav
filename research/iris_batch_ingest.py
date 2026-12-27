"""Private batch import of official XLSX result archives. Never publish output rows.
Uses strict travsport_results_import parser; conflicting days quarantined.
"""
import argparse, collections, json, zipfile, unicodedata, hashlib
from pathlib import Path
from travsport_results_import import date_track,parse_result,summary
def extract(archives, root):
    files=[]; counts={}
    for archive in archives:
        sub=root/archive.stem;sub.mkdir(parents=True,exist_ok=True)
        n=0
        with zipfile.ZipFile(archive) as z:
            for i in z.infolist():
                name=i.filename
                if name.startswith('__MACOSX/') or Path(name).name.startswith('._') or not name.lower().endswith('.xlsx'):continue
                if not i.flag_bits & 2048:
                    try:name=name.encode('cp437').decode('utf8')
                    except (UnicodeEncodeError,UnicodeDecodeError):pass
                name=unicodedata.normalize('NFC',Path(name).name)
                p=sub/name
                if p in files:raise ValueError('Duplicate archive filename')
                data=z.read(i); p.write_bytes(data);files.append(p);n+=1
        counts[archive.name]=n
    return files,counts
def canonical(rows):
    return sorted([{k:v for k,v in r.items() if k!='source_sha256'} for r in rows],key=lambda r:(r['race'],r['number']))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archives',nargs='+',type=Path);p.add_argument('--extra',nargs='*',type=Path,default=[]);p.add_argument('--root',required=True,type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--audit',required=True,type=Path);a=p.parse_args()
    files,counts=extract(a.archives,a.root);files+=a.extra
    groups=collections.defaultdict(list);errors=[];hashes=set(); byte_dups=0; cancelled_days=[]; quarantined=[]; all_exclusions=collections.Counter()
    for f in files:
        try:
            key=date_track(f)
            h=(key,hashlib.sha256(f.read_bytes()).hexdigest())
            if h in hashes:byte_dups+=1;continue
            hashes.add(h)
            skip=(3,) if key==("2026-07-31","GÄVLE") else ()
            rows,exc=parse_result(f,skip_races=skip)
            if skip:quarantined.append([list(key),list(skip),"unresolved placing code r0"])
            if not rows:
                if exc["cancelled_races"] and not skip:cancelled_days.append([list(key),dict(exc)]);all_exclusions.update(exc);continue
                raise ValueError("No ordinary results")
            groups[key].append((f,rows,exc))
        except Exception as e:errors.append((str(f),type(e).__name__,str(e)))
    rows=[];excluded=all_exclusions;conflicts=[];semantic_dups=0
    for day,items in sorted(groups.items()):
        f,r,e=items[0]
        if any(canonical(x[1])!=canonical(r) for x in items[1:]):
            conflicts.append([list(day),[str(x[0]) for x in items]]);continue
        rows.extend(r);excluded.update(e);semantic_dups+=len(items)-1
    with a.out.open('w') as f:
        for r in rows:f.write(json.dumps(r,ensure_ascii=False)+'\n')
    audit=dict(archives=counts,input_files=len(files),byte_duplicates=byte_dups,semantic_duplicates=semantic_dups,errors=errors,conflicts=conflicts,cancelled_days=cancelled_days,quarantined=quarantined,summary=summary(rows,excluded))
    a.audit.write_text(json.dumps(audit,ensure_ascii=False,indent=2))
    print(json.dumps({**audit,'errors':len(errors),'conflicts':len(conflicts)},ensure_ascii=False))
if __name__=='__main__':main()
