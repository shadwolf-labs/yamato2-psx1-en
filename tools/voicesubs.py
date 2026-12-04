r"""Subtitles for spoken voice that has no text box (NOTES.md "Voice subtitles"); ported from Iscandar's title
subtitles, drawn at the top of the screen.

Voice clips are requested with $8015EA54(a0 = voice bank = index in this disc's file table, a1 = clip number in
the table a2 = {u32 sector, u32 size} per clip). The sound starts later (after the CD read) at $8015E2E4.
  VREQ   (replaces both `jal $8015EA54`, at $8015E190 and $8015E2A0): remembers key = disc << 24 | bank << 16 |
         sector of the clip, then goes on to $8015EA54.
  VON    (replaces `jal $8015E2E4` at $8015E6AC: the voice really starts): looks the key up in VSUBDIR; if found
         the subtitle clock starts (clock from the vertical-blank counter $8018B220, 15 ticks a second;
         shared renderer SUBTICK of tools/moviesubs.py).
  TITLESUB (called by the title credit hook tools/credit.py once per title frame = 15 a second): ticks, renders
         the subtitle mask into a 4-bit 256x32 texture at video memory (832,480), palette (768,497), and links a
         sprite at the top of the screen into the same drawing-list entry as the credit.
  SUBDRAW (main loop, before DrawOTag): the same subtitles on every other screen, appended at the end of the
         drawing list; also the attract-demo captions (script/attract.json) at the bottom, timed by the
         demo's own clock ($801B87D4 while $801B87D0 = $000E0006).

Subtitles: script/voices.json {"NA:2840": [[start, end, "English"], ...]} = bank name : sector of the clip in
that bank (as tools/vag.py names the WAVs: NNNN_<byte offset hex>; sector = offset / 2048).
"""
import json
import sys
import os
import re
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import smallfont
SUBS = os.path.join(HERE, "..", "script", "voices.json")
WIDTH = 31            # 256-pixel texture, 8-pixel letters
TVX, TVY = 832, 480   # texture (4-bit, 64 x 32 halfwords) and palette in video memory
TCX, TCY = 768, 497
TSX, TSY = 32, 4      # on screen
ATTY = 188            # attract-demo captions: at the bottom (script/attract.json)
BOTY = 188            # voice subtitles off the title: at the bottom (screens are 224 high) ...
TOPBANKS = {"V"}      # battle voices: small font bottom-left (BATTLEY marks them; ported from Game 3)
BATTLEY = 1           # directory y value meaning "battle voice"
BSX, BSY = 7, 152     # their sprite: texture x 1 = screen x 8, texture row 30 = screen y 182
WRAP = 130            # line width in pixels (tools/smallfont.py), at most 3 lines
ALARM = {3096, 3182, 3258, 3331, 3379, 3452, 3527, 3591, 3663}   # Special Options > Alarm Voices (NA bank sectors)
ALARMY = -14          # their subtitles at the very top (one line, rows 5-13), above that page's title
TEXTBANKS = {"Y"}     # banks whose lines are also shown in a text box (DATA0Y, script/en/Y.tsv): no subtitles
SHAREDMAX = 10        # file numbers below this are the same on every disc (V 7, Y 8, NA 9): voice keys without disc
ATTRACT = os.path.join(HERE, "..", "script", "attract.json")
CREDITS = os.path.join(HERE, "..", "script", "endcredits.json")

HOOKS = {   # address: (original word, label)
    0x8015E190: (0x0C057A95, "VREQ"),
    0x8015E2A0: (0x0C057A95, "VREQ"),
    0x8015E6AC: (0x0C0578B9, "VON"),
    0x80103060: (0x0C059737, "SUBDRAW"),   # jal DrawOTag in the main loop
}

