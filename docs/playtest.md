# Playtest of 0.8.0 (headless PPSSPP, muted; not tested on a real PSP)
Release 0.8.0 is the same image as test build 0.1.1, the number used below.
Translation coverage is in `docs/coverage.md`; this file is only about what was seen running. The full log with pictures is in
`work/playtests/nise-no-chigiri-20261230-1930/` (`report.md`, `index.html`), which is kept locally because it contains game pictures.

| Run | Build | What was played | Result |
|---|---|---|---|
| 1 | 0.1.0 | prologue, tutorial, 7 map days, Shuuya chapters 1-3 | bad ending |
| 2 | 0.1.0 | prologue, tutorial, 7 map days, Suien chapters 1-3 | bad ending |
| 3 | 0.1.0 | Akatsuki chapters 1-3 (bad ending twice), then 1-6 | ending movie, Extras unlocked |
| 4 | 0.1.0, end again on 0.1.1 test image | Yatarou, new game to the end | ending movie, Extras unlocked |
| 5 | 0.1.0, chapter 6 again on 0.1.1 test image | Masato, new game to the end | ending movie, Extras unlocked |
| 6 | 0.1.1 test image | Masato from chapter 2 with affection 0 | bad ending, save loads and goes on |
| 7 | 0.1.1 test image | Kanehisa, new game to the end | ending movie, Extras unlocked |
| 8 | 0.1.1 test image | Kansuke, new game | plain credits (ending movie 9), back to the title; his own ending movie stayed locked |

The runs used the skip function and a cheat for the affection values, so pages were sampled, not read one by one.
The 0.1.1 test images were compared with the final image file by file; the fixed screens were looked at again after a cold boot.

Not played through: Rurimaru's route, the good endings of Suien, Shuuya and Kansuke, most map events, the extra stories.
