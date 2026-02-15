import time
import os
import random
import datetime

LOG_DIR = "d:/AI/sysops-monitor/test_logs"
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

LOG_FILE = os.path.join(LOG_DIR, "app.log")

ERRORS = [
    "Error: Connection timeout to database.",
    "Exception: NullPointerException in module auth.",
    "Error: Disk write failed.",
    "Critical: Service payment-gateway unresponsive.",
    "Exception: Division by zero in billing calculation."
]

INFOS = [
    "Info: User logged in.",
    "Info: Health check passed.",
    "Debug: Payload received.",
    "Info: Cache refreshed."
]

print(f"Writing logs to {LOG_FILE}...")
print("Press Ctrl+C to stop.")

while True:
    with open(LOG_FILE, "a") as f:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 20% chance of error
        if random.random() < 0.2:
            msg = random.choice(ERRORS)
            line = f"[{timestamp}] {msg}\n"
            print(f"Generating ERROR: {msg}")
        else:
            msg = random.choice(INFOS)
            line = f"[{timestamp}] {msg}\n"
            # print(f"Generating INFO: {msg}")
            
        f.write(line)
    
    time.sleep(2)
