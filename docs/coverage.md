# Coverage of the built image

Written by `tools/verify_iso.py` from `test.iso` (0.8.0, identical to test build 0.1.1).

| Category | Records | Result |
|---|---|---|
| Story pages read back and compared by ID | 27554 | 0 differ |
| Choices | 228 | included above |
| Japanese left in pages, speakers, chapter titles | - | 0 |
| Japanese left in any other drawn script operation | - | 0 |
| Character table of the save dialog | - | as intended |
| Data tables (names, places, glossary, fortunes, music, voices, synopsis) | 7 files | rebuilt |
| Program texts | 275 | written, slot and format checked |
| System dialog texts (UTF-8) | 40 | written |
| Repainted image files | 70 | rebuilt |
| Movie caption cues (opening, endings 1-8 and 9) | 30 | drawn by the player |
| Archive files the patch does not own | 3276 | 0 changed |
| ISO outside the four patched files | - | identical |
