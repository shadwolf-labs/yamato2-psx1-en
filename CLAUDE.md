# Saraba Yamato PSX translation - project guide

English fan translation of the Japanese PlayStation game *Saraba Uchuu Senkan Yamato - Ai no Senshi-tachi*
(3 discs, SLPS-02761/02762/02763). Translation only, not a port: it stays a PlayStation game, released as one
xdelta patch per disc. Done the same way as the finished Iscandar translation in the parent folder
(`..\CLAUDE.md`, `..\NOTES.md`, `..\docs\`); do NOT modify that project, copy what we need.

## The user
- Not a programmer. Plain English, no jargon unless explained. Short reports; say clearly what you need from them.
- Decisions: give the options, what each means for the game, and a recommendation with reasons.
- Never claim something works without proof: check in the emulator (screenshots, recordings, memory checks),
  say how it was checked, and what is confirmed vs assumed.
- Ask before deleting or discarding anything, except: once a new test disc is confirmed good, delete the older
  test discs (test_*/) it replaces.

## Ground rules
- Never modify the original .bin/.cue files (in this folder). Every test disc is a new copy.
- Only translation-related changes to the game.
- Must work on a real PlayStation and at different CD speeds: no emulator-only tricks; respect timing and memory
  limits. Disc swapping must keep working.
- Wording: follow the Star Blazers dub where a scene matches it (this is the "Comet Empire" story). Dessler stays
  Dessler; "Cosmo DNA"; Japanese names; the Iscandar glossary (..\docs\PLAN.md) for everything shared. Ask about
  other recurring names. All decisions: docs/PLAN.md.
- "Translation by shadwolf-labs" on the title screen of every disc.
- Subtitle all voiced speech that has no on-screen text (movies and in-game voice), not song lyrics. If our text
  overlaps the game's own captions, put a black box behind ours rather than moving it.
- Whole script in script/Saraba_script.xlsx (Japanese, English, where it's used) - not in git (holds game text).
- Git: user shadwolf-labs, email 344594856+shadwolf-labs@users.noreply.github.com. Commit after each working step.
  Disc files and anything extracted from them (work/, captures/, test discs, states) stay out of git.
- Release: one xdelta patch per disc against the Redump .bin files, public GitHub repo under shadwolf-labs
  (name to be confirmed by the user), v1.0.
- Reviews: at most two scenes at a time; a whole group's pending changes reviewed together; scene jumps (test
  builds only) for each scene; cutscenes first, then gameplay dialogue; log feedback in REVIEW_LOG.md.

## Every task
- At the end of every task, update docs/progress.md (finished, learned, didn't work, next step) without being asked.
- Working unattended: don't stop to ask. Take the option most consistent with docs/PLAN.md and the user's
  decisions, log it in docs/DECISIONS.md with how to reverse it, note anything only the user can decide in
  docs/progress.md, and move on.

## Folder layout
- `NOTES.md` - technical findings (formats, addresses, how things work). Read first.
- `docs/PLAN.md` phases and open decisions; `docs/progress.md`; `docs/DECISIONS.md`; `REVIEW_LOG.md`.
- `tools/` - our tools (Python 3 + Lua), copied from Iscandar and adapted. `tools/paths.py`: emulators etc.
  (shared from ..\..\Space Griffon\tools\ext) and the three discs (YM_DISCNO=1/2/3, default 1).
  `tools/redux.py` + `tools/redux/` scripted PCSX-Redux runs; `tools/ds_run.ps1` DuckStation runs.
  Many copied tools still hold Iscandar addresses/formats: check before use.
- `script/` - character table (chars.json), translation. `docs/` - plan and logs.
- Not in git: `work/disc1-3` (all disc files), `work/audio` (movie/voice audio, Japanese transcripts),
  `captures/` (screenshots, dumps, save states), test discs.
- Run Python as `python -X utf8 -I tools/X.py` (Japanese output); tools that use Pillow/numpy run without -I.
  Redux needs `--bios us` (JP BIOS hangs in Redux).

## Release patches: keep the game's own data out (rule from the user, 2026-12-24)
**Why:** the old `tools/vcdiff.py` / `tools/release.py` only recognised unchanged data at the same offset or in whole
2048-byte sectors. When a file inside a packed archive changes size, everything after it shifts by a few bytes, nothing
lines up any more, and the patch carries the rest of the archive. Battle Orchestra's patch was 212 MB for 4.6 MB of
real changes. That hands out the game's original data, so it must not be released.

- **Make every release patch with `tools/smallpatch.py`** (Python 3 + numpy; its header explains it), not with the old
  matching in vcdiff.py / release.py. If release.py is used for the README and checksums, make it call smallpatch.py.
  `python -X utf8 tools/smallpatch.py make ORIGINAL TRANSLATED PATCH`
- **It needs the xdelta3 program to make the smallest patch** (on the PATH, or `xdelta3.exe` next to smallpatch.py). Without
  it the built-in search is used: also correct, but on some discs far bigger (Yamato PS2 game 1: one file 53 MB instead
  of 4 MB). Version 3.0.11 (github.com/jmacd/xdelta-gpl) was put in tools/ on 2026-12-24 with the user's OK. Never commit
  xdelta3.exe to the repo (it is listed in .git/info/exclude).
- It rebuilds the disc from the patch, compares it, and lists which disc files the new bytes are in. **Read that list.**
  Release only if it says YES, there is no WARNING, and the size makes sense for what was translated.
- **Never re-encode a movie** or put movie data in a patch. English over a movie is drawn by the game while the original
  movie plays; the movie files stay byte-identical. If that isn't possible, stop and ask the user.
- If a patch is much bigger than the text and pictures that changed, find out why before releasing. (Repacking an
  archive: keep every unchanged file's packed bytes exactly as they were.)
- Also apply the finished patch once with Delta Patcher to a copy of the original image and compare the checksum.
- If this game's patch is in `Downloads\claude\Small patches\` (`plan.json` or `plan2.json`): the file on GitHub was replaced on 2026-12-24 with
  a small one of the same name and version (the translated disc and its checksums did not change). The bigger patch
  in this game's own release folder is out of date: don't upload it.
- READMEs on GitHub were edited directly on 2026-12-24 (an "Also known as" line): `git pull` before the next push.
