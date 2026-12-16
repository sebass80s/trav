"""Aggregate diagnostics for cross-provider horse labels. No automatic fuzzy join."""
import re
import unicodedata
from collections import Counter
from difflib import SequenceMatcher
from pdf_atg_backtest import label

def inspect_pair(pdf,horse):
    a=label(pdf).removesuffix("*").rstrip()
    b=label(horse["name"])
    if a==b: return []
    flags=[]
    def both(f): return f(a)==f(b)
    if both(lambda x:x.removesuffix("*").rstrip()): flags.append("trailing_asterisk")
    if both(lambda x:re.sub(r"\s*\([a-z]{2,3}\)$","",x)): flags.append("country_suffix")
    if both(lambda x:re.sub(r"\s+","",x)): flags.append("whitespace")
    if both(lambda x:re.sub(r"\s*([.'])\s*",r"\1",x)): flags.append("space_around_period_apostrophe")
    if both(lambda x:x.translate(str.maketrans({"’":"'","‘":"'","‐":"-","‑":"-","–":"-"}))): flags.append("typographic_punctuation")
    if both(lambda x:re.sub(r"[.\s]","",x)): flags.append("periods_or_spaces")
    if both(lambda x:"".join(c for c in unicodedata.normalize("NFD",x) if not unicodedata.combining(c))): flags.append("diacritics")
    if both(lambda x:re.sub(r"\s*\([a-z]{2,3}\)$","",x.removesuffix("*").rstrip()).replace(".","").replace(" ","")): flags.append("combined_suffix_periods_spaces")
    if a.startswith(b) or b.startswith(a): flags.append("prefix")
    # Report only character classes and length/position, not horse labels.
    for tag,i,j,k,l in SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if tag=="equal": continue
        def shape(s): return "".join("L" if c.isalpha() else "D" if c.isdigit() else "S" if c.isspace() else c if c in ".*()-'’" else "?" for c in s)
        flags.append("edit:"+tag+":"+("end" if j==len(a) and l==len(b) else "internal")+":"+shape(a[i:j])+":"+shape(b[k:l]))
    return flags

def diagnostics(program,game,selected,day,track):
    cards={r["number"]:r for r in program["races"]}
    raw={r["number"]:r for r in game["races"] if r["date"]==day and r["track"]["name"]==track}
    counts=Counter()
    mismatches=0
    for n in selected:
        p,g=cards[n],raw[n]
        horses={h["number"]:h for h in p["entrants"]}
        starters={s["number"]:s for s in g["starts"]}
        if set(horses)!=set(starters): raise ValueError("different field numbers")
        for k,h in horses.items():
            flags=inspect_pair(h["name"],starters[k]["horse"])
            if flags:
                mismatches+=1
                counts.update(set(flags))
    return dict(mismatches=mismatches,patterns=dict(sorted(counts.items())))
