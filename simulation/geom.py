from config import HERE, PROJ, PID, CST_LIB  # edit config.py for your machine
import os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
F = HERE + r"\results\fig"
plt.rcParams.update({"font.family": "Arial", "font.size": 9})
Wp, Lp, wf, yi, gi, Wg, Lg, h = 198.38, 135.16, 98.1, 43.6, 10.9, 361.88, 309.56, 40
yend = Lg / 2 + 180; pw = wf + 2 * h
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 5.2), gridspec_kw={"width_ratios": [1.15, 1]})
a.add_patch(Rectangle((-Wg / 2, -Lg / 2), Wg, Lg, fc="#e8d9a8", ec="k", lw=0.8, label="Substrate / ground"))
a.add_patch(Rectangle((-pw / 2, Lg / 2), pw, 180, fc="#e8d9a8", ec="k", lw=0.8))
for i in range(4):
    for j in range(3):
        a.add_patch(Rectangle((-200 + 100 * i + 5.6, -150 + 100 * j + 5.6), 88.8, 88.8, fill=False, ec="#7030a0", lw=0.8, ls=":"))
pts = [(-Wp / 2, -Lp / 2), (Wp / 2, -Lp / 2), (Wp / 2, Lp / 2), (wf / 2 + gi, Lp / 2), (wf / 2 + gi, Lp / 2 - yi),
       (wf / 2, Lp / 2 - yi), (wf / 2, yend), (-wf / 2, yend), (-wf / 2, Lp / 2 - yi), (-wf / 2 - gi, Lp / 2 - yi),
       (-wf / 2 - gi, Lp / 2), (-Wp / 2, Lp / 2)]
a.add_patch(Polygon(pts, fc="#c55a11", ec="k", lw=0.8, alpha=0.9, label="Patch + feed (Cu)"))
yc = -110
for x in (-65, 65): a.add_patch(Rectangle((x - 15, yc - 15), 30, 30, fill=False, ec="#1f4e79", lw=1.2, ls="--"))
a.add_patch(Rectangle((-50, yc - 3), 100, 6, fill=False, ec="#1f4e79", lw=1.2, ls="--"))
a.plot([], [], color="#1f4e79", ls="--", label="DGS (ground)"); a.plot([], [], color="#7030a0", ls=":", label="AMC patches (behind)")
a.annotate("", (Wp / 2, -Lp / 2 - 25), (-Wp / 2, -Lp / 2 - 25), arrowprops=dict(arrowstyle="<->", lw=0.7))
a.text(0, -Lp / 2 - 22, f"Wp = {Wp} µm", ha="center", va="bottom", fontsize=8)
a.annotate("", (Wp / 2 + 12, Lp / 2), (Wp / 2 + 12, -Lp / 2), arrowprops=dict(arrowstyle="<->", lw=0.7))
a.text(Wp / 2 + 16, 0, f"Lp = {Lp} µm", rotation=90, va="center", fontsize=8)
a.text(0, yend - 12, "port", ha="center", fontsize=8, color="w")
a.set_xlim(-230, 230); a.set_ylim(-200, yend + 15); a.set_aspect("equal"); a.set_xlabel("x (µm)"); a.set_ylabel("y (µm)")
a.set_title("Top view"); a.legend(fontsize=7, loc="lower left", framealpha=0.9)
# cross-section (z exaggerated)
L = [("AMC ground (Cu)", 0, 3, "#b87333"), ("AMC substrate 25 µm", 3, 25, "#e8d9a8"), ("AMC patches (Cu)", 28, 3, "#7030a0"),
     ("Air gap 8 µm", 31, 8, "#ffffff"), ("Ground + DGS (Cu)", 39, 3, "#b87333"), ("Polyimide 40 µm", 42, 40, "#e8d9a8"),
     ("Patch (Cu)", 82, 3, "#c55a11")]
for name, z, t, c in L:
    x0, w = (-180, 360) if "patch" not in name.lower() or "AMC" in name else (-99, 198)
    if "AMC patches" in name:
        for i in range(4): b.add_patch(Rectangle((-200 + 100 * i + 5.6, z), 88.8, t, fc=c, ec="k", lw=0.5))
    elif "Ground" in name:
        b.add_patch(Rectangle((-180, z), 100, t, fc=c, ec="k", lw=0.5)); b.add_patch(Rectangle((-50, z), 230, t, fc=c, ec="k", lw=0.5))
    else:
        b.add_patch(Rectangle((x0 if "AMC" not in name else -200, z), w if "AMC" not in name else 400, t, fc=c, ec="k", lw=0.5))
    b.text(215, z + t / 2, name, va="center", fontsize=8)
b.add_patch(Rectangle((-200, -60), 400, 25, fc="#f4b6a0", ec="k", lw=0.5)); b.text(215, -47, "Head phantom (skin) at distance d", va="center", fontsize=8)
b.annotate("", (-150, -35), (-150, 0), arrowprops=dict(arrowstyle="<->", lw=0.7)); b.text(-145, -20, "d", fontsize=8)
b.set_xlim(-220, 400); b.set_ylim(-70, 100); b.axis("off"); b.set_title("Cross-section along y (hybrid, z not to scale)")
fig.tight_layout(); fig.savefig(os.path.join(F, "geom.png"), dpi=200); plt.close(fig); print("ok")
