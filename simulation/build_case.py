"""Build one case from scratch in the open CST DE (final, verified settings).
usage: python build_case.py PID CASE DGS AMC HEAD [head_d_nm]"""
from config import HERE, PROJ, PID, CST_LIB  # edit config.py for your machine
import sys, time
sys.path.append(CST_LIB)
import cst.interface

pid, CASE = int(sys.argv[1]), sys.argv[2]
USE_DGS, USE_AMC, USE_HEAD = (sys.argv[3] == "1"), (sys.argv[4] == "1"), (sys.argv[5] == "1")
HEAD_D = sys.argv[6] if len(sys.argv) > 6 else "1000000"
OUT = PROJ + rf"\{CASE}.cst"
NX, NY = 4, 3

de = cst.interface.DesignEnvironment.connect(pid)
prj = de.new_mws()
m3d = prj.model3d
def H(c, code): m3d.add_to_history(c, code)

def brick(comp, name, mat, x, y, z):
    return f'''With Brick
 .Reset
 .Name "{name}"
 .Component "{comp}"
 .Material "{mat}"
 .Xrange "{x[0]}", "{x[1]}"
 .Yrange "{y[0]}", "{y[1]}"
 .Zrange "{z[0]}", "{z[1]}"
 .Create
End With'''

H("define units", '''With Units
 .SetUnit "Length", "nm"
 .SetUnit "Frequency", "THz"
 .SetUnit "Time", "ps"
 .SetUnit "Temperature", "K"
End With''')

params = [("f0","0.55"),("eps_sub","3.5"),("tand_sub","0.0027"),("t_cu","200"),
          ("tol_dim","0"),("tol_p","0"),("tol_h","0"),("gnd_scale","1"),
          ("h0","40000"),("wg0","361880"),("lg0","309560"),("Wp0","198380"),("Lp0","135160"),
          ("wf0","98100"),("yi0","43600"),("gi0","10900"),("feed_ext","150000"),("port_pad","30000"),
          ("h","h0*(1+tol_h)"),("wg","wg0*gnd_scale*(1+tol_dim)"),("lg","lg0*gnd_scale*(1+tol_dim)"),
          ("Wp","Wp0*(1+tol_p)"),("Lp","Lp0*(1+tol_p)"),("wf","wf0*(1+tol_dim)"),
          ("yi","yi0*(1+tol_p)"),("gi","gi0*(1+tol_p)"),("port_w","wf+2*h"),
          ("dgs_a","30000*(1+tol_p)"),("dgs_sep","130000*(1+tol_p)"),("dgs_g","6000*(1+tol_p)"),("dgs_yc","-110000"),
          ("amc_p","100000*(1+tol_p)"),("amc_w","88800*(1+tol_p)"),("amc_h","25000*(1+tol_h)"),("air_gap","8000"),
          ("z_back", "-t_cu-air_gap-2*t_cu-amc_h" if USE_AMC else "-t_cu"),
          ("head_d", HEAD_D),("ph_size","1000000"),("skin_t","200000"),("skull_t","100000"),("brain_t","200000"),
          ("eps_skin","3.8"),("sig_skin","95"),("eps_bone","3.2"),("sig_bone","20"),("eps_brain","4.4"),("sig_brain","110")]
H("parameters", "\n".join(f'MakeSureParameterExists "{n}", "{v}"' for n, v in params))

