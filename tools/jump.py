"""Scene jumps for test discs only (never in a release build).

The script command "load scene N" ($8010A444) reads the scene's entry {u32 file, u16 sector, u16 sector count}
from the chapter's scene table (lw s5, 0(v1) at $8010A5A4). JUMPHOOK replaces that load: if the jump number at
JUMP_ADDR is not 0 and the scene being loaded is the first one loaded by this command after NEW GAME (disc 1: the bridge scene after the prologue and movie M01),
the entry is taken from JTABLE[number - 1] instead. It works once per power-on (reset the console to jump again).

Set the number with a cheat code (DuckStation: Tools > Cheat Manager, or a .cht): `80{JUMP_ADDR:06X} 00NN`
(16-bit write, NN = scene number in hex), or build with `python -X utf8 tools/insert.py DISC NAME --start N`.
The list of numbers: docs/scenes.md (tools/insert.py writes it).
"""
HOOK = 0x8010A5A4
HOOK_ORIG = (0x8C750000, 0x94770004)     # lw s5, 0(v1); lhu s7, 4(v1)

ASM = r"""
JUMPHOOK:                   # v1 = scene entry about to be read; ra may be used (the function saved it)
    la t0, JDONE            # once per power-on (the next scenes must follow normally)
    lw t1, 0(t0)
    nop
    bne t1, zero, JH_GO
    nop
    la t0, JUMPIDX
    lhu t1, 0(t0)
    nop
    beq t1, zero, JH_GO
    nop
TRIGGER
    la t0, JDONE
    addiu t2, zero, 1
    sw t2, 0(t0)
    addiu t1, t1, -1
    sll t1, t1, 3
    la t2, JTABLE
    addu v1, t2, t1
JH_GO:
    j SCENEHOOK             # tools/voicesubs.py: scene subtitles, then the two loads we replaced
    nop
    .align 2
JDONE:
    .word 0
JTABLE:
ROWS
"""


TRIGGER = """    lw t2, 0(v1)            # only the scene NEW GAME starts with
    li t3, FROMFILE
    bne t2, t3, JH_GO
    lhu t2, 4(v1)
    li t3, FROMSECTOR
    bne t2, t3, JH_GO
    nop"""
# start = "story": the first scene loaded from a file other than DATA00 (file 0) = the first story scene of
# whatever chapter NEW GAME starts (discs 2/3 test builds with YM_CHAPSTART; boot/title scenes are DATA00 ones)
TRIGGER_STORY = """    lw t2, 0(v1)            # first story scene (not a DATA00 scene)
    nop
    beq t2, zero, JH_GO
    nop"""


def asm(entries, start):
    """entries: [(file, sector, count)] in scene-number order; start: (file, sector) of NEW GAME's first scene,
    or "story" (TRIGGER_STORY)"""
    rows = "".join("    .word %d\n    .half %d, %d\n" % e for e in entries)
    if start == "story":
        return ASM.replace("TRIGGER", TRIGGER_STORY).replace("ROWS", rows)
    return (ASM.replace("TRIGGER", TRIGGER).replace("ROWS", rows).replace("FROMFILE", str(start[0]))
            .replace("FROMSECTOR", str(start[1])))
