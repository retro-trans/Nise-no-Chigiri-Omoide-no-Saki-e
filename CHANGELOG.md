# Changelog
## 0.8.0 (2026-12-31, first public release)
The patched image is identical to test build 0.1.1 (SHA-1 0dbe987767dcdecc2e8decd7a143ea28d7562194); only the version number is new.
- Patch: `Nise-no-Chigiri-Omoide-no-Saki-e-English-v0.8.0.xdelta`, listed in the Retro Trans Automatic catalog.
- `tools/setup_source.py`: prepares a fresh clone for building from your own disc image. The committed copies now also hold names, labels and movie captions.
- `tools/images.py`: builds without the map capture; the three map tutorial pictures then stay in Japanese.
- README and licenses.
## 0.1.1 (test build, not released)
Fixes from the playtest of 2026-12-30 (IDs as in `work/playtests/nise-no-chigiri-20261230-1930/report.md`):
- B01 Config: the words Low and Slow no longer run into the sliders (Game and Sound pages).
- B02 Config > Skip & Auto-Play: Fast no longer runs into the slider.
- B03 Config > Sound > Per Voice and Voices: the 19 character names were still Japanese in 0.1.0; now English.
- B04 Config > Sound > Per Voice: High is no longer hidden behind the sliders.
- B05 Save and load list: quotes and apostrophes in the text preview are shown correctly (a save made with 0.1.0 keeps its old preview).
- B06 "Day N" cards: the tops of the letters are no longer cut off.
- B07 Ending movies 1-8: two credit pages no longer show the end of the Japanese line beside the English box.
- B08 The "Saving system data" message is centred in its box.
- B09 Music page: "Now Playing" no longer runs into the track name.
- B10 Affection and Glossary pages: specks of the Japanese heading removed.
- B11 War Record: the start prompt asks one question instead of two.
- B12 Ending movies: the Japanese word for "Cast" no longer shows for half a second before the English box on two cards.
- Return and reset prompts: a little space before the text.
- Patch: `work/output/Nise no Chigiri EN v0.1.1.xdelta`, for the source image with SHA-1 a7a660f4b5258d565c216dedfaeb85f5223b915b;
  patched image SHA-1 0dbe987767dcdecc2e8decd7a143ea28d7562194.
## 0.1.0 (test build, not released)
- First complete English translation: 27,782 pages and choices, names, places, glossary, fortunes, music and voice lists, synopsis.
- Proportional font, Latin name entry, repainted menus, cards, map and tutorial pictures.
- English captions for the opening and all nine endings, drawn over the original movies.
- English system dialogs, save titles and icons. The data-install option is switched off (it holds the Japanese text).
- Review: accuracy and editing pass over all 26,990 pages (462 rows changed), then an English-only proofreading pass over all pages (102 rows changed),
  a consistency pass (18 rows) and 17 corrections in the tables.
- Shop banner in one background translated; notice in the War Record aligned; long hero names on the Events page no longer run into the place names.
- Patch: `work/output/Nise no Chigiri EN v0.1.0.xdelta`, for the source image with SHA-1 a7a660f4b5258d565c216dedfaeb85f5223b915b;
  patched image SHA-1 02291126cb7593747f72202cbfe65275e9e99db7.
