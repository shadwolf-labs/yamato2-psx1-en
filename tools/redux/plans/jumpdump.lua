-- From a state before the NEW GAME scene jump: poke jump YM_JUMP, press Circle every 2 s, screenshot + RAM dump
-- every 2 s from frame YM_D0 (default 2700) for YM_N dumps (default 12). For heap checks of jump targets.
local p = { { frame = 3, poke = 0x800FFFFC, value = tonumber(os.getenv("YM_JUMP")), size = 2 } }
local d0, n = tonumber(os.getenv("YM_D0") or "2700"), tonumber(os.getenv("YM_N") or "12")
for f = 140, d0 + 120 * n, 120 do
    if f >= d0 then
        p[#p + 1] = { frame = f - 4, shot = string.format("s%05d", f) }
        p[#p + 1] = { frame = f - 3, dump = string.format("d%05d", f) }
    end
    p[#p + 1] = { frame = f, press = "CIRCLE" }
end
p[#p + 1] = { frame = d0 + 120 * n + 10, quit = true }
return p
