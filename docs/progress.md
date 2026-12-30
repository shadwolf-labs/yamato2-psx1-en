# Progress

## 2026-11-28 - Setup and investigation (steps 1-5 of the brief; nothing translated or patched yet)

**Finished**
- Game 2 set up like Iscandar: CLAUDE.md, NOTES.md, docs/, tools/ (copied, paths for three discs), own git repo
  (branch main). All three discs extracted to work/disc1-3.
- First-look findings checked: file lists, shared files byte-identical on all discs, the three programs identical,
  files opened by name, volume layout, ZZZZ3MIN padding. md5 of the three discs in NOTES.md.
- Disc rebuild: all three discs rebuild byte-identical to the originals (tools/build_disc.py, disc number added).
- Text cracked (emulator breakpoints): own 12x12 font in DATA03 (22 chapter fonts), messages = 12-byte records
  close to Iscandar's. Character table script/chars.json (all glyphs used by the text, ~210 automatic guesses
  corrected by context). Script dump work/script_ja.txt and script/Saraba_script.xlsx (not in git).
  Size: 7,589 messages / 136,057 characters; 4,232 different texts (~117,000 characters):
  disc 1 1,902 texts / 56,499 chars, disc 2 1,415 / 38,864, disc 3 292 / 7,837, shared menus/battle/system
  623 / 7,148. Comparable to Iscandar (4,167 texts / 158,514 chars).
- Voice: 5,577 SPU-ADPCM clips at 22,050 Hz, ~7.8 h (tools/vag.py). Story dialogue voice matches the on-screen
  text one clip per box page (checked: 86 clips of chapter A matched to their messages; Analyzer lines are in
  katakana-kanji text). Speech WITHOUT text: Z_STR prologue narration (~1.7 min, seen in the emulator: no text
  box), NA_STR chapter-end narration (26 clips, ~10 min, not in the script), Y_STR warp callouts (~2 min,
  to confirm in play). V_STR (584 shared clips, ~39 min): short battle shouts (first clips: 発射! / くらえ!); its transcription was
  stopped by Claude Code because the PC ran low on memory (2 of 584 done; bank A stopped at 103 of 301, enough to
  show dialogue = text). Whether battle shouts show any text: to check in a battle.
- Movies: Whisper transcripts in work/audio/movies. About 30 of 40 movies have speech, ~12-13 min (Iscandar
  5.6 min). OPEN00 has Japanese credits + karaoke lyrics burned into the picture.
- Save data: name BISLPS-02733-FNO<n>, title in DATA00 (translatable); the game does not read Iscandar saves.

**Learned**
- Codes are glyph offsets, so English letters can simply be added as new glyphs; records carry their own x, so
  letters can be spaced proportionally, one letter per record (few glyph-cache cells: no Iscandar-style cache
  overflow).
- Each chapter archive starts with the index of its voice bank (sector, size per clip), in groups per scene.
- Pictures use Iscandar's .vrm chunk format (DATA0V), so its picture tools should carry over.

**Didn't work / open**
- The chapter archives' piece table is nested (messages fall outside the first-level pieces): to map before
  insertion. Chapter -> font assignment is deduced from the text, not yet watched in the game for chapters B-W.
- Two leftover message blocks (DATA0H $1093D8, DATA0M $1412D0) use a font not on the disc: probably never shown.

**User decisions (2026-11-28, recorded in docs/PLAN.md)**: Japanese names (Zwordar, Teresa, Saito, Hijikata,
Sabera, Gatlantis); leave OPEN00's burned-in credits/lyrics; subtitle narration without text; subtitle battle
shouts too; release repo shadwolf-labs/yamato2-psx1-en.

**User decision (2026-11-28)**: English letter style approved as shown in captures/p3d/both.png.

## 2026-11-28 - Phase 3: English letters and the first English line (done)

