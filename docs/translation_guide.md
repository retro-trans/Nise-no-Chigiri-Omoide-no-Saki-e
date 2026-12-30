# Translation guide (Japanese to English)

## The job
Files in `work/source/sheets/<script>.txt`: one page per line, `number TAB speaker TAB Japanese`. Write
`work/translation/en/script/<script>.txt`: `number TAB English`, one line per sheet line, same numbers, nothing else. One row in,
one row out. Numbers may have gaps; that is normal. An empty speaker is narration or an unnamed voice. `<choice>` rows are the player's options.

Check with (from the project folder):
`python tools/check.py <script> ...`   and fix every reported line.

- `@M` = heroine's given name (player can change it), `@S` = the ermine's name. Keep each at least once wherever the Japanese has it.
  Never type "Mana" or "Shiro" for them.
- `{ }` = linked glossary word. Same number of brace pairs, in the same order as the Japanese if possible, around the English term
  given in `work/translation/en/glossary_table.txt` (`number|term|description`). Inflect or capitalise as the sentence needs.
- Page limit: 3 lines, about 150 characters. The game wraps by itself. Write the full line first; the checker tells you if it is too long, then
  tighten the wording. Never drop the end of a sentence or a detail that matters.
- Choices: at most about 40 characters.
- Punctuation: plain `"` and `'` (converted later), `...` for ellipsis, `—` for a dash (no spaces round it). No Japanese characters, no `#`.
  「…」 speech gets "..."; lines without 「」 are narration or thoughts and get no quotes. 『…』 inside speech gets '...'.
  『現代』-style marks around ordinary words usually disappear in English. 「……」 becomes "..." in quotes.
  If a Japanese speech runs over two pages (「 opens on one, 」 closes on a later one), do the same with the quotes.
- `～` drawn-out sounds: spell them ("Heeey"). Allowed symbols: ♪ ♥ é ō ū.

## How it should read
Lively spoken English, contractions, no stiffness. Restore the subjects and verbs Japanese leaves out. Read the lines around each row
before deciding who speaks to whom. Do not soften insults, threats or romance; do not add anything. Don't guess a person's gender: if
the text doesn't settle it, use "they". Fragments and interruptions stay fragments. Laughter, sighs and grunts become natural English.
- Mana's narration: first person, **past tense** for what happens, present tense for direct thoughts ("What do I do?") and lasting facts.
  Light, honest, modern teenage voice.
- Route prologues spoken by Kenshin: measured, warm, slightly old-fashioned; present tense.
- No fake archaic English ("thee", "verily"). Old-fashioned speakers get formal phrasing and few contractions instead.

## Cast
| Japanese | English | Who, and voice |
|---|---|---|
| 白羽 @M | Shiraha @M | she, 16. Archery-club girl from the present, "Envoy of Bishamonten". Cheerful, easygoing, stubborn, kind |
| 暁月 | Akatsuki | he. Ninja, next chief of the Nokisaru. Rough, blunt, hot-tempered, soft underneath. Contractions, "yeah", "damn". Calls her @M |
| 翠炎 | Suien | he. Ninja, flute player. Gentle, courteous, polite speech (です・ます) even in love. Few contractions |
| 翠 | Sui | he. Suien reborn in the present, a polite young man. Speaks softly; natural modern English |
| 秋夜 | Shuuya | he. Ninja and healer. Few words, dry, serious, unintentionally funny |
| 雅刀 | Masato | he. Ninja, "painter". Aloof, wry, teasing, calls her "you" (あんた); cool adult tone. In the present: 雅人 "Masato" |
| 小島弥太郎 | Kojima Yatarou | he. Huge infantry commander, "Demon Kojima". Hearty, loud, teasing, warm; calls her "lass" (嬢ちゃん). Casual |
| 刀儀兼久 | Tougi Kanehisa | he. Former Nokisaru chief, 50ish. Stern, formal, honest, awkward with feelings. Calls her "Lady Envoy" |
| 山本勘助 / 道鬼斎 | Yamamoto Kansuke / Doukisai | he. One-eyed ageless strategist. Smirking, arrogant, theatrical, obsessed with her as "Kanade" (奏), tender in his way |
| 瑠璃丸 | Rurimaru | he, a boy of about 12. Bouncy, bright, sometimes grown-up. Calls her "Lady Envoy" |
| 上杉謙信 (政虎, 長尾景虎, 輝虎) | Uesugi Kenshin (Masatora, Nagao Kagetora, Terutora) | he. Lord of Echigo. Frank, warm, poetic, noble, playful. Calls her "Envoy" (御使い殿) |
| 綾姫 | Ayahime | she. Kojima's sister, "Demon Princess of Echigo". Brisk, noble, soldierly, caring. Calls Mana 姫 = "Princess" |
| あや | Aya | she. Mana's older sister in the present; Kenshin fanatic, chatty |
| 水輪 | Minawa | the boy in the spring. Calls Mana 比女 = "my lady". Grave, dreamlike |
| 武田信玄 | Takeda Shingen | he. Boisterous old warlord |
| 高坂弾正 | Kousaka Danjou | he. Loyal, stiff, hates Kansuke |
| 蛇陣 | Jajin | he (body), speaks like a camp, venomous lady. "darling", "honey" |
| 鱗童子 | Urokodouji | he. Cold, blond water ninja |
| 傀儡丸 | Kugutsumaru | he. Giant; dull, battle-happy |
| 千両 | Senryou | he. Swordsman, ambitious |
| 艶乃 | Tsuyano | she. Ayahime's maid and kunoichi; composed |
| 奏 | Kanade | she. Mana's former self, gentle village girl |
| 天室 | Tenshitsu | old priest |
| 美穂, 瞳, 由佳, 美月 | Miho, Hitomi, Yuka, Mizuki | present-day women/girls |
| 伴天連 | Bateren | European missionary, broken Japanese in katakana: comic, slightly off English |

