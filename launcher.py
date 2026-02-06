#!/usr/bin/env python3
import os
import re
import sys
import time
import json
import socket
import signal
import shutil
import subprocess
from pathlib import Path

REQUIRED_PACKAGES = ["streamlit", "beautifulsoup4", "groq"]
DEFAULT_PORT = 8501
FALLBACK_PORT = 8502
DEFAULT_ENTRY_CANDIDATES = ["main.py", "streamlit_app.py"]


def _run(cmd, check=False, capture=False, text=True):
    return subprocess.run(cmd, check=check, capture_output=capture, text=text)


def _resolve_python():
    # Prefer local virtual environment if present
    project_root = Path(__file__).resolve().parent
    venv_candidates = [project_root / "venv" / "bin" / "python", project_root / ".venv" / "bin" / "python"]
    for candidate in venv_candidates:
        if candidate.exists():
            return str(candidate)
    return sys.executable


def _pip_install(packages):
    python = _resolve_python()
    cmd = [python, "-m", "pip", "install", *packages]
    print(f"Installing missing packages: {', '.join(packages)}")
    _run(cmd, check=True)


def _ensure_packages():
    missing = []
    for pkg in REQUIRED_PACKAGES:
        try:
            __import__(pkg.replace("-", "_"))
        except Exception:
            missing.append(pkg)
    if missing:
        _pip_install(missing)


def _port_in_use(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def _find_pids_on_port(port):
    # macOS: use lsof to get PID
    try:
        out = _run(["lsof", "-t", f"-iTCP:{port}", "-sTCP:LISTEN"], capture=True)
        pids = [int(p) for p in out.stdout.strip().split() if p.strip().isdigit()]
        return pids
    except Exception:
        return []


def _kill_pids(pids):
    for pid in pids:
        try:
            os.kill(pid, signal.SIGTERM)
        except Exception:
            pass


def _choose_port():
    if _port_in_use(DEFAULT_PORT):
        pids = _find_pids_on_port(DEFAULT_PORT)
        if pids:
            print(f"Port {DEFAULT_PORT} is in use. Stopping existing process(es): {pids}")
            _kill_pids(pids)
            time.sleep(1.0)
        if _port_in_use(DEFAULT_PORT):
            print(f"Port {DEFAULT_PORT} still in use. Falling back to {FALLBACK_PORT}.")
            return FALLBACK_PORT
    return DEFAULT_PORT


def _build_command(port, entry):
    python = _resolve_python()
    return [
        python,
        "-m",
        "streamlit",
        "run",
        entry,
        "--server.headless",
        "true",
        "--server.port",
        str(port),
    ]


def _should_restart(log_text):
    return "ModuleNotFoundError" in log_text or "ConnectionError" in log_text


def _print_fix(log_text):
    if "ModuleNotFoundError" in log_text:
        print("Fix: A Python module is missing. The launcher will reinstall dependencies and retry.")
    if "ConnectionError" in log_text:
        print("Fix: A network connection failed. The launcher will retry in a few seconds.")


def _resolve_entry():
    if len(sys.argv) > 1:
        return sys.argv[1]
    for candidate in DEFAULT_ENTRY_CANDIDATES:
        if Path(candidate).exists():
            return candidate
    return None


def main():
    project_root = Path(__file__).resolve().parent
    os.chdir(project_root)

    entry = _resolve_entry()
    if not entry:
        print(f"Error: No entry file found. Expected one of: {', '.join(DEFAULT_ENTRY_CANDIDATES)}")
        sys.exit(1)

    _ensure_packages()
    port = _choose_port()
    cmd = _build_command(port, entry)

    print("Launching Streamlit app on port", port, "...")
    print("Opening browser in 3 seconds...")
    time.sleep(3)
    
    # Open browser
    try:
        import webbrowser
        webbrowser.open(f"http://localhost:{port}")
    except Exception:
        pass

    while True:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        log_buffer = []
        try:
            for line in proc.stdout:
                print(line, end="", flush=True)
                log_buffer.append(line)
                if len(log_buffer) > 2000:
                    log_buffer.pop(0)
        except KeyboardInterrupt:
            print("\nStopping app...")
            proc.terminate()
            break

        proc.wait()
        log_text = "".join(log_buffer)

        if _should_restart(log_text):
            _print_fix(log_text)
            _ensure_packages()
            time.sleep(2)
            continue

        break


if __name__ == "__main__":
    main()
