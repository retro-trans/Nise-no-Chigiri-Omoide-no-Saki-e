# Nise no Chigiri: Omoide no Saki e — translation project

An English translation of **Nise no Chigiri: Omoide no Saki e** (二世の契り 想い出の先へ; PSP, Idea Factory / Otomate, 2011), and the
tools it is built with. It supports the Japanese disc **ULJM-05915, version 1.02**.

## Contribute

The whole script is translated, but no human has proofread it yet, and only part of the game has been played in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

The parts that most need a player are listed under [Status](#status).

## Play it

The latest release is **[v0.8.0](https://github.com/retro-trans/Nise-no-Chigiri-Omoide-no-Saki-e/releases/tag/v0.8.0)**, the first public one. It covers:

- All story text: 27,782 pages and choices.
- Names, places, glossary, fortunes, music and voice lists, and chapter synopses.
- Menus, cards, map, name entry, and the save and system dialogs.
- English captions for the opening and all nine endings. The voices stay in Japanese.
- A proportional English font.

### Apply

The easiest way is [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest). Open **Automatic**, click
**Refresh catalog**, select your Japanese `.iso`, choose **Latest** and click **Patch**. Or patch it yourself:

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| PSP | Japanese, ULJM-05915, version 1.02 | plain `.iso` image (unpack a CSO first) | `Nise-no-Chigiri-Omoide-no-Saki-e-English-v0.8.0.xdelta` |

The limited edition (ULJM-05914) and other disc versions have not been checked. Your image must match these values:

| | |
| --- | --- |
| Size | 1,759,281,152 bytes |
| SHA-1 | `a7a660f4b5258d565c216dedfaeb85f5223b915b` |
| MD5 | `245c59a3f9cd301456b6cb2cb27c5e4e` |
| SHA-256 | `7c98e3e49e751c891dbee34ed5dec6e29fb35a202d2e5b750fbd0b0c43b01d18` |

Use Delta Patcher, or xdelta3 on the command line:

    xdelta3 -d -s "Nise no Chigiri (Japan).iso" Nise-no-Chigiri-Omoide-no-Saki-e-English-v0.8.0.xdelta "Nise no Chigiri (English v0.8.0).iso"

The result must have the SHA-1 `0dbe987767dcdecc2e8decd7a143ea28d7562194`.

- **Start the patched game from a cold boot.** Emulator save states keep the old program in memory.
- Saves from the Japanese version have not been tested.
- The "Install" option only shows a notice. The install data on the disc is a copy of the Japanese files.

## Check the translation

After the setup [below](#translate-it), this prints any page with its speaker, the Japanese from your own disc, and our English:

```sh
python tools/review.py show 121:120      # script 121, page 120
```

The English is stored by script and page number. The Japanese script is not in this repository.

## Translate it

To fix a line, or to take the game into another language, start with **[docs/translation_guide.md](docs/translation_guide.md)**.

You need your own disc image and its decrypted program file. PPSSPP writes that file when `DumpDecryptedEboots = True` is set in `ppsspp.ini`
and the game is started once: `PSP/SYSTEM/DUMP/ULJM05915_EBOOT.BIN` in its memory stick folder. Put the image in this folder as `game.iso`, then:

```sh
python tools/setup_source.py game.iso path/to/ULJM05915_EBOOT.BIN   # check, unpack, write the working files
python tools/scenes.py extract                                      # list the Japanese pages in work/source/sheets
#   edit work/translation/en/script/<script>.txt
python tools/check.py 121                                           # check a script: tags, width, characters
python tools/build.py                                               # build work/output/test.iso
python tools/verify_iso.py                                          # read the image back and compare every page
python tools/package.py 0.8.0                                       # make the xdelta patch and test it
python tools/strip_jp.py                                            # update translation/en, the copy kept in git
```

The map tutorial shows small pictures of the game's own map. Without a capture of the English map they stay in Japanese, and the image differs
from the official one. To redraw them, save a 480 x 272 screenshot of the first map as `work/translation/en/ui/map_day1.png` and build again.

## What is here

| Path | Contents |
| --- | --- |
| [docs/translation_guide.md](docs/translation_guide.md) | **start here**: format rules, character voices, names and terms |
| [docs/debug_tools.md](docs/debug_tools.md) | the tools, and shortcuts for testing scenes |
| [docs/formats.md](docs/formats.md) | how the scripts, pictures, font and program changes work, and what stays in Japanese |
| [docs/coverage.md](docs/coverage.md) | what was read back from the built image |
| [docs/playtest.md](docs/playtest.md) | what has been played |
| [docs/review_notes.md](docs/review_notes.md) | review decisions and difficult lines |
| [tools/](tools) | extraction, build, checking, patch and playtest tools |
| [translation/en/](translation/en) | the English translation, by script and page number |
| [work/glossary/](work/glossary) | names and terms |
| [BASE_RULES.md](BASE_RULES.md) | general rules for a project like this |
| [CHANGELOG.md](CHANGELOG.md) | every version and what changed |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

The tools were run on Windows with 64-bit Python 3.11. You also need a 64-bit `gcc` on the PATH, and:

```sh
pip install numpy pillow opencv-python-headless capstone
```

`package.py` needs [xdelta3](https://github.com/jmacd/xdelta-gpl/releases) saved as `tools/xdelta3.exe`. The tools never change your disc image; built
images go to `work/output`. The playtest tools (`emu.py`, `play.py`, `autoplay.py`, `cheat.py`) also need a headless PPSSPP in `work/emulator`.
You do not need them to build.

## Do not sell this

This patch is free. Do not sell it, and do not sell anything made with it: no pre-patched discs or images, no loaded memory sticks or
consoles, no paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The tools are under
[PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md). The English text, docs and patches are under [CC BY-NC 4.0](LICENSE-TEXT.txt).
[LICENSE.md](LICENSE.md) says what each one covers.

It is an unofficial fan translation of a game owned by Idea Factory. This repository has no disc image and no Japanese script. You need
your own copy of the game.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tools and reverse engineering were done with Claude (Anthropic), directed by pow. The translation is machine-produced
and then edited by machine passes.

The English font is Noto Serif JP, under the [SIL Open Font License 1.1](tools/fonts/OFL-NotoSerifJP.txt).

The archive reader follows the format notes in [CriPakTools](https://github.com/esperknight/CriPakTools). Testing was done in
[PPSSPP](https://www.ppsspp.org/), and patches are made with [xdelta3](https://github.com/jmacd/xdelta-gpl).

## Status

| | |
| --- | --- |
| Translation | 27,782 of 27,782 pages and choices, 275 program strings, 40 system texts, 70 picture files, 30 movie caption cues |
| Human proofreading | not started. The script has had machine passes for accuracy, editing and proofreading |
| Playtesting | partial, in PPSSPP only. Not tested on a real PSP |

Played from a new game to the hero's ending movie: Akatsuki, Yatarou, Masato and Kanehisa. These runs used the skip function, so the text was
sampled, not read line by line. **Not played yet:**

- Rurimaru's route, the extra stories and most map events
- the good endings of Suien and Shuuya, and Kansuke's own ending movie
- system error messages, such as a missing memory stick or a damaged save

The title logo, one guest artist's handwritten note and the song lyrics are not translated. Some staff names in the ending credits are best
guesses; [docs/formats.md](docs/formats.md) lists them. The [changelog](CHANGELOG.md) has the details of each version.
