

import psutil
import psutil
import socket
import platform
import time
from datetime import datetime
import config  # module import

# Load configuration data
config_data = config.load_config()

if config_data is None:
    raise RuntimeError("config.yaml is empty or not loaded correctly")

HOST_ID = config_data["agent"]["host_id"]
INTERVAL = config_data["agent"]["interval_seconds"]

PROCESS_ENABLED = config_data["features"]["process_monitoring"]
TOP_N = config_data["features"]["top_n_processes"]

print("Agent started")



print("Agent started")

# Detect disk path based on OS
DISK_PATH = "C:\\" if platform.system() == "Windows" else "/"


def get_top_processes(limit):
    processes = []

    for proc in psutil.process_iter(attrs=[
        "pid", "name", "cpu_percent", "memory_percent",
        "memory_info", "status"
    ]):
        try:
            processes.append({
                "pid": proc.info["pid"],
                "name": proc.info["name"],
                "cpu_percent": proc.info["cpu_percent"],
                "memory_percent": round(proc.info["memory_percent"], 2),
                "memory_rss": proc.info["memory_info"].rss,
                "status": proc.info["status"]
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    processes.sort(
        key=lambda p: (p["cpu_percent"], p["memory_percent"]),
        reverse=True
    )

    return processes[:limit]


def collect_metrics():
    data = {
        "timestamp": datetime.utcnow().isoformat(),
        "host_id": HOST_ID,
        "hostname": socket.gethostname(),
        "os": platform.system(),

        # Core system metrics (always collected)
        "cpu": {
            "usage_percent": psutil.cpu_percent(interval=1)
        },
        "memory": {
            "total": psutil.virtual_memory().total,
            "used": psutil.virtual_memory().used,
            "available": psutil.virtual_memory().available,
            "percent": psutil.virtual_memory().percent
        },
        "disk": {
            "total": psutil.disk_usage(DISK_PATH).total,
            "used": psutil.disk_usage(DISK_PATH).used,
            "free": psutil.disk_usage(DISK_PATH).free,
            "percent": psutil.disk_usage(DISK_PATH).percent
        },
        "network": {
            "bytes_sent": psutil.net_io_counters().bytes_sent,
            "bytes_recv": psutil.net_io_counters().bytes_recv
        },
        "process_count": len(psutil.pids())
    }

    # Optional process-level monitoring
    if PROCESS_ENABLED:
        data["top_processes"] = get_top_processes(TOP_N)

    return data


if __name__ == "__main__":
    # Prime CPU stats for accurate cpu_percent
    psutil.cpu_percent()
    for p in psutil.process_iter():
        try:
            p.cpu_percent()
        except Exception:
            pass

    while True:
        metrics = collect_metrics()
        print(metrics)
        time.sleep(INTERVAL)
