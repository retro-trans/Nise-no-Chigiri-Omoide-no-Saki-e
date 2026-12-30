# Points to settle in review (row = script:row)
## Consistency across routes
- shuriken (937, one early script) vs throwing star (622 625 919 1012) -> throwing star
- "the Old Chief" (634:62, 634:70) -> "the old chief"
- mansion / residence / house for the lords' houses (512 520 vs 530-544 vs others) -> "house" for a named family, "residence" when formal
- sweet potato treats (919) / sweet potato cakes (530-544) / suu-eet po-tay-toh joke (516) -> sweet potato cakes
- raspberries (738?) / wild raspberries (719)
- Lord Kenshin Quiz / Lord Kenshin quiz -> Lord Kenshin Quiz
- Big Sis Aya (Masato); ryuuteki; planted ninja; Sui / Shuu / Ruri / Tora nicknames; ermine is "he"
- firefly poem: "Without a sound, the firefly burns with its longing, and moves the heart more than any insect that sings"
- 336:100 poem "Longing, longing for you..." (336:106 340:176 340:179 357:67); 622:117 Murasaki poem vs 7xx; 516:17 Inaba poem
- 445:83 must match Yatarou's first-meeting line; 741:96 must match Kansuke's first line; 527:128 "Until the next life" vs 530+; 533:1 vs Tanabata scene; 533:37 49 52 vs 534:87
## Rows the translators were unsure of
112:124 117:150 119:4 121:198 121:208-210 133:135 133:187 136:12 136:35 136:49 142:59 142:61 143:17 143:56 212:5 215:41 216:174 217:39 220:115
220:146-147 220:151 233:104 234:45 238:2 240:99 331:5 332:45-46 335:3 345:4 345:6-7 354:30-33 412:64-66 415:1 424:69 434:93 437:86 437:121 439:108
511:80 511:82 520:51 538:4 542:22 542:25-26 618:4 622:118-119 625:33-34 625:255 637:307 643:83 643:95-136 713:68 723:30 728:54 729:164 734:40-41
735:61 737:49 745:52 911:55-57 919:178-182 935:47 936:19 939:13 940:2-3 943:44 943:56-57 1101:75-76 1301:49 1301:172-176 1501:144 1901:110-118
2101:113 2201:154 2203:3-4 2204:5-6
## Kept as in the original
- 743:2, 745:1 place Kaizu Castle in Matsumoto (really Matsushiro)
## Decisions during review
- Repeated scenes must read the same: 1002 1010 1023 1030 1036 (opening), 1004 1011 1025 1038, 1012 1018 1026 1039. `tools/review.py same` lists equal Japanese with different English.
- "throwing star(s)", never shuriken. Kugutsumaru's lines are in capitals (725 730 1006 1013 1019 1701).
- "?!" everywhere (not "!?"); quotes in the files are plain `"` (global replacement by `tools/review.py tidy`).
- Accuracy and editing pass: 14 slices, 26,990 of 26,990 pages read, 462 rows changed (`work/review/fixes/s*.txt`, `z*.txt`). Proofreading: 8 slices, all pages read, 102 rows changed (`p*.txt`); tables 17 corrections (`tables_p08.md`).
- "my lord" only when speaking to Kenshin; about him "Lord Kenshin". Sworn retainers may still say "my lord" when they speak of their service.
