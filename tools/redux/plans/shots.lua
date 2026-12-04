-- Screenshots every YM_EVERY frames from YM_S0 (frames) for YM_SECS seconds; RAM dump at YM_DUMP (frame).
local s0 = tonumber(os.getenv("YM_S0") or "600")
local secs = tonumber(os.getenv("YM_SECS") or "100")
local every = tonumber(os.getenv("YM_EVERY") or "60")
local p = {}
if os.getenv("YM_BP") then p[#p + 1] = { frame = 2, bp = tonumber(os.getenv("YM_BP")), max = 20 } end
for f = s0, s0 + secs * 60, every do p[#p + 1] = { frame = f, shot = string.format("b%05d", f) } end
p[#p + 1] = { frame = s0 + secs * 60 + 1, quit = true }
return p
