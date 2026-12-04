# Translation brief (story text) - for helpers and for reference

Game: *Saraba Uchuu Senkan Yamato - Ai no Senshi-tachi* (PS1, 2000), a retelling of the 1978 film *Farewell to
Space Battleship Yamato*; the Star Blazers dub of this story is "The Comet Empire". Work folder:
this project folder (`Game 2`). Only write your own `script\en\X.tsv` file(s). No git, no
emulators, no disc builds, don't touch other files.

## Input
`work\script_ja.txt`: one message per line, `FILE<TAB>OFFSET<TAB>Japanese`, in the order they are stored (= roughly
the order of the scenes). In the Japanese, `/` = new line and `▼` = the player presses a button and a new page
starts; each page is one voice clip, so **the English must have exactly the same number of ▼ pages**. Messages
that are identical repeat at several offsets: translate each occurrence (same English is fine). A message may be
a single "……" or a name/exclamation; translate it as such ("...").

## Output format
`script\en\X.tsv`, UTF-8, one line per message: `FILE<TAB>OFFSET<TAB>English` (OFFSET exactly as in the dump, 6 hex
digits). Lines starting with # are comments. In the English, use `▼` between pages (same count as the Japanese);
don't add `/` (lines wrap automatically) unless a forced break is really needed.

## Fit rules (checked by `python -X utf8 -I tools\checktsv.py script\en\X.tsv` - run it and fix every problem)
- The box shows 3 lines of ~27-30 letters (196 pixels) per page. A page may wrap to 4 lines only if that
  Japanese page has 4 lines. Keep pages short: rephrase rather than overflow. Split long speeches only at the
  existing ▼ page breaks.
- Only these characters: A-Z a-z 0-9 space . , ' " ! ? - : ; ( ). No other punctuation (no em dash, no
  ellipsis character: write "...", no "&", "%", "/", curly quotes or accents). "!!" and "?!" are fine.

## Names and terms (the project owner's decisions)
- Japanese names, not the dub's: Susumu Kodai (Kodai), Yuki Mori (Yuki), Daisuke Shima (Shima), Sanada, Dr. Sado,
  Tokugawa, Aihara, Nambu, Ota, Saito (Hajime Saito), Captain Hijikata, Commander Todo (藤堂長官, "Commander"),
  Juzo Okita (Captain Okita), Mamoru Kodai, Starsha, Iscandar, Teresa, Telezart, Dessler (総統 = "Leader"),
  Talan, Zwordar (ズォーダー, 大帝 = "His Majesty" / "the Emperor"), Sabera, Gatlantis; 白色彗星帝国 = the Comet Empire,
  白色彗星 = the White Comet; Gamilas / Great Gamilas; Analyzer (アナライザー); Andromeda; the Yamato.
- Terms: 波動砲 Wave-Motion Gun, 拡散波動砲 Diffusion Wave-Motion Gun, 波動エンジン Wave-Motion Engine, ワープ warp,
  艦長 Captain, 長官 Commander, 司令 Commander, 地球防衛軍 the Earth Defense Force (EDF), 司令本部 Command HQ,
  宇宙ノット space knots, 第一艦橋 first bridge, コスモタイガー Cosmo Tiger, 空間騎兵隊 Space Cavalry, コスモDNA Cosmo DNA.
- Titles: 機関長 = Chief Engineer (Tokugawa), 技師長 = Science Officer (Sanada, as the dub), 参謀長 = Chief of Staff,
  艦長代理 = Acting Captain, 防衛会議 = Defense Council, 科学局 = Science Bureau, 隊長 = Sir / Lieutenant (context).
- Recurring crew: 新米俵太 = Hyota Arakome ("Rookie"), 加藤三郎 Saburo Kato, 山本 Yamamoto, ブラックタイガー Black Tiger.
- Comet Empire and others: ナスカ Nazca, ゲーニッツ Goenitz (Supreme Commander), ゴーランド Admiral Gorland, 破滅ミサイル Doom Missile, すくね Captain Miki (三木),
  ラーゼラー Lazeller, 惑星ソーサナー Planet Sosanar, サルガッソー the Sargasso, 航海長 Chief Navigator (Shima),
  潜宙艦 space submarine, すくね the Sukune, 大帝 (addressed) Your Majesty.
- Also used: デスラー砲 Dessler Gun, ドメル Domel, 瞬間物質移送機 instant matter transporter, バルゼー Admiral Barzel,
  ミル Mil, ザバイバル Zabaibal, 空間磁力メッキ Space Magnetic Mirror, テレザリアム the Telezarium.
- Analyzer's lines (written in katakana) in ALL CAPS.
- Follow the Star Blazers dub's wording where a line clearly matches a famous moment of the film, but keep the
  Japanese names. Natural, concise, period-appropriate English; keep each character's voice (Sado gruff, Dessler
  grand, Teresa gentle and solemn, Saito rough). Approved example: script\en\A.tsv, first 23 lines.

## When done
Run the checker until it reports 0 problems and 0 untranslated messages for your file(s). Report: messages
translated, any lines you were unsure of (offset, Japanese, your choice) - keep it short.
