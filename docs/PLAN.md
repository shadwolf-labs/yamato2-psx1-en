# Plan

Each phase ends with something you can see in the emulator (a test disc plus scene jumps or save states).
Test discs are always new copies; the original .bin/.cue files are never changed. One translated program serves
all three discs (the program files are identical); shared files are translated once and used on every disc.

## Phases

1. **Tooling: rebuilt discs identical in play.** Disc rebuild for all three discs (Iscandar's builder: files found
   by name, grown files go into the ZZZZ3MIN padding, EDC/ECC rebuilt). Proof: each rebuilt disc = original md5;
   boots; disc swap 1 -> 2 -> 3 still asks for and accepts the next disc.
2. **Character table and script dump.** Glyph table for the game's own font (done in a first version, being
   checked), every message dumped with file/offset into script/Saraba_script.xlsx; voice clip number per message
   where the scene scripts give it. Proof: spreadsheet; counts per disc.
3. **English font and first English message.** New letter glyphs added to the font (proportional placement,
   one letter per record), hook only if needed. Proof: first bridge line in English, Japanese around it intact.
4. **Insertion.** Longer English written back (messages moved/repointed, chapter archives rebuilt, every
   reference fixed). Proof: whole first scene in English.
5. **Scene jumps** (test discs only): open any scene directly, cutscenes first. Proof: you pick a scene from a list.
6. **Title screen, save name, pictures with Japanese text** (interface labels, ship names, menus, captions):
   "Translation by shadwolf-labs" on every disc's title screen.
7. **Story translation in groups** (chapter by chapter, disc by disc). You review two scenes at a time; all pending
   changes for a group are reviewed together; feedback goes into REVIEW_LOG.md.
8. **Movie subtitles** (drawn during playback like Iscandar, timed by frame): voiced movies, transcripts checked
   by ear.
9. **Voice without text** (prologue narration, any other spoken lines with no text box): subtitles. Size to be
   measured first and reported before starting.
10. **Menus, battle and system text** (DATA00).
11. **Whole-game checks**: memory, glyph cache, timing at 1x/2x CD speed, disc swaps, real-hardware rules,
    play-through of every scene.
12. **Release**: discs checked against Redump, one xdelta patch per disc, README with screenshots, public repo.

## Decisions made by the user (2026-11-28)
1. **Names: Japanese**, as in Iscandar: Teresa, Saito, Hijikata, Sabera, Gatlantis, Zwordar (Japanese spelling of
   ズォーダー, not the dub's "Zordar"). Star Blazers wording for lines where a scene matches.
2. **Opening movie (OPEN00): leave** the burned-in Japanese credits and karaoke lyrics as they are.
3. **Narration without a text box** (prologue Z_STR, chapter-end recaps NA_STR, warp callouts Y_STR): subtitle it.
4. **Battle shouts** (V_STR, 584 clips ~39 min): subtitle them too.
5. **Release repository: github.com/shadwolf-labs/yamato2-psx1-en**.

## Still open
- (none) English letter style approved by the user on 2026-11-28 (tools/enfont.py, DejaVu Sans Bold 10).

## Decisions carried over from Iscandar (assumed, same user)
- Japanese names (Kodai, Okita, Yuki, Shima, Sanada, Tokugawa, Gamilas, Yamato, Wave-Motion Gun), Star Blazers
  wording for lines where a scene matches; Dessler; Cosmo DNA; Analyzer katakana lines in ALL CAPS.
- Movie subtitles drawn by the game during playback (not re-encoded video).
- Songs: no subtitles over the music and no song-title caption.
- Memory-card save name translated if it fits.
