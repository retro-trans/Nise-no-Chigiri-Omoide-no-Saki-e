# Brief for one proofreading slice (English only, last pass)
Read the "How it should read", "Cast" and "Fixed terms" parts of `docs/translation_guide.md`. Then read your file `work/review/proof/<slice>.txt` completely, in
blocks (`=== script` headings, then `row TAB speaker TAB English`; no speaker = narration by Mana unless the scene shows otherwise). Read as a player who knows
no Japanese. Fix only what is wrong or trips the reader:
typos, missing or doubled words, grammar, tense slips in narration, wrong or unclear pronouns, quotes opened and not closed (speech may run over several pages),
names or terms against the guide, lines that do not follow from the line before, sentences that make no sense in English, clumsy or unidiomatic phrasing.
When the English alone does not show what is meant, look at the Japanese in `work/review/sheets/<script>.txt` before changing anything.
No taste-only rewrites, no softening, nothing added. Keep `@M`, `@S`, `{ }`, 3 lines (about 150 characters) a page, choices up to 40 characters, plain `"` `'` `...`.

Write changes with the Write tool to `work/review/fixes/<slice>.txt` (further parts `<slice>b.txt`...): `script:row TAB full new English TAB P: reason`.
Check with `python -X utf8 tools/review.py apply work/review/fixes/<slice>*.txt` (dry run). Do not edit the translation files.
No agents, emulators, browsers or web; no scripts that change text. Report under 120 words: rows examined / rows in slice, number of changes, anything uncertain.