ASM = r"""
VREQ:                       # a0 = bank, a1 = clip number, a2 = clip table {u32 sector, u32 size}
    sll t0, a1, 3
    addu t0, t0, a2
    lhu t1, 0(t0)           # sector (low 16 bits; banks are smaller than 128 MB)
    lui t2, 0x801f
    lbu t2, -0x257d(t2)     # disc 0-2 ($801EDA83)
    andi t3, a0, 0xff
    sltiu t4, t3, SHAREDMAX     # shared banks (V/Y/NA: files 7-9 on every disc): the key has no disc
    bne t4, zero, VR_SH
    sll t3, t3, 16
    sll t2, t2, 24
    or t1, t1, t2
VR_SH:
    or t1, t1, t3
    la t0, VPEND
    j 0x8015ea54
    sw t1, 0(t0)

VON:
    la t0, VPEND
    lw t1, 0(t0)
    addiu t2, zero, -1
    sw t2, 0(t0)            # use a request once (other key-ons on this channel must not restart it)
    la t2, VSUBDIR
VO_L:
    lw t3, 0(t2)
    addiu t4, zero, -1
    beq t3, t4, VO_GO       # no subtitle for this clip: leave whatever is running
    nop
    bne t3, t1, VO_N
    nop
    lhu t3, 6(t2)           # screen y for this clip's subtitles; BATTLEY = battle voice (small font, BRENDER)
    la t5, VY
    sw t3, 0(t5)
    addiu t4, zero, BATTLEY
    bne t3, t4, VO_STORY
    nop
    lhu t3, 4(t2)           # battle voice: own clock and lookup in SUBDRAW (BON / BIDX / BCNT / BLIST)
    lw t6, 8(t2)
    la t5, BCNT
    sw t3, 0(t5)
    la t7, BLIST
    sw t6, 0(t7)
    la t0, BIDX
    addiu t4, zero, -1
    sw t4, 0(t0)
    lui t0, 0x8019
    lw t4, -19936(t0)
    la t0, VSTART
    sw t4, 0(t0)
    la t0, TITLEON          # the story path stops
    sw zero, 0(t0)
    la t0, MASKON
    sw zero, 0(t0)
    la t0, BON
    addiu t4, zero, 1
    b VO_GO
    sw t4, 0(t0)
VO_STORY:
    la t0, BON              # a story clip ends a battle subtitle
    sw zero, 0(t0)
    lhu t3, 4(t2)
    lw t6, 8(t2)
    la t5, CURCNT
    sw t3, 0(t5)
    la t7, CURLIST
    sw t6, 0(t7)
    la t0, FRAMEN
    sw zero, 0(t0)
    la t0, CURIDX
    addiu t4, zero, -1
    sw t4, 0(t0)
    la t0, CONVIDX
    sw t4, 0(t0)
    la t0, MASKON
    sw zero, 0(t0)
    la t0, RCENTER
    addiu t4, zero, 128
    sw t4, 0(t0)
    lui t0, 0x8019
    lw t4, -19936(t0)       # vertical-blank counter ($8018B220, what VSync(-1) returns)
    la t0, VSTART
    sw t4, 0(t0)
    la t0, TITLEON
    addiu t4, zero, 1
    b VO_GO
    sw t4, 0(t0)
VO_N:
    b VO_L
    addiu t2, t2, 12
VO_GO:
    j 0x8015e2e4
    nop

TITLESUB:                   # a0 = drawing-list entry; once per title frame
    addiu sp, sp, -24
    sw ra, 16(sp)
    sw a0, 20(sp)
    la t0, TITLEON
    lw t1, 0(t0)
    nop
    beq t1, zero, TS_RET
    nop
    lui t0, 0x8019
    lw t1, -19936(t0)       # clock = vertical blanks since the voice started / 4 (15 ticks a second)
    la t2, VSTART
    lw t3, 0(t2)
    nop
    subu t1, t1, t3
    srl t1, t1, 2
    addiu t1, t1, -1        # SUBTICK adds 1
    la t2, FRAMEN
    jal SUBTICK
    sw t1, 0(t2)
    la t0, MASKON
    lw t1, 0(t0)
    nop
    beq t1, zero, TS_RET
    nop
    la t0, CURIDX
    lw t1, 0(t0)
    la t2, CONVIDX
    lw t3, 0(t2)
    nop
    beq t1, t3, TS_DRAW
    nop
    sw t1, 0(t2)
    la t4, MASK             # 2-bit mask (80 bytes a row) -> 4-bit texture (128 bytes a row), 32 rows
    la t5, TBUF
    addiu t6, zero, 32
TS_ROW:
    move t7, zero
TS_COL:
    srl t8, t7, 1
    addu t8, t8, t4
    lbu t8, 0(t8)
    andi t9, t7, 1
    sll t9, t9, 2
    srlv t8, t8, t9
    andi t9, t8, 3
    srl t8, t8, 2
    andi t8, t8, 3
    sll t8, t8, 4
    or t8, t8, t9
    sb t8, 0(t5)
    addiu t5, t5, 1
    addiu t7, t7, 1
    sltiu t9, t7, 128
    bne t9, zero, TS_COL
    nop
    addiu t6, t6, -1
    bne t6, zero, TS_ROW
    addiu t4, t4, 80
TS_DRAW:
    la a0, STRECT
    la a1, TBUF
    jal 0x80165994          # LoadImage
    nop
    la a0, STCRECT
    la a1, STPAL
    jal 0x80165994
    nop
    la t0, VAPPEND          # the two paths keep their own pair of sprites (a sprite may still be in a list
    lw t0, 0(t0)            # the graphics chip is drawing)
    nop
    bne t0, zero, TS_PAIR2
    nop
    la t0, SFLIP
    lw t1, 0(t0)
    nop
    xori t1, t1, 1
    sw t1, 0(t0)
    la t2, SPRA
    beq t1, zero, TS_ADD
    nop
    la t2, SPRB             # (never `la` in a delay slot: it is two instructions)
    b TS_ADD
    nop
TS_PAIR2:
    la t0, SFLIP2
    lw t1, 0(t0)
    nop
    xori t1, t1, 1
    sw t1, 0(t0)
    la t2, SPRC
    beq t1, zero, TS_ADD
    nop
    la t2, SPRD
TS_ADD:
    la t3, VAPPEND
    lw t3, 0(t3)
    nop
    beq t3, zero, TS_TITLE
    nop
    lui t5, 0x00ff          # other screens: append the sprite at the very end of the frame's list (drawn last)
    ori t5, t5, 0xffff
    lui t9, 0x8000
    ori t8, zero, 20000     # (guard against a broken list)
TA_L:
    lw t4, 0(t3)
    addiu t8, t8, -1
    beq t8, zero, TS_RET
    and t6, t4, t5
    beq t6, t5, TA_END
    nop
    b TA_L
    or t3, t6, t9
TA_END:
    lui t7, 0x09ff
    ori t7, t7, 0xffff
    sw t7, 0(t2)            # our sprite ends the list
    la t7, LASTMOD          # remember the item we change (SUBDRAW undoes it next frame: some screens keep
    sw t3, 0(t7)            # their list and redraw it, and our sprite would stay forever)
    sw t4, 4(t7)
    and t8, t2, t5
    lui t9, 0xff00
    and t4, t4, t9
    or t4, t4, t8
    sw t4, 8(t7)
    b TS_RET
    sw t4, 0(t3)            # the old last item -> our sprite
TS_TITLE:
    lui t0, 0x8019
    lw t1, -19936(t0)
    la t0, LASTT
    sw t1, 0(t0)            # title path drew this frame
    lw t3, 20(sp)           # this frame's copyright entry; the logo was drawn last frame into the other list,
    la t4, LOGOENT          # so use its distance from last frame's copyright entry (PREVCOPY)
    lw t4, 0(t4)
    la t0, PREVCOPY
    lw t0, 0(t0)
    beq t4, zero, TS_LINK
    nop
    beq t0, zero, TS_LINK
    nop
    subu t4, t4, t0
    addu t3, t3, t4
    addiu t3, t3, FRONTOFF
TS_LINK:
    lui t5, 0x00ff
    lw t4, 0(t3)
    ori t5, t5, 0xffff
    and t6, t4, t5
    lui t7, 0x0900
    or t6, t6, t7
    sw t6, 0(t2)
    and t8, t2, t5
    lui t9, 0xff00
    and t4, t4, t9
    or t4, t4, t8
    sw t4, 0(t3)
TS_RET:
    la t1, VAPPEND
    lw t1, 0(t1)
    lw t0, 20(sp)
    bne t1, zero, TS_OUT
    nop
    la t1, PREVCOPY
    sw t0, 0(t1)
TS_OUT:
    lw ra, 16(sp)
    nop
    jr ra
    addiu sp, sp, 24

SCENEHOOK:                  # replaces `lw s5, 0(v1); lhu s7, 4(v1)` at $8010A5A4 ("load scene", v1 = the entry
    lw t0, 0(v1)            # {u32 file, u16 sector, u16 count}; on test discs JUMPHOOK comes first and jumps here):
    lhu t1, 4(v1)           # CREDTAB = this scene's page table (SSUBDIR: the staff rolls) or 0
    la t2, SSUBDIR
SC_L:
    lw t3, 0(t2)
    addiu t4, zero, -1
    beq t3, t4, SC_SET
    move t6, zero
    lhu t5, 4(t2)
    bne t3, t0, SC_N
    nop
    bne t5, t1, SC_N
    nop
    lw t6, 8(t2)
    b SC_SET
    nop
SC_N:
    b SC_L
    addiu t2, t2, 12
SC_SET:
    la t0, CREDTAB
    sw t6, 0(t0)
    addiu t4, zero, -1
    la t0, CREDLAST
    sw t4, 0(t0)
    la t0, CREDZ
    sw zero, 0(t0)
    lw s5, 0(v1)
    lhu s7, 4(v1)
    jr ra
    nop

CREDTICK:                   # staff roll: page step $801B8780 (1 byte; 0 between pages) -> that page's lines
    la t0, CREDTAB
    lw t1, 0(t0)
    nop
    beq t1, zero, CT_RET
    nop
    lui t2, 0x801c
    lbu t3, -0x7880(t2)
    la t4, CREDLAST
    lw t5, 0(t4)
    nop
    beq t3, t5, CT_RET
    nop
    sw t3, 0(t4)
    la t5, CREDZ            # step 0 (a first page without a step, timed from the load) only until the first
    bne t3, zero, CT_SET    # page with a step: 0 between and after the pages must not show it again
    lw t6, 0(t5)
    nop
    bne t6, zero, CT_NONE
    nop
    b CT_GO
    nop
CT_SET:
    addiu t6, zero, 1
    sw t6, 0(t5)
CT_GO:
    ori t6, zero, 0xffff
CT_L:
    lhu t5, 0(t1)
    nop
    beq t5, t6, CT_NONE
    nop
    beq t5, t3, CT_HIT
    nop
    b CT_L
    addiu t1, t1, 8
CT_NONE:                    # no page (or a page without English): nothing shown
    la t0, TITLEON
    sw zero, 0(t0)
    la t0, MASKON
    b CT_RET
    sw zero, 0(t0)
CT_HIT:
    lhu t3, 2(t1)
    lw t6, 4(t1)
    la t5, CURCNT
    sw t3, 0(t5)
    la t7, CURLIST
    sw t6, 0(t7)
    la t0, FRAMEN
    sw zero, 0(t0)
    addiu t4, zero, -1
    la t0, CURIDX
    sw t4, 0(t0)
    la t0, CONVIDX
    sw t4, 0(t0)
    la t0, MASKON
    sw zero, 0(t0)
    addiu t4, zero, 128
    la t0, RCENTER
    sw t4, 0(t0)
    addiu t4, zero, BOTY
    la t0, VY
    sw t4, 0(t0)
    lui t0, 0x8019
    lw t4, -19936(t0)       # the page's lines are timed from its step
    la t0, VSTART
    sw t4, 0(t0)
    addiu t4, zero, 1
    la t0, TITLEON
    sw t4, 0(t0)
CT_RET:
    jr ra
    nop

SUBDRAW:                    # replaces `jal DrawOTag` ($80165CDC) in the main loop at $80103060; a0 = the list
    addiu sp, sp, -32
    sw ra, 16(sp)
    sw a0, 20(sp)
    la t0, LASTMOD          # undo last frame's link if that item still points at our sprite
    lw t1, 0(t0)
    lw t2, 8(t0)
    beq t1, zero, SD_CLEAN
    nop
    lw t3, 0(t1)
    nop
    bne t3, t2, SD_FORGET
    nop
    lw t3, 4(t0)
    nop
    sw t3, 0(t1)
SD_FORGET:
    sw zero, 0(t0)
SD_CLEAN:
    lui t0, 0x801c          # attract demo after the title: state word $801B87D0 = $000E0006, its clock
    lw t1, -0x7830(t0)      # (30 a second) at $801B87D4
    lui t2, 0x000e
    ori t2, t2, 6
    la t3, ATTRON
    lw t4, 0(t3)
    bne t1, t2, SD_NOATT
    nop
    bne t4, zero, SD_ATTCLK
    nop
    addiu t4, zero, 1
    sw t4, 0(t3)
    la t5, ATTN             # start the attract captions like a voice clip (VON)
    lw t6, 0(t5)
    la t5, CURCNT
    sw t6, 0(t5)
    la t6, ATTLIST
    la t5, CURLIST
    sw t6, 0(t5)
    la t0, FRAMEN
    sw zero, 0(t0)
    addiu t4, zero, -1
    la t0, CURIDX
    sw t4, 0(t0)
    la t0, CONVIDX
    sw t4, 0(t0)
    la t0, MASKON
    sw zero, 0(t0)
    addiu t4, zero, 128
    la t0, RCENTER
    sw t4, 0(t0)
    addiu t4, zero, 1
    la t0, TITLEON
    sw t4, 0(t0)
    jal SPRY
    addiu a0, zero, ATTY
SD_ATTCLK:
    lui t0, 0x801c
    lw t1, -0x782c(t0)      # demo clock -> VSTART = now - clock * 2 (TITLESUB counts vertical blanks / 4)
    lui t2, 0x8019
    lw t3, -19936(t2)
    sll t1, t1, 1
    subu t3, t3, t1
    la t4, VSTART
    b SD_CLEAN2
    sw t3, 0(t4)
SD_NOATT:
    beq t4, zero, SD_CLEAN2
    nop
    sw zero, 0(t3)          # demo over: captions off, sprites back at the top
    la t0, TITLEON
    sw zero, 0(t0)
    la t0, MASKON
    sw zero, 0(t0)
    jal SPRY
    addiu a0, zero, TSY
SD_CLEAN2:
    jal CREDTICK
    nop
    la t0, BON              # battle voice (bank V): small font, bottom left (ported from Game 3)
    lw t1, 0(t0)
    nop
    beq t1, zero, SB_OFF
    nop
    lui t0, 0x8019         # clock = vertical blanks since the voice started / 4 (15 ticks a second)
    lw t1, -19936(t0)
    la t2, VSTART
    lw t3, 0(t2)
    nop
    subu t1, t1, t3
    srl t1, t1, 2
    la t2, BCNT             # which subtitle: start <= clock < end (v0 = index or -1)
    lw t2, 0(t2)
    la t3, BLIST
    lw t3, 0(t3)
    addiu v0, zero, -1
    move t4, zero
SB_FIND:
    beq t4, t2, SB_FOUND
    nop
    lhu t5, 0(t3)
    lhu t6, 2(t3)
    sltu t7, t1, t5
    bne t7, zero, SB_NEXT
    nop
    sltu t7, t1, t6
    beq t7, zero, SB_NEXT
    nop
    b SB_FOUND
    move v0, t4
SB_NEXT:
    addiu t4, t4, 1
    b SB_FIND
    addiu t3, t3, 8
SB_FOUND:
    la t2, BIDX
    lw t3, 0(t2)
    nop
    beq v0, t3, SB_HAVE
    nop
    sw v0, 0(t2)
    bltz v0, SD_GO          # between subtitles: nothing drawn
    nop
    la t2, BLIST
    lw t2, 0(t2)
    sll t3, v0, 3
    addu t2, t2, t3
    lw a0, 4(t2)
    jal BRENDER             # text -> TBUF (small font, outline)
    nop
SB_HAVE:
    la t0, BIDX
    lw t1, 0(t0)
    nop
    bltz t1, SD_GO
    nop
SB_DRAW:
    la a0, STRECT
    la a1, TBUF
    jal 0x80165994
    nop
    la a0, STCRECT
    la a1, STPAL
    jal 0x80165994
    nop
    la t0, SFLIP3           # two sprites, used in turn (one may still be in a list the chip is drawing)
    lw t1, 0(t0)
    nop
    xori t1, t1, 1
    sw t1, 0(t0)
    la t2, SPRE
    beq t1, zero, SB_ADD
    nop
    la t2, SPRF             # (never `la` in a delay slot: it is two instructions)
SB_ADD:
    lw t3, 20(sp)           # append the sprite at the very end of the frame's list (drawn last)
    lui t5, 0x00ff
    ori t5, t5, 0xffff
    lui t9, 0x8000
    ori t8, zero, 20000     # (guard against a broken list)
SB_L:
    lw t4, 0(t3)
    addiu t8, t8, -1
    beq t8, zero, SD_GO
    and t6, t4, t5
    beq t6, t5, SB_END
    nop
    b SB_L
    or t3, t6, t9
SB_END:
    lui t7, 0x09ff
    ori t7, t7, 0xffff
    sw t7, 0(t2)            # our sprite ends the list
    la t7, LASTMOD          # remember the item we change (undone next frame)
    sw t3, 0(t7)
    sw t4, 4(t7)
    and t8, t2, t5
    lui t9, 0xff00
    and t4, t4, t9
    or t4, t4, t8
    sw t4, 8(t7)
    sw t4, 0(t3)            # the old last item -> our sprite
    b SD_GO                 # (the story path is off while a battle voice runs)
    nop
SB_OFF:
    lw a0, 20(sp)
    la t0, TITLEON
    lw t1, 0(t0)
    nop
    beq t1, zero, SD_GO
    nop
    lui t0, 0x8019
    lw t1, -19936(t0)       # skip when the title path drew a subtitle in the last few frames
    la t2, LASTT
    lw t3, 0(t2)
    nop
    subu t1, t1, t3
    sltiu t1, t1, 8
    bne t1, zero, SD_GO
    nop
    la t0, ATTRON           # voice subtitles: at the position their clip asks for (VY: battle voices at the
    lw t1, 0(t0)            # top, clear of the menus; the rest at the bottom); the attract demo sets its own
    la t0, VY
    lw a0, 0(t0)
    bne t1, zero, SD_POS
    nop
    jal SPRY
    nop
SD_POS:
    lw a0, 20(sp)
    la t0, VAPPEND
    sw a0, 0(t0)
    jal TITLESUB
    nop
    la t0, VAPPEND
    sw zero, 0(t0)
SD_GO:
    lw a0, 20(sp)
    lw ra, 16(sp)
    addiu sp, sp, 32
    j 0x80165cdc
    nop

BRENDER:                    # a0 = text (lines split by 10): drawn into TBUF (4-bit 256x32: 1 black, 2 white)
    addiu sp, sp, -40
    sw ra, 36(sp)
    sw s0, 8(sp)
    sw s1, 12(sp)
    sw s2, 16(sp)
    sw s3, 20(sp)
    sw s4, 24(sp)
    sw s5, 28(sp)
    sw s6, 32(sp)
    move s0, a0
    la t0, TBUF
    addiu t1, zero, 1024
BR_CLR:
    sw zero, 0(t0)
    addiu t1, t1, -1
    bne t1, zero, BR_CLR
    addiu t0, t0, 4
    move t0, s0             # count the lines (at most 3: the block ends at the texture's bottom)
    addiu t1, zero, 1
BR_CNT:
    lbu t2, 0(t0)
    addiu t0, t0, 1
    beq t2, zero, BR_CNTD
    addiu t3, t2, -10
    bne t3, zero, BR_CNT
    nop
    b BR_CNT
    addiu t1, t1, 1
BR_CNTD:
    sltiu t3, t1, 4
    bne t3, zero, BR_N
    nop
    addiu t1, zero, 3
BR_N:
    addiu t3, zero, 3
    subu t3, t3, t1
    sll t4, t3, 3
    sll t3, t3, 1
    addu t3, t3, t4         # (3 - lines) * 10
    addiu s2, t3, 1         # y of the first line
    addiu s1, zero, 1       # x
BR_CH:
    lbu t0, 0(s0)
    addiu s0, s0, 1
    beq t0, zero, BR_RET
    addiu t1, t0, -10
    bne t1, zero, BR_GL
    nop
    addiu s1, zero, 1
    b BR_CH
    addiu s2, s2, 10
BR_GL:
    addiu t0, t0, -32
    sltiu t1, t0, 95
    bne t1, zero, BR_G2
    nop
    move t0, zero
BR_G2:
    sll t1, t0, 3
    sll t0, t0, 1
    addu t0, t0, t1         # * 10 bytes a glyph
    la t1, BFONT
    addu s3, t0, t1
    move s4, zero           # row
BR_ROW:
    addu t0, s3, s4
    lbu s5, 0(t0)
    move s6, zero           # column
BR_COL:
    beq s5, zero, BR_ROWN
    andi t0, s5, 0x80
    beq t0, zero, BR_COLN
    nop
    addu a1, s1, s6
    jal INK
    addu a2, s2, s4
BR_COLN:
    sll s5, s5, 1
    andi s5, s5, 0xff
    b BR_COL
    addiu s6, s6, 1
BR_ROWN:
    addiu s4, s4, 1
    sltiu t0, s4, 9
    bne t0, zero, BR_ROW
    nop
    lbu t0, 9(s3)           # advance
    nop
    b BR_CH
    addu s1, s1, t0
BR_RET:
    lw ra, 36(sp)
    lw s0, 8(sp)
    lw s1, 12(sp)
    lw s2, 16(sp)
    lw s3, 20(sp)
    lw s4, 24(sp)
    lw s5, 28(sp)
    lw s6, 32(sp)
    jr ra
    addiu sp, sp, 40

INK:                        # a1 = x, a2 = y: white pixel, black outline around it (right, below, left, above)
    addiu sp, sp, -24
    sw ra, 20(sp)
    jal PX
    addiu a3, zero, 2
    addiu a3, zero, 1
    addiu a1, a1, 1
    jal PX
    nop
    addiu a2, a2, 1
    jal PX
    nop
    addiu a1, a1, -1
    jal PX
    nop
    addiu a2, a2, -2
    jal PX
    nop
    addiu a1, a1, -1
    jal PX
    addiu a2, a2, 1
    lw ra, 20(sp)
    nop
    jr ra
    addiu sp, sp, 24

PX:                         # TBUF pixel (a1, a2) = a3; a3 = 1 (outline) only where still empty
    sll t0, a2, 7
    srl t1, a1, 1
    addu t0, t0, t1
    la t1, TBUF
    addu t0, t0, t1
    lbu t2, 0(t0)
    andi t3, a1, 1
    sll t3, t3, 2
    srlv t4, t2, t3
    andi t4, t4, 15
    addiu t5, zero, 2
    beq a3, t5, PX_W
    nop
    bne t4, zero, PX_R
    nop
PX_W:
    addiu t6, zero, 15
    sllv t6, t6, t3
    nor t6, t6, zero
    and t2, t2, t6
    sllv t7, a3, t3
    or t2, t2, t7
    sb t2, 0(t0)
PX_R:
    jr ra
    nop

SPRY:                       # a0 = screen y of the SUBDRAW path's sprites (SPRC/SPRD)
    addiu t1, a0, 31
    la t0, SPRC
    sh a0, 10(t0)
    sh a0, 18(t0)
    sh t1, 26(t0)
    sh t1, 34(t0)
    la t0, SPRD
    sh a0, 10(t0)
    sh a0, 18(t0)
    sh t1, 26(t0)
    jr ra
    sh t1, 34(t0)

    .align 2
VPEND:
    .word -1
ATTRON:
    .word 0
BON:
    .word 0
BIDX:
    .word -1
BCNT:
    .word 0
BLIST:
    .word 0
SFLIP3:
    .word 0
SPRE:
    .word 0x09000000, 0x2c808080
    .half BSX, BSY, TUV0, TCLUT
    .half BSX2, BSY, TUV1, TTPAGE
    .half BSX, BSY2, TUV2, 0
    .half BSX2, BSY2, TUV3, 0
SPRF:
    .word 0x09000000, 0x2c808080
    .half BSX, BSY, TUV0, TCLUT
    .half BSX2, BSY, TUV1, TTPAGE
    .half BSX, BSY2, TUV2, 0
    .half BSX2, BSY2, TUV3, 0
CREDTAB:
    .word 0
CREDZ:
    .word 0
CREDLAST:
    .word -1
VY:
    .word TSY
VSTART:
    .word 0
PREVCOPY:
    .word 0
VAPPEND:
    .word 0
LASTT:
    .word -1000
LASTMOD:
    .word 0, 0, 0           # item changed, its old tag, the tag we wrote
STRECT:
    .half TVX, TVY, 64, 32
STCRECT:
    .half TCX, TCY, 16, 1
STPAL:
    .half 0, 0x8000, 0x7fff, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
SPRA:
    .word 0x09000000, 0x2c808080
    .half TSX, TSY, TUV0, TCLUT
    .half TSX2, TSY, TUV1, TTPAGE
    .half TSX, TSY2, TUV2, 0
    .half TSX2, TSY2, TUV3, 0
SPRB:
    .word 0x09000000, 0x2c808080
    .half TSX, TSY, TUV0, TCLUT
    .half TSX2, TSY, TUV1, TTPAGE
    .half TSX, TSY2, TUV2, 0
    .half TSX2, TSY2, TUV3, 0
SPRC:
    .word 0x09000000, 0x2c808080
    .half TSX, TSY, TUV0, TCLUT
    .half TSX2, TSY, TUV1, TTPAGE
    .half TSX, TSY2, TUV2, 0
    .half TSX2, TSY2, TUV3, 0
SPRD:
    .word 0x09000000, 0x2c808080
    .half TSX, TSY, TUV0, TCLUT
    .half TSX2, TSY, TUV1, TTPAGE
    .half TSX, TSY2, TUV2, 0
    .half TSX2, TSY2, TUV3, 0
SFLIP2:
    .word 0
TBUF:
    .space 4096
"""


