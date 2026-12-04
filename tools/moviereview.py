"""Review page for the movie lines nobody has checked by ear (script/movies_notes.md, the "(?)" items).

Makes work/review/: each movie concerned as an .mp4 (picture + sound, 2x size), our English as a .vtt subtitle
track, what Whisper heard (both runs) as a second, Japanese track, and index.html: one card per uncertain line
with a "Play this bit" button, the question in plain words, and answer buttons + notes (kept in the browser and
copied out with "Copy my answers"). Game data: work/ stays out of git.

  python -X utf8 tools/moviereview.py          then open work/review/index.html in a browser
"""
import html
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths

OUT = os.path.join(paths.ROOT, "work", "review")
DISC = {}          # movie -> (disc, folder)
for d in (1, 2, 3):
    for root, _, files in os.walk(paths.discdir(d)):
        for f in files:
            if f.upper().endswith(".STR") and re.match(r"M\d", f):
                DISC[f[:-4].upper()] = os.path.join(root, f)

# (movie, from s, to s, question). The time span is what "Play this bit" plays.
ITEMS = [
    ("M06A", 0, 30, "We left this movie WITHOUT subtitles: the computer only heard garble (maybe a dock announcement, "
                    "\"water level rising...\"). Is anyone speaking? If so, can you make out what is said?"),
    ("M03", 0, 8, "The first line was unclear to the computer. We guessed Sado says \"Captain Okita, look. Look at the "
                  "city lights.\" Does that fit what you hear and see?"),
    ("M06", 0, 19, "Whole movie. Before 0:09 the computer heard \"switch on\" / \"download\" (we left it out). Then "
                   "\"Both engines ahead, point five\" (order and repeat) and \"Yamato, moving out into the sea\". "
                   "Is anything missing or wrong?"),
    ("M07", 12, 26, "\"Wave-Motion Engine pressure rising. Energy charge at 120 percent.\" Is \"pressure rising\" right?"),
    ("M07", 46, 80, "After \"Yamato, launch!\" (0:45) nothing is subtitled. The computer heard maybe \"full power\" at "
                    "0:55 and, after 1:08, either nonsense or \"Wave-Motion Engine, ignition / Andromeda, launch\". "
                    "Is anyone speaking here, and what?"),
    ("M12", 4, 18, "The computer heard \"ganban\" (unknown word); we wrote \"gun mount\": \"Attach the gun mount!\" / "
                   "\"Rotate the gun mount!\", each repeated as an acknowledgement. Does that fit?"),
    ("M12", 25, 31, "\"Rotate the gun mount!\" then \"Fire, fire, fire!\" (only one computer run heard the second). "
                    "Is \"Fire, fire, fire!\" really said?"),
    ("M29", 2, 12, "\"Farewell, Yamato. May you rest in peace.\" We assumed the enemy commander says this. Right "
                   "speaker? (Subtitles don't name speakers, so this only matters if the line itself is wrong.)"),
    ("M29", 30, 42, "Left out: around 0:35 the computer heard something like \"Start generating! Discharge!\". Is "
                    "there a line here worth subtitling?"),
    ("M31", 13, 23, "Dessler/Kodai duel. \"Listen, Kodai.\" at 3:15 is below; this first bit is just to get used to "
                    "the voices - skip it if you like."),
    ("M31", 193, 213, "At 3:15 the computer heard \"good resolve\"; we wrote \"Listen, Kodai.\" (as in the other "
                      "version of this scene) and \"Aim for the core at the center of the Comet Empire's vortex.\" "
                      "Does it fit?"),
    ("M31B", 10, 19, "\"Mir, where are you going?\" The computer heard \"Birgun\"; we read it as Mir (the Comet "
                     "Empire's observer on Dessler's ship in the film). Right name?"),
    ("M31B", 134, 142, "Left out: around 2:17 something like \"Leader\" or \"Sado\" - speaker unclear. Is there a "
                       "line here?"),
    ("M34", 22, 32, "\"40 degrees to port, at 2 o'clock from the Yamato: an outlet!\" Is \"an outlet\" right "
                    "(a vent / exhaust opening on the enemy fortress)?"),
    ("M34", 32, 45, "Left out: 0:33-0:43, maybe \"Damn!\" (shimatta). Is there a line here?"),
    ("M35", 38, 63, "Kodai shouts \"Yamamoto!\" three times (one computer run heard \"Yamato\"). Yamamoto or "
                    "Yamato?"),
    ("M37", 3, 11, "\"Almost there! Don't hit the core!\" (literally \"don't hit the heart\"). Does it fit?"),
    ("M37B", 11, 18, "\"Chief Engineer! Hurry, but don't rush. Be precise!\" The computer heard \"gisuchou\"; we read "
                     "it as Chief Engineer (Sanada is called that in our script). Right?"),
    ("M37B", 35, 42, "\"Sir... thank you...\" (the Japanese is \"taichou\" = squad leader). Is \"Sir\" fine?"),
    ("M39", 2, 25, "Only the first line is subtitled. Around 0:14 the computer heard garble (\"engine... ... but "
                   "nothing here\"). Is there a second line worth subtitling?"),
    ("M40", 39, 49, "\"Teresa... You were alive?\" and \"Cease fire! Turn 180 degrees!\" - who speaks? Do the "
                    "lines fit?"),
    ("M41", 32, 42, "Yuki dies mid-sentence: \"That's what makes you Susumu Kodai... my...\" Does it fit?"),
]


