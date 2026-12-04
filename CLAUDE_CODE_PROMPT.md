# Saraba Uchuu Senkan Yamato - Ai no Senshi-tachi (PS1, 3 discs) English fan translation

I want an English fan translation of **Saraba Uchuu Senkan Yamato - Ai no Senshi-tachi (Japan)** (PlayStation,
3 discs, SLPS-02761/02762/02763), done exactly the way we just did the Iscandar translation (Uchuu Senkan Yamato -
Haruka naru Hoshi Iscandar). It is a translation only, not a port: no gameplay changes or other modifications
beyond what the translation needs.

## Where things are
- Disc images (Redump-style, one MODE2/2352 data track each, no CD audio), read-only, work on copies:
  `Game 2\Saraba Uchuu Senkan Yamato - Ai no Senshi-tachi (Japan) (Disc 1/2/3).bin/.cue`
  (566,991,936 / 673,424,640 / 581,992,992 bytes). Check them against Redump before the release.
- The finished Iscandar project is the parent folder (`..\`)
  (CLAUDE.md, NOTES.md, README.md, REVIEW_LOG.md, docs\, tools\, script\). **Read CLAUDE.md, NOTES.md and docs\
  first.** Reuse its pipeline (disc rebuild, EDC/ECC, archive repacking, script xlsx, 8-px two-letters-per-cell
  font hook, movie subtitle renderer, PCSX-Redux/DuckStation test scripts, scene jumps, vcdiff release tool)
  wherever it applies, and follow the same workflow, rules, folder layout and conventions (CLAUDE.md, progress.md,
  DECISIONS.md, REVIEW_LOG.md, commit after each working step, disc data kept out of git).
  Don't modify the Iscandar project: put this game's work in `Game 2\` in the same layout, with its own CLAUDE.md
  and git repo, and copy shared tools over instead of editing them in place. Emulators, BIOS, ffmpeg, Ghidra and
  Whisper are already installed (paths in the Iscandar tools\paths.py and NOTES.md).

## What a first look found (quick pass, verify it)
- Same engine family as Iscandar: the program opens files BY NAME (`\D\DATA00.DAT` ...), so a rebuilt disc may move
  files; volume ID `SPACE_BATTLE_SHIP_YAMATO2`; boot files SLPS_027.61/.62/.63 (PS-X EXE, load 0x80100000,
  disc 1 entry 0x8017A2BC), 577,536 bytes each.
- Disc layout:
  - Shared by all three discs and byte-identical on each: `\D\DATA00-04, DATA0V, DATA0Y`, `\V\V_STR, Y_STR, NA_STR`,
    `OPEN00.STR`, `LOGO00.STR`, `ZZZZ3MIN.BIN` (27.6 MB padding = free space). Translate these once, use on all 3.
  - Per disc (story chapters): disc 1 `DATA0A-0L` + `\V\A-L_STR, Z_STR`; disc 2 `DATA0M-0T` + `\V\M-T_STR`;
    disc 3 `DATA0U, 0W` + `\V\U_STR, W_STR, END_STR`. The letter of a DATA file matches the letter of a voice bank.
  - Movies: disc 1 `\M1\M01-M14` (12), disc 2 `\M2\M16-M45` (14), disc 3 `\M3\M32-M43` (14), plus OPEN00
    (opening theme, no subtitles) and LOGO00. About 30 min of movie audio in all (M31/M31B 3.5 min each, M43 2.3,
    M40 1.9 ...), five to six times Iscandar's. Check which have speech, which are songs.
- **The text format is NOT Iscandar's.** Iscandar's 16-byte character records (flags 01/11/31, Shift-JIS, $3A67,
  15x15) occur 0 times in Saraba, and no plain Shift-JIS dialogue was found. The chapter archives start with a
  table of (sector, byte size) pairs, no file names, and their contents have low entropy (probably not compressed).
  So the text very likely uses the game's own character numbers into its own font. `DATA03.DAT` (1.5 MB, looks like
  4-bit glyph pixels) may be that font: confirm. If so we need a character table (render every glyph, match it to a
  Japanese character, Japanese characters checked by the user only where unsure) before any script can be dumped.
  Watch for compression too (check the program's load routine).
- **Voice banks `\V\*_STR.DAT` are SPU-ADPCM (not XA), about 315 MB across the three discs: possibly several hours
  of in-game voice** (exact sample rate to be measured). The game may be fully voiced. Find out whether every voiced
  line also appears as on-screen text (then translating the text box covers it, as in Iscandar) or whether some
  speech has no text (then it needs subtitles, which is a much bigger job: tell me the size before starting it).
- Save data: check save names/headers, and whether it can read Iscandar saves (the later game Eiyuu no Kiseki
  lists Saraba and Iscandar save titles).

## How I want it done (same preferences as my earlier Yamato translations)
- Translate all text: dialogue, menus, battle and status text, save names, and pictures that contain Japanese
  text. Subtitle every voiced cutscene and any other spoken dialogue that has no on-screen text. No subtitles or
  title card for songs.
- Follow the Star Blazers dub's wording where a scene matches it (this game is the second film / Star Blazers
  "Comet Empire" story, so check those names too, and ask me about recurring names: e.g. Gatlantis, Zwordar/Zordar,
  Teresa/Trelaina, Saito, Hijikata). Keep Dessler as Dessler, "Cosmo DNA", and the Iscandar translation's glossary
  (docs\PLAN.md there) for everything shared.
- Don't move subtitles to a different spot on screen; if ours overlap the game's own captions, put a black box
  behind our text.
- "Translation by shadwolf-labs" on the title screen of every disc.
- Must work on real PS1 hardware and at different CD speeds, not just in an emulator. Mind original timing and
  memory limits. Disc swapping must still work.
- Testing and review: I'm not a programmer. Give me on-demand jumps to each cutscene (debug/test builds only) so I
  can review cinematics first, then gameplay dialogue. No more than two scenes per review viewing; batch fixes so I
  review all pending changes for a group of scenes at once; log my feedback in REVIEW_LOG.md.
- Plain English reports, short. For decisions: the options, what each means for the game, and your recommendation.
  Never say something works without proof from the emulator (screenshots, memory checks), and say what is confirmed
  versus assumed.
- Release: when I say the game is done, package it like Iscandar: a public GitHub repo under shadwolf-labs
  (I'll confirm the name), README with screenshots, one xdelta patch per disc against the Redump images, v1.0.

## First steps
1. Read the Iscandar project's docs and tools and summarise what carries over directly and what needs new work.
2. Set up `Game 2\` (CLAUDE.md, NOTES.md, docs\, tools\ copied from Iscandar, git), extract all three discs to
   `work\disc1-3`, and confirm the findings above.
3. Crack the text: find where the program draws a dialogue character (breakpoints in PCSX-Redux, as in Iscandar),
   confirm the encoding and font, build the character table, and dump the full script with file/offset references
   into script\ (xlsx like Iscandar). Estimate the size (messages, characters) per disc.
4. Survey the voice: movies with speech (Whisper transcripts in work\audio, checked by ear later), and how the
   SPU-ADPCM voice banks are played and whether that speech is also shown as text.
5. Propose a phased plan (tooling, script, insertion, pictures, movie/voice subtitles, testing, release) with the
   decisions only I can make, before translating anything at scale. Update docs\progress.md at the end.