Other names: 北条 Houjou, 織田信長 Oda Nobunaga, 斎藤 Saitou, 松平 Matsudaira, 本庄 Honjou, 神保 Jinbou, 直江 Naoe, 柿崎 Kakizaki,
甘粕 Amakasu, 典厩信繁 Nobushige, 義信 Yoshinobu, 晴景 Harukage, 虎千代 Torachiyo, 放生月毛 Houshou Tsukige. Family name first.
Long vowels are written out (ou, uu): Shuuya, Tougi, Houjou. Exceptions: Kyoto, Tokyo, Osaka.

Nicknames among the ninja: 翠 (for Suien) Sui, 秋 Shuu, 瑠璃 Ruri; 虎 (Yatarou about Kenshin) Tora; 月乃 Tsukino (Suien's late sister).

## Fixed terms
| Japanese | English |
|---|---|
| 御使い様 | Lady Envoy (address), "the Lady Envoy" (reference) |
| 御使い殿 / 使い殿 (Kenshin) | Envoy; "the Envoy" |
| 毘沙門天の使い | Envoy of Bishamonten |
| 軒猿 | Nokisaru (singular and plural) |
| 頭目 | chief |
| 先代 (= Kanehisa) | "Old Chief" when addressing him, "the old chief" about him |
| 謙信様, 綾姫様 | Lord Kenshin, Lady Ayahime |
| 御屋形様 | "my lord" (address, and sworn retainers speaking of their service); "Lord Kenshin" / "Lord Shingen" about him |
| 刀儀さん, 弥太郎さん, 瑠璃丸くん | Tougi-san, Yatarou-san, Rurimaru-kun (Mana keeps -san, -kun, -chan) |
| 刀儀殿, 小島殿, 小島様 | Lord Tougi, Lord Kojima; Suien/Shuuya/Akatsuki to Kanehisa: "Lord Kanehisa" for 兼久殿 |
| 鬼姫殿 / 鬼若殿 / 鬼小島 | Demon Princess / the Demon Lordling (Ayahime about Kenshin) / Demon Kojima |
| お姉ちゃん, 姉さま | Sis; "sister" (Rurimaru: "Big Sister") |
| 先の世 | the world to come (the future Mana came from); in a religious sense "the next life" |
| 現代 | the present; "my own time" when Mana speaks in the past |
| 泉 / 謙信の泉 | the spring / Kenshin's Spring |
| 二世の契り, 二世を契る | the vow of two lifetimes, to pledge oneself for two lifetimes |
| 前世 / 来世 / 今生 | past life / next life / this life |
| 塚 (軒猿の塚) | the Nokisaru mound |
| 忍び / 忍者 | ninja |
| 任務 / 警護 | mission / guard duty |
| 射場 / 教練場 / 城下 / 本丸 | archery range / training ground / castle town / inner keep |
| 毘沙門堂 | Bishamon Hall |
| 薬師 | healer |
| 透波 / 風魔 | suppa / Fuuma |
| 陣屋, 陣 | camp |
| 祝言, 婚儀 | wedding |
| 泉守の比女 | my lady, keeper of the spring |
| 龍笛 | ryuuteki (first mention) / flute |
| 予備校 / ゼミ | cram school / seminar |
| お兄ちゃん | Big Brother |
| 他国住みの忍び | planted ninja |
| 幻, 予知 | vision |
| サル (Rurimaru's monkey) | the monkey; サルさん "Mr. Monkey" |
| 永禄四年 | Eiroku 4 / the fourth year of Eiroku |
| 莫迦, 馬鹿 | idiot, fool |

Times and measures: 刻 "hour(s)" (一刻 = two hours, 半刻 = an hour), 里 = about 4 km ("league"), 町/間/尺 convert loosely.

## Story so far (read once)
Game one: Shiraha Mana, 16, is pulled by the boy Minawa through a spring from the present to Echigo in the summer of 1561 to save Kenshin's life.
Kenshin takes her in as Envoy of Bishamonten; the Nokisaru ninja (Akatsuki, Suien, Shuuya, Masato, Rurimaru, former chief Tougi) guard her. She lives at the Tougi house,
sometimes at the Kojimas'. She has a vision of Kenshin dying at the Fourth Battle of Kawanakajima (autumn), rides along in armor and saves him. Minawa then calls her home.
This game fills in the time before and after the battle for eight men, 6 chapters each: 1xx Akatsuki, 2xx Suien, 3xx Shuuya, 4xx Yatarou, 5xx Masato, 6xx Tougi, 7xx Kansuke, 9xx Rurimaru.
Chapters 1-3: before/during the battle. 4-6: afterwards.
- Akatsuki: follows her to the present after three years, starts a business there.
- Suien: died in the battle; reborn in the present as Sui (翠), a stranger who has no memories; "man and wife for two lives".
- Shuuya: marries are forbidden to Nokisaru; he elopes with her; they end as healers in a land without snow.
- Yatarou: widower; she stays in the past and marries him.
- Masato: came from the present himself as a small child; she stays, they travel, he hides that he is still a Nokisaru.
- Tougi: once had to kill his own younger brother; pushes her away for her own good; she stays with him.
- Kansuke: ageless. Loved the village girl Kanade centuries ago; Mana is her reincarnation. He lives on into the present, marries Mana.
- Rurimaru: like a little brother; after she leaves he writes a letter that reaches her across the centuries.
10xx: short map events before the battle. 1101-1901, 21xx-22xx: extra stories.