H("define material: Polyimide", '''With Material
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
H("define material: Copper (annealed)", '''With Material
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
if USE_HEAD:
    for nm, e, s, rho, col in [("Skin_THz","eps_skin","sig_skin","1109",'"1", "0.8", "0.6"'),
                               ("Bone_THz","eps_bone","sig_bone","1908",'"1", "1", "0.8"'),
                               ("Brain_THz","eps_brain","sig_brain","1046",'"1", "0.6", "0.7"')]:
        H(f"define material: {nm}", f'''With Material
 .Reset
 .Name "{nm}"
 .FrqType "all"
 .Type "Normal"
 .MaterialUnit "Frequency", "THz"
 .MaterialUnit "Geometry", "nm"
 .Epsilon "{e}"
 .Mu "1"
 .Sigma "{s}"
 .Rho "{rho}"
 .Colour {col}
 .Create
End With''')

H("new component: antenna", 'Component.New "antenna"')
H("define brick: substrate", brick("antenna","substrate","Polyimide",("-wg/2","wg/2"),("-lg/2","lg/2"),("0","h")))
H("define brick: ground", brick("antenna","ground","Copper (annealed)",("-wg/2","wg/2"),("-lg/2","lg/2"),("-t_cu","0")))
H("define brick: patch", brick("antenna","patch","Copper (annealed)",("-Wp/2","Wp/2"),("-Lp/2","Lp/2"),("h","h+t_cu")))
H("define brick: inset_cut", brick("antenna","inset_cut","Copper (annealed)",("-(wf/2+gi)","wf/2+gi"),("Lp/2-yi","Lp/2"),("h","h+t_cu")))
H("boolean subtract: patch - inset_cut", 'Solid.Subtract "antenna:patch", "antenna:inset_cut"')
H("define brick: feed", brick("antenna","feed","Copper (annealed)",("-wf/2","wf/2"),("Lp/2-yi","lg/2+feed_ext+port_pad"),("h","h+t_cu")))
H("boolean add: patch + feed", 'Solid.Add "antenna:patch", "antenna:feed"')
H("define brick: sub_ext", brick("antenna","sub_ext","Polyimide",("-port_w","port_w"),("lg/2","lg/2+feed_ext+port_pad"),("0","h")))
H("define brick: gnd_ext", brick("antenna","gnd_ext","Copper (annealed)",("-port_w","port_w"),("lg/2","lg/2+feed_ext+port_pad"),("-t_cu","0")))

if USE_DGS:
    for nm, x, y in [("dgs_head_L",("-dgs_sep/2-dgs_a/2","-dgs_sep/2+dgs_a/2"),("dgs_yc-dgs_a/2","dgs_yc+dgs_a/2")),
                     ("dgs_head_R",("dgs_sep/2-dgs_a/2","dgs_sep/2+dgs_a/2"),("dgs_yc-dgs_a/2","dgs_yc+dgs_a/2")),
                     ("dgs_slot",("-dgs_sep/2","dgs_sep/2"),("dgs_yc-dgs_g/2","dgs_yc+dgs_g/2"))]:
        H(f"define brick: {nm}", brick("antenna", nm, "Vacuum", x, y, ("-t_cu","0")))
        H(f"boolean subtract: ground - {nm}", f'Solid.Subtract "antenna:ground", "antenna:{nm}"')

if USE_AMC:
    xa, ya, zt = f"(-{NX}*amc_p/2)", f"(-{NY}*amc_p/2)", "(-t_cu-air_gap)"
    H("new component: amc", 'Component.New "amc"')
    H("define brick: amc_sub", brick("amc","amc_sub","Polyimide",(xa,f"{xa}+{NX}*amc_p"),(ya,f"{ya}+{NY}*amc_p"),(f"{zt}-t_cu-amc_h",f"{zt}-t_cu")))
    H("define brick: amc_gnd", brick("amc","amc_gnd","Copper (annealed)",(xa,f"{xa}+{NX}*amc_p"),(ya,f"{ya}+{NY}*amc_p"),(f"{zt}-2*t_cu-amc_h",f"{zt}-t_cu-amc_h")))
    code = []
    for i in range(NX):
        for j in range(NY):
            xc, yc = f"({xa}+({i}+0.5)*amc_p)", f"({ya}+({j}+0.5)*amc_p)"
            code.append(brick("amc",f"amc_patch_{i}_{j}","Copper (annealed)",
                        (f"{xc}-amc_w/2",f"{xc}+amc_w/2"),(f"{yc}-amc_w/2",f"{yc}+amc_w/2"),(f"{zt}-t_cu",zt)))
    H("define AMC patches (4x3)", "\n".join(code))

if USE_HEAD:
    H("new component: head", 'Component.New "head"')
    sq = ("-ph_size/2","ph_size/2"); sy = ("lg/2+feed_ext+port_pad-ph_size","lg/2+feed_ext+port_pad")
    H("define brick: skin", brick("head","skin","Skin_THz",sq,sy,("z_back-head_d-skin_t","z_back-head_d")))
    H("define brick: skull", brick("head","skull","Bone_THz",sq,sy,("z_back-head_d-skin_t-skull_t","z_back-head_d-skin_t")))
    H("define brick: brain", brick("head","brain","Brain_THz",sq,sy,("z_back-head_d-skin_t-skull_t-brain_t","z_back-head_d-skin_t-skull_t")))

H("define background", '''With Background
 .ResetBackground
 .XminSpace "0"
 .XmaxSpace "0"
 .YminSpace "0"
 .YmaxSpace "0"
 .ZminSpace "0"
 .ZmaxSpace "8*h"
 .ApplyInAllDirections "False"
End With''')
H("define boundaries", '''With Boundary
 .Xmin "expanded open"
 .Xmax "expanded open"
 .Ymin "expanded open"
 .Ymax "open"
 .Zmin "expanded open"
 .Zmax "expanded open"
 .Xsymmetry "none"
 .Ysymmetry "none"
 .Zsymmetry "none"
 .ApplyInAllDirections "False"
 .MinimumDistanceType "Fraction"
 .MinimumDistancePerWavelengthNewMeshEngine "4"
 .MinimumDistanceReferenceFrequencyType "User"
 .FrequencyForMinimumDistance "0.3"
End With''')
H("define port: 1", '''With Port
 .Reset
 .PortNumber "1"
 .Label ""
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .TextSize "50"
 .Coordinates "Free"
 .Orientation "ymax"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "-port_w/2", "port_w/2"
 .Yrange "lg/2+feed_ext+port_pad", "lg/2+feed_ext+port_pad"
 .Zrange "-t_cu", "h+3*h"
 .XrangeAdd "0.0", "0.0"
 .YrangeAdd "0.0", "0.0"
 .ZrangeAdd "0.0", "0.0"
 .SingleEnded "False"
 .Create
End With''')
H("define frequency range", 'Solver.FrequencyRange "0.3", "0.8"')
H("mesh settings", '''With MeshSettings
 .SetMeshType "Hex"
 .Set "Version", 1%
 .Set "StepsPerWaveNear", "40"
 .Set "StepsPerWaveFar", "40"
 .Set "StepsPerBoxNear", "20"
 .Set "StepsPerBoxFar", "1"
End With''')
H("define time domain solver parameters", '''Mesh.SetCreator "High Frequency"
With Solver
 .Method "Hexahedral"
 .CalculationType "TD-S"
 .StimulationPort "All"
 .StimulationMode "All"
 .SteadyStateLimit "-40"
 .MeshAdaption "False"
 .AutoNormImpedance "False"
 .NormingImpedance "50"
 .CalculateModesOnly "False"
 .SParaSymmetry "False"
 .StoreTDResultsInCache "False"
 .FullDeembedding "False"
 .SuperimposePLWExcitation "False"
 .UseSensitivityAnalysis "False"
End With''')
mons = [("e-field (f=0.55)","Efield"),("h-field (f=0.55)","Hfield"),
        ("surface-current (f=0.55)","Surfacecurrent"),("power-flow (f=0.55)","Powerflow"),("loss (f=0.55)","Powerloss")]
H("define field monitors", "\n".join(f'''With Monitor
 .Reset
 .Name "{n}"
 .Dimension "Volume"
 .Domain "Frequency"
 .FieldType "{t}"
 .MonitorValue "f0"
 .UseSubvolume "False"
 .Create
End With''' for n, t in mons))
H("define farfield monitor", '''With Monitor
 .Reset
 .Name "farfield (f=0.55)"
 .Domain "Frequency"
 .FieldType "Farfield"
 .MonitorValue "f0"
 .ExportFarfieldSource "False"
 .UseSubvolume "False"
 .Create
End With''')
prj.save(OUT, include_results=False)
print("BUILT", OUT, flush=True)



