import os, subprocess, sys, uuid, time, tempfile, json, textwrap, resource
from app.state import Runs

def _limit_resources():
    # Linux-only resource limits; ignored on Windows
    try:
        # CPU seconds
        resource.setrlimit(resource.RLIMIT_CPU, (300, 300))   # 5 minutes
        # Max address space ~ 1.5GB
        resource.setrlimit(resource.RLIMIT_AS, (1500*1024*1024, 1500*1024*1024))
    except Exception:
        pass

class Executor:
    def run(self, plan: dict) -> dict:
        run_id = str(uuid.uuid4())
        code = plan["code"]
        with tempfile.TemporaryDirectory() as td:
            script_path = os.path.join(td, "main.py")
            with open(script_path, "w", encoding="utf-8") as f:
                f.write(code)

            # Prepare a clean(ish) environment
            env = {k:v for k,v in os.environ.items() if k.startswith("AZURE_") or k in ("PATH","PYTHONPATH","HOME")}
            env["PYTHONUNBUFFERED"] = "1"

            start = time.time()
            try:
                proc = subprocess.run(
                    [sys.executable, script_path],
                    capture_output=True, text=True, timeout=900, env=env,
                    preexec_fn=_limit_resources
                )
                duration = time.time() - start
                status = "completed" if proc.returncode == 0 else "error"
                # Try to parse JSON stdout
                out = proc.stdout.strip()
                data = None
                try:
                    data = json.loads(out) if out else None
                except Exception:
                    data = {"raw_stdout": out}

                run = {
                    "id": run_id,
                    "status": status,
                    "returncode": proc.returncode,
                    "stdout": out,
                    "stderr": proc.stderr.strip(),
                    "data": data,
                    "duration_sec": round(duration,2),
                    "plan_id": plan["id"],
                }
                Runs.save(run)
                return run
            except subprocess.TimeoutExpired:
                run = {
                    "id": run_id, "status": "timeout", "plan_id": plan["id"],
                    "stdout": "", "stderr": "Execution timed out", "duration_sec": 900
                }
                Runs.save(run)
                return run
