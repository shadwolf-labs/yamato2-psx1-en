"""The game's fonts (DATA03): 22 versions, one per story chapter. Glyphs 0-768 are the same in all; the rest are
the extra kanji of that chapter. 12x12 pixels, 4-bit, 72 bytes per glyph; ink = values 14 and 11, shadow = 2.
Text codes are glyph number x 18 (pixels at font + code*4).

Which font: the chapter archive's letter (DATA0A -> font 0 ... DATA0W -> font 21, in the order of CHAPTERS);
shared files (DATA00-04, 0V, 0Y) only use glyphs 0-768. Font table: DATA00 $1474 (22 entries: file 3, sector, count).
"""
import hashlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

CHAPTERS = "ABCDEFGHIJKLMNOPQRSTUW"
SECTORS = [(0, 36), (36, 31), (67, 31), (98, 32), (130, 37), (167, 37), (204, 32), (236, 35), (271, 35), (306, 31),
           (337, 31), (368, 32), (400, 36), (436, 40), (476, 31), (507, 31), (538, 31), (569, 31), (600, 30),
           (630, 34), (664, 31), (695, 33)]
COMMON = 769
_data = None


def data():
    global _data
    if _data is None:
        _data = open(os.path.join(paths.discdir(1), "D", "DATA03.DAT"), "rb").read()
    return _data


def font_of(filename):
    """Font number used by the text in an archive (by its chapter letter); 0 for shared files."""
    n = os.path.basename(filename).upper()
    if n.startswith("DATA0") and n[5] in CHAPTERS:
        return CHAPTERS.index(n[5])
    return 0


def count(k):
    return SECTORS[k][1] * 2048 // 72


def glyph(k, g):
    s, n = SECTORS[k]
    o = s * 2048 + g * 72
    return data()[o:o + 72] if g * 72 + 72 <= n * 2048 else None


def key(k, g):
    """Content key of a glyph (the character table is keyed by this, so equal pictures share one entry)."""
    b = glyph(k, g)
    return hashlib.sha1(b).hexdigest()[:12] if b else None


def pixels(k, g):
    b = glyph(k, g)
    return [[(b[y * 6 + x // 2] >> ((x & 1) * 4)) & 15 for x in range(12)] for y in range(12)]
