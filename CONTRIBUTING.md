# Contributing

## Report filler that JACD misses

Open an issue with:

1. The text, as it appears on the page or in the app.
2. The language.
3. What it should say instead.

## Add a pattern

1. Add a line to `patterns.txt` under the language heading. One regular expression per line, case-insensitive.
2. Anchor button and link labels (`^learn more\W*$`) so the same words inside a sentence do not match.
3. Add the text to a file in `tests/samples/` and the expected hit to `EXPECT` in `tests/run.py`.
4. Run `python3 tests/run.py`. All checks must pass.

## Add a file format

1. Extend `texts()` in `check.py`. Return only visible copy: no keys, comments, identifiers or bindings.
2. Extend `compare()` in `verify.py` with the rule that proves a text-only edit for that format.
3. Add a sample file and test cases for both scripts.

## Rules

- `check.py` never writes files.
- No dependencies beyond Python 3 and `curl`.
- Text in `README.md`, `README.de.md`, `SKILL.md` and `SKILL.de.md` follows the skill: short, factual, no slogans.
- Keep `SKILL.md` and `SKILL.de.md` in sync.
