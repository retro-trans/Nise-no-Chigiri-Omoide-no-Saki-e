# File formats and patch layout (ULJM05915 v1.02)
Source image: 1,759,281,152 bytes, SHA-1 `a7a660f4b5258d565c216dedfaeb85f5223b915b`. All numbers little endian.

| Item | Where | Notes |
|---|---|---|
| Archive | `INSTALL.cpk` (CRI CPK, files packed with CRILAYLA) | `tools/isocpk.py`, `unpack_cpk.py`, `crilayla.c`. Changed files are repacked into the space of the files they replace |
| Scripts | `script/<n>` (STCM2L) | `tools/stcm2l.py`; opcodes below |
| Tables | names, places, glossary, fortunes, music, voices, synopsis | `tools/tables.py` |
| Pictures | ART2 sheets, CL3L layouts | `tools/art2.py`, `clsheet.py`, `images.py`, `paint.py` |
| Font | proportional English glyphs and width table | `tools/font.py`; previews by `simulate.py` |
| Program | EBOOT (PRX). File offset = address + 0xC0 | `eboot_text.py`, `patch_eboot.py`, `name_entry.py`, `system_text.py`, `movie_subs.py`; disassembler `eb.py dis ADDR COUNT` |
| Movies | PMF, 13 clips, untouched | captions are drawn by the player code |

## Script opcodes
`0xD4` speaker, `0x7A` voice, `0xD2` text line (3 a page at most), `0xD3` page end, `0xE7` choice option, `0xE6` select, `0xD6` wait, `0xD8` chapter title,
`0x67` jump to script (an end `0x0` must follow), `0x1C2` open map, `0x1C6` map end, `0x3D`/`0x3E` flags, `0x13` picture, `0x63` play ending movie.
`0x1AE` character names of the Config voice pages (19 names, English since 0.1.1).
In text: `#Name[1]` heroine, `#Name[2]` ermine, `#Color[1]`..`#Color[0]` glossary link, `#Kana[..]` ruby (dropped in English).
Text units x 0.75 = screen pixels.

## Program changes
- Movie captions: hooks 0xC5EB8 and 0xC65E8, code in the unused debug movie menu 0x603C0-0x607A0, movie buffer enlarged from 0x88000 to 0xA0000 bytes
  (0xC5E40/44). Three cue blocks of 0x18000 bytes lie raw in archive slot `script/70`: opening, endings 1-8, ending 9.
- Data install: the disc holds an encrypted copy of the Japanese archive (INSDIR). The English build never reads it: the save folder name becomes
  `ULJM05915ENG` and the title entry "Install" only shows a notice. Do not re-enable it: installed data would show Japanese text.
- `/PSP_GAME/USRDIR/data/jis2ucs.bin` (fourth patched file): Shift-JIS to Unicode table of the save dialog, one u16 per code. The English font puts
  curly quotes, apostrophe, dashes and accents on half-width kana codes, so those entries now give the matching Unicode character.
- Config labels left of a slider are drawn 8 units further left (0x7FA64, 0x7FAA4, 0x7FAB0), voice page labels moved at 0x80A18 and 0x80FD4.
- System dialogs run in English (0xCAD84, 0xCB614, 0x11EB98). Name entry has a Latin keyboard.
- Everything stays inside what a real PSP offers: no extra memory beyond the larger movie buffer, no new modules. Tested on PPSSPP only, not on hardware.

## Japanese that stays, and why
- Title logo and icon (ICON0), brand logos (crilogo, if, mate): artwork and trade marks.
- Opening movie: brush-written names carry captions; the theme song lyrics are not subtitled (copyright). Same for ending songs.
- Hero-specific cards 607, 608-636, 802-807: no script shows them.
- Program strings that are developer logs, debug menus or library leftovers: never shown.
- Staff names in the ending captions are romanized by best guess where no published reading was found (Minami Manae, Fukuya Dai, Kochiwa Takahisa, Akato Shin,
  Mashimo Konomi, Kaneko Yuusuke, Katou Anna, Satou Yoshiaki, Nakamura Tatsunori).
- Bonus picture back/762: a guest artist's handwritten note with signature ("Congratulations on finishing the game! Sakurai Shushushu"); part of the artwork. Pictures 759-760
  show the first game's logo; 656 is an unused rough sketch. All 302 pictures in `back/` were looked at: only 94, 139 and 226 carried text to replace.
- Pictures effect/501-503 and 801 (place captions of the first game) are translated but no script of this game calls them.
