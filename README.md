# Essensplan mit Bring!-Einkaufsliste

Claude plant jede Woche automatisch die Mahlzeiten: sieben Gerichte mit Kurzrezepten, eine fertige Einkaufsliste und Buttons, die alles mit einem Tipp in die **Bring!**-App übernehmen. Die Pläne landen als Webseite auf GitHub Pages. Man braucht also kein Claude-Konto, um sie zu nutzen, und kann den Link mit der ganzen Familie teilen.

**Beispiel:** https://lukasniestroj.github.io/wochenplan/

Was du bekommst:

- **Startseite** mit der aktuellen Woche (heute hervorgehoben), allen bisherigen Rezepten mit Suche und dem Archiv aller Wochen
- **Wochenseite** je Kalenderwoche: Übersicht, Kurzrezepte mit Link zur Original-Vorlage, Einkaufsliste nach Abteilungen zum Abhaken; die Portionen lassen sich oben anpassen
- **Bring!-Buttons**: „Ganze Woche in Bring!“ oder einzelne Tage; auf Android öffnet sich direkt die App
- Jeden Sonntag automatisch der Plan für die nächste Woche, mit Push-Nachricht, wenn er fertig ist

---

## So funktioniert es

```
Geplante Aufgabe in Claude (z. B. sonntags 17:30)
        │  führt den Skill „bring-essensplan“ aus
        ▼
Claude sucht Rezepte, schreibt Kurzrezepte + Einkaufsliste (plan.json)
        │  scripts/build_site.py
        ▼
Wochenordner 2026-kwNN/ + Startseite ──push──▶ dein GitHub-Repo ──▶ GitHub Pages
                                                                       │
                                     Bring!-App liest die Rezeptseiten ◀┘
```

Bring! kann Rezepte von jeder öffentlichen Webseite mit schema.org-Rezept-Markup importieren. Der Skill erzeugt deshalb für jeden Tag eine kleine eigene Rezeptseite mit genau den angepassten Mengen, plus eine Seite für den Wocheneinkauf. GitHub Pages macht sie öffentlich erreichbar.

---

## Einrichten (ca. 15 Minuten)

### Was du brauchst

- Ein **Claude-Konto**, in dem Skills, geplante Aufgaben und der GitHub-Zugriff verfügbar sind
- Ein kostenloses **GitHub-Konto**
- Die **Bring!**-App auf dem Handy (Android oder iOS)

### 1. GitHub-Repo anlegen

1. Auf GitHub ein **neues, öffentliches Repository** anlegen, z. B. `essensplan`. GitHub Pages ist im kostenlosen Plan nur für öffentliche Repos verfügbar.
2. Beim Anlegen „Add a README file“ ankreuzen, damit es den Branch `main` gibt.
3. Im Repo unter **Settings → Pages** bei „Build and deployment“ die Quelle **Deploy from a branch** wählen, Branch **main**, Ordner **/ (root)**, speichern.

Deine Seite liegt dann unter `https://DEIN-NAME.github.io/essensplan/`. Sie ist erst nach dem ersten Plan befüllt.

> Du brauchst nichts aus diesem Repo zu kopieren: Der Skill bringt alles mit und legt die Dateien beim ersten Lauf selbst an.

### 2. Claude Zugriff auf das Repo geben

Claude muss in dein Repo pushen dürfen. Verbinde dazu in Claude dein GitHub-Konto bzw. installiere die Claude-GitHub-App und gib ihr Zugriff auf das neue Repo. Am einfachsten: Starte einen Chat und schreib „Hänge mein Repo DEIN-NAME/essensplan an“. Fehlt der Zugriff noch, sagt Claude dir, was zu tun ist.

### 3. Skill installieren

1. Lade **[`skill/bring-essensplan.zip`](skill/bring-essensplan.zip)** aus diesem Repo herunter.
2. Lade die ZIP in Claude bei den **Skills** in den Einstellungen hoch.

