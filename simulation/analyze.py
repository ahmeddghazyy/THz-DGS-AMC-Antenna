"""Run solver on the active project (optionally after setting parameters) and store all metrics.
usage: analyze.py PID CASE TAG [json-params] [head]"""
from config import HERE, PROJ, PID, CST_LIB  # edit config.py for your machine
import sys, os, json, math, subprocess
sys.path.append(CST_LIB)
import cst.interface, cst.results
S = HERE
RES = os.path.join(S, "results"); os.makedirs(RES, exist_ok=True)
pid, case, tag = int(sys.argv[1]), sys.argv[2], sys.argv[3]
params = json.loads(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] else {}
head = len(sys.argv) > 5 and sys.argv[5] == "head"
path = PROJ + rf"\{case}.cst"

de = cst.interface.DesignEnvironment.connect(pid)
openp = [os.path.normcase(p) for p in de.list_open_projects()]
prj = de.get_open_project(path) if os.path.normcase(path) in openp else de.open_project(path)
m3d = prj.model3d
for k, v in params.items():
    m3d.StoreParameter(k, str(v))
if params:
    m3d.Rebuild()
import time as _t
logp = os.path.join(os.path.splitext(path)[0], "Result", "Model.log")
t_start = _t.time()
try:
    if os.environ.get("NOSOLVE") != "1":
        m3d.run_solver()
except Exception as e:
    ok = (os.path.exists(logp) and os.path.getmtime(logp) > t_start and
          "solver finished successfully" in open(logp, encoding="utf-8", errors="ignore").read())
    if not ok:
        raise
    print("note: solver reported an error but log shows a successful run", file=sys.stderr)
prj.save()

r3 = cst.results.ProjectFile(path, allow_interactive=True).get_3d()
def item(name):
    it = r3.get_result_item(name, run_id=0)
    return list(it.get_xdata()), list(it.get_ydata())
def at(name, f0=0.55):
    x, y = item(name)
    j = min(range(len(x)), key=lambda i: abs(x[i] - f0)); v = y[j]
    return abs(v) if isinstance(v, complex) else v

f, y = item(r"1D Results\S-Parameters\S1,1")
db = [20 * math.log10(abs(v)) for v in y]
k = min(range(len(db)), key=lambda i: db[i])
lo = hi = k
while lo > 0 and db[lo] < -10: lo -= 1
while hi < len(db) - 1 and db[hi] < -10: hi += 1
j55 = min(range(len(f)), key=lambda i: abs(f[i] - 0.55))
g55 = abs(y[j55]); gk = abs(y[k])
out = {"case": case, "tag": tag, "params": params,
       "f_res": f[k], "S11_min": db[k], "VSWR_fres": (1 + gk) / (1 - gk),
       "S11_055": db[j55], "VSWR_055": (1 + g55) / (1 - g55),
       "BW_GHz": (f[hi] - f[lo]) * 1000 if db[k] < -10 else 0.0,
       "band": [f[lo], f[hi]] if db[k] < -10 else None,
       "dips": [(f[i], db[i]) for i in range(1, len(db) - 1) if db[i] < db[i - 1] and db[i] <= db[i + 1] and db[i] < -6]}
b = "1D Results\\Power\\Excitation [1]\\"
for nm, key in [("Power Accepted", "P_acc"), ("Power Radiated", "P_rad"), ("Loss in Metals", "P_metal"),
                ("Loss in Dielectrics", "P_diel"), ("Power Absorbed at all Ports", "P_port")]:
    try: out[key] = at(b + nm)
    except Exception: out[key] = None
for nm in r3.get_tree_items():
    if nm.startswith(b + "Loss per Material"):
        out["loss:" + nm.split("\\")[-1]] = at(nm)
with open(os.path.join(RES, f"{tag}_S11.txt"), "w") as fo:
    for a, c in zip(f, db): fo.write(f"{a}\t{c}\n")

ffp = os.path.join(RES, tag)
r = subprocess.run([sys.executable, os.path.join(S, "ff.py"), str(pid), ffp, path], capture_output=True, text=True)
out["ff"] = json.load(open(ffp + "_ff.json"))["summary"] if os.path.exists(ffp + "_ff.json") else r.stderr[-500:]

if head and os.environ.get("NOSAR") != "1":
    sfn = os.path.join(RES, tag + "_sar.txt")
    vba = r'''
Sub Main
  Open "%F%" For Output As #1
  Dim w As Variant
  For Each w In Array(0.0001)
    With SAR
      .Reset
      .PowerlossMonitor "loss (f=0.55) [1]"
      .AverageWeight w
      .SetLabel "SAR " & CStr(w) & "g (1 mW acc.)"
      .SetOption "rescale 0.001"
      .SetOption "scale accepted"
      .Create
      Print #1, CStr(w) & ";" & CStr(.GetValue("max sar")) & ";" & CStr(.GetValue("point sar")) & ";" & CStr(.GetValue("power")) & ";" & CStr(.GetValue("tissue mass")) & ";" & CStr(.GetValue("total sar")) & ";" & CStr(.GetValue("accepted"))
    End With
  Next w
  Close #1
End Sub'''.replace("%F%", sfn)
    try:
        m3d._execute_vba_code(vba)
        rows = [l.strip().split(";") for l in open(sfn)]
        out["SAR"] = [dict(zip(["avg_g", "max_sar", "point_sar", "power_W", "mass_kg", "total_sar", "accepted"],
                               [float(x.replace(",", ".")) for x in rr])) for rr in rows]
    except Exception as e:
        out["SAR"] = f"ERR {e}"
    prj.save()

json.dump(out, open(os.path.join(RES, tag + ".json"), "w"), indent=1)
short = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in out.items() if k not in ("dips",)}
print(json.dumps(short))


