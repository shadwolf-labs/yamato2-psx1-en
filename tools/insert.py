"""Write the English script into one disc (NOTES.md "Chapter archives and insertion").

  python -X utf8 tools/insert.py DISCNO [NAME]      (needs Pillow, so no -I)     builds test_NAME (default "en") for that disc

Translations: script/en/*.tsv, lines "FILE<TAB>OFFSET<TAB>English" (# = comment). In the English, "▼" = page
break (wait for a button; must match the Japanese count), "/" = forced new line; lines wrap to the box width.

For every scene block with a translated message: the block's main part gets the English messages appended
(offset table entries repointed, size word updated), the main part is appended to DATA03 (sector aligned) and
the DATA00 scene table entries {file, sector, count} for that block now point there. DATA03 grows and moves
into the disc's padding; the chapter files themselves are not changed. Also: English letters in the font
(tools/enfont.py) and the program changes (tools/progpatch.py).
"""
import glob
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import build_disc
import enfont
import entext
import progpatch
import titlelogo
import recaps
import discchange

PAGE_LINES = 3      # lines visible in the box (a 4th line scrolls the box)
TYPE_WAIT = 1       # ticks (2 frames each) between typed letters; game: 4. User chose Iscandar's pace (review 1)
TYPE_LOOP = re.compile(rb"\x40\x06\xa8\x00\x0c\x04\x00\x02\x00\x00\x00\x00..\x00\x00\x00\x00\x04\x00", re.S)


def type_speed(data):
    """The scripts' typing loop: op 40 (show next letter), ..., op 00 = wait N ticks. Set N to TYPE_WAIT."""
    d = bytearray(data)
    n = 0
    for m in TYPE_LOOP.finditer(data):
        d[m.end() - 2] = TYPE_WAIT
        n += 1
    return bytes(d), n


def load_tsv():
    out = {}
    for p in sorted(glob.glob(os.path.join(paths.ROOT, "script", "en", "*.tsv"))):
        for n, line in enumerate(open(p, encoding="utf8"), 1):
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            f, off, en = line.split("\t", 2)
            out[(f, int(off, 16))] = (en, "%s:%d" % (os.path.basename(p), n))
    return out


def wrap(text):
    """English -> the dump's form: pages joined by "▼" at the start of a line, lines by "/"."""
    pages = []
    for page in text.split("▼"):
        lines = []
        for forced in page.split("/"):
            cur = ""
            for w in forced.split():
                t = (cur + " " + w) if cur else w
                if entext.width(t) <= entext.BOX_W or not cur:
                    cur = t
                else:
                    lines.append(cur)
                    cur = w
            lines.append(cur)
        pages.append(lines)
    return "/".join(("▼" if i else "") + "/".join(ls) for i, ls in enumerate(pages)), pages


def name_table(prog, disc):
    o = {1: 0x81D50, 2: 0x82230, 3: 0x82710}[disc]
    names = []
    while struct.unpack_from("<I", prog, o)[0] in (1, 2):
        names.append(prog[o + 4:o + 24].split(b"\0")[0].decode().split("\\")[-1])
        o += 24
    return names


