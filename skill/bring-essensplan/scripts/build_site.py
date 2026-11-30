#!/usr/bin/env python3
"""Baut aus plan.json alle Seiten für GitHub Pages.

Aufruf:
  python3 build_site.py plan.json <repo-ordner> <woche, z. B. 2026-kw51> <pages-url> [--artefakt pfad.html]

Schreibt in <repo-ordner>:
  <woche>/index.html      Wochenplan (Vorlage assets/vorlage.html mit eingesetztem PLAN)
  <woche>/mo.html … so.html  Bring!-Importseiten je Tag (schema.org Recipe als JSON-LD)
  <woche>/einkauf.html    Wocheneinkauf ohne Vorräte als Pseudo-Rezept
  bring.html              Brückenseite: öffnet die Bring!-App (Android per Intent)
  favicon.svg, apple-touch-icon.png
  .nojekyll
  index.html              Startseite mit allen Wochen und Rezepten (über build_index.py)

Die Bring!-Links (bring_url je Tag, einkauf_bring_url) setzt das Skript selbst.
Mit --artefakt wird der Wochenplan zusätzlich an diesen Pfad geschrieben (zum Veröffentlichen als Artefakt).
"""
import html
import shutil
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
artefakt = None
if "--artefakt" in args:
    i = args.index("--artefakt"); artefakt = args[i + 1]; del args[i:i + 2]
if len(args) != 4:
    sys.exit(__doc__)
plan_path, repo, week, base = args
base = base.rstrip("/")
plan = json.load(open(plan_path, encoding="utf-8"))
P = plan["portionen"]

for d in plan["tage"]:
    d["bring_url"] = f"{base}/{week}/{d['id']}.html"
plan["einkauf_bring_url"] = f"{base}/{week}/einkauf.html"

