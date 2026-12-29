"""Machine-specific settings shared by every script in this folder.
Edit these three values (or set the matching environment variables) before running."""
import os

# Folder that contains this file (scripts write their output to HERE/results)
HERE = os.path.dirname(os.path.abspath(__file__))

# Folder where the CST projects (*.cst) are built / opened
PROJ = os.environ.get("THZ_CST_PROJECTS", os.path.join(os.path.dirname(HERE), "cst_models"))

# Process ID of the running CST Design Environment (shown in Task Manager as CST DESIGN ENVIRONMENT)
PID = int(os.environ.get("CST_PID", "0"))

# CST Python libraries shipped with CST Studio Suite 2025
CST_LIB = os.environ.get("CST_LIB", r"C:\Program Files (x86)\CST Studio Suite 2025\AMD64\python_cst_libraries")