def credits_asm(with_rolls=True):
    """staff rolls (script/endcredits.json, made by tools/endcredits.py): scene -> {page step: [[start, end, text]]}"""
    import moviesubs
    cred = json.load(open(CREDITS, encoding="utf-8"))
    cred = {k: v for k, v in cred.items() if not k.startswith("_") and with_rolls}   # the rolls play on disc 3
    src = "    .align 2\nSSUBDIR:\n"
    for key in sorted(cred):
        f, sec = key.split(":")
        src += "    .word %d\n    .half %d, 0\n    .word CT_%s_%s\n" % (int(f), int(sec), f, sec)
    src += "    .word -1\n    .half 0, 0\n    .word 0\n"
    for key in sorted(cred):
        f, sec = key.split(":")
        src += "    .align 2\nCT_%s_%s:\n" % (f, sec)
        for step in sorted(cred[key], key=int):
            src += "    .half %d, %d\n    .word CP_%s_%s_%s\n" % (int(step), len(cred[key][step]), f, sec, step)
        src += "    .half 0xffff, 0\n    .word 0\n"
        for step in sorted(cred[key], key=int):
            src += "    .align 2\nCP_%s_%s_%s:\n" % (f, sec, step)
            lines = cred[key][step]
            for k, (a, b, text) in enumerate(lines):
                src += "    .half %d, %d\n    .word CL_%s_%s_%s_%d\n" % (moviesubs.frames(a), moviesubs.frames(b), f, sec, step, k)
            for k, (a, b, text) in enumerate(lines):
                src += "CL_%s_%s_%s_%d:\n    .byte %s, 0\n" % (f, sec, step, k,
                                                         ", ".join(str(ord(c)) for c in moviesubs.wrap(text, WIDTH)))
    return src


