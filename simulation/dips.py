"""Re-derive resonance from saved S11 curves: dip nearest 0.55 THz (interior minima only)."""
from config import HERE, PROJ, PID, CST_LIB  # edit config.py for your machine
import glob, os, json, sys
R = HERE + r"\results"
out = {}
for fn in sorted(glob.glob(os.path.join(R, "*_S11.txt"))):
    tag = os.path.basename(fn)[:-8]
    d = [tuple(map(float, l.split())) for l in open(fn) if l.strip()]
    f = [a for a, b in d]; s = [b for a, b in d]
    mins = [i for i in range(1, len(s) - 1) if s[i] < s[i - 1] and s[i] <= s[i + 1] and s[i] < -6]
    if not mins:
        out[tag] = None; continue
    i = min(mins, key=lambda k: abs(f[k] - 0.55))
    lo = hi = i
    if s[i] < -10:
        while lo > 0 and s[lo - 1] < -10: lo -= 1
        while hi < len(s) - 1 and s[hi + 1] < -10: hi += 1
        bw = (f[hi] - f[lo]) * 1000; band = [f[lo], f[hi]]
    else:
        bw = 0.0; band = None
    s055 = min(d, key=lambda p: abs(p[0] - 0.55))[1]
    out[tag] = {"f_res": round(f[i], 4), "S11_min": round(s[i], 2), "BW_GHz": round(bw, 1), "band": band,
                "S11_055": round(s055, 2), "all_dips": [(round(f[k], 4), round(s[k], 1)) for k in mins]}
json.dump(out, open(os.path.join(R, "dips.json"), "w"), indent=1)
for k, v in out.items():
    print(k, v if v is None else (v["f_res"], v["S11_min"], v["BW_GHz"], v["S11_055"], v["all_dips"]))
