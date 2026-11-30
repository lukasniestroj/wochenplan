---
name: bring-essensplan
description: Erstellt Rezepte oder einen Wochen-Essensplan als HTML-Seite mit Wochenübersicht, Kurzrezepten und Einkaufslisten mit „In Bring! übernehmen“-Buttons und veröffentlicht ihn auf GitHub Pages.
---

# Bring!-Essensplan

## Einstellungen (vor dem Hochladen anpassen)

```
GITHUB_REPO:  dein-github-name/essensplan
PAGES_URL:    https://dein-github-name.github.io/essensplan
GIT_AUTOR:    Dein Name <dein-github-name@users.noreply.github.com>
```

Stehen in der Anfrage bzw. im Prompt der geplanten Aufgabe andere Werte, gelten diese.

Standard-Vorgaben, falls Anfrage/Prompt nichts sagen: Mittagessen, Montag bis Sonntag, 2 Portionen, höchstens 30 Minuten, saisonal und günstig, keine Ernährungsvorgaben.

## Ergebnis

1. **Wochenplan-Seite** `PAGES_URL/JJJJ-kwNN/`: Wochenübersicht (Tag, Datum, Gericht, Zeit), Kurzrezepte mit Zutaten, Schritten und Link zur Online-Vorlage, Einkaufsliste mit Button „Ganze Woche in Bring!“, einem Bring!-Button pro Tag und einer abhakbaren, kopierbaren Liste.
2. **Startseite** `PAGES_URL/`: aktuelle Woche, alle Rezepte mit Suche, alle Wochenpläne.
3. Die Wochenplan-Seite zusätzlich als **Artefakt** in Claude (Titel „Essensplan KW NN“).

Funktioniert auch für einzelne Rezepte (dann nur ein Eintrag in `tage`). Sprache: Deutsch.

## Wie der Bring!-Import funktioniert

- Bring! lädt eine **öffentliche URL** und liest das schema.org-Recipe-Markup (JSON-LD): `recipeIngredient` → Artikel + Menge.
- Parser: `https://api.getbring.com/rest/bringrecipes/parser?url=<URL>&baseQuantity=<B>&requestedQuantity=<R>`. Bring! multipliziert alle Mengen mit R/B.
- Fremdrezepte (Chefkoch, lecker.de …) würden das **Original** importieren, nicht unsere Anpassungen. Darum erzeugt das Skript **eigene Importseiten** je Tag plus eine Wocheneinkaufsseite. `recipeYield` = `portionen`, die Buttons nutzen `baseQuantity = portionen`, bei unveränderten Portionen wird also nichts umgerechnet.
- **App öffnen:** Die offiziellen Bring!-Deeplinks landen auf Android im Play Store oder im Browser. Zuverlässig ist die **Brückenseite** `PAGES_URL/bring.html`: Auf Android öffnet sie die App per `intent://…;package=ch.publisheria.bring`, auf iOS `deeplink.getbring.com`, am Computer Bring! Web. Das Skript legt sie an, die Seiten verlinken darauf.
- Das Bring!-Widget-Script (`platform.getbring.com/widgets/import.js`) **nicht** verwenden: Externe Scripts sind in Artefakten blockiert.

## Ablauf

1. **Vorgaben klären** aus Anfrage/Prompt, sonst Standard-Vorgaben oben: Zeitraum mit Daten, ISO-Kalenderwoche, Mahlzeit, Personen, Zeitlimit, Saison, Budget, Ernährung. Läuft die Aufgabe unbeaufsichtigt (geplante Aufgabe): nicht nachfragen, sinnvoll entscheiden.
   - Portionen: Kinder ≈ ½ Erwachsenen-Portion (2 Erwachsene + 2 kleine Kinder ⇒ 3 Portionen).
