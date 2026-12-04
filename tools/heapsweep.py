"""Memory check of every scene on a test disc: jump into each scene, play it (Circle every 2 s) and walk the
game's heap in RAM dumps every 4 s. Reports the least room left between the heap's top and our code block.

  python -X utf8 tools/heapsweep.py DISC CUE STATE FIRST LAST OUT.json [--title] [--jobs 5] [--d0 F] [--secs S]

STATE: disc 1 = a state before the NEW GAME jump (prologue still to come, e.g. captures/bj2/n40 patched with
tools/statepatch.py); discs 2/3 = the title screen (--title: START, Circle). Dumps go to a temporary folder and
are deleted; per scene the result keeps: least room (KB), most heap in use, frames, crash/freeze, last
screenshot (kept in OUT folder as N.png).
"""
import concurrent.futures as cf
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths


def walk(r):
    w = lambda a: struct.unpack_from("<I", r, a & 0x1FFFFF)[0]
    cur, top, used = 0x80010000, 0x80010000, 0
    for _ in range(5000):
        nx, fl = w(cur), w(cur + 8)
        if not (0x80010000 < nx <= 0x80100000) or nx <= cur:
            return top, used
        if fl & 0x80000000:
            used += nx - cur
            top = nx
        cur = nx
    return top, used


def base_of(disc):
    """our block's start = the heap's end (EXE load address of the built program)"""
    p = os.path.join(paths.ROOT, "work", "en", "disc%d" % disc, "SLPS_027.6%d" % disc)
    return struct.unpack_from("<I", open(p, "rb").read(), 0x18)[0]


def one(n, a):
    tmp = tempfile.mkdtemp(prefix="hs%d_" % n, dir=a["tmp"])
    env = dict(os.environ, YM_JUMP=str(n), YM_D0=str(a["d0"]), YM_SECS=str(a["secs"]),
               YM_TITLE="1" if a["title"] else "0")
    cmd = [sys.executable, "-I", os.path.join(HERE, "redux.py"), os.path.join(HERE, "redux", "plans", "heapscene.lua"),
           tmp, "--state", a["state"], "--disc", a["cue"], "--bios", "us"]
    res = {"scene": n}
    p = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    try:
        log, _ = p.communicate(timeout=a["timeout"])
    except subprocess.TimeoutExpired:
        res["timeout"] = True       # emulator stopped (e.g. on a crash): end this run's process tree only
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        log, _ = p.communicate()
    if "exception" in log.lower():
        res["crash"] = [l for l in log.splitlines() if "xception" in l][:2]
    rooms, useds, shots = [], [], []
    for f in sorted(os.listdir(tmp)):
        if f.endswith(".ram"):
            top, used = walk(open(os.path.join(tmp, f), "rb").read())
            rooms.append(((a["base"] - top) // 1024, f))
            useds.append(used // 1024)
        if f.startswith("s") and f.endswith(".png"):
            shots.append(f)
    if rooms:
        res["least_room_kb"], res["at"] = min(rooms)
        res["most_used_kb"] = max(useds)
    res["dumps"] = len(rooms)
    if not rooms:
        res["log"] = log.splitlines()[-6:]
    if shots:
        shutil.copy(os.path.join(tmp, shots[-1]), os.path.join(a["outdir"], "%d.png" % n))
        try:
            from PIL import Image
            ims = [Image.open(os.path.join(tmp, s)).convert("L") for s in shots[-3:]]
            res["black_end"] = all(max(im.tobytes()) < 16 for im in ims)
            res["frozen_end"] = len(ims) == 3 and ims[0].tobytes() == ims[1].tobytes() == ims[2].tobytes()
        except Exception:
            pass
    shutil.rmtree(tmp, ignore_errors=True)
    return res


def main():
    args = sys.argv[1:]
    a = {"title": "--title" in args, "jobs": 5, "d0": 300, "secs": 90}
    args = [x for x in args if x != "--title"]
    for k in ("--jobs", "--d0", "--secs"):
        if k in args:
            i = args.index(k)
            a[k[2:]] = int(args[i + 1])
            del args[i:i + 2]
    disc, a["cue"], a["state"], first, last, out = int(args[0]), args[1], args[2], int(args[3]), int(args[4]), args[5]
    a["base"] = base_of(disc)
    a["outdir"] = os.path.splitext(out)[0]
    os.makedirs(a["outdir"], exist_ok=True)
    a["tmp"] = tempfile.mkdtemp(prefix="heapsweep_")
    a["timeout"] = 120 + (a["d0"] / 60 + a["secs"]) * 3
    done = json.load(open(out)) if os.path.exists(out) else {}
    todo = [n for n in range(first, last + 1) if str(n) not in done]
    print("block base %08x, %d scenes to run" % (a["base"], len(todo)), flush=True)
    with cf.ThreadPoolExecutor(a["jobs"]) as ex:
        for res in ex.map(lambda n: one(n, a), todo):
            done[str(res["scene"])] = res
            json.dump(done, open(out, "w"), indent=1)
            print(json.dumps(res), flush=True)
    shutil.rmtree(a["tmp"], ignore_errors=True)


if __name__ == "__main__":
    main()
