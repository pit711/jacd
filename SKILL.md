---
name: deslopper
description: Removes marketing filler and "AI slop" from websites and from Android, iOS and Windows apps (page copy, UI strings, store listings, onboarding, release notes, docs) and leaves short, factual information, without breaking code. Use for "deslop", "deslopper", "remove the fluff", "AI slop", "too much text", "short and to the point" (German: "desloppe", "Floskeln raus", "kurz und knackig"), and before new website, app or store copy goes live or gets translated.
---

# JACD: Just Another Claude Deslopper

Copy says what is there. Briefly. No slogan, no explainer heading, no repetition.

Works for English and German copy. Reply and write replacements in the language of the copy. German version of this file: `SKILL.de.md`.

## Remove

| Pattern | Examples |
|---|---|
| Slogan heading, often two short sentences | "One board. That's all." · "Built for the road." · "Three steps. Then drive." · „Ein Board. Mehr nicht.“ · „Gebaut für die Straße.“ |
| Question or explainer heading | "How it works" · "What you need" · "Why this matters" · "What it does" · „So funktioniert’s“ · „Was du brauchst“ · „Was es kann“ |
| Mood and exhortation | "Drive with your eyes on the road." · "… and watch it roll in" · "Really." · "Honest part first:" |
| Empty intensifiers | seamless, effortless, simple, smart, powerful, revolutionary, next level · nahtlos, mühelos, einfach, revolutionär |
| Quote and speech-bubble lines | "Hazard ahead!" under a card that already says so |
| Duplicates | eyebrow equals heading · intro repeats the heading · the same block twice |
| Filler paragraph | text under a heading when the list, cards or image already say it |
| App filler | "Oops!" · "Let's go!" · "Welcome to …" · "Discover …" · "Bug fixes and performance improvements" · „Los geht’s!“ · „Willkommen bei …“ · „Entdecke …“ |

## Write instead

- **Heading** = the noun for the content, at most four words: Setup, Receiver, Features, Pricing, Download, FAQ.
- **Product line**, technical: "V2X / ITS-G5 receiver for smartphones".
- **Sentence** = one statement with a fact: version, price, number, country, requirement.
- **Step** = an action in one or two words: Install, Connect, Drive.
- **Button** = verb + object, at most three words: "Flash firmware", "Share report". Never "Let's go" or "Learn more".
- **Error message** = what happened + what to do: "No connection to the receiver. Turn on Bluetooth."
- **Empty state** = what appears here and how: "No recordings yet. Start one with ●."
- **Permission text** = what exactly it is for: "Location: shows your position on the map."
- **Store listing**: the first sentence says what the app does and what it needs. Then features as a list, one fact per item.
- **Release notes**: one line per change the user notices. Nothing noticeable → "Fixed: <which bug>".
- When in doubt, delete rather than rephrase. Do not swap in other filler ("Overview", "At a glance").

## Where the copy lives

| Target | Files |
|---|---|
| Website | `*.html`, templates, `i18n` JSON/JS, `<title>`, meta and Open Graph text, JSON-LD, `llms.txt` |
| iOS / macOS | `Localizable.strings`, `*.xcstrings`, `InfoPlist.strings` (permissions), SwiftUI `Text("…")`, store metadata (`fastlane/metadata`) |
| Android | `res/values*/strings.xml`, Compose `Text("…")`, `fastlane/metadata/android`, Play listing |
| Windows | `*.resw`, `*.resx`, XAML attributes (`Text`, `Content`, `Header`, `Title`, `PlaceholderText`, `ToolTip`), `MessageBox.Show("…")`, Store listing |
| Flutter / web app | `*.arb`, `locales/*.json`, components with hard-coded text |
| All | onboarding, empty states, error messages, notifications, release notes, README |

## Do not break code

A copy edit changes text and nothing else.

- Change the **value**, never the key, name, id, class, anchor, file name or URL.
- Keep every placeholder and its count: `%@`, `%d`, `%1$s`, `{name}`, `{0}`, `${x}`, `$x`, `\(x)`. Order may change only for numbered or named ones.
- Keep inline tags and entities inside strings (`<b>`, `<xliff:g>`, `&amp;`, `\n`) and the escaping the format needs (`\'` in `strings.xml`, `\"` in `.strings`, `&quot;` in XAML).
- Prefer resource files. In source code touch only the text inside the quotes of a UI call. Leave strings alone that are keys, ids, log tags, analytics events, comparisons (`== "…"`), dictionary keys, test expectations or accessibility identifiers.
- Leave bindings and expressions alone: `{Binding …}`, `{x:Bind …}`, `@string/…`, `stringResource(…)`, template expressions.
- Deleting a string: only when nothing references its key. Search the code first; otherwise keep the key and shorten the value.
- Deleting markup: only whole elements, and only when no script, style or anchor link refers to their id or class.
- Plural rules and all languages of a key stay complete.
- Start from a clean git state so the change is one reviewable diff. Never edit generated files or build output.

`python3 verify.py --git` checks these rules against the last commit: files still parse, same keys, same placeholders and tags, markup and code outside string literals unchanged. `BROKEN` or `NOT CHECKED` means: fix or inspect by hand before going on.

## Procedure

1. **Inventory**: `python3 check.py <files, folders or URLs>` lists headings and hits with file and line: `FILLER` (known phrase), `SLOGAN` (two to four short sentences in a heading, button or title string), `DUP` (same text twice in one file). Then read the copy yourself; the script only knows the patterns in `patterns.txt` (English, German, French, Spanish, Italian, Dutch, Portuguese).
2. **Old → new list.** In apps keep the string keys and change only the values. Show the list and wait for approval before changing any file. Names and terms that must stay go into `.jacdignore` (one per line).
3. **Multilingual**: solve it structurally first (reuse existing factual text in the same language, language-neutral titles, delete lines). Translate only single words anew and say so in the report.
4. **Apply** as a repeatable script with an assertion per replacement, on a copy. Render the page or build the app and look at it: lengths change, buttons and headings may wrap or truncate.
5. **Verify**: `python3 verify.py --git` (or `verify.py <old> <new>`) must report no problems. Then `check.py` again, target 0 hits. Website: check links and scripts. App: build, run the tests and the linter, open the affected screens. A build that fails after the edit is reverted, not patched around.
6. **Report**: old → new table, what was deleted, and what was not checked.

## Limits

- Facts, numbers, legal, privacy and affiliate notices stay. Invent nothing to fill gaps.
- Product and feature names stay, even when they are figurative.
- Code safety comes before brevity: if a text cannot be changed without risk, leave it and list it in the report.
- Text that Apple, Google or a law prescribes verbatim stays.
- Publish (website live, store submission) only when asked for exactly that target; otherwise show a preview.
