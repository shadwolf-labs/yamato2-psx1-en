# Decisions taken without the user

Decisions made while working unattended, each with how to reverse it. Decisions the user made are in docs/PLAN.md.

| Date | Decision | Why | How to reverse |
|---|---|---|---|
| 2026-11-28 | Emulators, BIOS, ffmpeg, Ghidra, Whisper used from the shared installs (paths in tools/paths.py), not copied | same as Iscandar | set YM_EXT |
| 2026-11-28 | PCSX-Redux runs use the US BIOS (SCPH1001) | Redux hangs with SCPH1000 (Iscandar); the game has its own font | --bios option of tools/redux.py |
| 2026-11-28 | Git branch is main (Iscandar used master) | git default | git branch -m main master |

## 2026-11-28 (working unattended overnight, at the user's request)
- Story translation started at scale for disc 1 (chapters A-E) by helper agents following docs/translation_brief.md
  (user had approved the first scene's style and the plan's phase 7). Reverse: delete script/en/B-E.tsv and the
  lines after offset 00a854 in A.tsv.
- Movie subtitles: 32 movies translated from two Whisper runs, not checked by ear (uncertain lines listed in
  script/movies_notes.md for the user's review). Movies judged to have no speech get none (M06A, M08, M09, M14,
  M20, M21, M26, M38). Reverse: edit script/movies.json.
- Title credit placed between OPTION and the copyright lines (the copyright fills the bottom). Reverse:
  tools/credit.py SY.
- Program block of 64 KB below the program, heap 64 KB smaller (needed for subtitles). Reverse: progpatch RESERVE;
  heap peak still to be measured in big scenes.
