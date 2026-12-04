-- Boot; START at YM_T0 s, then YM_KEYS 2 s apart; screenshots every YM_EVERY frames from YM_S0 to the end.
local t0 = tonumber(os.getenv("YM_T0") or "126")
local p = { { frame = t0 * 60, press = "START" } }
local f = t0 * 60 + 120
for k in string.gmatch(os.getenv("YM_KEYS") or "", "%S+") do
    if k ~= "WAIT" then p[#p + 1] = { frame = f, press = k } end
    f = f + 120
end
for g = tonumber(os.getenv("YM_S0") or tostring(t0 * 60)), f, tonumber(os.getenv("YM_EVERY") or "20") do
    p[#p + 1] = { frame = g, shot = string.format("s%05d", g) }
end
p[#p + 1] = { frame = f + 1, quit = true }
return p
