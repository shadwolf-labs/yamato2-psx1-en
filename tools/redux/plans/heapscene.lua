-- Memory check of one scene (tools/heapsweep.py). From a state: optional NEW GAME from the title (YM_TITLE=1:
-- START, then Circle), poke the jump number YM_JUMP, then Circle every 2 s; from frame YM_D0 a screenshot and a
-- RAM dump every 4 s for YM_SECS seconds.
local p = { { frame = 3, poke = 0x800FFFFC, value = tonumber(os.getenv("YM_JUMP")), size = 2 } }
local f = 20
if os.getenv("YM_TITLE") == "1" then
    p[#p + 1] = { frame = 60, press = "START" }
    p[#p + 1] = { frame = 240, press = "CIRCLE" }
    f = 300
end
local d0 = tonumber(os.getenv("YM_D0") or "300")
local stop = d0 + 60 * tonumber(os.getenv("YM_SECS") or "90")
local step = tonumber(os.getenv("YM_STEP") or "240")   -- frames between RAM dumps (YM_STEP=60: every second)
local nextd = d0
while f < stop do
    f = f + 120
    while nextd <= f do
        if nextd >= d0 then
            p[#p + 1] = { frame = nextd - 4, shot = string.format("s%05d", nextd) }
            p[#p + 1] = { frame = nextd - 3, dump = string.format("d%05d", nextd) }
        end
        nextd = nextd + step
    end
    p[#p + 1] = { frame = f, press = "CIRCLE" }
end
p[#p + 1] = { frame = f + 10, quit = true }
return p
