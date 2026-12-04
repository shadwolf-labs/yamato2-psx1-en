"""Where the outside programs and the three discs live (installs shared with Space Griffon, not copied)."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLAUDE = os.path.abspath(os.path.join(ROOT, "..", ".."))           # ...\Downloads\claude
EXT = os.environ.get("YM_EXT", os.path.join(CLAUDE, "Space Griffon", "tools", "ext"))
REDUX = os.path.join(EXT, "pcsx-redux", "pcsx-redux.exe")
DUCKSTATION = os.path.join(EXT, "duckstation", "duckstation-qt-x64-ReleaseLTCG.exe")
BIOS_JP = os.path.join(EXT, "duckstation", "bios", "SCPH1000.BIN")   # Japanese BIOS v1.0
BIOS_US = os.path.join(EXT, "duckstation", "bios", "SCPH1001.BIN")
FFMPEG = os.path.join(EXT, "ffmpeg", "ffmpeg.exe")
FFPROBE = os.path.join(EXT, "ffmpeg", "ffprobe.exe")
GHIDRA = os.path.join(EXT, "ghidra_12.1.4_PUBLIC")
WHISPER = os.path.join(CLAUDE, "SubtitleEdit-Windows-x64")

NAME = "Saraba Uchuu Senkan Yamato - Ai no Senshi-tachi (Japan) (Disc %d)"
# Which disc a tool works on: YM_DISCNO=1/2/3 (default 1).
DISCNO = int(os.environ.get("YM_DISCNO", "1"))
assert DISCNO in (1, 2, 3), DISCNO


def cue(n=None):
    return os.path.join(ROOT, NAME % (n or DISCNO) + ".cue")


def binfile(n=None):
    return os.path.join(ROOT, NAME % (n or DISCNO) + ".bin")


def discdir(n=None):
    """Every file extracted from disc n (STR/XA files as whole 2352-byte sectors)."""
    return os.path.join(ROOT, "work", "disc%d" % (n or DISCNO))


DISC = cue()
BIN = binfile()
DISCDIR = discdir()
CATALOG = os.path.join(ROOT, "work", "catalog.json")
