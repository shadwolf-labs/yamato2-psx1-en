-- Boot; START at YM_T0 s, then YM_KEYS 2 s apart; peek YM_ADDR (YM_LEN bytes) every 10 frames from YM_T0-2 s.
local t0 = tonumber(os.getenv("YM_T0") or "126")
local p = { { frame = t0 * 60, press = "START" } }
local f = t0 * 60 + 120
for k in string.gmatch(os.getenv("YM_KEYS") or "", "%S+") do
    if k ~= "WAIT" then p[#p + 1] = { frame = f, press = k } end
    f = f + 120
end
for g = t0 * 60 - 120, f, 10 do p[#p + 1] = { frame = g, peek = tonumber(os.getenv("YM_ADDR")), len = tonumber(os.getenv("YM_LEN") or "12") } end
p[#p + 1] = { frame = f + 1, quit = true }
return p
