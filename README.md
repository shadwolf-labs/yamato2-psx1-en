# Saraba Uchuu Senkan Yamato: Ai no Senshi-tachi (PlayStation) — English Translation

An English fan translation of *Saraba Uchuu Senkan Yamato: Ai no Senshi-tachi* (さらば宇宙戦艦ヤマト 愛の戦士たち,
"Farewell to Space Battleship Yamato: Soldiers of Love", Bandai, 2000, SLPS-02761/02762/02763, three discs) for the
Sony PlayStation, by **shadwolf-labs**. The game retells the 1978 film, the story the Star Blazers dub calls
"The Comet Empire".

**Also known as:** Farewell to Space Battleship Yamato, Star Blazers: The Comet Empire. **Platform:** PlayStation (PS1 / PSX).

**Current version: 1.0** (3 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![Title screen](screenshots/title.png)
![In-game dialogue](screenshots/dialogue.png)
![A movie with English subtitles](screenshots/movie_subtitles.png)
![The battle menus](screenshots/battle_menu.png)
![A chapter-end recap page](screenshots/recap.png)

## Translated

- All story dialogue in all 22 chapters (about 4,000 messages)
- Menus, battle and system text: team menus, weapons, repairs, production, crew moves, comms, space-map panels,
  mission briefings, save/load and options screens, the Special Options gallery
- Pictures with Japanese text, redrawn in English: the title logo ("Farewell to Space Battleship Yamato,
  Soldiers of Love"), the 30 MISSION banners, interface labels, space-map area names, the chapter-end recap
  pages, scene captions (places, dates, introductions), the disc-change screen
- English subtitles for every voiced movie, the narrated prologue, chapter-end narration, battle voices,
  Teresa's voice on the title screen and the Alarm Voices (songs are not subtitled)
- The opening's staff credits and the demo's captions as subtitles; the ending staff rolls with an English strip
- "Translation by shadwolf-labs" on the title screen of every disc

Names follow the Japanese original (Kodai, Okita, Teresa, Zwordar, Gamilas ...); Dessler and the "Cosmo DNA"
follow the Star Blazers dub. The same choices as the shadwolf-labs translation of *Haruka naru Hoshi Iscandar*.

## Patching

One patch per disc. Each applies to the Redump dump of that disc:

| Your copy (Redump) | Patch |
|---|---|
| `Saraba Uchuu Senkan Yamato - Ai no Senshitachi (Japan) (Disc 1).bin` | `Saraba Uchuu Senkan Yamato - Ai no Senshitachi (Japan) (Disc 1) [English 1.0].xdelta` |
| `Saraba Uchuu Senkan Yamato - Ai no Senshitachi (Japan) (Disc 2).bin` | `Saraba Uchuu Senkan Yamato - Ai no Senshitachi (Japan) (Disc 2) [English 1.0].xdelta` |
| `Saraba Uchuu Senkan Yamato - Ai no Senshitachi (Japan) (Disc 3).bin` | `Saraba Uchuu Senkan Yamato - Ai no Senshitachi (Japan) (Disc 3) [English 1.0].xdelta` |

Apply each patch to its `.bin` with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another
xdelta patcher, and keep your `.cue` next to the patched `.bin`. A patch refuses a file that is not the right dump.
Patch all three discs: the game changes discs during the story.

Checksums of the `.bin` files before patching (Redump):

| Disc | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| 1 (SLPS-02761) | 566,991,936 | 06913B9C | d9ee508d7f2679fef38f3fd39783757b | e7852330f45228d9539345d7b0265274b44a5f88 |
| 2 (SLPS-02762) | 673,424,640 | 9488096E | 60f65c590c45024d3c5eeec1b1e15f27 | 608046c4fd473177e6b507a9d81d848239fab835 |
| 3 (SLPS-02763) | 581,992,992 | E7282712 | 2fcb5036e25939621f8ecb962af7145c | 97711e99d92bbd1466ac54d4556684b9cd84234a |

After patching: see the release's `README.txt` for the checksums of each patched `.bin`. The patches were tested
with Delta Patcher.

The patched game is meant to run on a real PlayStation; it was tested in PCSX-Redux and DuckStation, including
disc changes.

## Known limitations

None known.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow). No
game data is included in this repository. Put the three Redump `.bin`/`.cue` files in the project folder,
extract the disc files to `work/disc1` .. `work/disc3` (`tools/disc.py`), then
`python -X utf8 -I tools/release.py VERSION` builds the three discs and makes the patches in `work/release/`.
[`NOTES.md`](NOTES.md) describes the game's formats and the techniques used.

## Credits

Translation and hacking: shadwolf-labs.
Fonts: DejaVu (see `tools/fonts/LICENSE_DEJAVU`).
*Saraba Uchuu Senkan Yamato* © Leiji Matsumoto / Tohokushinsha / Bandai Visual / Bandai 2000. This is an
unofficial fan project, not affiliated with the rights holders. Please own the original game.

## Version history

- **1.0** (2026-12-03): first release.