BRIDGE_HTML = r"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<title>In Bring! öffnen</title>
<style>
body{font:17px/1.5 system-ui,sans-serif;max-width:520px;margin:0 auto;padding:32px 20px;background:#fbf8f3;color:#2b2620;text-align:center}
a.btn{display:block;margin:18px 0;padding:16px;border-radius:999px;background:#e2463b;color:#fff;font-weight:700;text-decoration:none;font-size:18px}
a.alt{display:block;margin-top:10px;color:#7a7066;font-size:15px}
p.hint{color:#7a7066;font-size:14px}
</style></head>
<body>
<h1 id="t">In Bring! übernehmen</h1>
<a class="btn" id="app" href="#">Bring!-App öffnen</a>
<p class="hint">Öffnet die Bring!-App direkt und übernimmt die Zutaten.</p>
<a class="alt" id="web" href="#">Stattdessen in Bring! Web öffnen</a>
<script>
{
  const q = new URLSearchParams(location.search);
  const src = q.get('src') || '';
  const name = q.get('name');
  if (name) document.getElementById('t').textContent = name;
  const path = 'import?type=RECIPE&src=' + encodeURIComponent(src);
  const web = 'https://web.getbring.com/import/login?type=RECIPE&src=' + encodeURIComponent(src);
  const isAndroid = /Android/i.test(navigator.userAgent);
  const isIOS = /iPhone|iPad|iPod/i.test(navigator.userAgent);
  const appHref = isAndroid
    ? 'intent://deeplink.getbring.com/' + path + '#Intent;scheme=https;package=ch.publisheria.bring;S.browser_fallback_url=' + encodeURIComponent(web) + ';end'
    : 'https://deeplink.getbring.com/' + path;
  document.getElementById('app').href = appHref;
  document.getElementById('web').href = web;
  if (!src) document.getElementById('t').textContent = 'Kein Rezept angegeben';
  else if (isAndroid || isIOS) setTimeout(() => { location.href = appHref; }, 300);
}
</script>
</body></html>
"""

KNOWN_UNITS = {"g", "kg", "ml", "l", "EL", "TL", "Bund", "Prise", "Prisen", "Msp.", "Dose", "Dosen", "Packung", "Pck."}


def fmt(n):
    if n is None:
        return ""
    if abs(n - round(n)) < 1e-9:
        return str(int(round(n)))
    return f"{n:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def line(i):
    """Zutatenzeile für Bring!: „Menge Einheit Name“; unbekannte Einheiten in Klammern hinter den Namen."""
    n = i.get("n"); u = i.get("u") or ""
    if u.lower() == "stück":
        u = ""
    if n is not None and not u:  # Stückzahlen ganzzahlig aufrunden
        n = math.ceil(n - 1e-9)
    amt = fmt(n)
    if i.get("n") is None:
        return f"{u} {i['name']}".strip() if u and u not in ("etwas", "nach Belieben") else i["name"]
    if u and u not in KNOWN_UNITS:
        return f"{amt} {i['name']} ({u})"
    return " ".join(x for x in (amt, u, i["name"]) if x)


def page(title, ingredients, steps, minutes, note):
    ld = {"@context": "https://schema.org", "@type": "Recipe", "name": title,
          "author": {"@type": "Person", "name": "Essensplan"},
          "recipeYield": f"{P} Portionen", "recipeIngredient": ingredients}
    if minutes:
        ld["totalTime"] = f"PT{int(minutes)}M"
    if steps:
        ld["recipeInstructions"] = [{"@type": "HowToStep", "text": s} for s in steps]
    body_ing = "".join(f"<li>{html.escape(x)}</li>" for x in ingredients)
    body_steps = "".join(f"<li>{html.escape(x)}</li>" for x in steps)
    return f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<link rel="icon" href="{base}/favicon.svg" type="image/svg+xml">
<title>{html.escape(title)}</title>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>
<style>body{{font:16px/1.5 system-ui,sans-serif;max-width:640px;margin:24px auto;padding:0 16px}}</style></head>
<body><h1>{html.escape(title)}</h1><p>{P} Portionen{(' · ' + html.escape(note)) if note else ''}</p>
<h2>Zutaten</h2><ul>{body_ing}</ul>{('<h2>Zubereitung</h2><ol>' + body_steps + '</ol>') if steps else ''}</body></html>"""


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


out_dir = os.path.join(repo, week)
for d in plan["tage"]:
    write(os.path.join(out_dir, f"{d['id']}.html"),
          page(f"{d['gericht']} ({d['tag']} {d['datum']})", [line(i) for i in d["zutaten"]],
               d["schritte"], d.get("minuten"), None))

shop = [line(a) for g in plan["einkauf"] if not g.get("vorrat") for a in g["artikel"]]
write(os.path.join(out_dir, "einkauf.html"),
      page(f"Wocheneinkauf {plan['titel'].replace('Essensplan ', '')}", shop, [], None,
           "komplette Einkaufsliste der Woche"))

# Wochenplan aus der Vorlage
tpl = open(os.path.join(HERE, "..", "assets", "vorlage.html"), encoding="utf-8").read()
week_html = (tpl.replace("__PAGES_URL__", base)
                .replace("__PLAN_JSON__", json.dumps(plan, ensure_ascii=False).replace("</", "<\\/")))
write(os.path.join(out_dir, "index.html"), week_html)
if artefakt:
    write(os.path.abspath(artefakt), week_html)

write(os.path.join(repo, "bring.html"), BRIDGE_HTML)
write(os.path.join(repo, ".nojekyll"), "")
for f in ("favicon.svg", "apple-touch-icon.png"):
    shutil.copyfile(os.path.join(HERE, "..", "assets", f), os.path.join(repo, f))

# Startseite neu erzeugen
subprocess.run([sys.executable, os.path.join(HERE, "build_index.py"), repo], check=True)

print(json.dumps({"woche": f"{base}/{week}/", "startseite": f"{base}/",
                  "tage": {d["id"]: d["bring_url"] for d in plan["tage"]},
                  "einkauf": plan["einkauf_bring_url"], "artefakt": artefakt}, ensure_ascii=False, indent=1))
