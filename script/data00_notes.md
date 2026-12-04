# data00 translation notes (data00_en.json)

586 strings from work/data00_unique.txt. Names per docs/translation_brief.md, battle-screen terms per
..\docs\GLOSSARY.md (Main Gun 1-3, Sub Gun 1/2, AA Guns, Bow Torpedo, Shock Gun, Sick Bay, Machine Shop,
Pilots' Room, Quarters, Launch Bay, Move Crew, Repairs, Production, Launch, Wait a Day, Pick Repair, Working,
Out of Action, Pulse Laser Guns, Main Machine Shop, Aft Launch Bay, Yamato Hull / Main Hull, W-M Engine).
Label length counted as letters only (spaces and punctuation not counted), max 16.

## Split sentences ("...ま" + "す。" / "した。")
The stems (主砲・副砲の攻撃力が上がりま etc.) are written in headline style with no final period:
"Main and sub gun attack up", "Crew healing 2x faster", "Items can no longer be produced". This reads correctly
whether the game adds "す。" (it will happen / it happens) or "した。" (it happened). Both endings are translated
as "." only, so the result is e.g. "Main and sub gun attack up." Multi-line stems keep their "/" and the English
second line continues the sentence in lower case ("AA gun attack up,/main and sub gun attack back to normal.").
If the engine ever shows a stem without an ending, it still reads fine. Some stems are long (up to ~40 letters on
one line, e.g. "Main and sub gun accuracy back to normal"); if the window is narrow, the fallback is
"Main+sub gun ..." (the "+" is allowed).

## Lines I was unsure of
- 森（１）/森（２） (voice-sample menu) and 森 (crew list): "Mori (1)", "Mori" per the surname-only rule. Game 1's
  lists used "Yuki" for her; switch to "Yuki" if preferred (雪１/雪２ are "Yuki 1/2" as in the Japanese).
- 目覚ましボイス: "Alarm Voices" (special-options item; literally "wake-up alarm voices").
- 無人: "Unmanned" (appears in the ship/commander list; could also mean "Vacant"/"None").
- 交戦受諾: "Accept Battle"; 宣戦布告: "Declare War"; 通信圏維持: "Stay in Range" - order labels, exact effect unseen.
- 探信 (comms command, lets you scan a HEX): "Scan".
- 敵に通信者を狙わせます。(help for 宣戦布告): "Make the enemy target the caller."
- 光学測定可能 (Planet Sosanar panel): "Optical sighting OK" (radar presumably blocked).
- 誘導ビーコン: "Decoy Beacon" (its effect is "enemies target the leader", so a lure, not a guide).
- 反重力感応機: "Anti-Grav Device" / message "Anti-Gravity Device" (literal: anti-gravity sensor).
- グラビート (space sub-battleship): "Gravito"; メダルーザ: "Medalusa"; デスバテーター: "Deathbatator" - romanizations
  without an official English; check against the brief if the owner has a preference.
- アルデバランの火球: "Fireball" (17 letters needed for "Aldebaran Fireball").
- あとマス: "HEX left" (moves remaining; number presumably inserted by the game - position may need a check).
- ／ alone (576e38) and in 損傷／ 状態／ 残弾／: the ASCII "/" is reserved for line breaks, so these use ":"
  ("Dmg:", "Cond:", "Ammo:", lone ":"). If the lone ／ is used as "level 1／6", "/" would read better - check in game.
- 艦用アイテムです。生産レベル： / 艦載機用...: "Ship item. Prod. level: " with a trailing space, because the level
  digit that follows comes from the next string ("1/Repairs 50% of ship damage.").
- 加藤／山本機: "Kato or Yamamoto" (the fighter flown by whichever of the two; ／ not usable).
- 白兵戦 "Ground Combat", 白兵隊編成 "Ground Team Setup" (Game 1 used "Ground Team" for 白兵戦中).
- 艦底部垂直発射爆雷, 艦底部垂直投下爆雷 and 底部空間爆雷 are all "Depth Charges" (three names for the same keel weapon).
- その他 crew group: "Others"; joining message "Hajime Saito has joined/the crew (Others)."
- 大破状態: "Critical Damage".

