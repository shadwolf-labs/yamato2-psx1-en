"""Dump the Japanese script: work/script_ja.txt, one message per line:  FILE<TAB>OFFSET<TAB>TEXT
(/ = new line, ▼ = wait for a button, then new line). Uses work/messages.json (tools/msgscan.py) and the
character table script/chars.json with each chapter's font (tools/fonts.py). Prints counts per file and disc.
  python -X utf8 -I tools/dumpscript.py"""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths, fonts

DISC_OF = {}
for n in (1, 2, 3):
    for f in os.listdir(os.path.join(paths.discdir(n), "D")):
        DISC_OF.setdefault(f, set()).add(n)


def text(recs, k, tab):
    s = ""
    for r in recs:
        if r[0] == 0x10:
            s += "/"
        elif r[0] == 0x30:
            s += "▼"
        s += tab.get(fonts.key(k, r[1]), "〓")
    return s


def main():
    tab = json.load(open(os.path.join(paths.ROOT, "script", "chars.json"), encoding="utf8"))
    m = json.load(open(os.path.join(paths.ROOT, "work", "messages.json")))
    out = open(os.path.join(paths.ROOT, "work", "script_ja.txt"), "w", encoding="utf8")
    seen = set()
    per_disc = collections.defaultdict(lambda: [0, 0, 0, 0])   # messages, chars, unique messages, unique chars
    shared = [0, 0, 0, 0]
    for f in sorted(m, key=lambda f: (min(DISC_OF[f]), f)):
        k = fonts.font_of(f)
        n = c = un = uc = 0
        for o, recs in m[f]:
            t = text(recs, k, tab)
            out.write("%s\t%06x\t%s\n" % (f, o, t))
            ln = len(recs)
            n += 1; c += ln
            if t not in seen:
                seen.add(t); un += 1; uc += ln
        d = DISC_OF[f]
        tgt = shared if len(d) == 3 else per_disc[min(d)]
        for i, v in enumerate((n, c, un, uc)):
            tgt[i] += v
        print("%-11s disc %-5s %5d messages %7d chars | new text: %5d messages %7d chars" %
              (f, ",".join(map(str, sorted(d))), n, c, un, uc))
    for d in (1, 2, 3):
        print("disc %d only: %d messages, %d characters (%d / %d after removing repeats)" % ((d,) + tuple(per_disc[d])))
    print("shared by all discs: %d messages, %d characters (%d / %d after removing repeats)" % tuple(shared))
    print("total distinct texts:", len(seen))


if __name__ == "__main__":
    main()
