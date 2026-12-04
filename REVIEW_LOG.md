# Review log

Your feedback on each review, newest last.

## 2026-11-28 - Review 1: first bridge scene (test_a1, chapter A block 0)
User feedback:
- Wording and look of the text: "outstanding". No wording changes.
- Letters should appear a touch faster (typing speed).
- Title screen: do it like Iscandar - the voice heard on the title screen subtitled at the top, the title shown
  translated the same way, title "Farewell to Space Battleship Yamato, Soldiers of Love" (fit if possible),
  attribution at the bottom like Iscandar.
Status: open (to do: typing speed, title screen).

## 2026-11-28 - Title screen (test_t5/t6)
- User: likes the pink glow on "Soldiers of Love"; wants it right-aligned so the last letter ends under the O of
  YAMATO (not centred over the menu). Done (test_t6, measured 265 vs 264).
- User: typing speed option 3 (Iscandar's pace, 2 frames per letter). Done (test_a3).
- Next per user: movie subtitles (Whisper, as in Iscandar), title-screen voice subtitles, attribution line.

## 2026-12-03 - Movie lines checked by ear (work/review/index.html, tools/moviereview.py)
- M06A (Yamato's dock flooding, was left without subtitles): user hears "sa-ye joushou ... sa-ye konkyuh
  koyabus" = 水位上昇 ... 水位、艦橋を越えます; "konkyuh" (艦橋, bridge) is said just as the bridge goes under.
  Now subtitled: 0:01.6 "Water level rising. Flooding." / 0:04.6 "Water level is passing the bridge." (user:
  the middle word is "flood"). Status: in script/movies.json, not yet built.
- M03 first line (0:02.3): the picture is a sunset, no city lights. Now "Captain Okita, look. Look at the
  sunset." (the garbled Whisper "ano chouhai..." likely 夕日 / 夕焼け). Status: in script/movies.json, not yet built.
- M06: confirmed as is (nothing said before 0:09; "Both engines ahead, point five" x2 and "Yamato, moving out
  into the sea" right).
- M07 0:14 "Wave-Motion Engine pressure rising. Energy charge at 120 percent.": confirmed as is.
- M07 0:55: user hears "su... zenkai" as the Yamato breaks free of the sea = 出力全開: added "Full power!"
  (0:55.3-0:57.0). After 1:08 it is singing: no subtitles. Status: in script/movies.json, not yet built.
- M12: user hears "ganban sohchaku" while rocks are attached to the ship = 岩盤装着 (attach rock / asteroids);
  "gun mount" -> "asteroid shield": "Attach/Attaching the asteroid shield!", "Rotate/Rotating the asteroid
  shield!" (岩盤回転). Status: in script/movies.json, not yet built.
- M12 0:25-0:31 is silent (user): removed the third "Rotate the asteroid shield!" (0:26.4) and "Fire, fire,
  fire!" (0:27.7) - both were Whisper inventions. Status: in script/movies.json, not yet built.
- M29 0:04 "Farewell, Yamato. May you rest in peace.": confirmed as is.
- M29 0:35: user hears "hot entai hai-issiyo" as the Yamato is about to ram Dessler's ship head-on =
  反転、退避せよ: added "Turn about! Evade!" (0:35.5-0:38.2). Status: in script/movies.json, not yet built.
- M31 0:13-0:23 (warm-up clip, "But what cause could you have in this battle?" / "The Yamato was strong..."): right as is.
- M31 3:15 "Listen, Kodai." / "Aim for the core at the center of the Comet Empire's vortex.": right as is.
- M31B 0:13 "Mir, where are you going?": right as is (name Mir confirmed).
- M31B 2:17: Kodai says "soto" to Dessler = 総統: added "Leader..." (2:17.4-2:19.0), after "My war is over."
  Status: in script/movies.json, not yet built.
- M34 0:25 "...at 2 o'clock from the Yamato: an outlet!": right as is.
- M34 0:33-0:43: no "Damn"; someone repeatedly calls the glasses-wearing crewman thrown by the blast: "shimai" =
  新米 (shinmai, Hyota Arakome's nickname). Added "Rookie! Rookie!" / "Rookie!" / "Rookie!" (as the story text
  calls him). Status: in script/movies.json, not yet built.
- M35 "Yamamoto!" x3: right (Kodai calling the fighter pilot Akira Yamamoto, whose plane is about to blow up).
- M37 0:04: 心臓には当てるなよ - he is shot repeatedly while setting the explosives: "Don't hit the core!" ->
  "Almost there! Just don't hit my heart!" (user OK). Status: in script/movies.json, not yet built.
- M37B 0:13: the speaker addresses Sanada; 技師長 = "Science Officer" (glossary), not "Chief Engineer"
  (Tokugawa's title). Now "Science Officer! Hurry, but don't rush. Be precise!". Status: not yet built.
- M37B 0:37 "Sir... thank you...": right as is (user: comes across great).
- M39 0:14: the engineer, dying at his console in the burning engine room: "anchin sterotickah skash kokori sooh
  nash" = エンジン出力低下...しかし、ここは異常なし: added "Engine output falling... but all's well here..."
  (0:14.8-0:23.3). Status: in script/movies.json, not yet built.
- M40 0:41-0:47: speaker is Zwordar (green skin, white hair); "Teresa... You were alive?" / "Cease fire! Turn 180 degrees!" fit as is.
- M41 0:34 "That's what makes you Susumu Kodai... my...": right as is. All 22 review items done.
  All changes above built into test_f1/f2/f3 and checked on screen (2026-12-03).
