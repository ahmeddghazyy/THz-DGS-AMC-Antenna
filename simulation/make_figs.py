from config import HERE, PROJ, PID, CST_LIB  # edit config.py for your machine
import sys, os, json
sys.path.insert(0, HERE)
from plots import *
import subprocess
subprocess.run([sys.executable, os.path.join(os.path.dirname(R), "dips.py")], capture_output=True)
D = json.load(open(os.path.join(R, "dips.json")))
def J(t):
    p = os.path.join(R, t + ".json")
    return json.load(open(p)) if os.path.exists(p) else None

CASES = [("baseline", "Baseline"), ("dgs", "DGS only"), ("amc", "AMC only"), ("hybrid", "Hybrid DGS-AMC")]
plot_s11([t for t, _ in CASES], [l for _, l in CASES], "s11_cases.png")
plot_s11(["baseline"], ["Baseline"], "s11_baseline.png")
plot_s11(["hybrid"], ["Hybrid DGS-AMC"], "s11_hybrid.png")
plot_vswr("baseline", "vswr_baseline.png"); plot_vswr("hybrid", "vswr_hybrid.png")
plot_pattern(["baseline"], ["Baseline"], "pat_baseline.png")
plot_pattern([t for t, _ in CASES], [l for _, l in CASES], "pat_cases.png")
plot_amc("amc_phase.png")

def vswr_multi(tags, labels, name):
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    for i, (t, lab) in enumerate(zip(tags, labels)):
        d = s11(t)
        if not d: continue
        g = [10 ** (b / 20) for b in d[1]]
        ax.plot(d[0], [(1 + x) / (1 - x) for x in g], color=C[i], lw=1.5, label=lab)
    ax.axhline(2, color="k", ls="--", lw=0.8); ax.set_ylim(1, 6); ax.set_xlim(0.45, 0.7)
    ax.set_xlabel("Frequency (THz)"); ax.set_ylabel("VSWR"); ax.legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(F, name), dpi=200); plt.close(fig)
vswr_multi([t for t, _ in CASES], [l for _, l in CASES], "vswr_cases.png")

def sweep(tags_x, xlabel, name, zoom=(0.45, 0.70)):
    tags = [t for t, x in tags_x]; labels = [x for t, x in tags_x]
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for i, (t, lab) in enumerate(zip(tags, labels)):
        d = s11(t)
        if d: ax.plot(d[0], d[1], color=C[i % len(C)], lw=1.4, label=lab)
    ax.axhline(-10, color="k", ls="--", lw=0.8); ax.axvline(0.55, color="grey", ls=":", lw=0.8)
    ax.set_xlim(*zoom); ax.set_xlabel("Frequency (THz)"); ax.set_ylabel("S11 (dB)")
    ax.legend(frameon=False, fontsize=7, title=xlabel, title_fontsize=8, loc="lower right")
    fig.tight_layout(); fig.savefig(os.path.join(F, name), dpi=200); plt.close(fig)

tp = [("tol_p_-0.10", "−10%"), ("tol_p_-0.05", "−5%"), ("tol_p_-0.02", "−2%"), ("hybrid", "0%"),
      ("tol_p_+0.02", "+2%"), ("tol_p_+0.05", "+5%"), ("tol_p_+0.10", "+10%")]
sweep(tp, "Dimensional tolerance", "tol_p_s11.png", (0.45, 0.70))
th = [(t.replace("p_", "h_"), l) if t != "hybrid" else (t, l) for t, l in tp]
sweep(th, "Substrate thickness", "tol_h_s11.png")
ep = [("eps_3.15", "3.15 (−10%)"), ("eps_3.325", "3.325 (−5%)"), ("eps_3.43", "3.43 (−2%)"), ("hybrid", "3.50"),
      ("eps_3.57", "3.57 (+2%)"), ("eps_3.675", "3.675 (+5%)"), ("eps_3.85", "3.85 (+10%)")]
sweep(ep, "Substrate εr", "eps_s11.png")
sweep([("tand_0.001", "0.001"), ("hybrid", "0.0027"), ("tand_0.005", "0.005"), ("tand_0.01", "0.010")], "tan δ", "tand_s11.png")
sweep([("gap_4", "4 µm"), ("hybrid", "8 µm"), ("gap_12", "12 µm"), ("gap_20", "20 µm")], "AMC air gap", "gap_s11.png")
sweep([("dgs_yc_-60", "−60 µm"), ("dgs_yc_-85", "−85 µm"), ("dgs", "−110 µm"), ("dgs_yc_-135", "−135 µm")], "DGS position y_c", "dgs_s11.png")
sweep([("hybrid", "Free space"), ("head_hyb_0p3mm", "Head @ 0.3 mm"), ("head_hyb_1mm", "Head @ 1 mm"), ("head_hyb_3mm", "Head @ 3 mm")], "Hybrid antenna", "head_s11.png")
plot_pattern(["hybrid", "head_hyb_0p3mm", "head_hyb_1mm", "head_hyb_3mm"], ["Free space", "Head 0.3 mm", "Head 1 mm", "Head 3 mm"], "pat_head.png")

def trend(groups, name):
    """f_res and realized gain vs % deviation for several groups."""
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.2))
    for i, (lab, pts) in enumerate(groups):
        xs, fr, rg = [], [], []
        for t, x in pts:
            if D.get(t) and J(t):
                xs.append(x); fr.append(D[t]["f_res"]); rg.append(J(t)["ff"]["realized gain"])
        axs[0].plot(xs, fr, "o-", color=C[i], label=lab, ms=4); axs[1].plot(xs, rg, "s-", color=C[i], label=lab, ms=4)
    axs[0].axhline(0.55, color="grey", ls=":"); axs[0].set_ylabel("f_res (THz)"); axs[1].set_ylabel("Realized gain @0.55 THz (dBi)")
    for a in axs: a.set_xlabel("Deviation from nominal (%)")
    axs[0].legend(frameon=False, fontsize=7)
    fig.tight_layout(); fig.savefig(os.path.join(F, name), dpi=200); plt.close(fig)
X = [-10, -5, -2, 0, 2, 5, 10]
trend([("Patch/DGS/AMC dims", list(zip([t for t, _ in tp], X))),
       ("Substrate h", list(zip([t for t, _ in th], X))),
       ("Substrate εr", list(zip([t for t, _ in ep], X)))], "tol_trend.png")

def balance(name):
    tags = [t for t, _ in CASES]; labs = [l for _, l in CASES]
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    keys = [("P_rad", "Radiated"), ("P_metal", "Conductor loss"), ("P_diel", "Dielectric loss"), ("P_port", "Higher-order port modes")]
    bottom = [0] * len(tags)
    for i, (k, kl) in enumerate(keys):
        v = [100 * J(t)[k] / J(t)["P_acc"] for t in tags]
        ax.bar(labs, v, bottom=bottom, color=C[i], label=kl, width=0.55)
        bottom = [a + b for a, b in zip(bottom, v)]
    ax.set_ylabel("Share of accepted power (%)"); ax.set_ylim(0, 105); ax.legend(frameon=False, fontsize=7, ncol=2, loc="lower center")
    fig.tight_layout(); fig.savefig(os.path.join(F, name), dpi=200); plt.close(fig)
balance("power_balance.png")
print("figs done")
