"""End credits (staff roll) subtitle strip -> script/voices_end.json (read by tools/voicesubs.py).

The staff roll is a DATA00 "scene": (0, 5432) the full roll with the ending song (END_STR clip at sector 0),
(0, 5406) the short roll (END_STR clip at sector 1706). Its pages (brush-lettered pictures, DATA00 sector 5458)
fade in and out; the roll's script counts them in a byte at $801B8780 (0 between pages), so each page's English
is keyed to that step (tools/voicesubs.py CREDTICK) and shown at the bottom while the page is up; pages with
long name lists get the role only.
Name readings are our reading of the kanji (see docs/DECISIONS.md).

  python -X utf8 -I tools/endcredits.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "script", "endcredits.json")

COMMON = [
    ["Concept/Story: Leiji Matsumoto"],
    ["Main Program: Ikuya Mochida"],
    ["Battle Program: Kenji Nishida\nSub Program: Takahiro Ichiba"],
    ["2D Effects: Rieko Doi\n3D Models/Chars: Junji Kawamoto", "3D Models/Animation:\nToru Mitsumoto"],
    ["Maps/Visuals: Ryoko Inoue,\nNozomi Taniguchi", "Visuals: Yuki Shiroma"],
    ["Script: Satoshi Yamazaki\nSound Work: Ken Kojima"],
    ["2D Graphics/Supervision:\nMichiaki Takahashi", "Game Planning: Takehiko Kishi"],
    ["VOICE CAST\nKodai: Koichi Yamadera", "Yuki: Yoko Asagami\nOkita: Goro Naya"],
    ["Shima: Hideyuki Tanaka\nSanada: Takeshi Aono", "Aihara: Shinji Nomura\nOta: Yoshito Yasuhara",
     "Nambu: Kazuo Hayashi"],
    ["Tokugawa, Sado: Ichiro Nagai\nAnalyzer: Kenichi Ogata", "Kato: Akira Kamiya\nYamamoto: Kojiro Oka"],
    ["Saito: Isao Sasaki\nArakome: Yuji Mitsuya", "Hijikata: Akio Otsuka\nTodo: Tamio Oki",
     "Chief of Staff:\nMahito Tsujimura"],
    ["Miki: Toru Sakura\nAndromeda XO: Yoji Kanda", "Sukune Helm: Takamasa Ohashi\nUzushio: Masayoshi Yamaguchi",
     "Matsushima: Toshiaki Doi\nEDF Captain: Usuke Koenji"],
    ["Dessler: Masato Ibu\nTalan: Koji Yada"],
    ["Zwordar: Osamu Kobayashi\nNazca: Hiroya Ishimaru", "Gorland: Osamu Saka\nZabaibal: Kosei Miyata"],
    ["Goenitz: Ichiro Murakoshi\nLazeller: Kazuyuki Sogabe", "Sabera: Kyoko Hikami\nBarzel: Chikao Otsuka",
     "Mil: Megumi Ogata"],
    ["Soldiers: Kazuyuki Ishikawa,\nNaoki Takamatsu, M. Miyashita",
     "Space Cavalry: Tsuyoshi Mizuki\nMi-kun: Koichi Yamadera"],
    ["Teresa: Junko Iwao\nNarrator: Taichiro Hirokawa"],
]
FULL_EXTRA = [
    ["Mechanical Design:\nKazutaka Miyatake", "Character Design:\nKeisuke Masunaga"],
    ["Animation Director: Yuji Asada", "Animation Supervisor:\nKeisuke Masunaga"],
    ["Key Animation"],
    ["Animation Check: Yoshiyuki Asai\nIn-between: Hana Production"],
    ["In-between Animation:\nKino Production"],
    ["In-between Animation:\nStudio Cockpit"],
    ["In-between Animation:\nStudio Cockpit"],
    ["Color Design & Check:\nTakehiro Ishikawa", "Ink & Paint: Studio Peacock"],
    ["Ink & Paint: Studio Peacock"],
    ["Special Effects"],
    ["Poster Art: Taichi Sasaki", "Digital Compositing:\nYuji Asada, Kayo Oshima"],
    ["Animation Editing: Yuji Asada", "Animation Production Manager:\nMasahiko Watanabe"],
    ["CG Producer: Junichi Doi\nCG Director: Kazutomo Hara", "CG Chief Designer:\nKohei Muramatsu"],
    ["CG Designers", "Opening Movie:\nYasuhiro Hanafusa"],
    ["Music: Hiroshi Miyagawa", "Arrangement/Game Music:\nJoe Goose"],
    ["Sound Producer:\nTetsuhisa Yamada", "Recording Directors:\nYasunori Honda, Hiroyuki Keifu"],
    ["Mixers: Kyosuke Ito,\nTatsuhiro Amano", "Recording Studio: Studio Echo\nRecording: Astro Vision"],
    ["Advisors"],
    ["Development Management:\nSadaaki Ieyumi", "Calligraphy: Naoyoshi Kitaya",
     "Special Thanks: Daichi Kai,\nKenta Mukai"],
    ["Development Control: Takashi\nAoyama, Tomoaki Imanishi"],
    ["Sales: Toshiyuki Hasegawa,\nKoji Senkawa, Fuyuki Nishizawa", "Advertising: Hirotaka\nWatanabe, Katsunori Kubo"],
    ["Executive Director:\nShin Unozawa"],
    ["Producers: Hisaya Yabusaki,\nHiroaki Hori"],
    ["Production Assistance: PD Inc.,\nStudio Cockpit, Studio Peacock"],
    ["Game Development: NK System"],
    ["Produced by Bandai Co., Ltd.\nBEC Co., Ltd. Dev. Dept. 3"],
    ["Director: Takehiko Kishi"],
]
PAGE = (0.3, 5.4)   # a page is up ~5.7 s after its step is set (Redux); its lines share this span


def pages(texts, steps):
    out = {}
    for lines, step in zip(texts, steps):
        a, b = PAGE
        d = (b - a) / len(lines)
        out[str(step)] = [[round(a + k * d, 2), round(a + (k + 1) * d, 2), t] for k, t in enumerate(lines)]
    return out


def main():
    import sys
    sys.path.insert(0, HERE)
    import moviesubs
    import voicesubs
    full = [["In 2201, the Yamato set out\non an eternal journey..."]] + COMMON + FULL_EXTRA
    data = {
        "_note": "made by tools/endcredits.py - edit there. scene 'file:sector' -> {page step: lines}",
        # short roll: page 1 has no step (0, as between pages: CREDTICK starts step 0's lines at the first frame
        # after the load, so they are timed from the scene load; up 4.3-9.0 s in Redux), page n = step n - 1; full roll: page 1 = step 1, page n = step n + 1 (Redux)
        "0:5406": dict(pages(COMMON[1:], range(1, 17)), **{"0": [[4.8, 8.8, COMMON[0][0]]]}),
        "0:5432": pages(full, [1] + list(range(3, 3 + len(full) - 1))),
    }
    for k, v in data.items():
        if not k.startswith("_"):
            for lines in v.values():
                for _, _, t in lines:
                    moviesubs.wrap(t, voicesubs.WIDTH)
    json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(OUT, {k: len(v) for k, v in data.items() if not k.startswith("_")}, "pages")


if __name__ == "__main__":
    main()
