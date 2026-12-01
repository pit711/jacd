<!-- Deutsche Fassung von SKILL.md. Maßgeblich für Claude Code ist SKILL.md. -->

# JACD: Just Another Claude Deslopper

Texte sagen, was da ist. Kurz. Ohne Slogan, ohne Erklär-Überschrift, ohne Wiederholung.

## Raus damit

| Muster | Beispiele |
|---|---|
| Slogan-Überschrift, oft zwei Kurzsätze | „Ein Board. Mehr nicht.“ · „Built for the road.“ · „Three steps. Then drive.“ |
| Frage- oder Erklär-Überschrift | „How it works“ · „What you need“ · „Why this matters“ · „So funktioniert’s“ · „Was es kann“ |
| Stimmung und Aufforderung | „Fahr mit Blick nach vorn.“ · „… und sieh zu, wie …“ · „Wirklich.“ · „Honest part first:“ |
| Leere Verstärker | nahtlos, mühelos, einfach, smart, revolutionär, seamless, effortless, powerful, next level |
| Zitat- und Sprechblasenzeilen | „Gefahr voraus!“ unter einer Karte, die das schon sagt |
| Doppeltes | Vorzeile = Überschrift · Einleitung wiederholt die Überschrift · derselbe Block zweimal |
| Füllabsatz | Text unter einer Überschrift, wenn Liste, Karten oder Bild schon alles sagen |
| App-Floskeln | „Oops!“ · „Los geht’s!“ · „Willkommen bei …“ · „Entdecke …“ · „Bug fixes and performance improvements“ |

## Rein damit

- **Überschrift** = Begriff für den Inhalt, höchstens vier Wörter: Einrichtung, Empfänger, Funktionen, Preise, Download, FAQ.
- **Produktzeile** technisch: „V2X-/ITS-G5-Empfänger fürs Smartphone“.
- **Satz** = eine Aussage mit Fakt: Version, Preis, Zahl, Land, Voraussetzung.
- **Schritt** = Tätigkeit in ein bis zwei Wörtern: Installieren, Verbinden, Losfahren.
- **Knopf** = Verb + Sache, höchstens drei Wörter: „Firmware flashen“, „Bericht teilen“. Nie „Los geht’s“, „Mehr erfahren“.
- **Fehlermeldung** = was passiert ist + was zu tun ist: „Keine Verbindung zum Empfänger. Bluetooth einschalten.“
- **Leerzustand** = was hier erscheint und wodurch: „Noch keine Aufnahmen. Aufnahme startet mit ●.“
- **Berechtigungstext** = wofür genau: „Standort: zeigt deine Position auf der Karte.“
- **Store-Eintrag**: erster Satz sagt, was die App tut und was man dafür braucht. Danach Funktionen als Liste, je Punkt ein Fakt.
- **Release Notes**: je Zeile eine Änderung, die der Nutzer bemerkt. Nichts Bemerkbares → „Fehler behoben: <welcher>“.
- Im Zweifel streichen statt umformulieren. Nicht durch andere Floskeln ersetzen („Überblick“, „Auf einen Blick“).

## Wo die Texte liegen

| Ziel | Dateien |
|---|---|
| Website | `*.html`, Vorlagen, `i18n`-JSON/JS, `<title>`, Meta- und Open-Graph-Texte, JSON-LD, `llms.txt` |
| iOS / macOS | `Localizable.strings`, `*.xcstrings`, `InfoPlist.strings` (Berechtigungen), SwiftUI-`Text("…")`, Store-Metadaten (`fastlane/metadata`) |
| Android | `res/values*/strings.xml`, Compose-`Text("…")`, `fastlane/metadata/android`, Play-Texte |
| Windows | `*.resw`, `*.resx`, XAML-Attribute (`Text`, `Content`, `Header`, `Title`, `PlaceholderText`, `ToolTip`), `MessageBox.Show("…")`, Store-Eintrag |
| Flutter / Web-App | `*.arb`, `locales/*.json`, Komponenten mit festen Texten |
| Alle | Onboarding, Leerzustände, Fehlermeldungen, Mitteilungen, Release Notes, README |

## Keinen Code kaputt machen

Eine Textänderung ändert Text und sonst nichts.

