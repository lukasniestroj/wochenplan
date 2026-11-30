#!/usr/bin/env python3
"""Erzeugt die Startseite index.html im Repo-Stamm aus allen Wochenordnern (JJJJ-kwNN).

Liest aus jedem JJJJ-kwNN/index.html den Datenblock `const PLAN = …;` und baut daraus
eine Übersicht: aktuelle (und ggf. nächste) Woche, alle Rezepte mit Suche, alle Wochenpläne.

Aufruf:  python3 build_index.py <repo-ordner>
(build_site.py ruft das automatisch auf.)
"""
import datetime as dt
import json
import os
import re
import sys

if len(sys.argv) < 2:
    sys.exit("Aufruf: python3 build_index.py <repo-ordner>")
REPO = sys.argv[1]
WEEK_RE = re.compile(r"^(\d{4})-kw(\d{2})$")
PLAN_RE = re.compile(r"^const PLAN = (.*);\s*$", re.M)


def load_week(slug):
    m = WEEK_RE.match(slug)
    path = os.path.join(REPO, slug, "index.html")
    if not m or not os.path.isfile(path):
        return None
    hit = PLAN_RE.search(open(path, encoding="utf-8").read())
    if not hit:
        print(f"Warnung: kein PLAN in {path}", file=sys.stderr)
        return None
    plan = json.loads(hit.group(1))
    year, kw = int(m.group(1)), int(m.group(2))
    mon = dt.date.fromisocalendar(year, kw, 1)
    return {
        "slug": slug, "kw": kw, "jahr": year,
        "von": mon.isoformat(), "bis": (mon + dt.timedelta(days=6)).isoformat(),
        "portionen": plan.get("portionen", 3),
        "einkauf_bring_url": plan.get("einkauf_bring_url"),
        "tage": [{k: d.get(k) for k in ("id", "tag", "datum", "gericht", "minuten",
                                        "quelle_name", "quelle_url", "bring_url")}
                 for d in plan.get("tage", [])],
    }


weeks = [w for w in (load_week(s) for s in sorted(os.listdir(REPO), reverse=True)) if w]
data = json.dumps(weeks, ensure_ascii=False).replace("</", "<\\/")

HTML = r"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<title>Essensplan</title>
<style>
  /* Gleiche Farbwelt wie die Wochenseiten: warmes Papier, Ziegelrot, Bring!-Rot */
  :root{--bg:#fbf8f3;--card:#fff;--ink:#2b2620;--muted:#7a7066;--line:#ece4d8;--accent:#c4552d;--soft:#f4ede3;--bring:#e2463b;--today:#fff1e8}
  *{box-sizing:border-box;min-width:0}
  body{margin:0;font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--ink);overflow-x:clip}
  main{max-width:900px;margin:0 auto;padding:28px 16px 64px}
  h1{font-size:clamp(1.8rem,5vw,2.4rem);line-height:1.1;margin:0 0 6px}
  h2{font-size:1.25rem;margin:44px 0 12px;padding-bottom:6px;border-bottom:2px solid var(--line)}
  h3{margin:0;font-size:1.15rem}
  a{color:inherit}
  .sub{color:var(--muted);margin:0 0 22px}
  .hint{color:var(--muted);font-size:.85rem}
  .card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px}
  .week-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:8px 16px;margin-bottom:10px}
  .label{color:var(--accent);font-weight:700;font-size:.8rem;text-transform:uppercase;letter-spacing:.05em}
  .days{list-style:none;margin:0;padding:0}
  .days li{border-top:1px solid var(--line)}
  .days li:first-child{border-top:0}
  .days a{display:grid;grid-template-columns:4.6em 1fr auto;gap:10px;align-items:baseline;padding:10px 6px;text-decoration:none;border-radius:8px}
  .days a:hover{background:var(--soft)}
  .days .d{font-weight:700}.days .d small{display:block;font-weight:400;color:var(--muted);font-size:.8rem}
  .days .t{color:var(--muted);font-size:.85rem;white-space:nowrap}
  .days li.today a{background:var(--today)}
  .days li.today .d::after{content:"heute";display:block;color:var(--accent);font-size:.75rem;font-weight:700}
  .actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}
  .btn{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:10px 16px;border-radius:999px;font-weight:700;text-decoration:none;background:var(--ink);color:#fff}
  .btn.bring{background:var(--bring)}
  .btn.ghost{background:transparent;color:var(--ink);border:1px solid var(--line)}
  .btn svg{width:18px;height:18px}
  .next{margin-top:14px}
  .next summary{cursor:pointer;font-weight:700;padding:6px 0}
  .search{display:flex;gap:10px;align-items:center;margin-bottom:14px}
  .search input{flex:1;font:inherit;font-size:16px;padding:10px 14px;border:1px solid var(--line);border-radius:999px;background:var(--card);color:var(--ink)}
  .search input:focus-visible,.btn:focus-visible,.days a:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}
  .rec{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;display:flex;flex-direction:column;gap:6px}
  .rec h3{font-size:1.02rem;line-height:1.3}
  .rec h3 a{text-decoration:none}
  .rec h3 a:hover{text-decoration:underline}
  .rec .meta{color:var(--muted);font-size:.85rem}
  .rec .links{display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:auto;padding-top:6px;font-size:.9rem}
  .rec .links a{font-weight:600}
  .rec .links a.b{color:var(--bring)}
  .empty{color:var(--muted);padding:12px 0}
  .weeks{list-style:none;margin:0;padding:0}
  .weeks li{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin-bottom:10px}
  .weeks .wt{display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 12px;align-items:baseline}
  .weeks .wt a{font-weight:700;text-decoration:none;border-bottom:1px dashed var(--accent)}
  .weeks .dishes{color:var(--muted);font-size:.9rem;margin-top:4px}
  footer{margin-top:44px;color:var(--muted);font-size:.85rem}
  @media(max-width:520px){.days a{grid-template-columns:3.6em 1fr}.days .t{grid-column:2}}
  @media print{.actions,.search{display:none}}
