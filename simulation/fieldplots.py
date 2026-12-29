from config import HERE, PROJ, PID, CST_LIB  # edit config.py for your machine
import os, json, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
S = HERE
FD = os.path.join(S, "results", "fields"); F = os.path.join(S, "results", "fig")
plt.rcParams.update({"font.family": "Arial", "font.size": 9})
PACC = {t: json.load(open(os.path.join(S, "results", f"{j}.json")))["P_acc"] for t, j in
        [("base", "baseline"), ("hyb", "hybrid"), ("dgs", "dgs"), ("hbase", "head_base_1mm"), ("hamc", "head_amc_1mm")]}
Wp, Lp, wf, yi, gi, Wg, Lg = 198.38, 135.16, 98.1, 43.6, 10.9, 361.88, 309.56

def load(pre, name):
    return np.loadtxt(os.path.join(FD, f"{pre}_{name}.txt"), skiprows=2)
def grid(x, y, v):
    xs, ys = np.unique(x), np.unique(y)
    G = np.full((len(ys), len(xs)), np.nan)
    G[np.searchsorted(ys, y), np.searchsorted(xs, x)] = v
    return xs, ys, G
def outline(ax, gnd=True):
    ax.add_patch(Rectangle((-Wp / 2, -Lp / 2), Wp, Lp, fill=False, ec="w", lw=0.8))
    ax.plot([-wf / 2, -wf / 2, wf / 2, wf / 2], [335, Lp / 2 - yi, Lp / 2 - yi, 335], color="w", lw=0.8)
    if gnd: ax.add_patch(Rectangle((-Wg / 2, -Lg / 2), Wg, Lg, fill=False, ec="w", lw=0.6, ls="--"))
def mag(d, k):  # complex vector magnitude from columns 3.. (Re, Im pairs)
    c = d[:, 3:3 + 2 * k]
    return np.sqrt((c ** 2).sum(1))

def xy_pair(name, label, fn, title):
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 4.4), sharey=True)
    for ax, (pre, lab) in zip(axs, [("base", "Baseline"), ("hyb", "Hybrid DGS-AMC")]):
        d = load(pre, name); v = mag(d, 3) * np.sqrt(1e-3 / PACC[pre])
        xs, ys, G = grid(d[:, 0] / 1e3, d[:, 1] / 1e3, v)
        im = ax.pcolormesh(xs, ys, 20 * np.log10(G / np.nanmax(G)), vmin=-30, vmax=0, cmap="jet", shading="auto")
        outline(ax); ax.set_aspect("equal"); ax.set_title(lab); ax.set_xlabel("x (µm)")
    axs[0].set_ylabel("y (µm)")
    cb = fig.colorbar(im, ax=axs, shrink=0.8); cb.set_label(f"{label} (dB, normalised)")
    fig.suptitle(title, fontsize=10); fig.savefig(os.path.join(F, fn), dpi=200, bbox_inches="tight"); plt.close(fig)

def surf(pre, zsel, fn, title, lab=None):
    d = load(pre, "j_top")
    sel = (d[:, 2] > zsel[0]) & (d[:, 2] < zsel[1])
    d = d[sel]; k = mag(d, 3) * np.sqrt(1e-3 / PACC[pre])
    x, y = d[:, 0] / 1e3, d[:, 1] / 1e3
    bx, by = np.arange(-200, 204, 6), np.arange(-180, 366, 6)
    num, _, _ = np.histogram2d(y, x, [by, bx], weights=k * d[:, 9]); den, _, _ = np.histogram2d(y, x, [by, bx], weights=d[:, 9])
    G = np.where(den > 0, num / np.maximum(den, 1e-30), np.nan)
    return bx, by, G

def surf_pair(fn):
    fig, axs = plt.subplots(1, 3, figsize=(9.6, 4.2), sharey=True)
    for ax, (pre, z, lab) in zip(axs, [("base", (39000, 41000), "Baseline – patch"), ("hyb", (39000, 41000), "Hybrid – patch"),
                                       ("dgs", (-300, 50), "DGS – ground plane")]):
        bx, by, G = surf(pre, z, None, None)
        im = ax.pcolormesh(bx, by, 20 * np.log10(G / np.nanmax(G)), vmin=-30, vmax=0, cmap="jet", shading="auto")
        outline(ax, gnd=True); ax.set_aspect("equal"); ax.set_title(lab); ax.set_xlabel("x (µm)"); ax.set_facecolor("#203040")
    axs[0].set_ylabel("y (µm)")
    cb = fig.colorbar(im, ax=axs, shrink=0.8); cb.set_label("|J_s| (dB, normalised)")
    fig.savefig(os.path.join(F, fn), dpi=200, bbox_inches="tight"); plt.close(fig)

