from config import HERE, PROJ, PID, CST_LIB  # edit config.py for your machine
import sys, os, json, math, cmath
sys.path.append(CST_LIB)
import cst.interface, cst.results
pid = int(sys.argv[1]); widths = json.loads(sys.argv[2])
path = PROJ + r"\AMC_UnitCell.cst"
RES = HERE + r"\results"
de = cst.interface.DesignEnvironment.connect(pid)
if len(sys.argv) > 3 and sys.argv[3] == "build":
    prj = de.new_mws(); m3d = prj.model3d
    H = m3d.add_to_history
    H("units", 'With Units\n .SetUnit "Length", "nm"\n .SetUnit "Frequency", "THz"\n .SetUnit "Time", "ps"\nEnd With')
    H("parameters", "\n".join(f'MakeSureParameterExists "{n}", "{v}"' for n, v in
      [("eps_sub","3.5"),("tand_sub","0.0027"),("t_cu","200"),("amc_p","100000"),("amc_w","88800"),("amc_h","25000"),("air_up","300000")]))
    H("material Polyimide", '''With Material
 .Reset
 .Name "Polyimide"
 .FrqType "all"
 .Type "Normal"
 .MaterialUnit "Frequency", "THz"
 .MaterialUnit "Geometry", "nm"
 .Epsilon "eps_sub"
 .Mu "1"
 .TanD "tand_sub"
 .TanDFreq "0.55"
 .TanDGiven "True"
 .TanDModel "ConstTanD"
 .Colour "0", "0.5", "1"
 .Create
End With''')
    H("material Copper", '''With Material
 .Reset
 .Name "Copper (annealed)"
 .FrqType "all"
 .Type "Lossy metal"
 .SetMaterialUnit "GHz", "mm"
 .Mu "1.0"
 .Kappa "5.8e+007"
 .Rho "8930.0"
 .Colour "1", "0.75", "0"
 .Create
End With''')
    H("component", 'Component.New "cell"')
    def brk(n, m, x, z):
        return f'With Brick\n .Reset\n .Name "{n}"\n .Component "cell"\n .Material "{m}"\n .Xrange "-{x}/2", "{x}/2"\n .Yrange "-{x}/2", "{x}/2"\n .Zrange "{z[0]}", "{z[1]}"\n .Create\nEnd With'
    H("gnd", brk("gnd", "Copper (annealed)", "amc_p", ("-t_cu", "0")))
    H("sub", brk("sub", "Polyimide", "amc_p", ("0", "amc_h")))
    H("patch", brk("patch", "Copper (annealed)", "amc_w", ("amc_h", "amc_h+t_cu")))
    H("background", 'With Background\n .ResetBackground\n .XminSpace "0"\n .XmaxSpace "0"\n .YminSpace "0"\n .YmaxSpace "0"\n .ZminSpace "0"\n .ZmaxSpace "air_up"\n .ApplyInAllDirections "False"\nEnd With')
    H("boundaries", '''With Boundary
 .Xmin "unit cell"
 .Xmax "unit cell"
 .Ymin "unit cell"
 .Ymax "unit cell"
 .Zmin "electric"
 .Zmax "expanded open"
 .Xsymmetry "none"
 .Ysymmetry "none"
 .Zsymmetry "none"
 .XPeriodicShift "0.0"
 .YPeriodicShift "0.0"
 .ZPeriodicShift "0.0"
 .PeriodicUseConstantAngles "False"
 .SetPeriodicBoundaryAngles "0.0", "0.0"
 .SetPeriodicBoundaryAnglesDirection "inward"
 .UnitCellFitToBoundingBox "True"
 .UnitCellDs1 "0.0"
 .UnitCellDs2 "0.0"
 .UnitCellAngle "90.0"
End With''')
    H("floquet", '''With FloquetPort
 .Reset
 .SetDialogTheta "0"
 .SetDialogPhi "0"
 .SetSortCode "+beta/pw"
 .SetCustomizedListFlag "False"
 .Port "Zmax"
 .SetNumberOfModesConsidered "2"
 .SetDistanceToReferencePlane "-air_up"
End With''')
    H("frequency", 'Solver.FrequencyRange "0.3", "0.8"')
    H("solver type", 'ChangeSolverType "HF Frequency Domain"')
    prj.save(path, include_results=False)
prj = de.active_project(); m3d = prj.model3d
assert os.path.normcase(prj.filename()) == os.path.normcase(path)
rows = []
for w in widths:
    m3d.StoreParameter("amc_w", str(w)); m3d.Rebuild(); m3d.run_solver(); prj.save()
    r3 = cst.results.ProjectFile(path, allow_interactive=True).get_3d()
    names = [n for n in r3.get_tree_items() if n.startswith("1D Results\\S-Parameters\\")]
    nm = [n for n in names if "Zmax(1),Zmax(1)" in n][0]
    it = r3.get_result_item(nm, run_id=0)
    f = list(it.get_xdata()); ph = [math.degrees(cmath.phase(v)) for v in it.get_ydata()]
    z = [(f[i] + (f[i+1]-f[i]) * (0 - ph[i]) / (ph[i+1]-ph[i])) for i in range(len(f)-1)
         if ph[i] * ph[i+1] <= 0 and abs(ph[i] - ph[i+1]) < 180]
    band = [f[i] for i in range(len(f)) if abs(ph[i]) <= 90]
    j = min(range(len(f)), key=lambda i: abs(f[i]-0.55))
    row = {"amc_w": w, "zero_deg_THz": z, "band90": [min(band), max(band)] if band else None, "phase@0.55": ph[j], "item": nm}
    rows.append(row); print(json.dumps(row), flush=True)
    with open(os.path.join(RES, f"amc_phase_{w}.txt"), "w") as fo:
        for a, c in zip(f, ph): fo.write(f"{a}\t{c}\n")
json.dump(rows, open(os.path.join(RES, "amc_sweep.json"), "a"))
