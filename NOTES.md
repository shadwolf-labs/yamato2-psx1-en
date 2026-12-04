# Saraba Uchuu Senkan Yamato - Ai no Senshi-tachi (PS1, Japan, 3 discs) - technical notes

Original discs (read-only, in this folder): `Saraba Uchuu Senkan Yamato - Ai no Senshi-tachi (Japan) (Disc N).bin/.cue`,
one MODE2/2352 data track each, no CD audio. md5 (compare with Redump before release):
- Disc 1 d9ee508d7f2679fef38f3fd39783757b (566,991,936 bytes)
- Disc 2 60f65c590c45024d3c5eeec1b1e15f27 (673,424,640 bytes)
- Disc 3 2fcb5036e25939621f8ecb962af7145c (581,992,992 bytes)
Game is (c) Bandai 2000 (title screen).
Redump check (2026-12-02, libretro-database metadat/redump "Sony - PlayStation.dat"): all three match by size, MD5 and
SHA-1. Redump names: "Saraba Uchuu Senkan Yamato - Ai no Senshitachi (Japan) (Disc N).bin" (no hyphen in
Senshitachi; ours say Senshi-tachi). SHA-1: disc 1 e7852330f45228d9539345d7b0265274b44a5f88, disc 2
608046c4fd473177e6b507a9d81d848239fab835, disc 3 97711e99d92bbd1466ac54d4556684b9cd84234a (CRC 06913B9C /
9488096E / E7282712).

## Test tools (checked 2026-11-28)
- PCSX-Redux headless as in Iscandar (`python -X utf8 -I tools/redux.py PLAN.lua captures/X --bios us [--state S]
  [--disc CUE]`), disc 1 by default. Boot to title menu: ~120 s. NEW GAME (START, then Circle) -> pictures
  prologue with voice -> first bridge scene ~4 min after NEW GAME.
- tools/redux/drive.lua: breakpoints can now print memory at a0 (`a0bytes`, handles the scratchpad) and skip one
  caller (`notra`). tools/redux/plans/watch.lua: run from a state with no input, screenshot every N s.
- States: captures/newgame/title.sstate (title), n60 (just before the first bridge scene),
  captures/w1/w0030.sstate (first dialogue box "──火星軌道を通過した。").
- tools/vram4.py (view video memory as 4/8-bit), tools/raw4.py (view file bytes as pixels), tools/disasm.py and
  tools/callers.py now read disc 1's program.

## Disc
- SYSTEM.CNF boots SLPS_027.6N (N = disc). The three programs are byte-identical (577,536 bytes, PS-X EXE, load
  $80100000, entry $8017A2BC): one program patch serves all discs.
- The program opens files BY NAME: per-disc tables of 24-byte entries (u32 type 1 = data / 2 = movie, then the
  name) at program offsets $81D50 (disc 1), $82230 (disc 2), $82710 (disc 3). Which disc is in the drive is found
  from \Y2D1.BIN / Y2D2 / Y2D3 (2048 zero bytes each, names at offset $82E0C).
- Shared and byte-identical on all three discs: \D\DATA00-04, DATA0V, DATA0Y; \V\V_STR, Y_STR, NA_STR;
  OPEN00.STR, LOGO00.STR, ZZZZ3MIN.BIN (27.6 MB padding; contents 00 01 02 ... = free space), SLPS program.
- Per disc: disc 1 DATA0A-0L + \V\A-L_STR, Z_STR, \M1 (12 movies); disc 2 DATA0M-0T + \V\M-T_STR, \M2 (14);
  disc 3 DATA0U, 0W + \V\U_STR, W_STR, END_STR, \M3 (14). The letter of a DATA file = the letter of a voice bank.