def blocks(d):
    """[(offset, main size)] of the scene blocks in a chapter file."""
    out = []
    for s in range(len(d) // 2048):
        a, b, c = struct.unpack_from("<III", d, s * 2048)
        if b == 5 and 0 < a < 0x20000 and 12 <= c < 0x400 and (c - 12) % 8 == 0:   # (bigger: false hit)
            out.append((s * 2048, a))
    return out


def message_offsets():
    """file -> offsets of every message (work/script_ja.txt)"""
    out = {}
    for line in open(os.path.join(paths.ROOT, "work", "script_ja.txt"), encoding="utf8"):
        f, off, _ = line.split("\t", 2)
        out.setdefault(f, []).append(int(off, 16))
    return out


def pointers(main, rel, msgs):
    """Positions in the block's main part of the message-table entries that point at `rel`: words equal to rel
    with a neighbouring word that also points at one of the block's messages (other equal words are data)."""
    val = lambda k: struct.unpack_from("<I", main, k)[0] if 0 <= k <= len(main) - 4 else None
    cand = [k for k in range(0, len(main) - 3, 4) if val(k) == rel]
    good = [k for k in cand if val(k - 4) in msgs or val(k + 4) in msgs]
    if good:
        return good
    return cand if len(cand) == 1 else []


def table_entries(d0, fidx, sector, count):
    pat = struct.pack("<IHH", fidx, sector, count)
    hits, i = [], d0.find(pat)
    while i >= 0:
        if i % 4 == 0:
            hits.append(i)
        i = d0.find(pat, i + 1)
    return hits


def scene_list(d0, dd, names, moved):
    """All scene blocks of this disc's chapters in scene-table order: [(chapter, block offset, entry, first text)]"""
    import fonts
    rows = []
    for fname in names:
        if not (fname.startswith("DATA0") and fname[5] in fonts.CHAPTERS):
            continue
        d = open(os.path.join(dd, "D", fname), "rb").read()
        fidx = names.index(fname)
        for bo, size in blocks(d):
            ents = table_entries(d0, fidx, bo // 2048, (size + 2047) // 2048)
            if ents:
                rows.append((min(ents), fname[5], bo, moved.get((fidx, bo // 2048), (fidx, bo // 2048, (size + 2047) // 2048))))
    rows.sort()
    return [(ch, bo, e) for _, ch, bo, e in rows]


def write_scenes(disc, rows, tr):
    ja = {}
    for line in open(os.path.join(paths.ROOT, "work", "script_ja.txt"), encoding="utf8"):
        f, off, t = line.rstrip("\n").split("\t", 2)
        ja.setdefault(f, []).append(int(off, 16))
    import progpatch
    out = ["# Scenes on disc %d (test discs: jump numbers)" % disc, "",
           "Test discs only: NEW GAME starts scene N when the cheat code `80%06X 00NN` is on (N in hex), or the" %
           (progpatch.JUMP_ADDR & 0xFFFFFF),
           "disc was built with `python -X utf8 tools/insert.py %d NAME --start N`." % disc, "",
           "| # | Chapter | Messages | Translated | First line |", "|---|---|---|---|---|"]
    for n, (ch, bo, e) in enumerate(rows, 1):
        f = "DATA0%s.DAT" % ch
        d = open(os.path.join(paths.discdir(disc), "D", f), "rb").read()
        size = struct.unpack_from("<I", d, bo)[0]
        offs = [o for o in ja.get(f, []) if bo <= o < bo + size]
        done = [o for o in offs if (f, o) in tr]
        first = tr[(f, offs[0])][0][:60] if offs and (f, offs[0]) in tr else ""
        out.append("| %d | %s | %d | %d | %s |" % (n, ch, len(offs), len(done), first.replace("|", "/").replace("▼", " ")))
    open(os.path.join(paths.ROOT, "docs", "scenes_d%d.md" % disc), "w", encoding="utf8").write("\n".join(out) + "\n")


def progpatch_for(disc, prog, jump):
    import moviesubs
    # Every disc's program carries ALL discs' subtitles: the program loaded at boot stays after a disc swap
    # (DuckStation swap test 2026-12-02), so disc 1's program also serves discs 2 and 3.
    moviesubs.ONLY_DISC = None
    return progpatch.patch(prog, jump)


def main():
    args = sys.argv[1:]
    start = 0
    release = "--release" in args
    if release:
        args.remove("--release")
        test = [k for k in os.environ if k.startswith("YM_") and k not in ("YM_EXT", "YM_DISCNO")]
        if test:      # release builds never carry a test option (jumps, chapter start, test texts ...)
            raise SystemExit("release build with test settings set: " + " ".join(sorted(test)))
    if "--start" in args:
        i = args.index("--start")
        start = int(args[i + 1])
        del args[i:i + 2]
    disc = int(args[0])
    name = args[1] if len(args) > 1 else "en"
    moved = {}
    all_msgs = message_offsets()
    dd = paths.discdir(disc)
    prog = open(os.path.join(dd, "SLPS_027.6%d" % disc), "rb").read()
    names = name_table(prog, disc)
    tr = load_tsv()
    import uitest
    import menutext
    import uisheet
    import banners
    import maps
    shared, cells = menutext.build_all({
        "DATA00": uitest.build(maps.build(banners.build(uisheet.build(discchange.build(recaps.build(titlelogo.build(
            open(os.path.join(dd, "D", "DATA00.DAT"), "rb").read()))))))),
        "DATA02": uisheet.build02(open(os.path.join(dd, "D", "DATA02.DAT"), "rb").read())})
    d0 = bytearray(type_speed(shared["DATA00"])[0])
    # text colour (user: grey, make it white like Game 3): palette $3820 (grey ramp, index 14 = 152/255) has two
    # copies in DATA00; indices 3-14 stretched to reach white, 1-2 (shadow) unchanged, same length (from Game 3)
    ja_p = bytes.fromhex("000021844288638ca594c698e79c29a54aa98cb1adb5ceb910c231c673ce")   # indices 0-14
    en_p = bytes(ja_p[:6]) + b"".join(
        struct.pack("<H", 0x8000 | v | v << 5 | v << 10)
        for v in (round(3 + (i - 3) * 28 / 11) for i in range(3, 15)))
    assert len(en_p) == len(ja_p) and d0.count(ja_p) == 2
    d0 = bytearray(bytes(d0).replace(ja_p, en_p))
    d3 = bytearray(menutext.patch_fonts(enfont.patch(open(os.path.join(dd, "D", "DATA03.DAT"), "rb").read()), cells))
    problems = []
    nmsg = nblk = 0
    # Every disc gets the SAME DATA00 and DATA03 holding all 22 chapters' English (as the original's shared files):
    # a disc swap keeps tables read from the previous disc (seen in DuckStation: chapter M's text came out of
    # disc 1's tables), so each disc's tables must also be right for the other discs' chapters.
    import scenecards
    jobs = []
    for k in (1, 2, 3):
        kdd = paths.discdir(k)
        knames = names if k == disc else name_table(open(os.path.join(kdd, "SLPS_027.6%d" % k), "rb").read(), k)
        for fname in sorted({f for f, _ in tr}):
            if os.path.exists(os.path.join(kdd, "D", fname)) and fname in knames and not fname.startswith(("DATA00", "DATA02", "DATA03")):
                if any(fname == f for kk, _, f, _ in jobs):
                    continue      # shared files (DATA0V, DATA0Y ...): once
                jobs.append((k, kdd, fname, knames.index(fname)))
    # A file number means a different file on each disc (12 = DATA0A on disc 1, DATA0M on disc 2), and a few blocks
    # of different discs have the same {file, sector, count} (DATA0B and DATA0N block 0). An entry that more than
    # one disc's blocks match belongs to the disc whose blocks its neighbouring entries match.
    d0_orig = bytes(d0)
    blockset = {}
    for jd, kdd, fname, fidx in jobs:
        for bo, size in blocks(open(os.path.join(kdd, "D", fname), "rb").read()):
            blockset.setdefault(jd, set()).add((fidx, bo // 2048, (size + 2047) // 2048))

    def owned(e, jd):
        pat = struct.unpack_from("<IHH", d0_orig, e)
        cands = {k for k, s in blockset.items() if pat in s}
        if len(cands) <= 1:
            return True
        votes = {k: 0 for k in cands}
        for j in list(range(-8, 0)) + list(range(1, 9)):
            if 0 <= e + 8 * j <= len(d0_orig) - 8:
                nb = struct.unpack_from("<IHH", d0_orig, e + 8 * j)
                if nb[0] == pat[0]:
                    for k in cands:
                        votes[k] += nb in blockset[k]
        best = max(votes.values())
        return votes[jd] == best and best > 0 and list(votes.values()).count(best) == 1

    for jdisc, kdd, fname, fidx in jobs:     # (not k: the page loop below uses k)
        p = os.path.join(kdd, "D", fname)
        d = type_speed(scenecards.build("%d:%s" % (jdisc, fname), open(p, "rb").read()))[0]   # caption cards
        for bo, size in blocks(d):
            mine = sorted((o, v) for (f, o), v in tr.items() if f == fname and bo <= o < bo + size)
            if not mine:
                continue
            main_ = bytearray(d[bo:bo + size])
            block_msgs = {o - bo for o in all_msgs.get(fname, []) if bo <= o < bo + size}
            for o, (en, where) in mine:
                rel = o - bo
                ja = d[o:o + 4096]
                ja_lines = []    # lines per Japanese page
                for k in range(0, ja.find(b"\xff\xff\x00\x00"), 12):
                    fl = struct.unpack_from("<H", ja, k)[0]
                    if k == 0 or fl & 0x20:
                        ja_lines.append(0)
                    if k == 0 or fl & 0x10:
                        ja_lines[-1] += 1
                ja_pages = len(ja_lines)
                text, pages = wrap(en)
                if len(pages) != ja_pages:
                    problems.append("%s %s: %d pages, Japanese has %d" % (where, fname, len(pages), ja_pages))
                for k, pg in enumerate(pages):
                    if len(pg) > PAGE_LINES and len(pg) > (ja_lines[k] if k < len(ja_lines) else 0):
                        problems.append("%s: a page has %d lines: %s" % (where, len(pg), " / ".join(pg)))
                ptr = pointers(d[bo:bo + size], rel, block_msgs)
                if not ptr:
                    problems.append("%s: no pointer table entry for %06x" % (where, o))
                    continue
                for k in ptr:
                    struct.pack_into("<I", main_, k, len(main_))
                main_ += entext.records(text)
                nmsg += 1
            struct.pack_into("<I", main_, 0, len(main_))
            old_cnt = (size + 2047) // 2048
            ents = [e for e in table_entries(d0_orig, fidx, bo // 2048, old_cnt) if owned(e, jdisc)]
            if not ents:
                problems.append("%s block %x: no scene table entry" % (fname, bo))
                continue
            sec, cnt = len(d3) // 2048, (len(main_) + 2047) // 2048
            d3 += main_ + bytes(cnt * 2048 - len(main_))
            for e in ents:
                struct.pack_into("<IHH", d0, e, 3, sec, cnt)
            moved[(jdisc, fidx, bo // 2048)] = (3, sec, cnt)
            nblk += 1
            print("%s block %06x: %d messages, main %d -> %d bytes, DATA03 sector %d (%d table entries)"
                  % (fname, bo, len(mine), size, len(main_), sec, len(ents)))
    for pr in problems:
        print("PROBLEM", pr)
    out = os.path.join(paths.ROOT, "work", "en", "disc%d" % disc)
    os.makedirs(out, exist_ok=True)
    jump = None
    if not release:
        rows = scene_list(open(os.path.join(dd, "D", "DATA00.DAT"), "rb").read(), dd, names,
                          {key[1:]: v for key, v in moved.items() if key[0] == disc})
        write_scenes(disc, rows, tr)
        first = rows[1][2]      # the prologue (rows[0]) is loaded another way; the next scene goes through the hook
        if os.environ.get("YM_JUMPFROM"):   # "file,sector": trigger on another disc's first scene (disc-swap tests)
            v = os.environ["YM_JUMPFROM"]
            first = "story" if v == "story" else tuple(int(x) for x in v.split(","))
        extra = [tuple(int(x) for x in e.split(",")) for e in os.environ.get("YM_JUMPEXTRA", "").split()]
        # YM_JUMPEXTRA="file,sector,count ...": extra jump targets after the scene list (e.g. the staff roll
        # "0,5406,26" in DATA00; numbers len(rows)+1 ...)
        jump = ([e for _, _, e in rows] + extra, first if first == "story" else (first[0], first[1]), start)
        print("scene jumps: %d scenes (docs/scenes_d%d.md), start %d, trigger %s" % (len(rows), disc, start, first[:2]))
    if os.environ.get("YM_CHAPSTART"):   # test discs only: NEW GAME starts chapter N (0 = A) via the chapter table
        k = int(os.environ["YM_CHAPSTART"])
        d0[0x1358:0x135c] = d0[0x1358 + 8 * k:0x135c + 8 * k]   # entries {u32 file, u16 sector, u16 count} from $1354
        # the disc each chapter needs: u16 per chapter at DATA00 $19E8 (0-based); NEW GAME checks chapter 0's
        d0[0x19e8:0x19ea] = d0[0x19e8 + 2 * k:0x19ea + 2 * k]
        print("test: NEW GAME starts chapter entry", k)
    files = {"D/DATA00.DAT": bytes(d0), "D/DATA03.DAT": bytes(d3), "D/DATA02.DAT": shared["DATA02"],
             "SLPS_027.6%d" % disc: progpatch_for(disc, prog, jump)}
    nloops = 0
    for p in sorted(glob.glob(os.path.join(dd, "D", "DATA0*.DAT"))):   # typing speed in every script file
        b = os.path.basename(p)
        if "D/" + b in files:
            continue
        import scenecards
        raw = open(p, "rb").read()
        carded = scenecards.build("%d:%s" % (disc, b), raw)
        data, n = type_speed(carded)
        if n or carded != raw:
            files["D/" + b] = data
            nloops += n
    print("typing speed: %d loops in other files" % nloops)
    for k, v in files.items():
        open(os.path.join(out, os.path.basename(k)), "wb").write(v)
    print(nmsg, "messages in", nblk, "blocks")
    print(build_disc.build(name, disc, files))


if __name__ == "__main__":
    main()