def yz_pair(pres, labs, name, fn, unit, ylim, head=None):
    fig, axs = plt.subplots(1, len(pres), figsize=(3.6 * len(pres) + 1, 4.6), sharey=True)
    for ax, pre, lab in zip(axs, pres, labs):
        d = load(pre, name)
        v = (mag(d, 3) if d.shape[1] >= 9 else np.sqrt((d[:, 3:6] ** 2).sum(1)))
        v = v * (np.sqrt(1e-3 / PACC[pre]) if "e_" in name else 1e-3 / PACC[pre])
        ys, zs, G = grid(d[:, 1] / 1e3, d[:, 2] / 1e3, v)
        im = ax.pcolormesh(ys, zs, 10 * np.log10(G) if "p_" in name else 20 * np.log10(G), cmap="jet", shading="auto",
                           vmin=unit[0], vmax=unit[1])
        ax.set_aspect("equal"); ax.set_title(lab); ax.set_xlabel("y (µm)"); ax.set_ylim(*ylim)
        ax.axhline(0, color="w", lw=0.6); ax.axhline(40, color="w", lw=0.6)
        if head:
            zb = head[pre]
            for z in (zb - 1000, zb - 1200, zb - 1300): ax.axhline(z, color="w", lw=0.6, ls="--")
            ax.text(ys[0] + 15, zb - 1100, "skin", color="w", fontsize=7); ax.text(ys[0] + 15, zb - 1260, "skull", color="w", fontsize=7)
            ax.text(ys[0] + 15, zb - 1420, "brain", color="w", fontsize=7)
    axs[0].set_ylabel("z (µm)")
    cb = fig.colorbar(im, ax=axs, shrink=0.8); cb.set_label(unit[2])
    fig.savefig(os.path.join(F, fn), dpi=200, bbox_inches="tight"); plt.close(fig)

def skin_sar(fn):
    fig, axs = plt.subplots(1, 2, figsize=(8, 4.2), sharey=True)
    vmax = 0
    data = []
    for pre in ("hbase", "hamc"):
        d = load(pre, "loss_skin"); sar = d[:, 3] * 1e-3 / PACC[pre] / 1109
        data.append(grid(d[:, 0] / 1e3, d[:, 1] / 1e3, sar)); vmax = max(vmax, np.nanmax(sar))
    for ax, (xs, ys, G), lab in zip(axs, data, ["Baseline, d = 1 mm", "AMC-backed, d = 1 mm"]):
        im = ax.pcolormesh(xs, ys, G, cmap="inferno", shading="auto", vmin=0, vmax=vmax)
        ax.add_patch(Rectangle((-Wg / 2, -Lg / 2), Wg, Lg, fill=False, ec="c", lw=0.7, ls="--"))
        ax.set_aspect("equal"); ax.set_title(lab); ax.set_xlabel("x (µm)")
        ax.text(0.02, 0.02, f"peak {np.nanmax(G):.1f} W/kg", transform=ax.transAxes, color="w", fontsize=8)
    axs[0].set_ylabel("y (µm)")
    cb = fig.colorbar(im, ax=axs, shrink=0.8); cb.set_label("Local SAR at skin surface (W/kg per 1 mW accepted)")
    fig.savefig(os.path.join(F, fn), dpi=200, bbox_inches="tight"); plt.close(fig)
    return [float(np.nanmax(g[2])) for g in data]

xy_pair("e_xy", "|E|", "fld_e_xy.png", "E-field magnitude in the substrate mid-plane (z = h/2) at 0.55 THz")
xy_pair("h_xy", "|H|", "fld_h_xy.png", "H-field magnitude in the substrate mid-plane (z = h/2) at 0.55 THz")
surf_pair("fld_jsurf.png")
yz_pair(["base", "hyb"], ["Baseline", "Hybrid DGS-AMC"], "p_yz", "fld_p_yz.png", (-10, 50, "|S| (dB W/m², per 1 mW accepted)"), (-500, 400))
yz_pair(["hbase", "hamc"], ["Baseline + head", "AMC-backed + head"], "p_yz", "fld_head_p_yz.png", (-10, 50, "|S| (dB W/m², per 1 mW accepted)"),
        (-1800, 400), head={"hbase": -0.2, "hamc": -33.6})
yz_pair(["hbase", "hamc"], ["Baseline + head", "AMC-backed + head"], "e_yz", "fld_head_e_yz.png", (0, 60, "|E| (dB V/m, per 1 mW accepted)"),
        (-1800, 400), head={"hbase": -0.2, "hamc": -33.6})
pk = skin_sar("fld_skin_sar.png")
json.dump({"skin_peak_sar_base": pk[0], "skin_peak_sar_amc": pk[1]}, open(os.path.join(S, "results", "skin_peak.json"), "w"))
print("ok", pk)
