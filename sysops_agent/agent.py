import time
import json
import requests
import socket
from . import monitor, cleaner, log_watcher

import sys

DEFAULT_CONFIG_FILE = "d:/AI/sysops-monitor/sysops_agent/config.json"

def load_config():
    config_path = DEFAULT_CONFIG_FILE
    if len(sys.argv) > 1:
        config_path = sys.argv[1]
    
    print(f"Loading config from: {config_path}")
    with open(config_path, 'r') as f:
        return json.load(f)

def on_log_event(source, level, message):
    config = load_config()
    url = f"{config['server_url']}/log/{socket.gethostname()}"
    payload = {
        "level": level,
        "message": message,
        "source_file": source
    }
    try:
        requests.post(url, json=payload)
        print(f"Reported log event: {message}")
    except Exception as e:
        print(f"Failed to report log: {e}")

def main():
    print("Starting SysOps Agent...")
    config = load_config()
    
    # Allow overriding hostname for simulation
    hostname = config.get('server_id', socket.gethostname())
    ip_address = socket.gethostbyname(socket.gethostname()) # Keep real IP for now

    watcher = log_watcher.LogWatcher(config['log_paths'], on_log_event)
    watcher.start()

    while True:
        try:
            # 1. Collect Metrics
            metrics = monitor.get_system_metrics()
            print(f"Metrics: {metrics}")

            # 2. Send Heartbeat
            payload = {
                "hostname": hostname,
                "ip_address": ip_address,
                "metrics": metrics
            }
            try:
                requests.post(f"{config['server_url']}/heartbeat", json=payload)
            except Exception as e:
                print(f"Failed to send heartbeat: {e}")

            # 3. Check Logs
            watcher.check()

            # 4. Cleanup
            cleaner.check_and_clean(config['cleanup_paths'], config['storage_threshold_percent'])

        except Exception as e:
            print(f"Agent Loop Error: {e}")

        time.sleep(config['check_interval_seconds'])

if __name__ == "__main__":
    main()
