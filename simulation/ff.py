"""Extract farfield metrics + E/H-plane cuts from the active project.  usage: ff.py PID OUTPREFIX"""
from config import HERE, PROJ, PID, CST_LIB  # edit config.py for your machine
import sys, os, json
sys.path.append(CST_LIB)
import cst.interface
pid, outp = int(sys.argv[1]), sys.argv[2]
de = cst.interface.DesignEnvironment.connect(pid)
m3d = (de.get_open_project(sys.argv[3]) if len(sys.argv) > 3 else de.active_project()).model3d
fn = outp + "_ff.txt"
if os.path.exists(fn): os.remove(fn)
vba = r'''
Sub Main
  Dim fn As String, i As Integer, th As Double, v As Variant, mode As Variant, ph As Variant
  fn = "%FN%"
  Open fn For Output As #1
  SelectTreeItem "Farfields\farfield (f=0.55) [1]"
  For Each mode In Array("directivity", "gain", "realized gain")
    With FarfieldPlot
      .Reset
      .Plottype "3D"
      .SetPlotMode mode
      .SetScaleLinear "False"
      .Step "2"
      .Plot
      Print #1, "MAX;" & mode & ";" & CStr(.GetMax)
      Print #1, "RADEFF;" & CStr(.GetRadiationEfficiency)
      Print #1, "TOTEFF;" & CStr(.GetTotalEfficiency)
      Print #1, "TRP;" & CStr(.GetTRP)
    End With
  Next mode
  For Each ph In Array(0, 90)
    With FarfieldPlot
      .Reset
      .Plottype "3D"
      .SetPlotMode "realized gain"
      .SetScaleLinear "False"
      .Plot
      For i = 0 To 180
        th = -180 + 2 * i
        .AddListEvaluationPoint th, ph, 0, "spherical", "", 0
      Next i
      .CalculateList ""
      v = .GetList("spherical abs")
      For i = 0 To 180
        Print #1, "CUT;" & ph & ";" & CStr(-180 + 2 * i) & ";" & CStr(v(i))
      Next i
    End With
  Next ph
  Close #1
End Sub
'''.replace("%FN%", fn)
r = m3d._execute_vba_code(vba)
print("vba returned:", r)
d = {"cut": {0: [], 90: []}}
for line in open(fn):
    p = line.strip().split(";")
    if p[0] == "MAX": d[p[1]] = float(p[2].replace(",", "."))
    elif p[0] == "CUT": d["cut"][int(p[1])].append((float(p[2]), float(p[3].replace(",", "."))))
    else: d[p[0]] = float(p[1].replace(",", "."))
c0 = d["cut"][0]; c90 = d["cut"][90]
summ = {k: d[k] for k in d if k != "cut"}
best = max(c0 + c90, key=lambda t: t[1])
fwd = [v for t, v in c0 if abs(t) < 1e-6][0]
back = [v for t, v in c0 if abs(abs(t) - 180) < 1e-6][0]
summ.update({"cut_max": best, "RG_broadside": fwd, "RG_back": back, "F/B_dB": fwd - back})
json.dump({"summary": summ, "cut": d["cut"]}, open(outp + "_ff.json", "w"))
print(json.dumps(summ))


