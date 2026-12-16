"""Bounded explicit-date ATG research inventory and result collection.

No automatic bulk crawl. Caller supplies dates and pool. Default inventory
does not classify race discipline or write raw data.
"""
import json
import re
import time
import urllib.request
from datetime import date
from atg_result_adapter import normalize

POOLS={"V64","V75","V85","V86"}
BASE="https://www.atg.se/services/racinginfo/v1/api/"

def candidate(calendar,pool,day):
    if pool not in POOLS or date.fromisoformat(day).isoformat()!=day:
        raise ValueError("invalid pool or date")
    found=set()
    def visit(v):
        if isinstance(v,dict):
            i=v.get("id")
            if isinstance(i,str) and re.fullmatch(pool+"_"+day+r"_\d+_\d+",i) and v.get("status")=="results":
                found.add(i)
            for x in v.values(): visit(x)
        elif isinstance(v,list):
            for x in v: visit(x)
    visit(calendar)
    if len(found)!=1: raise ValueError("no unique finished game")
    return next(iter(found))

class Client:
    def __init__(self):
        self.cache={}
        self.last=0
        self.requests=0
    def fetch(self,path):
        if not re.fullmatch(r"calendar/day/\d{4}-\d{2}-\d{2}|games/V(?:64|75|85|86)_\d{4}-\d{2}-\d{2}_\d+_\d+",path):
            raise ValueError("unsupported request")
        if path in self.cache: return self.cache[path]
        if self.requests>=8: raise ValueError("request budget reached")
        time.sleep(max(0,2-(time.monotonic()-self.last)))
        self.requests+=1
        req=urllib.request.Request(BASE+path,headers={"Accept":"application/json","User-Agent":"trav-research-inventory/0.1"})
        try:
            with urllib.request.urlopen(req,timeout=20) as r:
                raw=r.read(5_000_001)
                if len(raw)>5_000_000: raise ValueError("response too large")
                data=json.loads(raw)
        finally:
            self.last=time.monotonic()
        if not isinstance(data,dict): raise ValueError("unexpected response")
        self.cache[path]=data
        return data

def game(client,day,pool):
    gid=candidate(client.fetch("calendar/day/"+day),pool,day)
    g=client.fetch("games/"+gid)
    if g.get("id")!=gid or g.get("type")!=pool or g.get("status")!="results":
        raise ValueError("game mismatch")
    return g

def inventory(g,day):
    groups={}
    for r in g["races"]:
        if r["date"]!=day or r["status"]!="results":
            raise ValueError("race mismatch")
        track=r["track"]["name"]
        key=(track,r["number"])
        if key in groups: raise ValueError("duplicate event race")
        # Raw sport code and metadata flags only; no guessed discipline.
        terms=r.get("terms") or []
        if not isinstance(terms,list) or not all(isinstance(t,str) for t in terms):
            raise ValueError("unknown terms layout")
        text=" ".join([str(r.get("name") or "")]+terms).casefold()
        groups[key]=dict(track=track,race=r["number"],sport=r.get("sport"),
            method=r.get("startMethod"),monté_text="monté" in text or "monte" in text,
            starts=len(r["starts"]),scratchings=len(r["result"].get("scratchings",[])))
    return sorted(groups.values(),key=lambda x:(x["track"],x["race"]))

def collect(client,manifest):
    # Explicit reviewed race selection only. No implicit all-races ingestion.
    if not isinstance(manifest,list) or not 1<=len(manifest)<=4:
        raise ValueError("manifest must contain one to four cases")
    docs=[]
    for case in manifest:
        if case.get("discipline_reviewed") is not True:
            raise ValueError("explicit discipline review required")
        g=game(client,case["date"],case["pool"])
        docs.append(normalize(g,case["races"],case["date"],case["track"]))
    return docs