</style>
</head>
<body>
<main>
  <h1>Essensplan</h1>
  <p class="sub">Mittagessen für jede Woche – Kurzrezepte und Einkaufslisten für Bring!</p>

  <section id="current"></section>

  <h2 id="rezepte">Alle Rezepte</h2>
  <div class="search">
    <input id="q" type="search" placeholder="Rezept suchen, z. B. Kürbis, Reis, Fisch …" aria-label="Rezepte durchsuchen" autocomplete="off">
  </div>
  <p class="hint" id="count"></p>
  <div class="grid" id="recipes"></div>

  <h2 id="plaene">Alle Wochenpläne</h2>
  <ul class="weeks" id="weeks"></ul>

  <footer>Kurzrezepte frei zusammengefasst nach den jeweils verlinkten Vorlagen. Bring!-Buttons übernehmen die Zutaten in die Einkaufsliste.</footer>
</main>

<script>
/* ===== DATEN: wird von tools/build_index.py erzeugt ===== */
const WEEKS = __WEEKS_JSON__;
/* ===== ENDE DATEN ===== */
{
const BRIDGE = 'bring.html';  // relativ: Startseite liegt im selben Ordner wie die Brückenseite
const ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 6h15l-1.5 9h-12z"/><path d="M6 6 5 3H2"/><circle cx="9" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/></svg>';
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmtDate = iso => { const [y,m,d] = iso.split('-'); return `${d}.${m}.`; };
const range = w => `${fmtDate(w.von)} – ${fmtDate(w.bis)}${w.bis.slice(0,4)}`;

function bringHref(url, portions, name){
  if (!url) return '';
  const parser = 'https://api.getbring.com/rest/bringrecipes/parser?url=' + encodeURIComponent(url)
    + '&baseQuantity=' + portions + '&requestedQuantity=' + portions;
  return BRIDGE + '?src=' + encodeURIComponent(btoa(parser)) + (name ? '&name=' + encodeURIComponent(name) : '');
}

// Heute (lokal) als JJJJ-MM-TT
const now = new Date();
const today = [now.getFullYear(), String(now.getMonth()+1).padStart(2,'0'), String(now.getDate()).padStart(2,'0')].join('-');
const dayIso = (w, i) => { const d = new Date(w.von + 'T12:00:00'); d.setDate(d.getDate() + i);
  return [d.getFullYear(), String(d.getMonth()+1).padStart(2,'0'), String(d.getDate()).padStart(2,'0')].join('-'); };

const sorted = [...WEEKS].sort((a, b) => b.von.localeCompare(a.von));
const thisWeek = sorted.find(w => w.von <= today && today <= w.bis);
const upcoming = sorted.filter(w => w.von > today).sort((a, b) => a.von.localeCompare(b.von));
const main = thisWeek || upcoming[0] || sorted[0];
const nextWeek = thisWeek ? upcoming[0] : upcoming[1];

function weekCard(w, label){
  return `<div class="card">
    <div class="week-head">
      <div><div class="label">${esc(label)}</div><h3>KW ${w.kw} · ${esc(range(w))}</h3></div>
      <span class="hint">${w.portionen} Portionen</span>
    </div>
    <ul class="days">${w.tage.map((d, i) => `<li class="${dayIso(w, i) === today ? 'today' : ''}">
      <a href="${esc(w.slug)}/#r-${esc(d.id)}"><span class="d">${esc((d.tag||'').slice(0,2))}<small>${esc(d.datum)}</small></span>
      <span>${esc(d.gericht)}</span><span class="t">${esc(d.minuten)} Min.</span></a></li>`).join('')}</ul>
    <div class="actions">
      <a class="btn" href="${esc(w.slug)}/">Wochenplan öffnen</a>
      ${w.einkauf_bring_url ? `<a class="btn bring" href="${bringHref(w.einkauf_bring_url, w.portionen, 'Wocheneinkauf KW ' + w.kw)}" target="_blank" rel="noopener">${ICON} Wocheneinkauf in Bring!</a>` : ''}
    </div>
  </div>`;
}

if (main) {
  const label = main === thisWeek ? 'Diese Woche' : (main.von > today ? 'Nächste Woche' : 'Letzter Plan');
  let html = weekCard(main, label);
  if (nextWeek) html += `<details class="next"><summary>Nächste Woche: KW ${nextWeek.kw} · ${esc(range(nextWeek))}</summary>${weekCard(nextWeek, 'Nächste Woche')}</details>`;
  $('#current').innerHTML = html;
} else {
  $('#current').innerHTML = '<p class="empty">Noch kein Wochenplan veröffentlicht.</p>';
}

// Rezepte: gleiche Gerichte zusammenfassen, neuestes Vorkommen verlinken
const byName = new Map();
for (const w of sorted) for (const d of w.tage) {
  const key = (d.gericht || '').trim().toLowerCase();
  if (!byName.has(key)) byName.set(key, { d, w, mal: [] });
  byName.get(key).mal.push(`KW ${w.kw} ${(d.tag||'').slice(0,2)}`);
}
const recipes = [...byName.values()];

function renderRecipes(){
  const q = $('#q').value.trim().toLowerCase();
  const list = q ? recipes.filter(r => (r.d.gericht + ' ' + (r.d.quelle_name||'')).toLowerCase().includes(q)) : recipes;
  $('#count').textContent = q ? `${list.length} von ${recipes.length} Rezepten` : `${recipes.length} Rezepte`;
  $('#recipes').innerHTML = list.length ? list.map(({d, w, mal}) => `<article class="rec">
      <h3><a href="${esc(w.slug)}/#r-${esc(d.id)}">${esc(d.gericht)}</a></h3>
      <div class="meta">${esc(d.minuten)} Min. · ${esc(mal.join(', '))}</div>
      <div class="links">
        <a href="${esc(w.slug)}/#r-${esc(d.id)}">Rezept</a>
        ${d.bring_url ? `<a class="b" href="${bringHref(d.bring_url, w.portionen, d.gericht)}" target="_blank" rel="noopener">In Bring!</a>` : ''}
        ${d.quelle_url ? `<a href="${esc(d.quelle_url)}" target="_blank" rel="noopener">Vorlage: ${esc(d.quelle_name)}</a>` : ''}
      </div></article>`).join('') : '<p class="empty">Kein Rezept gefunden.</p>';
}
$('#q').addEventListener('input', renderRecipes);
renderRecipes();

$('#weeks').innerHTML = sorted.map(w => `<li>
  <div class="wt"><a href="${esc(w.slug)}/">KW ${w.kw} / ${w.jahr}</a><span class="hint">${esc(range(w))}</span></div>
  <div class="dishes">${w.tage.map(d => esc(d.gericht)).join(' · ')}</div></li>`).join('');
}
</script>
</body>
</html>
"""

open(os.path.join(REPO, "index.html"), "w", encoding="utf-8").write(HTML.replace("__WEEKS_JSON__", data))
print(f"index.html geschrieben: {len(weeks)} Woche(n), {sum(len(w['tage']) for w in weeks)} Gerichte")
