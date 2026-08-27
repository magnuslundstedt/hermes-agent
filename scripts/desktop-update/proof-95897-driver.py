import os, subprocess, sys
from pathlib import Path

label = sys.argv[1]
env = {**os.environ}
for k in sys.argv[2:]:
    key, _, val = k.partition("=")
    env[key] = val
ps1 = Path("scripts/desktop-update/windows.ps1").resolve()
powershell = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
print(f"=== ARM-RUN {label} env-overrides={sys.argv[2:]} ===", flush=True)
try:
    r = subprocess.run(
        [str(powershell), "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1), "-SelfTestPipeDrain"],
        capture_output=True, text=True, timeout=420, env=env,
    )
except subprocess.TimeoutExpired as e:
    out = (e.stdout or b"")
    err = (e.stderr or b"")
    if isinstance(out, bytes): out = out.decode("utf-8", "replace")
    if isinstance(err, bytes): err = err.decode("utf-8", "replace")
    print(f"RESULT {label}: TIMEOUT after 420s (hung)")
    print(f"--- partial stdout ---\n{out}\n--- partial stderr ---\n{err}", flush=True)
    sys.exit(2)
print(f"RESULT {label}: exit={r.returncode}")
print(f"--- stdout ---\n{r.stdout}\n--- stderr ---\n{r.stderr}", flush=True)
sys.exit(0 if (r.returncode == 0 and "PIPE-DRAIN SELF-TEST: PASS" in r.stdout) else 1)
