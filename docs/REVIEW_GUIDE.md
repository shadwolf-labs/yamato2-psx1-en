# How to review a test disc

1. Open DuckStation, File > Start Disc, choose the disc:
   - disc 1: `Game 2\test_f1\Saraba_f1_d1.cue` (scene list docs/scenes_d1.md)
   - disc 2: `Game 2\test_f2\Saraba_f2_d2.cue` (docs/scenes_d2.md)
   - disc 3: `Game 2\test_f3\Saraba_f3_d3.cue` (docs/scenes_d3.md)
2. NEW GAME.
   - Disc 1: the prologue (narrated, with subtitles) and movie M01 play first, then the first bridge scene.
   - Discs 2 and 3 (test discs only): NEW GAME starts that disc's first chapter (M on disc 2, U on disc 3)
     instead of asking for disc 1.
3. To start at another scene: Tools > Cheat Manager, add a cheat with the code `800FFFFC 00NN` where NN is the
   scene number in hexadecimal from that disc's scene list (scene 3 = 0003, scene 12 = 000C, scene 20 = 0014).
   Turn it on, then NEW GAME: the game goes to that scene instead of the chapter's first one (on disc 1 after
   the prologue and M01).
   It jumps once per power-on: to try another scene, change the number and reset (System > Reset).
   After the chosen scene the game carries on with the chapter's normal order from the start, so only the
   chosen scene counts. Scenes reached this way may miss things the earlier chapters set up (e.g. a portrait
   or an item), so tell me if something looks odd and I check it against the Japanese.
4. Tell me the scene numbers and what to change; I log it in REVIEW_LOG.md.

Test discs are for checking only; the release will be patches without the jump code.
