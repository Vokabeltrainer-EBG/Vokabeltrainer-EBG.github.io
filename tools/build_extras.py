#!/usr/bin/env python3
"""Baut grammatik/themen.json (aus grammatik/themen.txt) und <kind>/schreiben.json (aus <kind>/schreiben.txt)."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def alts(x): return [a.strip() for a in x.split("/") if a.strip()]

def grammar():
    topics, cur = [], None
    for n, line in enumerate((ROOT/"grammatik/themen.txt").read_text().splitlines(), 1):
        line = line.strip()
        if not line or (line.startswith("#") and not line.startswith("##")): continue
        if line.startswith("## "):
            tid, title, info = [x.strip() for x in line[3:].split("|", 2)]
            cur = {"id": tid, "title": title, "info": info.replace("\\n", "\n"), "ex": []}
            topics.append(cur); continue
        p = [x.strip() for x in line.split("|")]
        k = p[0]
        i = len(cur["ex"]) + 1
        if k == "g" and len(p) == 3: e = {"k": "g", "q": p[1], "a": alts(p[2])}
        elif k == "t" and len(p) == 4: e = {"k": "t", "task": p[1], "q": p[2], "a": alts(p[3])}
        elif k == "f" and len(p) == 3: e = {"k": "f", "q": p[1], "a": alts(p[2])}
        else: raise SystemExit(f"themen.txt Zeile {n}: unbekanntes Format")
        e["id"] = f"{cur['id']}-{i}"
        cur["ex"].append(e)
    (ROOT/"grammatik/themen.json").write_text(json.dumps({"topics": topics}, ensure_ascii=False, indent=1))
    print(f"grammatik: {len(topics)} Themen, {sum(len(t['ex']) for t in topics)} Übungen")

def writing(kid):
    src = ROOT/kid/"schreiben.txt"
    if not src.exists(): return
    stages, task = [], None
    for line in src.read_text().splitlines():
        line = line.rstrip()
        if not line: continue
        m = re.match(r"# Stufe (\d+): (.*)", line)
        if m: stages.append({"n": int(m[1]), "title": m[2], "tasks": []}); continue
        if line.startswith("@ "):
            task = {"id": line[2:].strip()}; stages[-1]["tasks"].append(task); continue
        key, _, val = line.partition(":")
        key = {"Titel":"title","Aufgabe":"task","Umfang":"size","Pflichtwörter":"must","Grammatik":"gram","Tipps":"tips","Satzanfänge":"starts","Beispiel":"example"}[key.strip()]
        val = val.strip()
        if key in ("must","gram"): val = [x.strip() for x in val.split(",") if x.strip()]
        if key in ("tips","starts"): val = [x.strip() for x in val.split("|") if x.strip()]
        task[key] = val
    (ROOT/kid/"schreiben.json").write_text(json.dumps({"stages": stages}, ensure_ascii=False, indent=1))
    print(f"{kid}: {len(stages)} Stufen, {sum(len(s['tasks']) for s in stages)} Schreibaufgaben")

grammar()
for kid in ("emil", "paula"): writing(kid)