**Finished**
- Narrow English letters (tools/enfont.py, DejaVu Sans Bold with grey edges and the game's shadow) written into
  the game's font in place of unused cells: no size or memory change.
- tools/entext.py makes the game's character records from English (one letter per record, proportional).
- Program change (tools/progpatch.py, 2 instructions): pages after a button press kept the Japanese 12-px
  spacing; now they keep our spacing. Japanese text is unaffected.
- Proof: test_p3b disc 1 booted from scratch in PCSX-Redux, NEW GAME, first bridge scene: page 1 "Passing Mars
  orbit.", page 2 after a button press "Aihara, report to Earth HQ." (captures/p3d/both.png). The line is
  shortened only because it had to fit in the old message's space; full text comes with insertion (phase 4).

**Learned**: a 192-px line holds about 27-30 English letters; 4 lines per page.

## 2026-11-28 - Phase 4: insertion, first scene in English (done)

**Finished**
- Chapter files mapped: each is a row of scene blocks; a block's main part (script + messages) is found through a
  table in DATA00 {file, sector, length}. Enlarged main parts (English appended) go at the end of DATA03, which
  moves into the disc's spare space; the table points there. Chapter files stay untouched. (tools/insert.py)
- Line wrapping to the box: 3 lines per page, ~200 px per line; page count kept equal to the Japanese (each page
  goes with its voice clip).
- Fixed my page-layout change: lines after a button press were all drawn on the top line (CPU load-delay rule).
- First bridge scene translated (script/en/A.tsv, 23 messages).
- Proof: test_a1 disc 1, booted from scratch in PCSX-Redux, NEW GAME, whole first scene played with a button
  press every 3 s: English pages type out, a 4-line page scrolls like the Japanese ones, screen-panel shots and
  the next scene still load (contact sheets captures/a1s/m0-m3.png).

**Learned**: heap has ~370 KB free in the first scene; English adds ~10 KB there. English types out slower than
Japanese (more letters per line at the same speed per letter); to watch with the voice in review.

**Didn't work**: one boot run quit early in the emulator (rerun was fine).

**Next step**: phase 5 - scene jumps for review; first review = this first scene (test_a1: NEW GAME, about
4 minutes in). Then the rest of chapter A.

## 2026-11-28 - Review 1 follow-up (in progress)
- Typing speed: now 6 frames per letter (was 8), built into tools/insert.py; checked on test_a2. Iscandar's pace
  was measured for the user: 2 frames per character. **Needs the user**: pick the speed (10 / 15 / 30 letters a
  second; recommended 30 = Iscandar's pace).
- Title screen (user request): logo pieces located; plan "Farewell to" for さらば, "Soldiers of Love" for
  愛の戦士たち, credit at the bottom, title-screen voice subtitled at the top (voice source not found yet).

## 2026-11-28 - Title screen, movie subtitles, title voice (done except movie translations in progress)
**Finished**
- Title logo in English (tools/titlelogo.py): "Farewell to", full SPACE BATTLESHIP YAMATO, "Soldiers of Love"
  right-aligned under YAMATO with the game's own red tint, pulsing glow and shimmer. User liked the glow.
- Typing speed: Iscandar's pace (2 frames per letter), user's choice.
- Credit "Translation by shadwolf-labs" between the menu and the copyright (tools/credit.py).
- Movie subtitles ported from Iscandar (tools/moviesubs.py); M01 checked in the emulator, in time with the voice.
- Voice-clip subtitles (tools/voicesubs.py): Teresa's title line subtitled at the top in front of the logo,
  timed from the console's frame counter. Same mechanism will serve the narration banks later.
- Program now carries a 64 KB code block below it (heap 64 KB smaller).
**Learned**: whisper with a vocabulary prompt fixes most names; hallucinates the prompt over music.
**Didn't work at first**: subtitle linked into the wrong one of the game's two alternating drawing lists.
**Next**: movie translations (helper running) -> check each movie in the emulator; heap peak check for the
smaller heap; then the rest of chapter A.

## 2026-11-29 - Overnight (unattended, at the user's request)
**Finished**
- Whole story translated: all 22 chapters, about 4,050 messages (helpers following docs/translation_brief.md,
  each file checked by tools/checktsv.py: page counts, 3-line pages, letters the font has). Built into all three
  discs (test_d1, test_d2, test_d3) with no insertion problems (3 leftover garbled blocks the game never loads).
- Movie subtitles: 32 movies (Whisper twice, the second with a name list); checked in the emulator on all three
  discs (M01, M04, M07 / M31 / M40). Fixed: the disc number byte is $801EDA83.
- Narration subtitles at the top of the screen on any screen (DrawOTag hook): prologue (checked), chapter-end
  recaps, Teresa's message, warp/rest/mining callouts, wake-up voices. Battle shouts: transcribed (584 clips),
  translation in progress.
- Scene jumps on test discs (docs/scenes_d1.md): cheat code 800FFFFC 00NN, or build with --start N. Checked:
  scene 3 starts right after the prologue and M01. Disc 2/3 jumps not possible yet (NEW GAME on disc 2 asks
  for disc 1).
- Heap check: a battle scene leaves 187 KB free below our code block.
**Didn't work / fixed**: subtitles stuck on screens that keep their draw list (now undone each frame); a `la`
in a delay slot overwrote our code (the assembler now refuses it); false block headers in DATA0F.
**Needs the user** (morning): review the first scenes with test_d1 (see docs/REVIEW_GUIDE.md); new names and
terms the helpers chose (docs/DECISIONS.md, script/en/*.tsv comment lines); uncertain movie lines
(script/movies_notes.md).
**Next**: battle shouts into the build; menus/battle text in DATA00 (586 different texts - needs relocation
like the scenes and a look at the battle screens); pictures with Japanese (disc-change screen, menus, ship
names); disc 2/3 test jumps; heap peaks in the big battles.

### Later the same night
- Battle shouts: 562 of 584 clips subtitled (script/voices_v.json; 22 are hallucinations/grunts). Code block
  grown to 80 KB for them (heap 16 KB smaller again, via a hook on InitHeap); 77.8 KB used.
- Scene jump made once per power-on (it looped back to the chosen scene) - built, NOT yet checked: the check
  (test_v8) was stopped by Claude Code because the PC ran low on memory; not restarted.
- Fixed: Teresa's title subtitle stuck on screen on disc 2 (screens that keep their draw list).
- State of the test discs: test_d1 = everything current. test_d2 / test_d3 = complete but built before the
  battle-shout subtitles (and test_d3 before the stuck-subtitle fix); rebuild with
  `python -X utf8 tools/insert.py 2 d2` / `... 3 d3` (no emulator needed).

## 2026-11-29 - Continued (user: clean up, then continue)
**Cleanup**: removed superseded test discs, build intermediates (work/en), scratch files and ~170 experiment
capture folders (kept: save states/dumps the notes refer to, title shots, proof images). ~1.8 GB freed.
**Finished**
- Discs 2 and 3 rebuilt with all current code (battle-shout subtitles, stuck-subtitle fix).
- Scene jump once per power-on: checked in the emulator. After the chosen scene the chapter continues from its
  normal order (noted in docs/REVIEW_GUIDE.md).
- Chapter-end recap pages (brush-lettered Japanese pictures, DATA00) redrawn in English; their narration no
  longer gets a duplicate top subtitle. Checked as data, not yet seen in play (shown at chapter ends).
- Disc-change screen: "No disc inserted." / "Please insert DISC n." / "Wrong disc." redrawn with the original
  glow, slice and shine effects; checked on disc 2 (NEW GAME asks for disc 1).
- Picture survey (tools/vrmscan.py): list in NOTES.md.
- Played on from scene 3: memorial scenes, M03/M04 subtitles, Analyzer caps all fine in English.
**Needs the user**
- Attract-demo captions (the brush-lettered phrases flying over the comet after the title): translating them
  means redesigning their animated layout. Worth it, or leave them?
- End credits (staff names in brush lettering): leave Japanese, or translate?
- The small さらば logo on the disc-change screen is ~8 px tall: leave it, or squeeze in "Farewell to" /
  "Soldiers of Love"?
**Next**: battle and menu text (DATA00) once a battle screen has been reached; interface pictures (DATA00
sector 33); heap peaks in big battles.

## 2026-11-29 - Intro credits, attract captions (user review of test_d1)
User: title screen looks great; intro (OPEN00) credits and the comet captions should be translated as subtitles
(leave the Japanese, English at the bottom); end credits could have English over the brush lettering; the small
logo on the disc-change screen stays as it is.
- Finished: OPEN00 credits subtitled at the TOP (the lyrics fill the bottom), title card at the bottom; movie
  subtitles can now be placed at the top ("top" in script/movies.json). Attract captions subtitled at the
  bottom, timed by the demo's own clock (script/attract.json). Both checked in Redux on test_o1 (disc 1).
- Learned: attract demo state word $801B87D0 = $000E0006, clock $801B87D4 (30/s); the screen is 224 high
  there (a sprite at y 196 was cut off). After the demo OPEN00 plays again, now with the credit subtitles.
- End credits (DATA00 sector 5458, ten 4-bit sheets): several hundred hand-brushed staff names in columns,
  role labels in small katakana. Waiting for the user's choice of approach (see report).
- Open question from the user: why voice subtitles are at the top (answer: copied from the title screen /
  Iscandar; the bottom holds the text box and battle menus) - their choice whether to move them.
- Next: user's answers; build test discs 2 and 3 with these changes; end credits.

## 2026-11-29 - Voice subtitles at the bottom; trying to reach the end credits
- Finished: voice subtitles at the bottom off the title (battle voices stay at the top); checked on the prologue.
- End credits (user: subtitle strip): need to see them play to time the strip. Tried reaching the ending in
  Redux: disc 3 test build (test_e3: jump to scene 43, triggered by disc 1's first scene, YM_JUMPFROM) + disc
  swap from a Lua plan (tools/redux/plans/ending.lua, swaptest.lua; drive.lua: openlid/closelid/iso steps).
  Result: Redux shows "No disc inserted." while the lid is open and the English prompt again after, but the
  game does not accept the swapped disc 1 (stays on "Please insert DISC 1."). Not solved.
- Also: the staff roll is probably run by the last chapter's flow after the final movie, not by a scene, so a
  scene jump may not reach it even with a working swap.

## 2026-11-29 - End credits subtitle strip (user: option 1, keep digging)
- Found the staff rolls: DATA00 scenes (0,5432) full roll with the ending song (END_STR clip 0, 46 pages) and
  (0,5406) short roll (END_STR clip at sector 1706, 17 pages), started by the master script (DATA00 $113C).
  Reached them on test discs with the scene jump (YM_JUMPEXTRA / YM_JUMPFROM=0,5139: on disc 3 the boot loads
  scene (0,5139), which triggers the jump; tools/insert.py).
- Page timing varies between runs, so the English is keyed to the roll's page step byte $801B8780 (full roll:
  page 1 = 1, page n = n + 1; short roll: page 1 none -> timed from the scene load, page n = n - 1).
- New hook SCENEHOOK on the load-scene read ($8010A5A4; on test discs after JUMPHOOK). Code slot 88 KB.
- Checked in Redux: every page's English appears and leaves with the page on both rolls; disc 1 new game
  (title, prologue, M01, first bridge scene) still fine on test_f1. Test discs: test_f1/f2/f3 (everything),
  test_sr3 (short roll at boot), test_sr3b (full roll at boot). Older test discs deleted.
- Redux: -debugger runs stop at ~F12500 (don't use breakpoints for long recordings).

## 2026-11-29 - Hang in chapter A fixed (heap); battle text started
- User: battle text next; be diligent (Iscandar's battle menus were a hidden second font no tool saw).
- Plan: reach real battles on test discs; log every string the game draws (text-draw hook) and flag Japanese;
  look for other fonts / picture text; checklist of battle screens with screenshots.
- Found while auto-playing disc 1 to reach a battle: OUR build hung (black screen) after the crew's night scene
  in chapter A, where the original plays a 3D fly-by. Cause: our 80/88 KB code block came out of the game's
  heap and the scene's 242 KB model load no longer fit (NOTES.md "Heap limit"). Fixed: per-disc subtitle data
  and a right-sized slot (54/56/58 KB). Checked on test_f1 in Redux: fly-by plays, story continues.
- DATA00 battle text: ~25 copies of a battle overlay (~100 sectors each: weapon names, crew, ship and unit
  names, fighter orders), plus menus at sectors 2750+. 3,408 of the messages are outside scene blocks.
- Next: keep auto-playing disc 1 to the first real battle (states in captures/pl4), then the draw-log.
- Risk to keep in mind: the game's heap margin is thin; keep our block small, re-check big scenes/battles.

## 2026-11-29 - Battle and menu text in English (first battle checked)
- Reached the first real battle (chapter B, satellite net) by auto-playing disc 1 in Redux (states in
  captures/pl9, captures/battle1; the end-of-chapter save screen needs Cross, Left, Circle without a card).
- Lesson from Iscandar applied: glyph-draw logging (tools/glyphcheck.py) must start before the battle (labels
  are cached at battle start); table scan of DATA00 found ~900 messages the text scan missed (75 distinct:
  map info panels, Yes/No confirmations, enemy ship lists...). All now translated.
- Built: tools/menutext.py (+ msgtables.py, pairfont.py): every DATA00 and DATA02 message table rewritten in
  English with two-letter glyphs (620 of 642 free cells). DATA0Y callouts translated in their box (Y.tsv).
- Checked in Redux (test_m1/test_f1, font loaded into the battle state): Nav/Combat/Comms/Tech/Others tabs and
  their buttons, weapon list, Repair/Build, Yamato/Fighters, data panel, Requirements; glyph log of the whole
  menu tour: 0 non-English characters. New game on test_f1 still fine.
- Still Japanese (pictures, next): the 出力強制UP button and other pieces of the interface sheet (DATA00 sector
  33), each battle's MISSION banner, the team wheel kanji (戦航通技他), the save screen title セーブ.
- Not yet seen on screen: comms orders, production, crew move, fighter launch/orders, map info panels,
  confirmations, memory-card messages, ground combat, later battles; label widths there are estimates.
- Test discs: test_f1/f2/f3 (everything). test_sr3/sr3b (end credits preview) are older builds.

## 2026-11-29 - User approved the battle menus; names, banners, save screen
- User: wheel letters B/N/C/T/O and "Battle" approved; "Boost" fine; redraw crew panel names to match dialogue.
- Done (all checked on screen in Redux): crew panel names Ota / Saito / Kato; 30 MISSION banners in English
  (tools/banners.py; first battle seen); interface title words OPTION, ITEM, STEER, AUTO FIRE, ESCAPE, TARGET
  redrawn in place, Save / Load titles rebuilt from their kana pieces (tools/uisheet.py); save screen seen fully
  English (title, memory-card slots, Exit the save screen? Yes/No). Ground-combat controls title 移動オプション
  becomes just OPTION (its 動 piece is cut from 自動砲撃).
- Not yet seen on screen: Load / Option / Item screens, STEER / AUTO FIRE / ESCAPE / TARGET labels, later
  battles and banners other than the first, production, crew move, fighter orders, ground combat.
- Test helpers: tools/statevram.py (new interface sheet into a state), YM_LOADFILE (new font into a state).

## 2026-11-29 - MOVE OPTION; Load/Option screens; title credit fix
- MOVE OPTION title for the ground-combat controls (user), drawn into an unused blank of the interface sheet.
- Load and Option screens (from the title) seen in English, glyph log 0 non-English.
- Fixed (our bug): "Translation by shadwolf-labs" stayed on screen over the Load/Option panels (the copyright
  object is still drawn, slid off to the right). The renderer's stack argument 24(sp) = object centre x; the
  credit is now drawn only while the copyright is at rest (x 160). Checked: title, Option, back to title.

## 2026-11-29 - Every first-battle button toured
- Toured all 15 buttons of the first battle (glyph log + screenshots): 0 Japanese characters drawn; found and
  fixed pictures/texts the scans had missed: Analyzer in the crew pop-up, mission briefing panels (all battles),
  space-map area names (21 maps), "Left 10 hex" fits its box. Checked on screen: crew pop-up, Make list, crew
  transfer panels, Boost messages, Comms ally select, Space Map, mission panel.
- Next: later battles (need real play: the first battle must be won; auto-play cannot do that), ground combat.

## 2026-11-29 - PENDING (from the Game 3 project): battle voice subtitles move to the bottom-left
- Decided by the user in the Game 3 project, for both games: battle voices (bank V) no longer at the top (they
  ran across the team-menu button row) but bottom-left, last line just above the Requirements / "Left N hex"
  box; small proportional font ~8 px tall (DejaVu Sans Bold), white with thin black outline, no box; wrap at
  ~130 px (up to 3 lines). Story, title, attract and movie subtitles unchanged.
- Do NOT build yet: Game 3 is building and testing it; a second message will bring the tested details
  (positions, font data, code) to port. Until then: no changes to the battle-subtitle code (tools/voicesubs.py
  SUBDRAW / TOPBANKS path).
- Update: user approved raising the block ~12 px (last line ends at about y 182) so it clears the Comms bar
  (mockup captures/comms_conflict.png); Game 3 agreed and is building it with that position.

## 2026-11-29 - All 21 battles swept
- Every battle started on a test disc (jump 236+k, test_bj) with a glyph log and screenshots through the menus:
  0 Japanese characters drawn in all 21. In-battle dialogue boxes (portraits) show English. Battle 14's
  scrolling "MOVE" lane marker is the game's own English. In battles 3 and 19 the MISSION banner and the
  briefing panel showed; no battle-voice subtitle appeared while the briefing was up (in those recordings).
- Not proven: label widths in screens the sweep did not open in later battles (production lists with later
  items, fighter orders, crew moves with later crew); ground combat (hand-to-hand); later chapters' story
  callouts in battle. Next: ground combat, then fighter launch/orders in a battle that has fighters.

## 2026-11-29 - Battle voice subtitles ported from Game 3 (bottom-left, small font)
- Done: smallfont.py / small8.bin copied; BRENDER / INK / PX, the battle clock lookup and sprite (x 7, y 152)
  ported into tools/voicesubs.py for bank V only (VON branches on the directory y BATTLEY). Code slot 52-58 KB.
- Checked in Redux (first battle, state patched with the new code by tools/statepatch.py): one-line shouts
  ("Exhaust valves closed.", "Output up 20 percent." ...) ink x 8-106, y 174-181; a test-only 3-line text
  (YM_BSUBTEST) ink x 8-137, y 153-179 - same as Game 3's s17 sheets; the Comms "Select an ally." bar stays clear;
  fresh boot: Teresa's title subtitle at the top and prologue narration at the bottom as before.
- Fixed on the way: a test-disc build replaced "FONT:" inside "BFONT:" (progpatch now matches "\nFONT:").
- Learned: states hold our old code: tools/statepatch.py copies the rebuilt code block, hook words and font in.

## 2026-11-29 - Scene caption cards (found by the user), white text, ship tags
- User found Japanese scene cards (place/time, ship and person introductions: 翌日 / 防衛軍科学局分析室, 地下・旧防衛軍...)
  before scenes 10 and 12. They are pictures: the bottom strip of each scene's 8-bit background, drawn as 32-byte
  pieces in the scene's picture data (tpage 8-bit, palette chunk id = clut - $3980). tools/capscan2.py (candidates,
  170 on 3 discs) + tools/capsheet2.py (render each from its own scene block) -> ~50 real caption pieces so far,
  many split into several pieces; inventory incomplete (101 candidates not located, captions above y 150 missed).
- Text white (palette from Game 3), checked on screen; ship tags, PATROL, font "o" built, not yet seen in play.
- Ground combat: jumping straight into DATA00 4858 (ground-team setup) hung the emulator; another route needed.

## 2026-11-30 - Ground combat: route attempts
- Finished: scene cards (14; scenes 10/11 checked in play), white text, ship tags/PATROL, small-font o (checked
  on screen), 5 more battle voice subtitles (from Game 3), attract captions confirmed by the user.
- Test option YM_CHAPSTART=N: NEW GAME starts chapter N's script (chapter list DATA00 $1354). Chapter E starts
  and plays in English up to the warp briefing, then a black screen: the chapter's script reads a table entry
  (space map / battle list, index = script variable $8A, written from DATA00's shared routine at $1530) that
  depends on progress from earlier chapters. Setting $8A or variable 2 by hand did not help (the routine
  overwrites it). Not a translation problem (the original disc would do the same with this shortcut).
- Ground-combat pictures (DATA02: isometric map tiles and effects) checked as images: no lettering seen.
- Didn't work: scene jump into DATA00 4858 (ground-team setup) or a chapter script: the emulator freezes.
- Next: a save state from real play near Planet 11 (ask the user), or work out the variables chapter E needs.

## 2026-11-30 - Special Options (bonus gallery) checked
- Reached by a test jump to DATA00 (0,278,6). Menu, Movies list (Disc 1: 1-12, Disc 2: 13-21), Alarm Voices list
  all English; Movies 1 and 2 play with subtitles; alarm voices subtitled (moved to the top: they covered the list).
- Item picker: the item names are in the battle files' tables (translated with the menu text); seen in play
  in the battle sweep only if the item menu opens.
- Second battle group (14 files, ship tags): sweep running (captures/sweep2.sh).

## 2026-12-01 - Follow-up of the "not yet seen" items
**Finished**
- Chapter-end recap pages reached in play for the first time (each is a tiny DATA00 scene; test jump, test_rc).
  Found and fixed our bug: the game hides 4 columns of each page, which cut letters in half ("Brandet", "liein").
  All 14 pages checked on screen after the fix. Test discs f1/f2/f3 rebuilt with it; f1 boot + NEW GAME checked.
- Second battle group (14 battle files): every jump goes black or crashes. The untouched Japanese program crashes
  the same way (test_og2), so the test shortcut cannot reach them; not a translation fault. Group 1 (21 battles)
  re-checked: the sweep screenshots show different maps per battle, so that sweep stands.
- Label widths checked as data for screens not yet opened: 306 English labels use more slots than their Japanese
  (most by 1-2); biggest: crew-join messages, "Great Battleship", "Kodai's Fighter", "Patrol Starboard".
  Many of these were already seen fitting; the rest need the screens.
**Not reachable without real play** (save states needed): second battle group, ground combat (MOVE OPTION),
fighter orders / later production items / later crew moves.
**Didn't work**: overnight sweep2 had stopped at battle 22 (it froze there; it was never a finished run).
**Done (user OK, 2026-12-02)**: experiment discs test_rc, test_og2, test_g2 deleted.
Save states from real play (battle with fighters; later chapters; ground combat) would unlock the rest.

## 2026-12-02 - Checks done without the user (user: "complete the ones you can do on your own")
**Finished**
- Scene jumps on discs 2 and 3 (test_f2/f3: NEW GAME starts the disc's first chapter; cheat code picks a scene).
  Chapter-to-disc table found (DATA00 $19E8). docs/REVIEW_GUIDE.md updated for all three discs.
- Redump: all three discs match (MD5 + SHA-1, via libretro-database's copy of the Redump list).
- Release tool for three discs (tools/release.py): patches made and checked (our applier + Delta Patcher:
  identical discs); release discs boot, start a new game, and disc 2 asks for disc 1 like the original.
  Release builds refuse any test setting.
- Disc swaps tested in DuckStation (Redux cannot swap, not even with the original discs). Found two real bugs
  (text garbled and subtitles missing after a swap) and fixed both: same DATA00/DATA03 and all subtitles on
  every disc. After the fix: 2->1, 1->2, 2->3 swaps all show English text and subtitles.
- CD speed: subtitles identical at 1x and 8x (DuckStation).
- README draft + screenshots.
- Memory sweep (tools/heapsweep.py, every scene + battles + recaps): running; disc 1 so far lowest 71 KB free.
**Didn't work**
- Fighter launch/orders: menu presses without seeing the screen live don't reliably reach them; left for real play.
- First sweep attempt measured one scene 45 times: a save state from before the code block grew lets the game
  overwrite our code (states must be made fresh after the block size changes).
**Needs the user**: saves from real play for the 14 unreachable battles, ground combat, fighter orders.

## 2026-12-03 - Unattended checks finished
**Finished**
- Memory sweep of every scene on all three discs + 21 battles + 14 recap pages (66 KB block): no story scene
  crashed or hung; least free memory disc 1 71 KB, disc 2 39 KB (one moment in scene 15), disc 3 143 KB.
- Found and fixed: chapter N's first scene showed chapter B's text (same table entry on two discs); now each
  entry goes to the disc its neighbouring entries match. Checked: disc 2 scene 1 in English.
- Battle 20 crashes only when jumped to from disc 1 (it is a disc 2 battle); on disc 2 it plays fine.
- Every scene's last screenshot looked through: all English, nothing garbled.
- Final builds: release patches 18.5 / 19.4 / 23.0 MB, Delta Patcher gives identical discs for all three; disc
  swaps 2->1, 1->2, 2->3 checked again on the final release discs (DuckStation).
- Deleted superseded test discs test_bt, test_bk (replaced by test_f1).
**Needs the user**
- Done (user OK, 2026-12-03): experiment discs test_og20, test_oc2, test_b2 deleted. test_sw1/sw2 kept for swap tests.
- Saves from real play for: 14 unreachable battles, ground combat, fighter launch/orders, a chapter-end disc change.
**Next**: user's scene review (test_f1/f2/f3, docs/REVIEW_GUIDE.md); real-play checks above.

## 2026-12-03 - Movie lines checked by ear (user) and built
- Review page tools/moviereview.py -> work/review/index.html (clip per uncertain line, our English + what
  Whisper heard, answer buttons). User went through all 22 items (REVIEW_LOG.md).
- Changes (script/movies.json): M06A now subtitled (water level / flooding / bridge); M03 "Look at the sunset";
  M07 "Full power!" added; M12 "gun mount" -> "asteroid shield", two invented lines removed; M29 "Turn about!
  Evade!" added; M31B Kodai's "Leader..." added; M34 "Rookie!" calls added; M37 "Just don't hit my heart!";
  M37B "Science Officer!"; M39 the engineer's last report added. Confirmed as is: M06, M07 first line, M29, M31
  (x2), M31B Mir, M34 outlet, M35 Yamamoto, M37B Sir, M40 (speaker Zwordar), M41.
- Built into test_f1/f2/f3 and all 10 changes seen on screen in Redux (captures/mv_*_subs.png).
- Release patches in work/release are now older than the script: rebuild them at release time.

## 2026-12-03 - Release 1.0 (user: "We're releasing as 1.0 now")
- Patches built with tools/release.py 1.0 (work/release, + README.txt with checksums before/after).
- README final (no draft note, 1.0, known limitations: none known).
- Local user paths removed from three tracked files; the public repo gets a single "1.0" commit (local history
  kept as is).
- PUBLISHED 2026-12-03: https://github.com/shadwolf-labs/yamato2-psx1-en (public), release v1.0 with the three
  .xdelta patches + README.txt (GitHub renames spaces/brackets to dots, as for Iscandar). Downloads checked: same
  MD5 as the tested files. Delta Patcher: all three discs identical; release disc 1 boots and starts a new game;
  disc 2 -> disc 1 swap works (DuckStation).
- Public repo = branch `public` here (one commit, no local paths) pushed as `main`; this repo's `main` keeps the
  full working history. For a later version: commit on main, then put main's tree on `public` as a new commit
  (git checkout public; git checkout main -- .; git commit) and push public:main; check for local paths first.
