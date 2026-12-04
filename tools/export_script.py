"""Write script/Saraba_script.xlsx (not in git: holds the game's Japanese text).
  python -X utf8 tools/export_script.py          (needs openpyxl, so no -I)

Sheets:
- Script: every message (work/script_ja.txt from tools/dumpscript.py): disc(s), file, offset, Japanese, English
  (empty until translated), first place the same text appears. In the text "/" = new line, "▼" = wait for a button.
- Movies: Whisper transcripts of the movie audio (work/audio/movies/*.srt) - unchecked, to be confirmed by ear.
- Voice without text: Whisper transcripts of voice clips that have no text box (narration banks NA, Z, ...).
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

OUT = os.path.join(paths.ROOT, "script", "Saraba_script.xlsx")
NOTEXT_BANKS = ["Z", "NA", "Y"]  # voice banks whose speech has no on-screen text (see NOTES.md)


def discs_of():
    out = {}
    for n in (1, 2, 3):
        for f in os.listdir(os.path.join(paths.discdir(n), "D")):
            out.setdefault(f, []).append(str(n))
    return {k: ",".join(v) for k, v in out.items()}


def srt(path):
    rows = []
    for m in re.finditer(r"(\d+:\d+:\d+),\d+ --> (\d+:\d+:\d+),\d+\n(.*)", open(path, encoding="utf8").read()):
        rows.append(m.groups())
    return rows


def sheet(wb, title, head, widths):
    ws = wb.create_sheet(title)
    ws.append(head)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="DDDDDD")
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = "A2"
    return ws


def main():
    wb = Workbook()
    wb.remove(wb.active)
    dmap = discs_of()
    ws = sheet(wb, "Script", ["#", "Disc", "File", "Offset", "Japanese", "English", "Same text first at"],
               [6, 7, 12, 10, 60, 60, 22])
    first = {}
    n = 0
    for line in open(os.path.join(paths.ROOT, "work", "script_ja.txt"), encoding="utf8"):
        f, off, t = line.rstrip("\n").split("\t", 2)
        n += 1
        ref = f"{f} {off}"
        same = first.setdefault(t, ref)
        ws.append([n, dmap.get(f, ""), f, off, t, "", "" if same == ref else same])
        ws.cell(ws.max_row, 5).alignment = Alignment(wrap_text=True)
    ws = sheet(wb, "Movies", ["Disc", "Movie", "Start", "End", "Japanese (Whisper, unchecked)", "English"],
               [6, 8, 10, 10, 60, 60])
    for d in (1, 2, 3):
        for p in sorted(glob.glob(os.path.join(paths.discdir(d), "M%d" % d, "*.STR"))):
            name = os.path.basename(p)[:-4]
            s = os.path.join(paths.ROOT, "work", "audio", "movies", name + ".srt")
            if os.path.exists(s):
                for a, b, t in srt(s):
                    ws.append([d, name, a, b, t, ""])
    ws = sheet(wb, "Voice without text", ["Bank", "Clip", "Start", "End", "Japanese (Whisper, unchecked)", "English"],
               [6, 18, 10, 10, 60, 60])
    for bank in NOTEXT_BANKS:
        for s in sorted(glob.glob(os.path.join(paths.ROOT, "work", "audio", "tr", bank, "*.srt"))):
            for a, b, t in srt(s):
                ws.append([bank, os.path.basename(s)[:-4], a, b, t, ""])
    wb.save(OUT)
    print(OUT, n, "messages")


if __name__ == "__main__":
    main()
