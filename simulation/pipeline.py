"""Full, consistent dataset: build each case fresh, then run the listed analyses.
usage: pipeline.py STAGE   (STAGE = test | cases | head | tol)"""
from config import HERE, PROJ, PID, CST_LIB  # edit config.py for your machine
import sys, json, subprocess
sys.path.append(CST_LIB)
import cst.interface
S = HERE
PY = sys.executable
def close_all():
    de = cst.interface.DesignEnvironment.connect(PID)
    for p in de.list_open_projects():
        try: de.get_open_project(p).close()
        except Exception as e: print("close err", p, e)
def build(case, dgs, amc, head, hd="1000000"):
    close_all()
    r = subprocess.run([PY, S + r"\build_case.py", str(PID), case, dgs, amc, head, hd], capture_output=True, text=True)
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-600:], flush=True)
def an(case, tag, params=None, head=False):
    args = [PY, S + r"\analyze.py", str(PID), case, tag, json.dumps(params or {})] + (["head"] if head else [])
    r = subprocess.run(args, capture_output=True, text=True)
    print((r.stdout.strip().splitlines() or ["(no output)"])[-1], flush=True)
    if r.returncode: print("ERR", tag, r.stderr[-600:], flush=True)

st = sys.argv[1]
TOL = [-0.10, -0.05, -0.02, 0.02, 0.05, 0.10]
if st == "test":
    build("THz_Baseline", "0", "0", "0"); an("THz_Baseline", "baseline"); an("THz_Baseline", "base_tolchk", {"tol_dim": "0.02"})
    an("THz_Baseline", "baseline", {"tol_dim": "0"})
if st == "cases":
    build("THz_Baseline", "0", "0", "0"); an("THz_Baseline", "baseline")
    build("THz_DGS", "1", "0", "0"); an("THz_DGS", "dgs")
    build("THz_AMC", "0", "1", "0"); an("THz_AMC", "amc")
    build("THz_Hybrid", "1", "1", "0"); an("THz_Hybrid", "hybrid")
if st == "tol":
    for t in TOL: an("THz_Hybrid", f"tol_p_{t:+.2f}", {"tol_p": str(t)})
    an("THz_Hybrid", "tmp", {"tol_p": "0"})
    for t in TOL: an("THz_Hybrid", f"tol_h_{t:+.2f}", {"tol_h": str(t)})
    an("THz_Hybrid", "tmp", {"tol_h": "0"})
    for e in [3.15, 3.325, 3.43, 3.57, 3.675, 3.85]: an("THz_Hybrid", f"eps_{e}", {"eps_sub": str(e)})
    an("THz_Hybrid", "tmp", {"eps_sub": "3.5"})
    for td in [0.001, 0.005, 0.01]: an("THz_Hybrid", f"tand_{td}", {"tand_sub": str(td)})
    an("THz_Hybrid", "hybrid", {"tand_sub": "0.0027"})
if st == "head":
    build("THz_Hybrid_Head", "1", "1", "1"); an("THz_Hybrid_Head", "head_hyb_1mm", head=True)
    for d, nm in [("300000", "0p3mm"), ("3000000", "3mm")]:
        an("THz_Hybrid_Head", f"head_hyb_{nm}", {"head_d": d}, head=True)
    an("THz_Hybrid_Head", "head_hyb_1mm_gap20", {"head_d": "1000000", "air_gap": "20000"}, head=True)
    an("THz_Hybrid_Head", "head_hyb_1mm_gap4", {"air_gap": "4000"}, head=True)
    an("THz_Hybrid_Head", "tmp_head", {"air_gap": "8000"}, head=False)
    build("THz_Baseline_Head", "0", "0", "1"); an("THz_Baseline_Head", "head_base_1mm", head=True)
    an("THz_Baseline_Head", "head_base_0p3mm", {"head_d": "300000"}, head=True)
    build("THz_AMC_Head", "0", "1", "1"); an("THz_AMC_Head", "head_amc_1mm", head=True)
    build("THz_DGS_Head", "1", "0", "1"); an("THz_DGS_Head", "head_dgs_1mm", head=True)