def data_asm(program):
    import moviesubs
    import glob
    subs = {}
    for p in sorted(glob.glob(os.path.join(os.path.dirname(SUBS), "voices*.json"))):   # voices.json, voices_v.json
        subs.update(json.load(open(p, encoding="utf-8")))
    import recaps
    subs = {k: v for k, v in subs.items() if not k.startswith("_") and v and k not in recaps.RECAP
            and k.split(":")[0] not in TEXTBANKS}
    for k in list(subs):     # alarm voices: one line at a time (the band above that page's title holds one line)
        bank, sector = k.split(":")
        if bank.upper() == "NA" and int(sector) in ALARM:
            out = []
            for a, b, text in subs[k]:
                lines = moviesubs.wrap(text, WIDTH).split(chr(10))
                fa, fb = moviesubs.frames(a) / moviesubs.FPS, moviesubs.frames(b) / moviesubs.FPS
                tot, t = sum(len(x) for x in lines), fa
                for x in lines:
                    d = (fb - fa) * len(x) / tot
                    out.append([round(t, 2), round(t + d, 2), x])
                    t += d
            subs[k] = out
    tabs = moviesubs.tables(program)
    for names in tabs.values():      # the shared banks must sit below SHAREDMAX on every disc, the others above
        for i, n in enumerate(names):
            if n.endswith("_STR.DAT"):
                assert (i < SHAREDMAX) == (n in ("V_STR.DAT", "Y_STR.DAT", "NA_STR.DAT")), (i, n)
    subs = {k: v for k, v in subs.items() if any(k.split(":")[0].upper() + "_STR.DAT" in n for n in tabs.values())}
    src = credits_asm(3 in tabs)
    src += "    .align 2\nVSUBDIR:\n"
    for clip in sorted(subs):
        bank, sector = clip.split(":")
        keys = set()     # shared banks: one key for every disc (VREQ leaves the disc out for files < SHAREDMAX)
        for disc, names in tabs.items():
            if bank.upper() + "_STR.DAT" in names:
                i = names.index(bank.upper() + "_STR.DAT")
                keys.add((0 if i < SHAREDMAX else (disc - 1) << 24) | i << 16 | int(sector))
        for key in sorted(keys):
            y = BATTLEY if bank.upper() in TOPBANKS else BOTY
            if bank.upper() == "NA" and int(sector) in ALARM:
                y = ALARMY
            src += "    .word %d\n    .half %d, %d\n    .word VL_%s_%s\n" % (key, len(subs[clip]), y, bank, sector)
    src += "    .word -1\n    .half 0, 0\n    .word 0\n"
    att = json.load(open(ATTRACT, encoding="utf-8"))["ATTRACT"]
    src += "    .align 2\nATTN:\n    .word %d\nATTLIST:\n" % len(att)
    for k, (a, b, text) in enumerate(att):
        src += "    .half %d, %d\n    .word AT_%d\n" % (moviesubs.frames(a), moviesubs.frames(b), k)
    for k, (a, b, text) in enumerate(att):
        src += "AT_%d:\n    .byte %s, 0\n" % (k, ", ".join(str(ord(c)) for c in moviesubs.wrap(text, WIDTH)))
    for clip in sorted(subs):
        bank, sector = clip.split(":")
        src += "    .align 2\nVL_%s_%s:\n" % (bank, sector)
        for k, (a, b, text) in enumerate(subs[clip]):
            src += "    .half %d, %d\n    .word VT_%s_%s_%d\n" % (moviesubs.frames(a), moviesubs.frames(b), bank, sector, k)
        for k, (a, b, text) in enumerate(subs[clip]):
            if bank.upper() in TOPBANKS:
                text = os.environ.get("YM_BSUBTEST") or text     # test builds only: one long text everywhere
                lines = smallfont.wrap(text, WRAP)
                if len(lines) > 3:
                    raise ValueError("battle subtitle longer than 3 lines: %r" % text)
                t = "\n".join(lines)
            else:
                t = moviesubs.wrap(text, WIDTH)
            src += "VT_%s_%s_%d:\n    .byte %s, 0\n" % (bank, sector, k, ", ".join(str(ord(c)) for c in t))
    src += "    .align 2\nBFONT:\n    .byte %s\n" % ", ".join(str(x) for x in smallfont.data())
    return src


def asm(program):
    v0 = TVY - 256
    import credit
    c = dict(SHAREDMAX=SHAREDMAX, BATTLEY=BATTLEY, BSX=BSX, BSY=BSY, BSX2=BSX + 256, BSY2=BSY + 31, BOTY=BOTY, ATTY=ATTY, FRONTOFF=credit.FRONT, TVX=TVX, TVY=TVY, TCX=TCX, TCY=TCY, TSX=TSX, TSY=TSY, TSX2=TSX + 256, TSY2=TSY + 31, TUV0=v0 << 8,
             TUV1=255 | v0 << 8, TUV2=(v0 + 31) << 8, TUV3=255 | (v0 + 31) << 8,
             TCLUT=(TCY << 6) | (TCX >> 4), TTPAGE=(TVX // 64) | (1 << 4))
    src = ASM
    for k in sorted(c, key=len, reverse=True):
        src = re.sub(r"\b%s\b" % k, str(c[k]), src)
    return src + data_asm(program)
