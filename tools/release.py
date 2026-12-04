"""Release: build each disc without test hooks (tools/insert.py --release), make the xdelta (VCDIFF) patch against
the original Redump .bin, check it by applying it to the original, and write work/release/ (patches + check_dN
.bin/.cue = the translated discs, for patcher and emulator tests).

  python -X utf8 -I tools/release.py [VERSION] [DISC ...]       (default: all three discs)

The patch is made with tools/vcdiff.py windows (xdelta3-compatible, checks the source file). Moved files sit
elsewhere on the patched disc, so each 64-sector window takes its source from wherever the same data was on the
original disc (found by the 2048 data bytes of each sector); only sector headers/ECC and new data are stored.
"""
import hashlib
import zlib
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths
import vcdiff

SECTOR = 2352
WSEC = 16


def data_key(b, off):
    return hashlib.md5(b[off + 24:off + 24 + 2048]).digest()


def make(src, tgt, log=print):
    index = {}
    for s in range(len(src) // SECTOR):
        index.setdefault(data_key(src, s * SECTOR), s)
    zero = bytes(2048)
    zrun, z0 = 0, None          # first WSEC sectors in a row with all-zero data on the original (for blanked areas)
    for s in range(len(src) // SECTOR):
        zrun = zrun + 1 if src[s * SECTOR + 24:s * SECTOR + 2072] == zero else 0
        if zrun == WSEC:
            z0 = s - WSEC + 1
            break
    out = bytearray(b"\xd6\xc3\xc4\x00\x00")
    nsec = len(tgt) // SECTOR
    moved = 0
    for t0 in range(0, nsec, WSEC):
        n = min(WSEC, nsec - t0)
        tw = tgt[t0 * SECTOR:(t0 + n) * SECTOR]
        s0 = t0
        if src[t0 * SECTOR:(t0 + n) * SECTOR] != tw:
            # same place first; otherwise where this window's data came from
            same = sum(src[(t0 + k) * SECTOR + 24:(t0 + k) * SECTOR + 2072] == tgt[(t0 + k) * SECTOR + 24:(t0 + k) * SECTOR + 2072]
                       for k in range(0, n, 8))
            if same < (n + 7) // 8:
                votes = {}
                for k in range(0, n, 4):
                    s = index.get(data_key(tgt, (t0 + k) * SECTOR))
                    if s is not None and any(tgt[(t0 + k) * SECTOR + 24:(t0 + k) * SECTOR + 2072]):
                        votes[s - k] = votes.get(s - k, 0) + 1
                if not votes and z0 is not None and all(tgt[(t0 + k) * SECTOR + 24:(t0 + k) * SECTOR + 2072] == zero for k in range(n)):
                    s0 = z0
                    moved += 1
                elif votes:
                    best = max(votes, key=votes.get)
                    if votes[best] > same * 2 and 0 <= best and best + n <= len(src) // SECTOR:
                        s0 = best
                        moved += 1
        out += vcdiff.window(src[s0 * SECTOR:(s0 + n) * SECTOR], tw, s0 * SECTOR)
    log("%d windows, %d taken from another place on the original" % ((nsec + WSEC - 1) // WSEC, moved))
    return bytes(out)


# Redump source of each disc (checked against Redump's PlayStation DAT via libretro-database, 2026-12-02)
SOURCES = {
    1: ("Saraba Uchuu Senkan Yamato - Ai no Senshitachi (Japan) (Disc 1)", "d9ee508d7f2679fef38f3fd39783757b"),
    2: ("Saraba Uchuu Senkan Yamato - Ai no Senshitachi (Japan) (Disc 2)", "60f65c590c45024d3c5eeec1b1e15f27"),
    3: ("Saraba Uchuu Senkan Yamato - Ai no Senshitachi (Japan) (Disc 3)", "2fcb5036e25939621f8ecb962af7145c"),
}


def main():
    version = sys.argv[1] if len(sys.argv) > 1 else "test"
    discs = [int(x) for x in sys.argv[2:]] or [1, 2, 3]
    out = os.path.join(paths.ROOT, "work", "release")
    os.makedirs(out, exist_ok=True)
    for disc in discs:
        title, md5 = SOURCES[disc]
        src = open(paths.binfile(disc), "rb").read()
        assert hashlib.md5(src).hexdigest() == md5, "not the Redump dump: " + paths.binfile(disc)
        name = "release_d%d" % disc
        r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(HERE, "insert.py"), str(disc), name,
                            "--release"], capture_output=True, text=True, errors="replace")
        if r.returncode:
            raise SystemExit(r.stdout[-2000:] + r.stderr[-2000:])
        cue = os.path.join(paths.ROOT, "test_" + name, "Saraba_%s_d%d.cue" % (name, disc))
        tgt = open(cue[:-4] + ".bin", "rb").read()
        print("disc %d translated: %d bytes, crc32 %08X, md5 %s, sha1 %s" % (disc, len(tgt), zlib.crc32(tgt),
              hashlib.md5(tgt).hexdigest(), hashlib.sha1(tgt).hexdigest()), flush=True)
        patch = make(src, tgt)
        assert vcdiff.apply(src, patch) == tgt, "patch does not reproduce the disc"
        pname = "%s [English %s].xdelta" % (title, version)
        open(os.path.join(out, pname), "wb").write(patch)
        print("patch %s: %.1f MB; applied to the Redump dump it gives the translated disc" % (pname, len(patch) / 1e6),
              flush=True)
        shutil.move(cue[:-4] + ".bin", os.path.join(out, "check_d%d.bin" % disc))   # for patcher / emulator tests
        shutil.move(cue, os.path.join(out, "check_d%d.cue" % disc))
        with open(os.path.join(out, "check_d%d.cue" % disc), "r+") as f:
            t = f.read().replace(os.path.basename(cue)[:-4] + ".bin", "check_d%d.bin" % disc)
            f.seek(0); f.truncate(); f.write(t)
        os.rmdir(os.path.dirname(cue))


if __name__ == "__main__":
    main()
