import time
import os

class LogWatcher:
    def __init__(self, log_paths, callback):
        self.log_paths = log_paths
        self.callback = callback
        self.files = {} # path -> file_handle
        self.positions = {} # path -> last_position

    def start(self):
        # Initial open, seek to end
        for path in self.log_paths:
            if os.path.exists(path):
                try:
                    f = open(path, 'r', encoding='utf-8', errors='ignore')
                    f.seek(0, os.SEEK_END)
                    self.files[path] = f
                    self.positions[path] = f.tell()
                except Exception as e:
                    print(f"Error opening {path}: {e}")

    def check(self):
        for path in self.log_paths:
            if path in self.files:
                f = self.files[path]
                current_pos = f.tell()
                line = f.readline()
                while line:
                    if "Error" in line or "Exception" in line:
                        level = "ERROR" if "Error" in line else "EXCEPTION"
                        self.callback(path, level, line.strip())
                    line = f.readline()
            else:
                 # Try to open if it didn't exist before
                 if os.path.exists(path):
                    try:
                        f = open(path, 'r', encoding='utf-8', errors='ignore')
                        f.seek(0, os.SEEK_END)
                        self.files[path] = f
                    except:
                        pass
