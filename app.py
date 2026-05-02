import psutil
from flask import Flask, jsonify, render_template

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/stats")
def stats():
    # --- CPU ---
    cpu_percent = psutil.cpu_percent(interval=0.5)
    cpu_per_core = psutil.cpu_percent(interval=0.1, percpu=True)
    cpu_freq = psutil.cpu_freq()
    cpu_count = psutil.cpu_count()
    load_avg = psutil.getloadavg()

    cpu = {
        "percent": cpu_percent,
        "per_core": cpu_per_core,
        "count": cpu_count,
        "frequency": {
            "current": round(cpu_freq.current, 1) if cpu_freq else None,
            "min": round(cpu_freq.min, 1) if cpu_freq else None,
            "max": round(cpu_freq.max, 1) if cpu_freq else None,
        },
        "load_avg_1m": round(load_avg[0], 2),
        "load_avg_5m": round(load_avg[1], 2),
        "load_avg_15m": round(load_avg[2], 2),
    }

    # --- Memory ---
    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()

    memory = {
        "virtual": {
            "total_gb": round(mem.total / (1024**3), 2),
            "used_gb": round(mem.used / (1024**3), 2),
            "available_gb": round(mem.available / (1024**3), 2),
            "percent": mem.percent,
        },
        "swap": {
            "total_gb": round(swap.total / (1024**3), 2),
            "used_gb": round(swap.used / (1024**3), 2),
            "percent": swap.percent,
        },
    }

    # --- Network ---
    net_io = psutil.net_io_counters()
    try:
        net_conns = psutil.net_connections(kind="inet")
    except (psutil.AccessDenied, PermissionError):
        net_conns = []
    net_if = psutil.net_if_addrs()
    net_if_stats = psutil.net_if_stats()

    interfaces = {}
    for name, addrs in net_if.items():
        interfaces[name] = {
            "addresses": [
                {"family": str(a.family), "address": a.address, "netmask": a.netmask}
                for a in addrs
            ],
            "is_up": net_if_stats[name].isup if name in net_if_stats else False,
            "speed": net_if_stats[name].speed if name in net_if_stats else 0,
        }

    network = {
        "io": {
            "bytes_sent_mb": round(net_io.bytes_sent / (1024**2), 2),
            "bytes_recv_mb": round(net_io.bytes_recv / (1024**2), 2),
            "packets_sent": net_io.packets_sent,
            "packets_recv": net_io.packets_recv,
            "errin": net_io.errin,
            "errout": net_io.errout,
        },
        "connections": {
            "total": len(net_conns),
            "established": sum(1 for c in net_conns if c.status == "ESTABLISHED"),
            "listen": sum(1 for c in net_conns if c.status == "LISTEN"),
            "time_wait": sum(1 for c in net_conns if c.status == "TIME_WAIT"),
            "close_wait": sum(1 for c in net_conns if c.status == "CLOSE_WAIT"),
        },
        "interfaces": interfaces,
    }

    # --- Processes ---
    procs = []
    for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent", "status"]):
        try:
            info = p.info
            info["cpu_percent"] = info["cpu_percent"] or 0
            info["memory_percent"] = round(info["memory_percent"] or 0, 2)
            procs.append(info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    top_cpu = sorted(procs, key=lambda x: x["cpu_percent"], reverse=True)[:10]
    top_mem = sorted(procs, key=lambda x: x["memory_percent"], reverse=True)[:10]

    processes = {
        "count": len(procs),
        "top_cpu": top_cpu,
        "top_mem": top_mem,
    }

    return jsonify({"cpu": cpu, "memory": memory, "network": network, "processes": processes})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8899, debug=False)