- Den **Wert** ändern, nie Schlüssel, Namen, id, Klasse, Anker, Dateinamen oder Adresse.
- Jeden Platzhalter samt Anzahl behalten: `%@`, `%d`, `%1$s`, `{name}`, `{0}`, `${x}`, `$x`, `\(x)`. Die Reihenfolge darf sich nur bei nummerierten oder benannten ändern.
- Tags und Entities in Strings bleiben (`<b>`, `<xliff:g>`, `&amp;`, `\n`), ebenso die Maskierung des Formats (`\'` in `strings.xml`, `\"` in `.strings`, `&quot;` in XAML).
- Ressourcendateien bevorzugen. Im Quelltext nur den Text in den Anführungszeichen eines UI-Aufrufs anfassen. Finger weg von Strings, die Schlüssel, ids, Log-Tags, Analytics-Ereignisse, Vergleiche (`== "…"`), Wörterbuch-Schlüssel, Test-Erwartungen oder Accessibility-Kennungen sind.
- Bindungen und Ausdrücke bleiben: `{Binding …}`, `{x:Bind …}`, `@string/…`, `stringResource(…)`, Template-Ausdrücke.
- String löschen: nur wenn nichts mehr auf den Schlüssel verweist. Erst im Code suchen; sonst Schlüssel behalten und Wert kürzen.
- Markup löschen: nur ganze Elemente und nur, wenn kein Skript, Stil oder Ankerlink ihre id oder Klasse nutzt.
- Plural-Regeln und alle Sprachen eines Schlüssels bleiben vollständig.
- Von einem sauberen Git-Stand starten, damit die Änderung ein prüfbarer Diff ist. Nie erzeugte Dateien oder Bau-Ausgaben ändern.

`python3 verify.py --git` prüft diese Regeln gegen den letzten Commit: Dateien lesbar, gleiche Schlüssel, gleiche Platzhalter und Tags, Markup und Code außerhalb der Texte unverändert. `BROKEN` oder `NOT CHECKED` heißt: beheben oder von Hand ansehen, bevor es weitergeht.

## Vorgehen

1. **Bestand**: `python3 check.py <dateien, ordner oder adressen>` listet Überschriften und Treffer mit Datei und Zeile: `FILLER` (bekannte Floskel), `SLOGAN` (zwei bis vier Kurzsätze in Überschrift, Knopf oder Titel-String), `DUP` (derselbe Text zweimal in einer Datei). Danach selbst lesen; das Skript kennt nur die Muster aus `patterns.txt` (Englisch, Deutsch, Französisch, Spanisch, Italienisch, Niederländisch, Portugiesisch).
2. **Liste alt → neu** aufstellen. Bei Apps Schlüssel der Strings beibehalten, nur Werte ändern. Liste zeigen und auf Zustimmung warten, bevor eine Datei geändert wird. Namen und Begriffe, die bleiben müssen, kommen in `.jacdignore` (einer je Zeile).
3. **Mehrsprachig**: erst strukturell lösen (vorhandene sachliche Texte derselben Sprache wiederverwenden, sprachneutrale Titel, Zeilen streichen). Nur einzelne Wörter neu übersetzen und das im Bericht nennen.
4. **Umsetzen** als wiederholbares Skript mit Zusicherung je Ersetzung, auf einer Kopie. Rendern oder App bauen und ansehen: Längen ändern sich, Knöpfe und Überschriften können umbrechen oder abschneiden.
5. **Nachprüfen**: `python3 verify.py --git` (oder `verify.py <alt> <neu>`) darf kein Problem melden. Danach `check.py` erneut, Ziel 0 Treffer. Website: Links und Skripte prüfen. App: bauen, Tests und Linter laufen lassen, betroffene Ansichten öffnen. Schlägt der Bau nach der Änderung fehl, wird sie zurückgenommen, nicht umgangen.
6. **Bericht**: Tabelle alt → neu, Gestrichenes, und was nicht geprüft ist.

## Grenzen

- Fakten, Zahlen, Rechts-, Datenschutz- und Affiliate-Hinweise bleiben. Nichts erfinden, um Lücken zu füllen.
- Produkt- und Funktionsnamen bleiben, auch wenn sie bildhaft sind.
- Code-Sicherheit geht vor Kürze: Lässt sich ein Text nicht gefahrlos ändern, bleibt er stehen und kommt in den Bericht.
- Texte, die Apple, Google oder ein Gesetz wörtlich vorgeben, bleiben.
- Veröffentlichen (Website live, Store-Einreichung) nur mit Auftrag für genau dieses Ziel; sonst Vorschau zeigen.