## Shortened labels (long form)
| Japanese | Label | Longer form |
|---|---|---|
| 徳川彦左衛門 | H. Tokugawa | Hikozaemon Tokugawa |
| 宇宙戦艦ヤマト | Yamato | Space Battleship Yamato |
| 艦隊旗艦アンドロメダ | Andromeda | Fleet Flagship Andromeda |
| 防衛軍主力戦艦 / 巡洋艦 | EDF Battleship / EDF Cruiser | EDF Main Battleship / EDF Cruiser |
| 防衛軍突撃駆逐艦 | EDF Destroyer | EDF Assault Destroyer |
| パトロール艦うずしお | Uzushio | Patrol Ship Uzushio |
| 戦闘空母まつしま | Matsushima | Battle Carrier Matsushima |
| 巡洋艦すくね / 戦艦さつま | Sukune / Satsuma | Cruiser Sukune / Battleship Satsuma |
| 高速中型空母エウレカ | Eureka | Fast Medium Carrier Eureka |
| 零式宇宙艦上戦闘機 | Type 0 Fighter | Type 0 Space Fighter |
| シームレス装甲戦闘機 | Seamless Fighter | Seamless-Armor Fighter |
| 斎藤コスモタイガー | Saito's Tiger | Saito's Cosmo Tiger |
| 中距離/遠距離攻撃型戦闘衛星 | Mid-Range Sat. / Long-Range Sat. | Mid-/Long-Range Attack Satellite |
| 防衛軍実験型戦艦 / 巡洋艦 | EDF X-Battleship / EDF X-Cruiser | EDF Experimental Battleship / Cruiser |
| ガミラス駆逐巡洋艦 | Gamilas Destroyer | Gamilas Destroyer-Cruiser |
| ガミラス攻撃空母 | Gamilas Carrier | Gamilas Attack Carrier |
| 高速中型空母 | Fast Carrier | Fast Medium Carrier |
| 潜宙艦 / 潜宙戦艦 | Space Sub / Sub Battleship | Space Submarine / Space Submarine Battleship |
| 潜宙戦艦グラビート | Gravito | Space Sub-Battleship Gravito |
| 艦隊旗艦メダルーザ | Medalusa | Fleet Flagship Medalusa |
| イーターⅡ迎撃戦闘機(/号機) | Eater II Fighter / Eater II/Unit | Eater II Interceptor |
| ガミラス急降下爆撃機 | Gamilas Bomber | Gamilas Dive Bomber |
| 長距離迎撃ミサイル | L-R Interceptor | Long-Range Interceptor Missile |
| 長距離追尾ミサイル | Homing Missile | Long-Range Homing Missile |
| 迎撃ミサイル | Interceptor | Interceptor Missile |
| カモフラージュ砲台 | Camo Battery | Camouflaged Battery |
| 巨大光子砲要塞 | Photon Cannon Fort | Giant Photon Cannon Fortress |
| 大戦艦改 / 高速駆逐艦改 / 巡洋艦改 | Great BB Mk.II / Fast Dest. Mk.II / Cruiser Mk.II | Modified Great Battleship / Fast Destroyer / Cruiser |
| 白色彗星帝国都市 | Comet Empire City | City of the White Comet Empire |
| 彗星帝国軍兵士 | Comet Soldier | Comet Empire Soldier |
| 前衛艦隊司令・ナスカ | Commander Nazca | Vanguard Fleet Commander Nazca |
| 艦隊司令・バルゼー | Admiral Barzel | Fleet Commander Barzel |
| ガミラス総統デスラー | Leader Dessler | Dessler, Leader of Gamilas |
| ガニメデ基地士官 | Ganymede Officer | Ganymede Base Officer |
| 第二艦橋緊急操舵席 | Emergency Helm | Second Bridge Emergency Helm |
| 中央コンピュータ室 | Computer Room | Central Computer Room |
| 艦砲制御室 | Gun Control | Gun Control Room |
| 波動エンジン機関室 | Engine Room | Wave-Motion Engine Room |
| 多弾頭攻撃宇宙魚雷 | Multi-Warhead Torp. | Multi-Warhead Torpedo (used in messages) |
| 垂直軸長射程ミサイル | Long-Range Missile | Vertical Long-Range Missile |
| 波動エネルギーパック / 増幅器 | W-M Energy Pack / W-M Amplifier | Wave-Motion Energy Pack / Amplifier (messages) |
| 電磁チャフ散布装置 | Chaff Dispenser | EM Chaff Dispenser (messages) |
| 反重力感応機 | Anti-Grav Device | Anti-Gravity Device (messages) |
| 空間磁力メッキ | Magnetic Mirror | Space Magnetic Mirror (messages) |
| 緊急修理ユニットα/β | Repair Unit Alpha/Beta | Emergency Repair Unit Alpha/Beta |
| タキオン波動推進機関 | Tachyon Engine | Tachyon Wave Engine |
| タキオン波動収束砲 | Tachyon Cannon | Tachyon Wave Cannon |
| 三連装４６糎衝撃波砲 etc. | 46cm Shock Gun x3 | Triple 46cm Shock Gun |
| 煙突ミサイル | Missiles | Smokestack Missiles (glossary list form) |
| 地球－火星間防衛圏 | Earth-Mars Defense | Earth-Mars Defense Zone |
| 火星－木星間小惑星帯 | Asteroid Belt | Mars-Jupiter Asteroid Belt |
| 大宇宙気流帯 / 出口 | Space Currents / Current Exit | Great Space Current Belt / Space Current Exit |
| 牡牛座の２つの海峡 | Taurus Straits | The Two Straits of Taurus |
| 土星圏・フェーベ軌道 | Phoebe Orbit | Saturn Sphere: Phoebe Orbit |
| 土星近海・絶対防衛圏 | Saturn Defense | Near Saturn: Absolute Defense Zone |
| 木星圏・ガニメデ近海 | Near Ganymede | Jupiter Sphere: Near Ganymede |
| 地球圏・対都市帝国戦 | City Empire Battle | Earth Sphere: Battle with the City Empire |
| 地球圏・最後の戦い | The Final Battle | Earth Sphere: The Final Battle |
| 小犬座プロキオン宙域 etc. | Procyon Sector | Procyon Sector (Canis Minor) |

Item names inside 『』 messages use the longer form in double quotes; lists use the short label.
