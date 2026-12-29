"""Run a list of analyze jobs: jobs.py JOBFILE   (JSON list of [case, tag, params-dict, head-flag])"""
from config import HERE, PROJ, PID, CST_LIB  # edit config.py for your machine
import sys, json, subprocess
S = HERE
for case, tag, params, head in json.load(open(sys.argv[1])):
    args = [sys.executable, S + r"\analyze.py", str(PID), case, tag, json.dumps(params)] + (["head"] if head else [])
    r = subprocess.run(args, capture_output=True, text=True)
    print((r.stdout.strip().splitlines() or ["(no output)"])[-1], flush=True)
    if r.returncode: print("ERR", tag, r.stderr[-800:], flush=True)
