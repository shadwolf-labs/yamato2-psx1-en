-- Boot; START at YM_T0 s, then YM_KEYS 2 s apart; RAM dumps + shots at the frames in YM_FRAMES.
local t0 = tonumber(os.getenv("YM_T0") or "126")
local p = { { frame = t0 * 60, press = "START" } }
local f = t0 * 60 + 120
for k in string.gmatch(os.getenv("YM_KEYS") or "", "%S+") do
    if k ~= "WAIT" then p[#p + 1] = { frame = f, press = k } end
    f = f + 120
end
local last = 0
for g in string.gmatch(os.getenv("YM_FRAMES"), "%d+") do
    g = tonumber(g)
    p[#p + 1] = { frame = g, dump = string.format("d%05d", g) }
    p[#p + 1] = { frame = g, shot = string.format("d%05d", g) }
    if g > last then last = g end
end
p[#p + 1] = { frame = last + 2, quit = true }
return p
