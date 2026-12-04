-- Disc-swap test to reach disc 3 scenes from NEW GAME (test discs only): boot a disc 3 test build made with
-- YM_JUMPFROM=<disc 1 first scene> and --start N; NEW GAME asks for disc 1 -> swap to YM_D1 (lid); when the
-- jump fires (write to JDONE = YM_JDONE) swap back to disc 3 silently and set the disc byte $801EDA83 = 2.
-- Then Circle every 2 s with screenshots for YM_SECS seconds, RAM dumps every 60 s.
local d1 = os.getenv("YM_D1")
local d3 = os.getenv("YM_D3")
local secs = tonumber(os.getenv("YM_SECS") or "400")
local p = {}
p[#p + 1] = { frame = 2, bp = tonumber(os.getenv("YM_JDONE")), kind = "Write", after = 9000, once_iso = d3, once_poke = 0x801EDA83, once_value = 2 }
p[#p + 1] = { frame = 140 * 60, press = "START" }
p[#p + 1] = { frame = 143 * 60, press = "CIRCLE" }
p[#p + 1] = { frame = 148 * 60, shot = "prompt" }
p[#p + 1] = { frame = 150 * 60, iso = d1, lid = true }
local f = 156 * 60
local n = 0
while f < (156 + secs) * 60 do
    n = n + 1
    p[#p + 1] = { frame = f - 2, shot = string.format("e%03d", n) }
    if n % 30 == 0 then p[#p + 1] = { frame = f - 1, dump = string.format("e%03d", n), state = string.format("e%03d", n) } end
    p[#p + 1] = { frame = f, press = "CIRCLE" }
    f = f + 120
end
p[#p + 1] = { frame = f, quit = true }
return p
