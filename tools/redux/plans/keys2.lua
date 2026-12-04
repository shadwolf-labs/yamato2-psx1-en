-- From a save state: press each key in YM_KEYS (space separated) 3 s apart, screenshot before each and at the end.
local p, f = {}, 60
if os.getenv("YM_LOADFILE") then p[#p + 1] = { frame = 1, load = os.getenv("YM_LOADFILE"), addr = tonumber(os.getenv("YM_LOADADDR")) } end
for k in string.gmatch(os.getenv("YM_KEYS"), "%S+") do
    p[#p + 1] = { frame = f - 2, shot = string.format("k%03d", math.floor(f / 60)) }
    p[#p + 1] = { frame = f - 1, peek = 0x801B87D0, len = 4 }
    p[#p + 1] = { frame = f, press = k }
    f = f + 180
end
p[#p + 1] = { frame = f, shot = "kend" }
p[#p + 1] = { frame = f + 1, state = "kend" }
p[#p + 1] = { frame = f + 2, dump = "kend" }
p[#p + 1] = { frame = f + 4, quit = true }
return p