Du musst im Skill nichts ändern: Repo, Seiten-URL und Git-Autor gibst du im Prompt der geplanten Aufgabe an (Schritt 5). Wer mag, trägt sie stattdessen oben in `SKILL.md` unter „Einstellungen“ ein und lädt den Ordner selbst als ZIP hoch.

### 4. Testlauf im Chat

Starte einen neuen Chat und schreib z. B.:

```
/bring-essensplan Essensplan für nächste Woche, nur Abendessen, 2 Personen, vegetarisch.
Repo: DEIN-NAME/essensplan, Pages-URL: https://DEIN-NAME.github.io/essensplan,
Git-Autor: Dein Name <DEIN-NAME@users.noreply.github.com>
```

Claude sucht Rezepte, baut die Seiten, pusht sie ins Repo und zeigt dir den Plan als Artefakt. Nach ein bis zwei Minuten ist er auch unter deiner Pages-URL erreichbar. Teste dort einen Bring!-Button auf dem Handy.

### 5. Wöchentliche Aufgabe anlegen

Bitte Claude im Chat: „Lege eine geplante Aufgabe ‚Wöchentlicher Essensplan‘ an, jeden Sonntag um 17:30, mit folgendem Prompt:“ und füge die Vorlage unten ein. Passe vorher die markierten Stellen an.

```
Erstelle den Essensplan für die kommende Woche (Montag bis Sonntag) mit dem Skill
„bring-essensplan“: Rufe ihn mit dem Skill-Tool auf und folge seiner Anleitung vollständig.
Die Aufgabe läuft unbeaufsichtigt: nicht nachfragen, sinnvoll entscheiden.
Sprache: Deutsch. Zeitzone: Europe/Berlin.

Einstellungen:
- GITHUB_REPO: DEIN-NAME/essensplan
- PAGES_URL: https://DEIN-NAME.github.io/essensplan
- GIT_AUTOR: Dein Name <DEIN-NAME@users.noreply.github.com>

Vorgaben für den Plan:                                    ← anpassen
- Nur Mittagessen: 7 Gerichte, eins pro Tag, jeweils mit Datum.
- Haushalt: 2 Erwachsene, 2 kleine Kinder → 3 Portionen.
- Kindgerecht und mild, höchstens ca. 30 Minuten pro Gericht.
- Saisonal und günstig, Zutaten mehrfach nutzen und Reste verwerten.
- Abwechslung: Gemüse, Nudeln/Reis/Kartoffeln, Fleisch, Fisch, vegetarisch.
- Ernährung: keine besonderen Vorgaben.                   ← z. B. vegetarisch, ohne Schwein, laktosefrei

Das Ergebnis muss im Repo landen: auf main pushen und mit git ls-remote prüfen.
Existiert der Wochenordner schon, nichts überschreiben.
Die Seiten sind öffentlich: keine Namen oder Alter auf die Seiten schreiben.
Danach die Seite zusätzlich als Artefakt „Essensplan KW NN“ veröffentlichen.
Abschlussmeldung: die Woche in einem Satz; falls der Push fehlschlägt, deutlich sagen warum.
Sende keine Nachrichten und ändere sonst nichts.
```

Tipp: Lege die Aufgabe nicht genau auf eine volle Stunde, dann startet sie zuverlässiger.

---

## Bring! nutzen

| Gerät | Was passiert beim Tipp auf „In Bring!“ |
|---|---|
| Android | Die Bring!-App öffnet sich direkt und zeigt die Zutaten zum Übernehmen. |
| iPhone/iPad | Öffnet Bring! über den Bring!-Link; sonst die Seite „Bring! Web“. |
| Computer | Öffnet Bring! Web im Browser (dort anmelden). |

