# THz-DGS-AMC-Antenna

**DGS-AMC enhanced terahertz microstrip patch antenna at 0.55 THz, with SAR analysis using a layered human-head phantom. Full CST Studio Suite 2025 models, Python automation, simulation data and full technical report.**

Author: **Ahmed Ghazy**. Independent research project, supervised by Prof. Ahmed Hassan Abd El-Malek and Dr. Anwer Sayed.

[[Introduction](#introduction)] [[Repository layout](#repository-layout)] [[Antenna design](#antenna-design)] [[Results](#results)] [[Head phantom and SAR](#head-phantom-and-sar)] [[Tolerance and robustness](#manufacturing-tolerance-and-robustness)] [[Reproduce the simulations](#reproduce-the-simulations)] [[License and citation](#license-and-citation)]

[[Report (PDF)](docs/THz_DGS_AMC_Antenna_Report.pdf)] [[Raw CST results (Release)](https://github.com/ahmeddghazyy/THz-DGS-AMC-Antenna/releases/tag/v1.0-cst-results)] [[Full project on Google Drive](https://drive.google.com/drive/folders/1vO0BQriIhW_Ac-PXCsu8leP7B3KDAdGQ)]

## Introduction

This repository contains the complete design and simulation work for a single-element terahertz (THz) inset-fed microstrip patch antenna resonating at **0.55 THz**. Two techniques are added to it:

- A **Defected Ground Structure (DGS)**: a dumbbell slot etched in the ground plane.
- An **Artificial Magnetic Conductor (AMC)** reflector: a 4 × 3 array placed behind the antenna.

Exposure of the human head is evaluated with a three-layer phantom (skin, skull, brain). The study covers:

1. A baseline antenna at 0.55 THz.
2. Baseline results: S11, VSWR, gain, directivity, bandwidth, radiation pattern, surface current, E-field and H-field.
3. Four design cases (**Baseline, DGS, AMC, Hybrid DGS-AMC**) and a comparison between them.
4. The same results for the final hybrid design, plus power density.
5. A head-phantom study: absorbed power, SAR, power density and field distribution in the tissues.
6. A SAR-reduction study comparing the baseline with the AMC-backed designs.
7. Manufacturing tolerance at ±2 %, ±5 % and ±10 %.
8. Robustness to substrate thickness and material properties (εr, tan δ).

All numbers in this repository and in the report come from full-wave CST simulations of the models in [cst_models/](cst_models/).

This work is licensed under **CC BY-NC 4.0**. You may use and adapt it for non-commercial purposes if you credit the author. Commercial use needs written permission from the author. See [License and citation](#license-and-citation).

Design cases (all built from one parametric script, [simulation/build_case.py](simulation/build_case.py)):

| Case | CST model | DGS | AMC | Head phantom |
|------|-----------|:---:|:---:|:------------:|
| Baseline | [THz_Baseline.cst](cst_models/THz_Baseline.cst) | – | – | – |
| DGS only | [THz_DGS.cst](cst_models/THz_DGS.cst) | ✓ | – | – |
| AMC only | [THz_AMC.cst](cst_models/THz_AMC.cst) | – | ✓ | – |
| Hybrid DGS-AMC (final) | [THz_Hybrid.cst](cst_models/THz_Hybrid.cst) | ✓ | ✓ | – |
| Baseline + head | [THz_Baseline_Head.cst](cst_models/THz_Baseline_Head.cst) | – | – | ✓ |
| AMC + head | [THz_AMC_Head.cst](cst_models/THz_AMC_Head.cst) | – | ✓ | ✓ |
| Hybrid + head | [THz_Hybrid_Head.cst](cst_models/THz_Hybrid_Head.cst) | ✓ | ✓ | ✓ |
| AMC unit cell (Floquet) | [AMC_UnitCell.cst](cst_models/AMC_UnitCell.cst) | – | unit cell | – |

## Repository layout

```
THz-DGS-AMC-Antenna/
├── cst_models/            CST Studio Suite 2025 projects (geometry + solver setup, no results)
├── simulation/            Python automation through the CST Python API
│   ├── config.py          machine-specific settings (CST PID, paths)
│   ├── build_case.py      builds any case from scratch (all dimensions are CST parameters)
│   ├── analyze.py         runs the solver and extracts S11, BW, efficiency, gain, power balance
│   ├── ff.py              far-field metrics and E/H-plane cuts
│   ├── pipeline.py        full study: cases, tolerance, material sweeps, head phantom
│   ├── jobs.py            runs a list of parameter jobs (e.g. jobs_extra.json)
│   ├── unitcell.py        AMC unit-cell reflection-phase sweep
│   ├── dips.py            resonance / bandwidth post-processing of every S11 file
│   ├── fieldexp.py        exports field monitors (E, H, J, power flow, loss) as ASCII
│   ├── plots.py, make_figs.py, fieldplots.py, geom.py   figure generation
│   └── results/           simulation data (*.json metrics, *_S11.txt, *_ff.json)
│       ├── fields/        raw field exports at 0.55 THz (E, H, surface current, power flow, loss; ASCII)
│       └── fig/           all figures
├── docs/                  technical report (PDF)
├── CITATION.cff
├── LICENSE
└── requirements.txt
```

### Raw CST results (download)

The full CST result folders for every model are about 6.5 GB (3.8 GB zipped). They include S-parameters, far-field data, all field monitors, mesh and logs, and are published as zip files in the release **[CST raw results (v1.0)](https://github.com/ahmeddghazyy/THz-DGS-AMC-Antenna/releases/tag/v1.0-cst-results)**.

The complete project (CST models with their result folders already unpacked, scripts, data, figures and report) is also available on **[Google Drive](https://drive.google.com/drive/folders/1vO0BQriIhW_Ac-PXCsu8leP7B3KDAdGQ)**. Anyone with the link can view and download it.

To use the release zips, extract a zip into `cst_models/` so that each `.cst` file sits next to its result folder, for example `THz_Hybrid.cst` and `THz_Hybrid/`. CST will then open the model with all results, with no need to re-run the solver.

## Antenna design

![Geometry](simulation/results/fig/geom.png)

| Parameter | Value |
|-----------|-------|
| Design frequency f0 | 0.55 THz (λ0 = 545 µm) |
| Substrate | Polyimide, εr = 3.5, tan δ = 0.0027, h = 40 µm |
| Ground / substrate (W × L) | 361.88 × 309.56 µm |
| Patch (Wp × Lp) | 198.38 × 135.16 µm |
| Feed width / inset depth / inset gap | 98.1 / 43.6 / 10.9 µm |
| Metal | Annealed copper, σ = 5.8 × 10⁷ S/m, t = 0.2 µm |
| DGS (dumbbell) | 30 × 30 µm heads, 130 µm head spacing, 6 µm slot, centred at y = −110 µm |
| AMC | 4 × 3 cells, period 100 µm, patch 88.8 µm, polyimide 25 µm, air gap 8 µm |
| Excitation | Waveguide port at the feed end |
| Solver | Time domain (hexahedral mesh, 40 cells/λ), open boundaries, 0.3–0.8 THz |

The AMC unit cell is designed with Floquet boundaries in the frequency-domain solver. With an 88.8 µm patch, the reflection phase crosses 0° at **0.551 THz**, and the ±90° AMC band is 0.480–0.631 THz:

![AMC reflection phase](simulation/results/fig/amc_phase.png)

## Results

### Four-case comparison (free space)

| Case | f_res (THz) | S11 min (dB) | −10 dB BW (GHz) | Rad. eff. (%) | Total eff. (%) | Gain (dBi) | F/B (dB) |
|------|:-----------:|:------------:|:---------------:|:-------------:|:--------------:|:----------:|:--------:|
| Baseline | 0.5565 | −16.19 | 31.0 | 82.0 | 78.8 | 5.57 | 18.0 |
| DGS only | 0.5590 | −15.30 | 25.0 | 80.8 | 75.3 | – | 15.0 |
| AMC only | 0.5565 | −15.59 | 31.0 | 82.5 | 79.0 | 5.57 | 20.0 |
| **Hybrid DGS-AMC** | **0.5585** | **−14.57** | **25.5** | **81.3** | **75.7** | **5.38** | **28.9** |

The hybrid design keeps the resonance at 0.55 THz (S11 at 0.55 THz = −11.6 dB, VSWR 1.71) and a total efficiency above 75 %. Its front-to-back ratio is **28.9 dB**, about 11 dB better than the baseline. The backward realized gain drops to −24.5 dBi.

| S11 | VSWR |
|:---:|:----:|
| ![S11](simulation/results/fig/s11_cases.png) | ![VSWR](simulation/results/fig/vswr_cases.png) |

![Radiation patterns](simulation/results/fig/pat_cases.png)

### Fields at 0.55 THz

| Surface current | E-field |
|:---:|:---:|
| ![J](simulation/results/fig/fld_jsurf.png) | ![E](simulation/results/fig/fld_e_xy.png) |
| **H-field** | **Power density (side view)** |
| ![H](simulation/results/fig/fld_h_xy.png) | ![S](simulation/results/fig/fld_p_yz.png) |

![Power balance](simulation/results/fig/power_balance.png)

### Design studies

- **DGS position** (y_c = −60 … −135 µm): At y_c = −60 µm the resonance moves down to 0.40 THz, and at −85 µm the match degrades. y_c = −110 µm keeps the resonance at 0.559 THz with a good match, so it is the chosen position. At −135 µm the slot comes within 5 µm of the ground edge. Results: [dgs_s11.png](simulation/results/fig/dgs_s11.png).
- **AMC air gap** (4 / 8 / 12 / 20 µm): F/B = 29.0 / 28.9 / 27.4 / 25.4 dB, with f_res ≈ 0.5585 THz in every case. Results: [gap_s11.png](simulation/results/fig/gap_s11.png).

## Head phantom and SAR

The phantom is a 1 × 1 mm block with three layers: skin (200 µm), skull (100 µm) and brain (200 µm). It is placed behind the antenna, on the ground/AMC side. All values are normalized to **1 mW accepted power**.

| Case (distance d) | Skin (µW) | Bone (µW) | Brain (µW) | Total absorbed (µW) | APD (W/m²) | Phantom-average SAR (W/kg) |
|------|:--:|:--:|:--:|:--:|:--:|:--:|
| Baseline, 1 mm | 2.991 | 0.150 | 0.469 | 3.610 | 3.61 | 5.81 |
| AMC only, 1 mm | – | – | – | 3.643 | – | – |
| **Hybrid, 1 mm** | **2.645** | **0.151** | **0.485** | **3.281** | **3.28** | **5.28** |
| Hybrid, 0.3 mm | – | – | – | 23.407 | 23.41 | 37.64 |

- The hybrid design reduces the absorbed power and SAR by **9 %** compared with the baseline. The AMC alone gives no reduction.
- CST 0.1 mg-averaged SAR for the hybrid at 1 mm: maximum 13.2 W/kg.
- The phantom barely detunes the antenna. For the hybrid at 1 mm: 0.559 THz, −14.5 dB, radiation efficiency 80.9 %.
- Most of the absorbed power enters at the phantom edges on the feed side, where energy diffracts around the finite ground.

| Power density with head | Skin SAR map |
|:---:|:---:|
| ![P head](simulation/results/fig/fld_head_p_yz.png) | ![SAR](simulation/results/fig/fld_skin_sar.png) |

## Manufacturing tolerance and robustness

Tolerance runs scale the patch / DGS / AMC dimensions (tol_p) or the substrate thickness (tol_h) of the hybrid design.

| Variation | −10 % | −5 % | −2 % | +2 % | +5 % | +10 % |
|-----------|:-----:|:----:|:----:|:----:|:----:|:-----:|
| Planar dimensions, f_res (THz) | 0.6265 | 0.589 | 0.572 | 0.580* | 0.5305 | 0.5055 |
| Patch only (±2 %), f_res (THz) | – | – | 0.5705 | 0.548 | – | – |

\*At +2 % for all patterns, the enlarged AMC/DGS couples with the patch and shifts the deepest dip. Scaling the patch alone gives the regular trend.

- **Substrate thickness ±10 %**: f_res stays within +3 / −2.5 GHz.
- **Permittivity** εr = 3.15 → 3.85: f_res = 0.5865 → 0.535 THz, about −7.4 GHz per +0.1 in εr.
- **Loss tangent** tan δ = 0.001 → 0.01: radiation efficiency = 83.7 % → 71.7 %.

![Tolerance trend](simulation/results/fig/tol_trend.png)

| Substrate thickness | Permittivity | Loss tangent |
|:---:|:---:|:---:|
| ![h](simulation/results/fig/tol_h_s11.png) | ![eps](simulation/results/fig/eps_s11.png) | ![tand](simulation/results/fig/tand_s11.png) |

## Reproduce the simulations

Pre-conditions:

- CST Studio Suite 2025 (MW & RF & Optical), with its Python libraries.
- Python 3.11 with `numpy` and `matplotlib` (`pip install -r requirements.txt`).

**Option 1: open the models directly**

Open any file in [cst_models/](cst_models/) in CST and press *Start Simulation* (Time Domain solver). All dimensions are in the Parameter List, so you can tune or sweep them directly:

- `tol_p`, `tol_h`: tolerance
- `eps_sub`, `tand_sub`: substrate material
- `dgs_yc`: DGS position
- `air_gap`: AMC spacing
- `head_d`: phantom distance

**Option 2: rebuild everything with Python**

1. Start CST and note the PID of *CST DESIGN ENVIRONMENT* (Task Manager → Details).
2. Edit [simulation/config.py](simulation/config.py), or set the environment variables:
   ```
   set CST_PID=12345
   set THZ_CST_PROJECTS=C:\path\to\cst_models
   ```
3. Run the stages:
   ```
   cd simulation
   python pipeline.py cases     # Baseline, DGS, AMC, Hybrid
   python pipeline.py tol       # tolerance, eps_r and tan(delta) sweeps
   python pipeline.py head      # head-phantom cases
   python jobs.py jobs_extra.json
   ```
   Build or run a single case:
   ```
   python build_case.py <PID> THz_Hybrid 1 1 0
   python analyze.py <PID> THz_Hybrid hybrid
   ```
   For a head case, add the argument `head`. Set `NOSAR=1` to skip CST's averaged-SAR post-processing, which is slow.
4. Post-process and plot:
   ```
   python dips.py
   python make_figs.py
   python fieldexp.py
   python fieldplots.py
   ```
   Figures are written to `simulation/results/fig/`.

Each run stores `<tag>.json` (all metrics and the power balance), `<tag>_S11.txt` and `<tag>_ff.json` (far-field metrics and cuts) in [simulation/results/](simulation/results/).

## License and citation

Copyright © 2026 **Ahmed Ghazy**.

This project is licensed under the [Creative Commons Attribution-NonCommercial 4.0 International License (CC BY-NC 4.0)](LICENSE). The license covers the design, CST models, data, figures, scripts and report. You may share and adapt the work for **non-commercial** purposes, as long as you:

- give appropriate credit to **Ahmed Ghazy**,
- link to this repository, and
- indicate any changes.

Commercial use requires prior written permission from the author.

CST Studio Suite is a product of Dassault Systèmes. It is not included here and needs its own license.

If you use this work, please cite it (see [CITATION.cff](CITATION.cff)):

```
A. Ghazy, "Design and Optimization of a DGS-AMC Enhanced Terahertz Microstrip Patch Antenna
with SAR Analysis Using a Human Head Phantom," independent research project, 2026.
[Online]. Available: https://github.com/ahmeddghazyy/THz-DGS-AMC-Antenna
```

Base reference design: Youssef et al., *Scientific African*, 2024. The full reference list is in the [report](docs/THz_DGS_AMC_Antenna_Report.pdf).