def secs(t):
    m, s = t.split(":")
    return int(m) * 60 + float(s)


def vtt_time(x):
    return "%02d:%02d:%06.3f" % (x // 3600, x % 3600 // 60, x % 60)


def srt(path):
    if not os.path.exists(path):
        return []
    out = []
    for block in open(path, encoding="utf8").read().strip().split("\n\n"):
        lines = block.strip().split("\n")
        if len(lines) >= 3 and "-->" in lines[1]:
            a, b = [x.strip().replace(",", ".") for x in lines[1].split("-->")]
            ta = sum(float(p) * m for p, m in zip(a.split(":"), (3600, 60, 1)))
            tb = sum(float(p) * m for p, m in zip(b.split(":"), (3600, 60, 1)))
            out.append((ta, tb, " ".join(lines[2:])))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    subs = json.load(open(os.path.join(paths.ROOT, "script", "movies.json"), encoding="utf8"))
    cards, cues = [], {}
    for movie in sorted({m for m, *_ in ITEMS}):
        mp4 = os.path.join(OUT, movie + ".mp4")
        if not os.path.exists(mp4):
            subprocess.run([paths.FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", DISC[movie],
                            "-vf", "scale=640:448:flags=lanczos", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", mp4], check=True)
        en = ["WEBVTT", ""] + ["%s --> %s\n%s\n" % (vtt_time(secs(a)), vtt_time(secs(b)), t)
                               for a, b, t, *_ in subs.get(movie, [])]
        open(os.path.join(OUT, movie + ".en.vtt"), "w", encoding="utf8").write("\n".join(en))
        ja = ["WEBVTT", ""]
        for run, folder in ((1, "movies"), (2, "movies2")):
            for a, b, t in srt(os.path.join(paths.ROOT, "work", "audio", folder, movie + ".srt")):
                ja.append("%s --> %s\n[%d] %s\n" % (vtt_time(a), vtt_time(b), run, t))
        open(os.path.join(OUT, movie + ".ja.vtt"), "w", encoding="utf8").write("\n".join(ja))
        # (browsers refuse <track> files on a page opened from disk: the cues go into the page itself)
        cues[movie] = {"en": [[secs(a), secs(b), t] for a, b, t, *_ in subs.get(movie, [])],
                       "ja": [[x, y, "[%s] %s" % ("A" if run == 1 else "B", t)]
                              for run, folder in ((1, "movies"), (2, "movies2"))
                              for x, y, t in srt(os.path.join(paths.ROOT, "work", "audio", folder, movie + ".srt"))]}
    for n, (movie, a, b, q) in enumerate(ITEMS, 1):
        ours = [t for x, y, t, *_ in subs.get(movie, []) if secs(y) > a and secs(x) < b]
        heard = []
        for run, folder in ((1, "movies"), (2, "movies2")):
            for x, y, t in srt(os.path.join(paths.ROOT, "work", "audio", folder, movie + ".srt")):
                if y > a and x < b:
                    heard.append("%s %d:%04.1f %s" % ("A" if run == 1 else "B", x // 60, x % 60, t))
        cards.append((n, movie, a, b, q, ours, heard))
    open(os.path.join(OUT, "index.html"), "w", encoding="utf8").write(page(cards, cues))
    print(len(cards), "items ->", os.path.join(OUT, "index.html"))


def page(cards, cues):
    esc = html.escape
    items = []
    for n, movie, a, b, q, ours, heard in cards:
        items.append("""
<section class="card" id="c{n}">
  <h2>{n}. Movie {movie} <span class="when">{a0} - {b0}</span></h2>
  <p class="q">{q}</p>
  <video id="v{n}" src="{movie}.mp4" data-movie="{movie}" controls preload="metadata">
  </video>
  <div class="row"><button class="play" data-n="{n}" data-a="{a}" data-b="{b}">&#9654; Play this bit</button>
    <button class="jp" data-n="{n}">Show computer's Japanese instead</button></div>
  <div class="cols">
    <div><h3>Our subtitles now</h3><ul>{ours}</ul></div>
    <div><h3>What the computer heard (two runs, A and B)</h3><ul class="ja">{heard}</ul></div>
  </div>
  <fieldset><legend>Your answer</legend>
    <label><input type="radio" name="a{n}" value="Our English is right"> Our English is right</label>
    <label><input type="radio" name="a{n}" value="Needs a change"> Needs a change</label>
    <label><input type="radio" name="a{n}" value="Can't tell"> Can't tell</label>
    <textarea name="t{n}" placeholder="What do you hear? What should it say? (optional)"></textarea>
  </fieldset>
</section>""".format(n=n, movie=movie, a=a, b=b, a0="%d:%02d" % divmod(a, 60), b0="%d:%02d" % divmod(b, 60),
                     q=esc(q), ours="".join("<li>%s</li>" % esc(t) for t in ours) or "<li><i>(nothing)</i></li>",
                     heard="".join("<li>%s</li>" % esc(t) for t in heard) or "<li><i>(nothing)</i></li>"))
    return """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Movie lines to check</title>
<style>
:root{--bg:#f6f6f4;--fg:#1b1b1b;--card:#fff;--muted:#666;--line:#ddd;--accent:#1f5fae}
@media (prefers-color-scheme:dark){:root{--bg:#141414;--fg:#e8e8e8;--card:#1f1f1f;--muted:#aaa;--line:#333;--accent:#7db2ff}}
body{background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,sans-serif;margin:0 auto;max-width:900px;padding:16px}
h1{font-size:1.5em}.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;margin:18px 0}
h2{margin:0 0 6px;font-size:1.15em}.when{color:var(--muted);font-weight:normal}.q{margin:6px 0 10px}
video{width:100%;max-width:640px;background:#000;border-radius:6px;display:block}
.row{margin:8px 0;display:flex;gap:8px;flex-wrap:wrap}
button{font:inherit;padding:6px 14px;border-radius:6px;border:1px solid var(--line);background:var(--card);color:var(--fg);cursor:pointer}
button.play{background:var(--accent);color:#fff;border-color:var(--accent)}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:12px}@media (max-width:640px){.cols{grid-template-columns:1fr}}
h3{font-size:.9em;color:var(--muted);margin:6px 0}ul{margin:0;padding-left:18px}.ja{font-size:.95em}
fieldset{border:1px solid var(--line);border-radius:8px;margin-top:10px}label{margin-right:14px;white-space:nowrap}
textarea{width:100%;box-sizing:border-box;margin-top:8px;min-height:3em;font:inherit;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:6px}
#bar{position:sticky;top:0;background:var(--bg);padding:8px 0;border-bottom:1px solid var(--line);display:flex;gap:10px;align-items:center;flex-wrap:wrap;z-index:2}
#msg{color:var(--muted)}
</style></head><body>
<h1>Movie lines to check by ear</h1>
<p>For each item: press <b>Play this bit</b> (it plays that moment with our English subtitles, then stops), then pick an
answer. Write what you hear or what it should say in the box if you like. Your answers stay in this browser while you work.
When done, press <b>Copy my answers</b> and paste them into the chat.</p>
<div id="bar"><button id="copy">Copy my answers</button><span id="msg"></span></div>
""" + "".join(items) + """
<script>
const CUES = """ + json.dumps(cues, ensure_ascii=False) + """;
document.querySelectorAll("video").forEach(v => {
  const c = CUES[v.dataset.movie];
  for (const [kind, label] of [["en", "Our English"], ["ja", "What the computer heard"]]) {
    const t = v.addTextTrack("subtitles", label, kind);
    for (const [a, b, text] of c[kind]) t.addCue(new VTTCue(a, b, text));
    t.mode = kind === "en" ? "showing" : "hidden";
  }
});
const KEY = "saraba-movie-review";
let saved = {};
try { saved = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) {}
function store() { try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch (e) {} }
document.querySelectorAll("input[type=radio], textarea").forEach(el => {
  const k = el.name;
  if (el.type === "radio") { if (saved[k] === el.value) el.checked = true; el.addEventListener("change", () => { saved[k] = el.value; store(); }); }
  else { if (saved[k]) el.value = saved[k]; el.addEventListener("input", () => { saved[k] = el.value; store(); }); }
});
document.querySelectorAll("button.play").forEach(b => b.addEventListener("click", () => {
  const v = document.getElementById("v" + b.dataset.n), a = +b.dataset.a, e = +b.dataset.b;
  document.querySelectorAll("video").forEach(o => { if (o !== v) o.pause(); });
  v.currentTime = Math.max(0, a); v.play();
  const stop = () => { if (v.currentTime >= e) { v.pause(); v.removeEventListener("timeupdate", stop); } };
  v.addEventListener("timeupdate", stop);
}));
document.querySelectorAll("button.jp").forEach(b => b.addEventListener("click", () => {
  const t = document.getElementById("v" + b.dataset.n).textTracks;
  const jp = t[1].mode !== "showing";
  t[0].mode = jp ? "hidden" : "showing"; t[1].mode = jp ? "showing" : "hidden";
  b.textContent = jp ? "Show our English instead" : "Show computer's Japanese instead";
}));
document.getElementById("copy").addEventListener("click", async () => {
  const lines = [];
  document.querySelectorAll(".card").forEach(c => {
    const n = c.id.slice(1), h = c.querySelector("h2").textContent.trim();
    const a = saved["a" + n] || "(no answer)", t = (saved["t" + n] || "").trim();
    lines.push(h + ": " + a + (t ? " - " + t : ""));
  });
  const text = "Movie review answers\\n" + lines.join("\\n");
  try { await navigator.clipboard.writeText(text); document.getElementById("msg").textContent = "Copied - paste it into the chat."; }
  catch (e) { const w = window.open("", "_blank"); if (w) { w.document.body.innerText = text; } document.getElementById("msg").textContent = "Couldn't copy automatically: the answers opened in a new tab to copy by hand."; }
});
</script></body></html>"""


if __name__ == "__main__":
    main()