2. **Repo holen**: `add_repo` (owner/repo aus `GITHUB_REPO`, access `push`), dann `git clone --depth 1 https://github.com/GITHUB_REPO /home/claude/essensplan-repo`. Existiert der Wochenordner der Zielwoche schon und wurde kein Neuplanen verlangt: nichts überschreiben, das in der Antwort sagen.
3. **Gerichte wählen**: Abwechslung (Gemüse, Nudeln/Reis/Kartoffeln, Fleisch, Fisch, vegetarisch), Zutaten über die Woche mehrfach nutzen, Reste verwerten, saisonal. Gerichte aus den letzten Wochenordnern im Repo möglichst nicht wiederholen.
4. **Vorlage je Gericht suchen** (WebSearch → WebFetch): echtes Einzelrezept (keine Sammelseite) auf chefkoch.de, lecker.de, rewe.de/rezepte, eatsmarter.de, essen-und-trinken.de, kitchenstories.com/de o. ä. Nur tatsächlich abgerufene URLs verwenden, nie erfinden. Passt kein Rezept zum Zeitlimit: Gericht tauschen oder vereinfachen (und das im `tipp` sagen).
5. **Kurzrezept schreiben**: Zutaten für `portionen`, angepasst; Beilagen und Ersatzzutaten direkt in die Zutatenliste. 3–6 Schritte **in eigenen Worten**, nicht den Quelltext abschreiben. Einfache Artikelnamen („Zwiebeln“, „Schlagsahne“, „Hackfleisch gemischt“), Gewürze einzeln, keine Zusätze wie „(1 kleine)“ im Namen. Einheiten, die Bring! kennt: g, kg, ml, l, EL, TL, Bund, Prise, Dose, Packung; andere (z. B. „Glas“) setzt das Skript in Klammern hinter den Namen. Optional `tipp` (Reste, kindgerechte Variante).
6. **Einkaufsliste** zusammenführen: gleiche Zutaten addieren; Gruppen: Obst & Gemüse · Kühlregal · Fleisch & Fisch · Brot & Backwaren · Trockenwaren & Konserven · Tiefkühl · Sonstiges. Grundvorräte (Salz, Pfeffer, Öl, Mehl, Zucker, Brühe, Gewürze) in „Vermutlich vorrätig“ mit `"vorrat": true`. `fuer` = Tageskürzel („Mo, Mi“).
7. **plan.json schreiben** (Format unten) und das Skript aus diesem Skill-Ordner ausführen:
   ```
   python3 <skill-ordner>/scripts/build_site.py plan.json /home/claude/essensplan-repo JJJJ-kwNN PAGES_URL --artefakt /home/claude/essensplan-kwNN.html
   ```
   Es setzt die Bring!-Links, schreibt Wochenordner, `bring.html`, `.nojekyll` und die Startseite `index.html`.
8. **Prüfen**: Mengen der Einkaufsliste gegen die Rezepte gegenrechnen. Falls Playwright verfügbar: Seite laden, keine JS-Fehler, alle Tage da, Bring!-Links zeigen auf `PAGES_URL/bring.html?src=…`.
9. **Veröffentlichen**:
   - Nur den Wochenordner, `index.html`, `.nojekyll` und `bring.html` ändern, nichts löschen.
   - Commit mit `GIT_AUTOR`, Nachricht „Essensplan KW NN“, direkt auf `main`: `git -C <repo> -c push.negotiate=true push origin main`.
   - Prüfen: `git ls-remote origin main` zeigt den neuen Commit. Abgelehnt, weil `main` weiter ist: `git fetch --depth=50 origin main`, auf `origin/main` rebasen, Skript erneut ausführen (Startseite), committen, pushen.
   - Die Datei aus `--artefakt` als Artefakt „Essensplan KW NN“ veröffentlichen.
   - Schlägt der Push endgültig fehl: Artefakt trotzdem veröffentlichen und deutlich sagen, dass die Bring!-Buttons diese Woche nicht funktionieren und warum.
10. **Antwort**: kurz, die Woche in einem Satz.

**Datenschutz:** Die Seiten sind öffentlich (GitHub Pages). Keine Namen, Alter oder sonstigen persönlichen Angaben auf die Seiten schreiben, auch nicht in Untertitel, Tipps oder Fußzeile.

## Datenformat (`plan.json`)

```json
{
  "titel": "Essensplan KW 51",
  "untertitel": "Mittagessen · Mo 14.12. – So 20.12.2026",
  "portionen": 3,
  "fusszeile": "Kurzrezepte frei zusammengefasst nach den verlinkten Vorlagen.",
  "tage": [
    {
      "id": "mo", "tag": "Montag", "datum": "14.12.",
      "gericht": "Kürbissuppe mit Baguette", "minuten": 30,
      "quelle_name": "LECKER", "quelle_url": "https://www.lecker.de/…",
      "zutaten": [
        {"n": 600, "u": "g", "name": "Hokkaido-Kürbis"},
        {"n": 1, "u": "", "name": "Zwiebel"},
        {"n": 1, "u": "Glas", "name": "Apfelmus"},
        {"n": null, "u": "", "name": "Salz"}
      ],
      "schritte": ["…"],
      "tipp": "Optional."
    }
  ],
  "einkauf": [
    {"abteilung": "Obst & Gemüse", "artikel": [{"name": "Hokkaido-Kürbis", "n": 600, "u": "g", "fuer": "Mo"}]},
    {"abteilung": "Vermutlich vorrätig", "vorrat": true, "artikel": [{"name": "Salz", "n": null, "u": ""}]}
  ]
}
```

- `id`: mo, di, mi, do, fr, sa, so (Dateiname der Importseite).
- `n` = Menge für `portionen` (`null` bei „etwas“/„nach Geschmack“), `u` = Einheit (leer bei Stückzahlen).
- `bring_url` und `einkauf_bring_url` **nicht** selbst setzen, das macht das Skript.
- Ändert man oben auf der Wochenseite die Portionen, skalieren Mengen und Bring!-Buttons mit.
