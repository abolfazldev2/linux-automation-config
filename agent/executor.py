import subprocess
from typing import List, Tuple

def run_cmd(cmd: List[str]) -> Tuple[int, str, str]:
    # Never use shell=True to avoid injection vectors
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr

def run_plan(commands: List[List[str]]) -> bool:
    # Validate execution by checking returncode on each command
    for cmd in commands:
        rc, out, err = run_cmd(cmd)
        if out.strip():
            print(out.strip())
        if rc != 0:
            print(f"❌ Command failed: {' '.join(cmd)}")
            if err.strip():
                print(err.strip())
            return False
    return True
