#!/usr/bin/env python3
"""Start the five containers, generate traffic, then provision the dashboard."""
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def main():
    subprocess.run(["docker", "compose", "up", "--build", "-d"], cwd=ROOT, check=True)
    for _ in range(90):
        try:
            with OPENER.open("http://127.0.0.1:8080/api/orders", timeout=3) as response:
                if response.status == 200:
                    break
        except (OSError, urllib.error.HTTPError):
            pass
        time.sleep(2)
    else:
        raise RuntimeError("Nginx/backend chưa sẵn sàng. Kiểm tra docker compose logs.")
    for script in ("demo.py", "setup-kibana.py"):
        subprocess.run([sys.executable, str(ROOT / "scripts" / script)], cwd=ROOT, check=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