- work/disc1-3 = every file extracted (tools/disc.py; STR files as raw 2352-byte sectors).
- Library: LoadImage $80165994, AddPrim $8016853C, CdIntToPos $8016BDBC (found by matching Iscandar's code).

## Text (found 2026-11-28)
- NOT Shift-JIS. The game has its own font: DATA03.DAT = 12x12-pixel 4-bit glyphs, 72 bytes each (ink = 14 or 11,
  shadow = 2). Glyph order: space, digits, %, ー, symbols, hiragana (あいうえお order with punctuation mixed in),
  katakana, A-Z, a-z, symbols, then kanji sorted by reading (以 囲 威 移 ...), and a second kanji block from 725.
  Every 22nd cell (21, 43, 65, ...) is an unused junk cell.
- In memory the font is at $8001F824 (pointer at $801E82D4). Glyphs 0-1023 = DATA03; from 1024 on the memory
  holds a different set per chapter (to be mapped; see script/chars.json and the character-table notes).
- Message = list of 12-byte records (like Iscandar's 16-byte ones), little-endian:

      +0 u16 flags   $00 character, $10 new line, $30 new line after a button wait; FFFF 0000 = end (4 bytes)
      +2 u16 code    glyph number x 18 (pixels at font + code*4); signed (lh)
      +4 s16 x, +6 s16 y   pixel position in the box (12-px steps)
      +8 u8 u, +9 u8 v     glyph-cache cell, filled at run time (0 on disc)
      +10 u16 palette      $3820

- Messages are stored plainly in the chapter archives (e.g. DATA0A $9350 = the first bridge line), preceded by a
  table of u32 offsets. tools/msgscan.py finds them: first count ~7,970 messages / 136,000 characters (before
  removing false positives / duplicates). DATA00 = menus, system, battle text.
- Drawing: glyph cache of 378 cells (21 per row, 12x12) in video memory at x=960 (halfword units), y=0..
  Function $801121AC(pixels, code, out_uv): table at $801E0628+$75CC per cell {s16 code, u16 use count}; a new
  code is uploaded with LoadImage. Called from $8011212C (message start: whole message cached in advance) and
  $801117B8 (numbers). $80112340 releases a message's cells. Message records pointer at window+$A0.
- Box: 4 lines visible, ~16 Japanese characters per line (x 0..180); the message types out letter by letter.
- English plan (to decide): because codes are just glyph offsets, English letters can be new glyphs with their
  own codes; records carry their own x, so letters can be placed proportionally (e.g. 6-7 px apart). One letter
  per record uses few cache cells (~70 codes), unlike Iscandar's two-letters-per-cell trick.

## Voice (found 2026-11-28)
- \V\*_STR.DAT = raw SPU-ADPCM (16-byte blocks, no header). Each clip starts with a block flagged 04 and ends with
  a block flagged 01 (then a silent 07 block), sector aligned. tools/vag.py splits and decodes them.
- Sample rate 22,050 Hz: the sound chip's voice 23 gets pitch $0800 when a line starts (breakpoint on the pitch
  registers). 5,577 clips, ~7.8 hours in all. Per chapter the clip count is close to the message count
  (A 301 clips / 255 messages, N 735 / 625): the dialogue is voiced. V_STR (584 clips, shared) probably battle
  voices; NA_STR (26 long clips) probably narration; END_STR (3 clips, 9.4 min); Y_STR 21, Z_STR 15.
- The new-game prologue (pictures, no text box) is narrated: speech without on-screen text exists.

## Movies
- \M1-\M3 STR files: 320x224, 15 fps, MDEC + XA 37.8 kHz mono (same as Iscandar). Audio in work/audio/movies.
- OPEN00 (opening theme) has Japanese credits and karaoke lyrics burned into the picture.

## Save data
- Memory-card file names BISLPS-02733-FNO<n> (program $83154); title "さらば宇宙戦艦ヤマト〜愛の戦士たち〜　ＦＩＬＥ"
  (Shift-JIS, save header in DATA00 at $3C924). The program has no reference to Iscandar's saves
  (BISLPS-01900-SYSTEM), so it does not read them.

## Pictures with text
- Video memory during the bridge scene holds many interface pictures, some English already (VOICE, SCENARIO, ANIME,
  SYSTEM, SPEED, DEFAULT, ON/OFF, NEW GAME/LOAD GAME/OPTION) and many Japanese (オプション, アイテム, 操縦, 自動,
  砲撃, 離脱, 目標, ship names アンドロメダ, 主力戦艦 ...). Survey to do (Iscandar's vrm tools may apply).
- Title logo: "さらば宇宙戦艦ヤマト" + "SPACE BATTLESHIP YAMATO" with 愛の戦士たち inside it.

## Open questions
- Chapter archive layout (first words look like (sector, size) pairs but messages fall outside the listed pieces).
- How a voice clip is chosen for a message (script command), whether every clip has a message.
- Per-chapter glyphs from 1024 on.

## English letters (phase 3, 2026-11-28)
- tools/enfont.py: narrow letters rendered from DejaVu Sans Bold (grey edges: palette $3820 is a grey ramp 0-14,
  index 2 = shadow right/below). A-Z / a-z replace the full-width Latin cells 198-251 (junk cells 219, 241
  skipped); . , ' " ! ? - : ; ( ) and narrow digits go into the empty placeholder cells 18-20, 258-262, 712-724,
  767-768. Written into all 22 chapter fonts; DATA03 keeps its size. Widths in tools/fonts/enfont.json
  (~7 px per letter on average, space 3 px -> about 27-30 letters per 192-px line).
- tools/entext.py: English -> 12-byte records, one letter per record, proportional x, lines 12 px apart, spaces
  get no record. Same "/" and "▼" marks as the dump.
- Page after a button wait: $80111da0 re-lays out the rest of the message (x = 12 px per record, y from 0 per
  line, written as one word at record+4 by $80111df4). tools/progpatch.py changes it to write y only, so the
  stored proportional x is kept (Japanese x values are already 12-px steps, so they are unaffected).
  Drawing ($801127b0..): sprite at window origin + record x/y, read every frame.
- Breakpoints need YM_REDUX_ARGS="-interpreter -debugger"; tools/redux/plans/rdwatch.lua = memory read/write
  watch (YM_ADDR, YM_KIND). tools/mips_dis.py now reads work/disc1/SLPS_027.61 and decodes GTE ops.

## Chapter archives and insertion (found 2026-11-28)
- A chapter file (DATA0A ...) is a series of scene blocks. Each starts with a main part:
  u32 size, u32 5, u32 header size, then (sector, size) pairs = the scene's voice clips in the voice bank;
  then the scene script, the message offset table (u32 offsets relative to the main part) and the messages.
  After the main part (sector aligned) come the scene's pictures/models.
- The main parts are found through a table in DATA00 of 8-byte entries {u32 file index, u16 sector, u16 sector
  count} (chapter A: 20 entries at DATA00 $FD72C; a second copy at $9EF05C). File index = the program's name
  table (program $8018154C, 24-byte entries; disc 1: 0 DATA00 ... 3 DATA03 ... 12 DATA0A ... 23 DATA0L).
- Heap: InitHeap($80010000, $F0000) at $8010C8B8. First bridge scene: heap used up to $800A4C18, ~370 KB free.
- Insertion route (proven on the first scene, test_p4c): enlarged main part (English messages appended at its
  end, offset table entries repointed, size word updated) is appended to DATA03 (font file, read by the same
  table mechanism), DATA03 grows and moves into the ZZZZ3MIN padding, the DATA00 entry becomes (3, sector, count).
  The scene's pictures/models still load from the chapter file. Whole chapter files are too large to move
  (disc 1 chapters ~67 MB vs 27.6 MB padding); main parts are ~0.5 MB per chapter.
- Box: 3 lines visible per page (a 4th line scrolls, as some Japanese pages do); text up to ~200 px wide stays
  inside the frame (entext.BOX_W = 196). tools/insert.py wraps English, checks page count = Japanese, flags
  pages over 3 lines (unless the Japanese page has as many).
- progpatch: the y-only fix loads y with lh (first try used lw + shift in the load delay slot: the R3000 gives
  the OLD register value there, so every line landed on y=0).
- Translations: script/en/*.tsv (FILE, OFFSET, English; ▼ page break, / forced line). In git (our text).

## Typing speed (2026-11-28)
- Message typing is a scene-script loop: op 40 06 A8 00 (show next letter, handler $80111AC4), ..., op 00 00 NN 00
  = wait NN ticks (a tick = 2 frames), jump back. Every copy in the game uses NN = 4 (8 frames per letter).
  tools/insert.py type_speed() sets TYPE_WAIT in every DATA file (checked on test_a2: 6 frames per letter at 3).
- Iscandar for comparison (measured on its first bridge scene): one character every 2 frames; its English used
  two letters per step.
- Title screen: logo sheet = DATA00 sector 143 vrm, image (0,260) 64x248 4-bit at VRAM (0,256): pieces さらば宇宙戦艦,
  愛の戦士たち (plain and glow), SPACE BATTLESHIP YAMATO, menu words. The title doesn't use AddPrim.
- Title pieces are textured quads built from a layout table in DATA00 ($3937C...: per piece u16 ?, u16 clut id
  ($460 + clut - $3F00), u16 mode, u16 clut, s16 x0,y0,x1,y1 from the object's centre, the same x15, u0 v0 u1 v1,
  u1-1 v1-1, u8 GPU code). さらば/宇宙戦艦 = two opaque 8-bit layers of alternate columns (page 192 u76 v92; page 320
  u4 v200) + a faint additive copy (page 320 u100 v200); per-character pulsing shine pieces (clut $3F23, sheet
  u80-244 v52-76, entries $3A274...); 愛の戦士たち = grey outlined layer ($3F1D, drawn tinted), red layer ($3F1A),
  pulsing glow ($3F1C). tools/titlelogo.py redraws them in English and moves the red line 16 px down (proven:
  test_t5 title screenshots).
- The title shows ~15 s, then the attract sequence starts (captions such as 彼方からの声).

## Movie subtitles, title credit, voice subtitles (2026-11-28)
- Program block: progpatch.py loads the program from $800EC000 (80 KB of our code/data below it); heap
  InitHeap($80010000, $DC000) via HEAPINIT (replaces the jal at $8010C8C0).
- Movies (tools/moviesubs.py, ported from Iscandar): player $80132A18; hooks $80132A3C (start, jal $80165650),
  $80132D08 (per frame, jal $80133B3C), $8013314C (strip LoadImage). Movie = 0x250($gp) ($gp = $8018C0B4) =
  index in this disc's file table, 0x254 = frame count; disc index byte $801EDA83 (from the Y2Dn.BIN check $8010C6F4 at boot). Key = disc*256 + index.
  tools/redux/plans/movie.lua plays any movie at boot (pokes $8018C304/$8018C308). Checked: M01.
- Title credit (tools/credit.py): object renderer $80144860 called at $80145284 (16(sp) piece list, 20(sp)
  drawing-list entry); copyright object = first piece palette $3F4E. The game alternates two drawing lists; the
  logo (first piece $3F10) is drawn after the copyright, so its entry is from the other list.
- Voice clips: request $8015EA54(a0 bank file index, a1 clip number, a2 table {sector, size}) from $8015E190 /
  $8015E2A0; sound starts at $8015E2E4 (called at $8015E6AC). VSync counter $8018B220 (60 Hz).
  tools/voicesubs.py: key = disc<<24 | bank<<16 | sector; subtitles script/voices.json; drawn at the top on the
  title (front of the logo: logo entry - 4, translated to this frame's list). Title voice = NA_STR sector 2840
  (Teresa: "I am Teresa. Teresa of Telezart."), requested at ~121 s after boot.
- Voice subtitles on every other screen: SUBDRAW replaces `jal DrawOTag` ($80165CDC) at $80103060 in the main
  loop (a0 = the frame's list) and appends the subtitle sprite at the end of the list (drawn last, on top). Its
  own sprite pair (SPRC/SPRD): sharing the title's pair let a sprite be relinked while the chip was still
  drawing it (DMA bus errors). Lesson: `la`/`li` are two instructions - never in a delay slot (the assembler now
  refuses it); one did overwrite the first word of our code block.
- Heap check (tools/heappeak.py): first scene 300 KB free below our block; a battle scene 187 KB free.

## DATA00 text (menus, battle, system) - first look (2026-11-29)
- 3,469 messages, 586 different texts: crew and ship/unit names, orders (突撃, 一斉射撃), weapon/item names and
  descriptions, battle data repeated per battle (pattern 6 + 108 + 1 messages, ~30 battles).
- 81 blocks in DATA00 have the scene-block header (u32 size, 5, header size); 78 have scene-table entries
  {file 0, sector, count}: they hold 1,245 of the messages and can be relocated like the story scenes. The other
  2,224 are in other structures (to map before inserting; English names need more records than the Japanese,
  so in-place replacement does not fit).
- The disc-change screen ("DISC 1を入れて下さい") is a picture with Japanese: picture survey to do.

## Pictures with Japanese text (survey, tools/vrmscan.py, 2026-11-29)
DATA00 (shared):
- sector 33: interface sheets (bridge/battle menus: 操縦, 自動, 砲撃 ... mixed with English labels).
- sector 143: title (done, tools/titlelogo.py).
- sector 394 #0: attract-demo captions (彼方からの声 ...) shown during the demo after the title.
- sectors 5154-5388 (14 files, #0 18x224 + #1 64x224 halfwords, 4-bit, white background): the chapter-end recap
  TEXT, written in brush lettering - the same words the narrator reads (NA bank). Proper fix: redraw these in
  English (as Iscandar's captions); then the NA voice subtitles at the top would duplicate them (decide).
- sector 5458 (#0-#9): end credits (staff names in brush lettering) - leave or translate (decision).
- sector 5660: fighter production/order menu (mostly English, some Japanese).
- sectors 9641 / 9738: disc-change screen ("DISC 1を入れて下さい" + small さらば logo).
- English already: GAME OVER (6640), ENEMY (3005), NEW FIGHTER etc.
- DATA0V/0Y/01/02/04 scanned too (captures/pics2): mostly scene backgrounds, models and portrait sheets; small
  labels can't be judged from 4-bit thumbnails - check in play instead.
- Disc-change screens: DATA00 sectors 8962 + 97*k (k = 0..8), each a .vrm with a 4-bit strip image at
  (320,260) 62x240: "ディスクが入っていません。" (no disc), "DISC nを入れて下さい。" (insert disc n), "ディスクが違います。"
  (wrong disc), each also as a blurred glow copy and a scan-line copy, plus a small さらば/宇宙戦艦/愛の戦士たち logo
  (also in image (514,260)). The prompt is a picture, not text. To redraw like the title (layout entries to find).
- Chapter-end recap pages redrawn in English (tools/recaps.py); their NA clips no longer get voice subtitles.
- Disc-change messages redrawn in English (tools/discchange.py): "No disc inserted.", "Please insert DISC n.",
  "Wrong disc." with their glow / sliced / sweep copies; the sweep pieces are refilled with the part of the
  English prompt each covers on screen. Checked on disc 2 (NEW GAME asks for disc 1). Not done: the small
  logo on that screen (さらば / 愛の戦士たち at ~8 px: too small for legible English; open item).
- Chapter-end recap pages: each is a tiny DATA00 scene (0, 5140+k, 1), k = 0..13 (table of 4-byte {sector, count}
  at DATA00 $1210), so a test jump reaches them (YM_JUMPEXTRA="0,5140,1 ..."; test_rc). Seen in play 2026-12-01:
  the screen shows page columns 0-251 then 256-323 (252-255 hidden; 320 wide), which cut letters in half;
  tools/recaps.py now lays the text out on the 320 visible columns around that gap.
- Attract-demo captions (DATA00 sector 394 #0, page (640,256), palette $3BD0): phrases 謎の白色彗星 / 最強の敵 /
  かりそめの平和 / 忘れられた艦 / 彼方からの声 / まだ見ぬ星 / 希望と絶望 / 出会いと別れ / そして、愛 /
  さらば宇宙戦艦ヤマト ~愛の戦士たち~, built from ~35 small pieces (single kanji, words; vertical phrases one
  character per piece) that fly in. English needs a new layout of the pieces (layout table), not just new
  pixels. Done instead as an English subtitle line at the bottom (user's choice; script/attract.json).

## Heap limit: a hang caused by our code block (2026-11-29)
- Disc 1 chapter A, scene (12, $6F1, 25) ("Hey!! Everyone's here!!", crew at night): its 3D fly-by loads a
  242 KB model (DATA04 sector $A8F, $3C800 bytes, read via $801319B8 from $80134AC4). With our 80/88 KB block
  taken from the heap the read never happened and the game sat on a black screen (test_d1 .. test_f1); the
  original goes on (heap: 620 KB in use, 339 KB left before the model; ours had 247 KB).
- Disc reads: $801319B8(a0 buffer, a1 = file entry $8018154C + 24 * index (+ per-disc table), a2 sector,
  a3 bytes). Logged with tools/redux/plans/playlog.lua (YM_BPADDR=0x801319B8).
- Fix: each disc's program carries only its own subtitles (moviesubs.ONLY_DISC, set by tools/insert.py) and the
  slot is sized to fit (tools/progpatch.py block(): 2 passes): disc 1 54 KB, disc 2 56 KB, disc 3 58 KB.
  JUMP_ADDR stays $800FFFFC. Keep this block as small as possible: the game's own heap margin is thin.

## Menu / battle / system text (DATA00) - 2026-11-29
- Battle screens draw their labels with the main font ($801121AC caches each glyph; menu labels are cached when
  the battle starts, so a glyph log must start BEFORE the battle: tools/glyphcheck.py + plans/glyphlog.lua).
- Most labels are laid out by the game, one 12-px slot per record, left-aligned in boxes sized to the Japanese
  (test_u1: "Nav" -> "N a v"); dialogs place records at fixed x (Yes/No; numbers drawn into gaps, あと__マス).
  So English goes two letters per record: letter-pair pictures (tools/pairfont.py) in font cells English never
  needs (Japanese glyphs 0-768, all 22 chapter fonts) - 611 pairs of 642 free cells used.
- Messages are reached through tables: u32 offsets from a base, then a 0 word, then the messages (the first
  ones may be empty FFFF0000). tools/msgtables.py finds 288 tables by checking every entry lands on a
  well-formed message; they cover all 3,469 scanned messages AND ~900 more the text scan missed (map info
  panels "名称：/効果：", Yes/No confirmations, enemy ship lists...). Files: DATA00 master table entries or entries
  referenced by >= 5 battle files (menu files 2740-2823).
- tools/menutext.py rewrites each file's tables: packs the English into the old message space + the file's zero
  tail, updates table entries; files keep their size. Crew lists use surnames (space; matches the crew panel
  pictures). Box widths ~ Japanese slots + 1 (labels shortened: Nav, Tech, Repair, Build...).
- Checked on screen (test_m1, Redux, font loaded into the state): team tabs, Fire Guns / W-M Gun / Crew,
  Main Gun 1-3 list, Repair / Build, Yamato / Fighters, Comms / Space Map, Wait a Day, Requirements.
- Still Japanese, as PICTURES: 出力強制UP button (interface sheet DATA00 sector 33, also 操縦 自動 砲撃 離脱 目標
  オプション アイテム, ship-type pieces), the MISSION banner of each battle (red brush text), team wheel kanji.
- Also untranslated text found: DATA02 ground-combat controls (17), DATA0Y warp/rest/mining callouts (20, text
  boxes WITH voice: our Y voice subtitles would duplicate them).

## MISSION banners (2026-11-29) - tools/banners.py
- Each battle's opening scene (DATA00 blocks ~7387+) holds a picture list with one 4-bit image at video memory
  (704,256) (palettes $258 red header, $259 white text) and after it a layout table: u32 count + 32-byte pieces
  {tpage $1B, palette, mode, clut, x0 y0 x1 y1 (from screen centre), the same x15 (zoom start), u0 v0 u1 v1 ...}.
  Pieces 1-2 = the MISSION header above/below (image rows 0-15, kept). 30 distinct banners (2 = MISSION FAILED),
  some used by several battles. English redrawn from row 16, one piece per line (or two side by side for a
  line wider than the image), spare pieces emptied. Checked on screen: first battle.

## Missed text found by touring every battle button (2026-11-29)
- The text scan (work/script_ja.txt) missed 53 more texts: the MISSION briefing panels ("タイトル：/成功条件：",
  one per battle), more map info panels, 離脱しますか？, カタパルト. tools/msgtables.seeds(): table search from every
  record run, not just scanned messages (332 tables now). Pair cells: chapter-kanji cells 769-852 added to the
  free list (dialogue is all English), 639 of 722 used.
- Pictures: アナライザー in the crew pop-up (interface sheet #1, u124-180 v48-60) -> Analyzer; the SPACE MAP's
  area name is baked into each battle area's map picture (21 maps, DATA00 every $8800 from $10CC000, label bar
  rows 166-187) -> tools/maps.py.
- Title credit: renderer stack argument 24(sp) = object centre x.

## Reaching any battle on a test disc (2026-11-29)
- A battle starts with the ordinary "load scene" command: entry (0, 535, 97) = the first battle file. The 21
  battle files are listed at DATA00 $15AC (8-byte entries). Test discs: YM_JUMPEXTRA="0,535,97 0,632,100 ..."
  (tools/insert.py) adds them after the 235 disc-1 scenes, so jump 236 + k-1 = battle k from NEW GAME (no MISSION
  banner: that is a separate scene before the battle). From a state taken before the jump (captures/bj2/n40),
  poke the number at $800FFFFC and play on: tools/redux/plans/battlesweep.lua.

## Scene caption cards (2026-11-29) - tools/scenecards.py
- Place/time cards and ship/person introductions are pictures: the bottom strip (or a spare corner) of a scene's
  8-bit background picture, drawn as 32-byte pieces {.., tpage (8-bit), clut, s16 x0 y0 x1 y1 (x from centre),
  the same x15, u0 v0 u1 v1 u1-1 v1-1, code} in the scene's picture data. Palette chunk id = clut - $3980.
  Pixel values: background = the highest index (16-22), letters 1 .. bg-1 dark -> light.
- Lines are often cut into several pieces (by width); several scenes reuse one card.
- tools/capscan2.py finds candidate pieces (8-bit, 10-30 rows); tools/capsheet2.py renders each from the
  picture in its own scene block -> work/captions.json; tools/capview.py contact sheets; the real cards picked
  by eye (captures/capgroups.png). 14 cards; checked in play: scene 10 (Next Day / EDF Science Lab) and scene 11
  (Underground: Old EDF Command HQ) on test_bk.

## Chapter scripts and starting a chapter (2026-11-30)
- Each chapter's script (its scene entries {u32 file, u16 sector, u16 count} in story order, plus control
  data) is a small DATA00 file: A 506, B 507, C 508, D 509, E 510, F 511, G 513, H 514, I 515, J 517, K 518,
  L 519 (disc 1). NEW GAME loads chapter A's into $80031830 through the scene loader ($8010A68C).
- The chapter list is in DATA00 at $1354: 8-byte entries {u32 file 0, u16 sector, u16 count}, chapter A first
  (A's sector at $1358, E's at $1378). DATA00's start is loaded at boot (a save state keeps the old copy).
- Test discs: YM_CHAPSTART=N (tools/insert.py) copies chapter N's entry over chapter A's, so NEW GAME starts
  chapter N the game's own way (prologue, then the chapter). Checked: N=4 starts chapter E (Planet 11 SOS).
  Jumping into a chapter script or the ground-team setup file directly (scene jump) freezes the emulator.
- The chapter number is also a script variable: $8A (halfword at $801E863C + 2*$8A = $801E8750; A=0, B=1).
  Scripts index tables with it (e.g. the space map), so a YM_CHAPSTART disc must also set it: the test plan
  tools/redux/plans/playstates.lua pokes it (YM_CHAP=N) after loading a state. Without it chapter E froze on
  a black screen after the warp briefing (read a scene entry from DATA00's header). Script interpreter:
  $80102B60 (command table $801823EC); scene-load command $8010A45C (arg byte 3 >= $80: index from a variable).

## Second battle group cannot be jumped to (2026-12-01)
- DATA00 $16A8: a second table of 14 battle files {0, sector, count} (sectors 3056 .. 4740, main parts ~280 KB,
  later enemies: Gamilas dive bombers, the carrier Eureka). A scene jump to any of them (test_bt, jumps 257-270)
  ends black or with "LoadAddressError from $8013109C" (the allocator's free-list walk: heap list damaged).
- Same crash on the ORIGINAL program with no code of ours (test_og2: only DATA00's chapter A scene entries pointed
  at (0,3056,145)), so it is the shortcut, not the translation: these battles need state set up by the chapters.
  Checking them needs real play (save states). Their texts come from the shared tables (menutext.py).
- Redux stops completely on such an exception ("First chance exception" in the log, written only when Redux exits).
- tools/redux/plans/jumpdump.lua: jump + screenshot + RAM dump every 2 s (heap checks with tools/heappeak.py).

## Scene jumps on discs 2 and 3 (2026-12-02)
- NEW GAME checks the disc of chapter 0: DATA00 $19E8 = u16 per chapter, the disc it needs (0-based: A-L 0, M-T 1,
  U/W 2). YM_CHAPSTART=N now copies chapter N's disc entry as well as its script entry, so NEW GAME on a disc 2/3
  test build starts that disc's chapter (M = 12, U = 20) with no disc-1 request.
- YM_JUMPFROM=story: the jump fires on the first scene loaded from a file other than DATA00 (the chapter's first
  story scene). Booting straight into a scene (trigger 0,5139) gives garbled text: the chapter font is not loaded.
- Test discs: `YM_JUMPFROM=story YM_CHAPSTART=12 python -X utf8 tools/insert.py 2 f2` (disc 3: 20, `3 f3`).
  Checked in Redux: disc 2 jump to scene 3 (chapter M route briefing) and disc 3 scene 3 (vortex core), English;
  disc 2 NEW GAME without a jump plays chapter M from its start. Teresa's portrait shows as static in her first
  message - the same on the untouched Japanese disc with the same chapter start (test_oc2): the game's own look.

## Disc swaps (2026-12-02) - two bugs found and fixed
- PCSX-Redux cannot test swaps: with the ORIGINAL discs it also keeps asking for the disc after a lid
  open / iso change / lid close. DuckStation can: an .m3u playlist + hotkey SwitchToNextDisc (tools/ds_run.ps1
  -DiscKey = F6; -KeyPad adds keyboard keys to pad 1 when pad 1 is bound to a gamepad only; settings restored).
- After a swap the game carries on with the program and tables it already has (no reboot). Two bugs of ours:
  1. Each disc's DATA00/DATA03 held only its own chapters' English, so chapter M started from disc 1's tables
     showed the original Japanese records drawn with our font = garbage. Now every disc gets the same DATA00 and
     DATA03 with all 22 chapters (tools/insert.py; DATA03 ~25.7 MB of the 27.6 MB padding).
  2. Each disc's program carried only its own subtitles (the 54-58 KB block of the heap fix), so after a swap
     the other discs' movie/voice subtitles were missing (seen: disc 2 -> disc 1, prologue without subtitles).
     Now every program carries all discs' subtitles; shared voice banks (V 7, Y 8, NA 9 on every disc) use a key
     without the disc (voicesubs SHAREDMAX) so they are listed once: block 66 KB (test discs 68 KB with the jump
     table). Heap margin to be confirmed by the sweep (tools/heapsweep.py).
- Checked in DuckStation (release discs work/release/check_dN + test_sw1/sw2 = NEW GAME starts chapter M / U, so
  the game asks for the next disc): 2->1 prologue with subtitles; 1->2 chapter M in English; 2->3 chapter U in
  English. A swap at a chapter end in real play not seen (needs a save at the end of disc 1/2).
- The Y2Dn.BIN check updates the disc byte $801EDA83 on a swap (voice keys found for the new disc).

## CD speed (2026-12-02)
- DuckStation, release disc 1, NEW GAME, screenshot every 2 s for 150 s at CD read/seek speed-up 1 (console)
  and 8 (tools/ds_run.ps1 -CDSpeed): at 8x the game reaches each picture sooner, but every prologue picture and
  every M01 shot carries the same subtitle line at both speeds; none stuck or out of place (captures/cdcmp.png).
  Subtitles are timed from the clip/movie start by the frame counter, not by CD reads.

## Memory sweep results (2026-12-03, 66 KB block; test discs 68 KB)
- tools/heapsweep.py: every scene (all three discs), the 21 battles and 14 recap pages, played 90 s each with a
  RAM dump every 4 s. Least room between the heap's top and our block: disc 1 71 KB (scene 22), disc 2 39 KB
  (scene 15, Dessler's last words; sampled every second: one moment at 39 KB, otherwise >= 157 KB), disc 3 143 KB.
  No crash or hang in any story scene. Results: captures/heap/d1-3.json (+ last screenshot per scene).
- Battle 20 jumped to from DISC 1 crashes (bad scene entry read in SCENEHOOK = the game's own lw): it is a
  chapter T battle; its in-battle dialogue entries name file 19 = DATA0T on disc 2 but DATA0H on disc 1. On
  disc 2 (test_b2, jump 209) it plays fine (150 s, English dialogue, 194 KB free). Test-shortcut artifact.
- Save states must be made fresh after the block size changes: a state from a smaller block lets the game's heap
  overwrite our code (all jumps silently failed in the first try of the sweep).
- Same {file, sector, count} for blocks of two discs (DATA0B and DATA0N block 0, file 13): insert.py now gives an
  entry to the disc whose blocks its neighbouring entries match (chapter N's first scene had chapter B's text).
