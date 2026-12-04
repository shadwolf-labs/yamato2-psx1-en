-- From a state: press keys (YM_KEYS, 2 s apart), then dump RAM + screenshot at each frame in YM_FRAMES.
local p, f = {}, 20
for k in string.gmatch(os.getenv("YM_KEYS") or "", "%S+") do
    f = f + 120
    if k ~= "WAIT" then p[#p + 1] = { frame = f, press = k } end
end
local last = 0
for fr in string.gmatch(os.getenv("YM_FRAMES"), "%d+") do
    fr = tonumber(fr)
    p[#p + 1] = { frame = fr, dump = string.format("d%05d", fr) }
    p[#p + 1] = { frame = fr, shot = string.format("d%05d", fr) }
    if fr > last then last = fr end
end
p[#p + 1] = { frame = last + 3, quit = true }
return p