- **Ganze Woche in Bring!** übernimmt die komplette Einkaufsliste ohne „Vermutlich vorrätig“ (Salz, Öl, Gewürze …).
- Werden oben auf der Wochenseite die **Portionen** geändert, rechnen auch die Bring!-Buttons um.
- Die offiziellen Bring!-Links landen auf Android oft im Play Store. Darum gehen alle Buttons über die kleine Brückenseite `bring.html` im Repo, die die App gezielt öffnet.

---

## Was liegt im Repo?

```
index.html                 Startseite (wird bei jedem Plan neu erzeugt)
bring.html                 Brückenseite, die die Bring!-App öffnet
.nojekyll                  GitHub Pages soll die Dateien unverändert ausliefern
favicon.svg                Symbol im Browser-Tab
apple-touch-icon.png       Symbol, wenn die Seite auf dem iPhone-Homescreen liegt
robots.txt                 Bitte an Suchmaschinen, nichts aufzunehmen (siehe Datenschutz)
2026-kw49/
  index.html               Wochenplan
  mo.html … so.html        Bring!-Importseiten je Tag
  einkauf.html             Bring!-Importseite für den Wocheneinkauf
skill/bring-essensplan/    der Skill (zum Weitergeben)
  SKILL.md                 Anleitung für Claude
  scripts/build_site.py    baut Wochenordner, Brückenseite und Startseite aus plan.json
  scripts/build_index.py   baut die Startseite aus allen Wochenordnern
  assets/vorlage.html      Vorlage der Wochenseite
  assets/favicon.svg, assets/apple-touch-icon.png   Symbole (werden ins Repo kopiert)
skill/bring-essensplan.zip derselbe Skill als ZIP zum Hochladen
tools/build_index.py       Startseite von Hand neu erzeugen: python3 tools/build_index.py
```

Die Skripte brauchen nur Python 3, keine Zusatzpakete. Du kannst sie auch selbst ausführen:

```bash
python3 skill/bring-essensplan/scripts/build_site.py plan.json . 2026-kw51 https://DEIN-NAME.github.io/essensplan
```

---

## Datenschutz

- Repo und Seiten sind **öffentlich**. Jeder mit dem Link kann die Pläne sehen. Die Seiten sind mit `noindex` markiert, damit Suchmaschinen sie nicht aufnehmen sollen. Eine Garantie ist das nicht.
- Die `robots.txt` in diesem Repo wirkt nur unter einer eigenen Domain: Suchmaschinen lesen sie ausschließlich im Stamm einer Domain, bei `NAME.github.io/REPO/` also nicht. Der Skill legt deshalb keine an. Wer eine eigene Domain nutzt, kann sie aus diesem Repo übernehmen.
- Schreib keine Namen, Alter oder anderen persönlichen Angaben in die Pläne. Die Vorgaben im Prompt der geplanten Aufgabe sind privat und landen nicht auf der Seite.

## Wenn etwas nicht klappt

- **Seite zeigt 404:** GitHub Pages ist nicht aktiviert (Schritt 1.3), oder der erste Plan wurde noch nicht gepusht. Nach einem Push dauert es ein bis zwei Minuten.
- **„Push fehlgeschlagen“ in der Abschlussmeldung:** Claude hat keinen Schreibzugriff auf das Repo (Schritt 2), oder das Repo heißt anders als im Prompt angegeben.
- **Bring! übernimmt merkwürdige Mengen:** Bring! braucht einfache Einheiten (g, ml, EL, Stück …). Gib Claude Bescheid, welche Zutat falsch ankam; die Importseite lässt sich neu bauen.
- **Bring!-Button öffnet den Play Store:** Die Seite wurde vermutlich in einer App-internen Ansicht geöffnet. Öffne den Link in Chrome.
- **Ein Gericht passt nicht:** Sag Claude im Chat z. B. „Tausch den Mittwoch in KW 51 gegen etwas mit Fisch“. Es baut den Wochenordner neu und pusht ihn.

Die Rezepte sind frei nach den jeweils verlinkten Vorlagen zusammengefasst und angepasst.