- Titles: 機関長 Tokugawa = "Chief Engineer", 技師長 Sanada = "Science Officer" (Star Blazers' role names), the
  rookie 新米俵太 = "Hyota Arakome". Reverse: search script/en/*.tsv.
- Enemy admiral ゴーランド = "Gorland" (matches the dub's spelling of the same name). Reverse: script/en/*.tsv.
- デスラー砲 = "Dessler Gun" (as in Iscandar). 空間磁力メッキ = "Space Magnetic Mirror" (helper's choice; the user may prefer another term).
- Code block below the program grown to 80 KB (heap $F0000 -> $DC000 via a hook on InitHeap) to fit the battle-voice subtitles (77.8 KB used). Reverse: progpatch RESERVE. Heap peaks to verify in the biggest battles.

## 2026-11-29 - Intro (OPEN00) credits subtitled at the top
User (changing the earlier "leave OPEN00's credits"): translate the burned-in credits as subtitles, leaving the
Japanese in the picture. They go at the TOP of the picture (new "top" flag in script/movies.json,
tools/moviesubs.py TOPY) because the karaoke lyrics fill the bottom band; the title card (24.5-29.3 s) is
subtitled at the bottom in two one-line parts, below 愛の戦士たち. Name readings are our best reading of the
kanji (not checked against an official English credit list). Reverse: delete "OPEN00" from script/movies.json.

## 2026-11-29 - Attract-demo captions subtitled at the bottom
User: leave the brush-lettered phrases over the comet and subtitle them in English at the bottom.
script/attract.json, drawn by tools/voicesubs.py SUBDRAW while the demo runs (state word $801B87D0 = $000E0006),
timed by the demo's own clock ($801B87D4, 30 a second), sprite at y 188 (the screen is 224 high). The closing
card already has English ("Farewell to SPACE BATTLESHIP YAMATO in the name of love."): no subtitle.
Checked in Redux (test_o1). Reverse: empty the ATTRACT list in script/attract.json.

## 2026-11-29 - Voice subtitles at the bottom (user: option 2)
Off the title screen, voice subtitles are drawn at the bottom (y 188, tools/voicesubs.py BOTY), except battle
voices (bank V, TOPBANKS) which stay at the top, clear of the battle menus. Title screen (Teresa) stays at the
top. Per clip in the directory entry (VY). Checked: prologue narration at the bottom (Redux, test_o1).
Assumed: warp callouts (Y) have no text box under them. Reverse: BOTY = TSY.

## 2026-11-29 - End credits: English subtitle strip (user: option "subtitle strip")
The staff rolls are DATA00 "scenes" (0,5432 full roll with the ending song; 0,5406 short roll). Their pages
(brush-lettered pictures) keep the Japanese; each page's English goes in a strip at the bottom, keyed to the
roll's page step byte $801B8780 (tools/voicesubs.py SCENEHOOK + CREDTICK; script/endcredits.json made by
tools/endcredits.py). Pages with long name lists (in-between animation, ink & paint, advisors...) get the role
only; the short roll's first page has no step and is timed from the scene load. Name readings are our reading of
the kanji (not checked against an English source). Code slot raised to 88 KB (heap $DA000).
Checked in Redux on test_sr3 / test_sr3b (disc 3, jump to the rolls). Reverse: empty script/endcredits.json.

## 2026-11-29 - Warp/rest/mining callouts (DATA0Y) as text, not subtitles
Found while checking battles: the Y_STR callouts are also shown in a text box (DATA0Y scene blocks, 20 messages),
so they are translated in the box (script/en/Y.tsv) and their voice subtitles are switched off
(tools/voicesubs.py TEXTBANKS), as for the recap pages. Reverse: TEXTBANKS = set().

## 2026-11-29 - Ground-combat controls title: MOVE OPTION (user)
User asked for "MOVE OPTN" instead of plain OPTION; the full "MOVE OPTION" fits: MOVE is drawn into an unused
blank area of the interface sheet (image #2, u 0-55 v 36-48, no piece in DATA00-04 uses it) and the title's
pieces are re-pointed (tools/uisheet.py move_word / build02). Checked as data only (screen not reached yet).

## 2026-11-29 - Battle voice subtitles bottom-left (PENDING, coming from Game 3)
Battle voices (bank V) to move from the top to bottom-left (above the Requirements / Left N hex box), small
8-px proportional white font with black outline, wrap ~130 px. Not built: waiting for the tested port from the
Game 3 project. Story/title/attract/movie subtitles unchanged. Battle-subtitle code frozen until then.
Update: last line ends at about y 182 (raised ~12 px to clear the Comms bar), agreed with Game 3.
DONE (ported from Game 3, user choice C, raised 12 px at Game 2's request): tools/smallfont.py + fonts/small8.bin
copied; voicesubs.py: bank V clips (directory y = BATTLEY) take the BRENDER path (own clock, small font, outline,
sprite x 7 y 152, wrap 130 px, max 3 lines); all other subtitles unchanged. Reverse: TOPBANKS = set().

## 2026-11-29 - Credit name readings accepted (user)
The intro and end-credit staff name readings are accepted as they are ("as good as can reasonably be performed").

## 2026-11-29 - Text white (user) and Game 3's picture requests
- Dialogue/menu text white like Game 3: palette $3820 indices 3-14 stretched to white (tools/insert.py, from Game 3).
  Checked on screen (first bridge scene). Reverse: remove the ja_p/en_p replace.
- Allied ship name tags: right side "Andromeda" (flagship) or "EDF" (others): the kanji there only repeated the
  English class word on the left (B.SHIP, CRUISER, DESTROYER, FLATTOP, TRANSF). パトロール -> PATROL (block capitals
  like TEAM). 読 / 込 pieces: no screen uses them, unchanged. tools/uisheet.py. Not yet seen in play.
- Small font "o" fixed (from Game 3).

## 2026-11-30 - Five more battle voice subtitles (from Game 3)
V:3502 "Right behind us!", V:12338 "Commence firing!", V:12438 "Fire!", V:12451 "Return fire!", V:469 "Ahead
slow!" (Game 3: two independent Whisper passes agreed; our single pass had given nonsense). V_STR is identical on
all three discs, so the keys hold for every disc. V:12215 and V:11993 stay without (unclear).

## 2026-11-30 - Alarm Voices subtitles at the very top, one line at a time
Special Options > Alarm Voices lists 10 names down to the bottom edge, so the usual bottom subtitles covered
"Teresa"/"Back". Those 9 clips (NA:3096 .. NA:3663, tools/voicesubs.py ALARM) now show at y -14 (rows 5-13,
above the page title), each two-line subtitle split into single lines with the time shared by length.
Checked in Redux (test_sp). Reverse: empty ALARM.

## 2026-12-02 - Same DATA00/DATA03 and all subtitles on every disc (disc-swap fix)
A disc swap keeps the program and tables from the disc the game booted from, so every disc now carries the same
DATA00/DATA03 (all chapters' English) and a program with every disc's subtitles (66 KB block instead of 54-58 KB:
12 KB less heap). Patches grow to ~18-23 MB per disc. Reverse: moviesubs.ONLY_DISC = disc in
tools/insert.py progpatch_for, and the per-disc loop in insert.py (would break text and subtitles after a swap).
## 2026-12-02 - Test discs 2/3: NEW GAME starts that disc's first chapter
test_f2 / test_f3 are built with YM_JUMPFROM=story YM_CHAPSTART=12 / 20 so scene jumps work there. Test only;
release builds refuse any YM_ test setting. Reverse: build without those settings.
