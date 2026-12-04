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
