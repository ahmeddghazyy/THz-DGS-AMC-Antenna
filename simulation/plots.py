from config import HERE, PROJ, PID, CST_LIB  # edit config.py for your machine
import json, os, sys, glob
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = HERE + r"\results"
F = os.path.join(R, "fig"); os.makedirs(F, exist_ok=True)
plt.rcParams.update({"font.family": "Arial", "font.size": 10, "axes.grid": True, "grid.alpha": 0.3,
                     "axes.spines.top": False, "axes.spines.right": False})
C = ["#1f4e79", "#c55a11", "#548235", "#7030a0", "#bf9000", "#2e75b6", "#7f7f7f"]

def s11(tag):
    p = os.path.join(R, f"{tag}_S11.txt")
    if not os.path.exists(p): return None
    d = [l.split() for l in open(p)]
    return [float(a) for a, b in d], [float(b) for a, b in d]

def plot_s11(tags, labels, name, title=None):
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for i, (t, lab) in enumerate(zip(tags, labels)):
        d = s11(t)
        if d: ax.plot(d[0], d[1], color=C[i % len(C)], lw=1.6, label=lab)
    ax.axhline(-10, color="k", ls="--", lw=0.8); ax.axvline(0.55, color="grey", ls=":", lw=0.8)
    ax.set_xlabel("Frequency (THz)"); ax.set_ylabel("S11 (dB)"); ax.set_xlim(0.3, 0.8)
    if title: ax.set_title(title)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout(); fig.savefig(os.path.join(F, name), dpi=200); plt.close(fig)

def plot_vswr(tag, name):
    d = s11(tag)
    if not d: return
    g = [10 ** (b / 20) for b in d[1]]; v = [(1 + x) / (1 - x) for x in g]
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    ax.plot(d[0], v, color=C[0], lw=1.6); ax.axhline(2, color="k", ls="--", lw=0.8)
    ax.set_ylim(1, 6); ax.set_xlim(0.3, 0.8); ax.set_xlabel("Frequency (THz)"); ax.set_ylabel("VSWR")
    fig.tight_layout(); fig.savefig(os.path.join(F, name), dpi=200); plt.close(fig)

def plot_pattern(tags, labels, name):
    fig, axs = plt.subplots(1, 2, subplot_kw={"projection": "polar"}, figsize=(7.4, 3.8))
    for k, (ph, ttl) in enumerate([("0", "E-plane (φ = 0°)"), ("90", "H-plane (φ = 90°)")]):
        ax = axs[k]
        for i, (t, lab) in enumerate(zip(tags, labels)):
            p = os.path.join(R, f"{t}_ff.json")
            if not os.path.exists(p): continue
            cut = json.load(open(p))["cut"][ph]
            import math
            th = [math.radians(a) for a, v in cut]; v = [max(b, -30) for a, b in cut]
            ax.plot(th, v, color=C[i % len(C)], lw=1.4, label=lab)
        ax.set_theta_zero_location("N"); ax.set_theta_direction(-1); ax.set_rlim(-30, 10)
        ax.set_title(ttl, fontsize=10, pad=12)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, frameon=False, fontsize=8, loc="lower center", ncol=len(l))
    fig.text(0.5, 0.075, "Realized gain (dBi) at 0.55 THz", ha="center", fontsize=9)
    fig.tight_layout(rect=(0, 0.1, 1, 1)); fig.savefig(os.path.join(F, name), dpi=200); plt.close(fig)

def plot_amc(name):
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for i, w in enumerate([70000, 80000, 88800, 94000]):
        p = os.path.join(R, f"amc_phase_{w}.txt")
        if not os.path.exists(p): continue
        d = [l.split() for l in open(p)]
        ax.plot([float(a) for a, b in d], [float(b) for a, b in d], color=C[i], lw=1.6 if w != 88800 else 2.4,
                label=f"w = {w/1000:.1f} µm")
    for y in (90, 0, -90): ax.axhline(y, color="k", ls="--" if y else "-", lw=0.7)
    ax.axvline(0.55, color="grey", ls=":", lw=0.8)
    ax.set_xlabel("Frequency (THz)"); ax.set_ylabel("Reflection phase (deg)"); ax.set_xlim(0.3, 0.8); ax.set_ylim(-180, 180)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(F, name), dpi=200); plt.close(fig)

def plot_sweep(prefix, xs, xlabel, name):
    fr, s, rg = [], [], []
    for tag, x in xs:
        p = os.path.join(R, tag + ".json")
        if not os.path.exists(p): continue
        d = json.load(open(p)); fr.append((x, d["f_res"])); rg.append((x, d["ff"]["realized gain"] if isinstance(d["ff"], dict) else None))
    if not fr: return
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    ax.plot([a for a, b in fr], [b for a, b in fr], "o-", color=C[0], label="Resonant frequency")
    ax.axhline(0.55, color="grey", ls=":", lw=0.8)
    ax.set_xlabel(xlabel); ax.set_ylabel("f_res (THz)", color=C[0])
    ax2 = ax.twinx(); ax2.plot([a for a, b in rg], [b for a, b in rg], "s--", color=C[1]); ax2.set_ylabel("Realized gain (dBi)", color=C[1])
    ax2.grid(False)
    fig.tight_layout(); fig.savefig(os.path.join(F, name), dpi=200); plt.close(fig)

if __name__ == "__main__":
    plot_amc("amc_phase.png")
    print("ok")
