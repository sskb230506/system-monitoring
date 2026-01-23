import psutil
import socket
import platform
import time
from datetime import datetime
import requests
import config

# Load configuration
config_data = config.load_config()

HOST_ID = config_data["agent"]["host_id"]
INTERVAL = config_data["agent"]["interval_seconds"]

BACKEND_ENABLED = config_data["backend"]["enabled"]
BACKEND_URL = config_data["backend"]["url"]

PROCESS_ENABLED = config_data["features"]["process_monitoring"]
TOP_N = config_data["features"]["top_n_processes"]

print("Agent started")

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
        "cpu": {
            "usage_percent": psutil.cpu_percent(interval=1)
        },
        "memory": {
            "percent": psutil.virtual_memory().percent
        },
        "disk": {
            "percent": psutil.disk_usage(DISK_PATH).percent
        }
    }

    if PROCESS_ENABLED:
        data["top_processes"] = get_top_processes(TOP_N)

    return data


def send_to_backend(payload):
    try:
        response = requests.post(
            BACKEND_URL,
            json=payload,
            timeout=3
        )
        print("Status:", response.status_code)
        print("Response:", response.text)
    except Exception as e:
        print("Backend unreachable:", e)


if __name__ == "__main__":
    # Prime CPU stats
    psutil.cpu_percent()
    for p in psutil.process_iter():
        try:
            p.cpu_percent()
        except Exception:
            pass

    while True:
        metrics = collect_metrics()

        if BACKEND_ENABLED:
            send_to_backend(metrics)
        else:
            print(metrics)

        time.sleep(INTERVAL)
