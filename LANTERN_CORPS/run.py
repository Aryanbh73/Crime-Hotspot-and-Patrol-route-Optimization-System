"""
LANTERN CORPS — Unified Application Runner
Launches both the FastAPI backend and Vite React frontend concurrently
with a single command, opens the browser, and cleanly shuts down on Ctrl+C.
"""

import os
import sys
import time
import subprocess
import webbrowser
from pathlib import Path
from threading import Thread

ROOT_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = ROOT_DIR / 'frontend'
BACKEND_DIR = ROOT_DIR / 'backend'

if os.name == 'nt':
    venv_python = ROOT_DIR / '.venv' / 'Scripts' / 'python.exe'
else:
    venv_python = ROOT_DIR / '.venv' / 'bin' / 'python'

PYTHON_EXE = str(venv_python) if venv_python.exists() else sys.executable


def stream_output(process, prefix):
    try:
        for line in iter(process.stdout.readline, ''):
            if not line:
                break
            print(f"{prefix} {line.rstrip()}")
    except Exception:
        pass


def main():
    print("=" * 70)
    print(" LANTERN CORPS — Crime Hotspot & Patrol Route Optimizer")
    print(" Unified Single-Command Runner")
    print("=" * 70)
    print(f"[*] Project root: {ROOT_DIR}")
    print(f"[*] Python executable: {PYTHON_EXE}")

    if not (ROOT_DIR / '.venv').exists():
        print("[!] Virtual environment (.venv) not found. Using system Python.")

    if not (FRONTEND_DIR / 'node_modules').exists():
        print("[*] Installing frontend dependencies (npm install)...")
        subprocess.run(["npm", "install"], cwd=FRONTEND_DIR, shell=True, check=True)

    processes = []

    try:
        print("\n[+] Starting FastAPI backend on http://127.0.0.1:8000 ...")
        backend_cmd = [
            PYTHON_EXE,
            "-m", "uvicorn",
            "main:app",
            "--host", "127.0.0.1",
            "--port", "8000",
            "--app-dir", str(BACKEND_DIR),
            "--reload"
        ]
        backend_proc = subprocess.Popen(
            backend_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            cwd=ROOT_DIR
        )
        processes.append(backend_proc)

        backend_thread = Thread(target=stream_output, args=(backend_proc, "[BACKEND]"), daemon=True)
        backend_thread.start()

        time.sleep(2)

        print("[+] Starting Vite React frontend on http://localhost:5173 ...")
        frontend_cmd = "npm run dev"
        frontend_proc = subprocess.Popen(
            frontend_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            cwd=FRONTEND_DIR,
            shell=True
        )
        processes.append(frontend_proc)

        frontend_thread = Thread(target=stream_output, args=(frontend_proc, "[FRONTEND]"), daemon=True)
        frontend_thread.start()

        print("\n" + "=" * 70)
        print(" [✓] BOTH SERVICES ARE RUNNING:")
        print("     • Frontend:  http://localhost:5173")
        print("     • Backend:   http://127.0.0.1:8000")
        print("     • API Docs:  http://127.0.0.1:8000/docs")
        print(" Press Ctrl+C at any time to stop both servers.")
        print("=" * 70 + "\n")

        time.sleep(1.5)
        try:
            webbrowser.open("http://localhost:5173")
        except Exception:
            pass

        while True:
            time.sleep(1)
            for p in processes:
                if p.poll() is not None:
                    print(f"\n[!] A subprocess terminated unexpectedly (exit code {p.returncode}).")
                    return

    except KeyboardInterrupt:
        print("\n[*] Stopping all LANTERN CORPS services...")
    finally:
        for p in processes:
            try:
                if os.name == "nt":
                    subprocess.run(
                        ["taskkill", "/F", "/T", "/PID", str(p.pid)],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL
                    )
                else:
                    p.terminate()
            except Exception:
                pass
        print("[✓] All services stopped cleanly.")


if __name__ == "__main__":
    main()
