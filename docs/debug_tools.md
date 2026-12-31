# Debug tools
Python 3.11 64-bit, run from the project folder. The emulator is the project's own headless, muted PPSSPP in `work/emulator/headless`.

| Task | Command |
|---|---|
| Prepare a fresh clone | `python tools/setup_source.py GAME.iso DECRYPTED_EBOOT.BIN`, then `python tools/scenes.py extract` |
| Build the test image | `python tools/build.py [out.iso]` (about 15 s; reports pages, problems, free archive space) |
| Jump straight to a scene | `python tools/build.py --warp 635 work/output/w.iso`, then New Game. Also `map`, `tutorial`, `ending:1`..`ending:9` |
| Unlock Extras | `python tools/build.py --unlock work/output/u.iso` (test only) |
| Start or stop the emulator | `python tools/emu.py start [iso]` / `stop`; `NC_EMU=headless_2` for a second instance, `NC_FRESH=1` for an empty memory stick |
| Send buttons, take pictures | `python tools/play.py --boot ISO @title @new x5:cross settle s:name` (see the file header). Confirm is circle |
| Check a script | `python tools/check.py 635` (rows, tags, links, width, glyphs) |
| Find a page | record ID `script:number` = `work/source/sheets/<script>.txt` and `work/translation/en/script/<script>.txt`; first line of `check.py` output names the row |
| Preview text without the game | `python tools/simulate.py` (game font, box, wrapping) |
| Movie captions | `python tools/movie_subs.py` writes `work/movies/preview_*.png` |
| Compare a built image with the source and the translation | `python tools/verify_iso.py [iso]` (about 1 min) -> `docs/coverage.md` |
| Same Japanese, different English | `python tools/review.py same` -> `work/review/same.txt` |
| Play on its own | `python tools/autoplay.py OUTDIR SECONDS [choices] [map moves]` after `play.py --boot ISO @title @new`; `tools/contact.py OUT.jpg DIR` makes the overview |
| List repainted labels with coordinates | `python tools/ui_index.py` -> `work/ui/labels.json` |
| Show or set a hero's affection in the running game | `python tools/cheat.py show` / `set HERO VALUE` (0 Akatsuki 1 Suien 2 Shuuya 3 Yatarou 4 Masato 5 Kanehisa 6 Kansuke) |
| Play a chosen route on its own | `NC_HERO=5 python tools/autoplay.py ...` keeps that hero at 20 (`NC_LOVE=0` gives the bad ending) |
| Go to an entry of the title menu | step `m:N` of `tools/play.py` (0 Start, 1 Continue, 2 Config, 3 Extras, 4 Glossary, 5 War Record, 6 Install) |
| Japanese left in any script operation | `python tools/leftover.py [iso]` (also part of `verify_iso.py`) |
| Labels drawn outside the original rows (may be cropped) | `python tools/ink_audit.py` |
| Remains of the original lettering | `python tools/rest_audit.py` -> list and `work/ui/two.png` (many false hits from frames: look at the picture) |
| Archive playtest pictures | `python tools/shots_add.py STAGE BUILD "name|screen|route|note|bug|result"` for the run named in `work/playtests/CURRENT` |
| Original credits not covered by a caption | `python tools/caption_gaps.py` (all nine endings, under a minute) |
| Apply reviewed rows | `python tools/review.py apply FILE... [--write]`; `show 121:120` prints a row with its Japanese |
| Make and verify the patch | `python tools/package.py 0.8.0 [iso]` (applies it to the clean source and compares) |
| Copies without Japanese for git | `python tools/strip_jp.py` -> `translation/en/*.en.json` |
| Disassemble the program | `python tools/eb.py dis C5EB8 40` |

Game notes: quick menu in scenes = triangle, Auto = start, the title idles back into the opening movie. An emulator that holds an image open blocks its
rebuild: stop it first.
Warp images skip the step that enables the quick menu, so test the menu in an ordinary new game. In scenes: square = skip, select = Skip Read / Skip All,
d-pad down = open the glossary word. On the map: square = zoom, then d-pad and circle; the prompt starts on No. Nothing is selected when a choice opens.
