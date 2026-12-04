-- RAM dumps at the frames listed in YM_FRAMES ("f1 f2 ..."), then quit.
local p, last = {}, 0
for f in string.gmatch(os.getenv("YM_FRAMES"), "%d+") do
    f = tonumber(f); p[#p + 1] = { frame = f, dump = string.format("d%05d", f) }; if f > last then last = f end
end
p[#p + 1] = { frame = last + 2, quit = true }
return p
