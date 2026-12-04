"""Check translation files without building a disc: every line of script/en/X.tsv against its Japanese message.

  python -X utf8 -I tools/checktsv.py script/en/B.tsv [...]

Checks: the FILE/OFFSET is a real message (work/script_ja.txt); only letters the English font has; the page count
(▼) equals the Japanese; no page wraps to more than 3 lines (4 allowed where the Japanese page has 4); every message
of the file's chapter that is not translated yet is listed at the end (count only).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entext
import insert
import paths

OK = set(entext.FONT["letters"]) | {" "}


def ja_messages():
    out = {}
    for line in open(os.path.join(paths.ROOT, "work", "script_ja.txt"), encoding="utf8"):
        f, off, t = line.rstrip("\n").split("\t", 2)
        out[(f, int(off, 16))] = t
    return out


def main():
    ja = ja_messages()
    bad = 0
    for p in sys.argv[1:]:
        seen = set()
        for n, line in enumerate(open(p, encoding="utf8"), 1):
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            try:
                f, off, en = line.split("\t", 2)
                key = (f, int(off, 16))
            except ValueError:
                print("%s:%d: not FILE<TAB>OFFSET<TAB>English" % (p, n)); bad += 1; continue
            seen.add(key)
            if key not in ja:
                print("%s:%d: no message at %s %s" % (p, n, f, off)); bad += 1; continue
            odd = sorted(set(c for c in en.replace("▼", "").replace("/", "") if c not in OK))
            if odd:
                print("%s:%d: letters the font doesn't have: %s" % (p, n, "".join(odd))); bad += 1; continue
            jt = ja[key]
            jpages = [pg.split("/") for pg in jt.split("▼")]
            _, pages = insert.wrap(en)
            if len(pages) != len(jpages):
                print("%s:%d: %d pages, Japanese has %d: %s" % (p, n, len(pages), len(jpages), jt)); bad += 1
            for k, pg in enumerate(pages):
                jl = len(jpages[k]) if k < len(jpages) else 0
                if len(pg) > 3 and len(pg) > jl:
                    print("%s:%d: page %d has %d lines: %s" % (p, n, k + 1, len(pg), " / ".join(pg))); bad += 1
        files = {f for f, _ in seen}
        left = [k for k in ja if k[0] in files and k not in seen]
        print("%s: %d lines, %d untranslated messages left in %s" % (p, len(seen), len(left), ", ".join(sorted(files))))
    print("problems:", bad)
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
