from config import HERE, PROJ, PID, CST_LIB  # edit config.py for your machine
import sys, os
sys.path.append(r'C:\Program Files (x86)\CST Studio Suite 2025\AMD64\python_cst_libraries')
import cst.interface
path = sys.argv[1]
de = cst.interface.DesignEnvironment.connect(PID)
for p in de.list_open_projects():
    if os.path.normcase(p) != os.path.normcase(path): de.get_open_project(p).close()
openp = [os.path.normcase(p) for p in de.list_open_projects()]
prj = de.get_open_project(path) if os.path.normcase(path) in openp else de.open_project(path)
fn = os.path.join(os.environ["TEMP"], "par.txt")
prj.model3d._execute_vba_code(f'''Sub Main
 Open "{fn}" For Output As #1
 Print #1, CStr(RestoreDoubleParameter("head_d")) & ";" & CStr(RestoreDoubleParameter("z_back")) & ";" & CStr(RestoreDoubleParameter("air_gap"))
 Close #1
End Sub''')
print(open(fn).read())
