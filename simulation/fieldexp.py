"""Export field magnitudes on planes via ASCIIExport. usage: fieldexp.py project.cst prefix spec
spec items: item|name|x0,x1,y0,y1,z0,z1|step   separated by ';' (nm)"""
from config import HERE, PROJ, PID, CST_LIB  # edit config.py for your machine
import sys, os
sys.path.append(r'C:\Program Files (x86)\CST Studio Suite 2025\AMD64\python_cst_libraries')
import cst.interface
path, pre, spec = sys.argv[1], sys.argv[2], sys.argv[3]
O = HERE + r"\results\fields"
os.makedirs(O, exist_ok=True)
de = cst.interface.DesignEnvironment.connect(PID)
for p in de.list_open_projects():
    if os.path.normcase(p) != os.path.normcase(path): de.get_open_project(p).close()
openp = [os.path.normcase(p) for p in de.list_open_projects()]
prj = de.get_open_project(path) if os.path.normcase(path) in openp else de.open_project(path)
m = prj.model3d
for s in spec.split(";"):
    item, name, box, step = s.split("|")
    x0, x1, y0, y1, z0, z1 = box.split(",")
    fn = os.path.join(O, f"{pre}_{name}.txt")
    vba = f'''Sub Main
 SelectTreeItem("{item}")
 With ASCIIExport
  .Reset
  .FileName "{fn}"
  .Mode "FixedWidth"
  .Step "{step}"
  .UseSubvolume True
  .SetSubvolume "{x0}", "{x1}", "{y0}", "{y1}", "{z0}", "{z1}"
  .Execute
 End With
End Sub'''
    try:
        m._execute_vba_code(vba); print("ok", name, os.path.getsize(fn) if os.path.exists(fn) else "missing")
    except Exception as e:
        print("ERR", name, str(e).splitlines()[-1][:200])
