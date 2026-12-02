"""
PC Diagnostics, Network Ping, Process Eviction, and Workflows Engine.
"""

from __future__ import annotations

import logging
import os
import re
import socket
import subprocess
import time
from typing import List, Tuple

import psutil

logger = logging.getLogger("veera.agents.pc.workflows")
USER_HOME: str = os.path.expanduser("~")


def create_project(name: str, project_type: str = "python") -> str:
    """Scaffolds a standard directory hierarchy and starter templates on the Desktop."""
    desktop = os.path.join(USER_HOME, "Desktop")
    project_dir = os.path.join(desktop, name)

    if os.path.exists(project_dir):
        return f"Boss, a workspace directory labeled '{name}' already exists on the Desktop."

    try:
        os.makedirs(project_dir, exist_ok=True)
        if project_type in ("python", "py"):
            for folder in ["src", "tests", "docs"]:
                os.makedirs(os.path.join(project_dir, folder), exist_ok=True)
            with open(os.path.join(project_dir, "main.py"), "w", encoding="utf-8") as f:
                f.write(f'"""{name} — Entry point."""\n\ndef main():\n    print("Hello from {name}!")\n\nif __name__ == "__main__":\n    main()\n')
            with open(os.path.join(project_dir, "requirements.txt"), "w", encoding="utf-8") as f:
                f.write("# Project dependencies\n")
            with open(os.path.join(project_dir, "README.md"), "w", encoding="utf-8") as f:
                f.write(f"# {name}\n\nScaffolded autonomously by Veera AI Assistant.\n")
        elif project_type in ("web", "html"):
            for folder in ["css", "js", "assets"]:
                os.makedirs(os.path.join(project_dir, folder), exist_ok=True)
            with open(os.path.join(project_dir, "index.html"), "w", encoding="utf-8") as f:
                f.write(f'<!DOCTYPE html>\n<html><head><title>{name}</title><link rel="stylesheet" href="css/style.css"></head><body><h1>{name}</h1></body></html>\n')
        else:
            os.makedirs(os.path.join(project_dir, "src"), exist_ok=True)
        try:
            subprocess.Popen(["code", project_dir], shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            os.startfile(project_dir)
        return f"Boss, I have constructed the {project_type} project '{name}' on your Desktop."
    except OSError as err:
        return f"Boss, failed to instantiate project workspace: {err}"


def run_deep_diagnostics() -> str:
    """Aggregates comprehensive hardware health telemetry across compute, memory, and disk."""
    diagnostics: List[str] = []
    cpu_pct = psutil.cpu_percent(interval=1)
    cpu_cores = psutil.cpu_count(logical=True)
    diagnostics.append(f"CPU: {cpu_pct}% load across {cpu_cores} threads")

    ram = psutil.virtual_memory()
    diagnostics.append(f"RAM: {ram.used / (1024**3):.1f} GB used of {ram.total / (1024**3):.1f} GB ({ram.percent}%)")

    disk = psutil.disk_usage("C:\\")
    diagnostics.append(f"C Drive: {disk.free / (1024**3):.0f} GB available of {disk.total / (1024**3):.0f} GB")

    battery = psutil.sensors_battery()
    if battery:
        plugged = "AC Connected" if battery.power_plugged else "Discharging"
        diagnostics.append(f"Power: {battery.percent}% ({plugged})")

    heavy_procs: List[Tuple[str, float]] = []
    for proc in psutil.process_iter(attrs=["name", "memory_percent"]):
        try:
            heavy_procs.append((str(proc.info.get("name")), float(proc.info.get("memory_percent") or 0)))
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    heavy_procs.sort(key=lambda item: item[1], reverse=True)
    top_str = ", ".join(f"{name} ({pct:.1f}%)" for name, pct in heavy_procs[:3] if pct > 0)
    if top_str:
        diagnostics.append(f"Top Processes: {top_str}")

    uptime_hours = int((time.time() - psutil.boot_time()) // 3600)
    diagnostics.append(f"Uptime: {uptime_hours}h")
    return "Boss, hardware health assessment: " + "; ".join(diagnostics) + "."


def check_network_speed() -> str:
    """Evaluates network latency and ICMP ping round-trip times against primary tier-1 DNS hubs."""
    targets = [("Google DNS", "google.com"), ("Cloudflare DNS", "1.1.1.1")]
    results: List[str] = []
    for label, host in targets:
        try:
            start = time.time()
            proc = subprocess.run(["ping", "-n", "3", host], capture_output=True, text=True, timeout=10)
            elapsed = (time.time() - start) * 1000 / 3
            if proc.returncode == 0:
                avg = re.search(r"Average\s*=\s*(\d+)ms", proc.stdout)
                results.append(f"{label}: {avg.group(1) if avg else f'{elapsed:.0f}'}ms")
            else:
                results.append(f"{label}: Unreachable")
        except Exception:
            results.append(f"{label}: Timeout")
    return f"Boss, network telemetry complete: {', '.join(results)}." if results else "Boss, network check timed out."


def kill_heavy_processes(threshold_pct: float = 20.0) -> str:
    """Safely terminates non-critical runaway userland processes exceeding RAM thresholds."""
    protected = {
        "explorer.exe", "svchost.exe", "csrss.exe", "wininit.exe", "winlogon.exe",
        "lsass.exe", "services.exe", "smss.exe", "system", "dwm.exe", "python.exe", "code.exe",
    }
    terminated: List[str] = []
    for proc in psutil.process_iter(attrs=["name", "memory_percent"]):
        try:
            name = str(proc.info.get("name") or "").lower()
            pct = float(proc.info.get("memory_percent") or 0)
            if pct > threshold_pct and name not in protected:
                proc.terminate()
                terminated.append(f"{proc.info['name']} ({pct:.1f}%)")
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return f"Boss, terminated {len(terminated)} heavy processes: {', '.join(terminated[:4])}." if terminated else "Boss, no runaway processes exceeded the resource threshold."


def execute_workflow(workflow_name: str) -> str:
    """Executes compound desktop orchestration workflows (application sets)."""
    workflows = {
        "office": {"desc": "Office Workspace", "steps": [("open", "chrome.exe"), ("open", "code"), ("open", "explorer.exe")]},
        "study": {"desc": "Study Session", "steps": [("open", "chrome.exe"), ("open", "notepad.exe")]},
        "gaming": {"desc": "Gaming Optimization", "steps": [("close", "chrome.exe"), ("close", "Code.exe")]},
    }
    wf = workflows.get(workflow_name.lower())
    if not wf:
        return f"Boss, no workflow registered for '{workflow_name}'. Available: {', '.join(workflows.keys())}."
    action_log: List[str] = []
    for act, target in wf["steps"]:
        try:
            if act == "open":
                subprocess.Popen(target, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                action_log.append(f"Launched {target}")
            elif act == "close":
                for proc in psutil.process_iter(attrs=["name"]):
                    if proc.info.get("name") and str(proc.info["name"]).lower() == target.lower():
                        proc.terminate()
                action_log.append(f"Closed {target}")
            time.sleep(0.3)
        except Exception:
            pass
    return f"Boss, {wf['desc']} engaged: {', '.join(action_log)}."
