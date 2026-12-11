#!/usr/bin/env python3
"""Korrekturblatt (schwarz-weiß, A4) aus einer JSON-Datei erzeugen.
Aufruf: python3 tools/korrekturblatt.py korrektur.json ausgabe.pdf
JSON: {"kind":"Paula","aufgabe":"Mein Held","datum":"11.12.2026",
 "text":"Originaltext …",
 "korrigiert":"Text mit [[falsch->richtig]] Markierungen",
 "fehler":[{"art":"he/she/it -s","beispiel":"she help → she helps","erklaerung":"…"}],
 "gut":["…"], "tipp":"…", "bewertung":"e", "grammatik":["simple-past"]}
Markierung im Text: [[falsch->richtig]] (durchgestrichen + Korrektur darüber), [[+wort]] (fehlendes Wort)."""
import json, re, sys, html, asyncio
from pathlib import Path
d = json.loads(Path(sys.argv[1]).read_text())
E = html.escape
def mark(t):
    t = E(t)
    t = re.sub(r"\[\[\+(.+?)\]\]", r'<span class="ins">\1</span>', t)
    t = re.sub(r"\[\[(.+?)-&gt;(.+?)\]\]", r'<span class="fix"><s>\1</s><b>\2</b></span>', t)
    return t.replace("\n", "<br>")
STUFEN = {"üe":"Erwartungen übertroffen","e":"Erwartungen erfüllt","te":"Erwartungen teilweise erfüllt","ne":"Erwartungen nicht erfüllt"}
page = f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><style>
@page{{size:A4;margin:15mm}} body{{font-family:Helvetica,Arial,sans-serif;color:#000;font-size:12.5pt;line-height:1.5}}
h1{{font-size:20pt;margin:0 0 2px}} .meta{{border-bottom:2px solid #000;padding-bottom:6px;margin-bottom:12px}}
h2{{font-size:13pt;border-bottom:1px solid #000;margin:16px 0 6px}}
.box{{border:1.5px solid #000;border-radius:8px;padding:10px 14px}}
.txt{{line-height:2.4}} .fix{{display:inline-block;position:relative}} .fix s{{text-decoration-thickness:1.5px}}
.fix b{{position:absolute;left:0;top:-1.15em;font-size:10pt;white-space:nowrap;text-decoration:underline}}
.ins{{font-weight:bold;text-decoration:underline;border:1px dashed #000;padding:0 3px}}
table{{width:100%;border-collapse:collapse}} td,th{{border:1px solid #000;padding:5px 7px;vertical-align:top;text-align:left}} th{{font-weight:bold}}
.stufe{{float:right;border:2px solid #000;border-radius:10px;padding:4px 12px;font-weight:bold;font-size:16pt}}
li{{margin:3px 0}}
</style></head><body>
<div class="meta">{f'<span class="stufe">{E(d["bewertung"])}</span>' if d.get("bewertung") else ""}<h1>Korrekturblatt</h1>
{E(d.get("kind",""))} · {E(d.get("aufgabe",""))} · {E(d.get("datum",""))}{f'<br><small>{E(STUFEN.get(d.get("bewertung",""),""))}</small>' if d.get("bewertung") else ""}</div>
<h2>Dein Text – korrigiert</h2><div class="box txt">{mark(d.get("korrigiert",d.get("text","")))}</div>
<h2>Das ist dir gut gelungen</h2><ul>{"".join(f"<li>{E(x)}</li>" for x in d.get("gut",[]))}</ul>
<h2>Deine Fehler und wie es richtig geht</h2><table><tr><th>Was?</th><th>Beispiel aus deinem Text</th><th>So merkst du es dir</th></tr>
{"".join(f"<tr><td>{E(f['art'])}</td><td>{E(f['beispiel'])}</td><td>{E(f['erklaerung'])}</td></tr>" for f in d.get("fehler",[]))}</table>
{f'<h2>Tipp für den nächsten Text</h2><p>{E(d["tipp"])}</p>' if d.get("tipp") else ""}
{f'<h2>Übe in der App</h2><p>Grammatik: {E(", ".join(d["grammatik"]))}</p>' if d.get("grammatik") else ""}
<h2>Verbessere diese Sätze noch einmal selbst</h2>
{"".join('<div style="border-bottom:1px solid #000;height:34px"></div>' for _ in range(4))}
</body></html>"""
out = Path(sys.argv[2])
html_path = out.with_suffix(".html"); html_path.write_text(page)
async def pdf():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(); await pg.goto(html_path.resolve().as_uri())
        await pg.pdf(path=str(out), format="A4", margin={"top":"15mm","bottom":"15mm","left":"15mm","right":"15mm"})
        await b.close()
asyncio.run(pdf()); print("gespeichert:", out)

# Belohnungsdatei: das Kind löst sie in der App unter „Texte schreiben“ ein -> Samen für die Farm.
# Nötig im JSON: "pid" (Code des Kindes, z. B. "paula") und "task" (Aufgaben-ID aus <kind>/schreiben.json).
SAMEN = {"üe": 40, "e": 30, "te": 20, "ne": 10}
def pruef(s):
    h = 5381
    for ch in s:
        h = ((h * 33) ^ ord(ch)) & 0xFFFFFFFF
    return format(h, "08x")
if d.get("pid") and d.get("task"):
    import secrets, json as _j
    n = SAMEN.get(d.get("bewertung", ""), 20)
    rid = secrets.token_hex(6)
    r = {"typ": "wortkasten-korrektur", "kind": d["pid"], "aufgabe": d["task"], "titel": d.get("aufgabe", ""),
         "bewertung": d.get("bewertung", ""), "samen": n, "id": rid,
         "pruef": pruef(f'{d["pid"]}|{d["task"]}|{n}|{rid}|wk-korrektur')}
    rp = out.with_name(f'samen-{d["pid"]}-{d["task"]}.json')
    rp.write_text(_j.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Belohnung:", rp, f"({n} Antworten fürs Farm-Konto)")
