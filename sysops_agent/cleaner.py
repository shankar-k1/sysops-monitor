import os
import shutil
import psutil

SAFE_EXTENSIONS = {'.log', '.dmp', '.tmp', '.dump'}

def check_and_clean(cleanup_paths, threshold_percent):
    """
    Checks disk usage. If above threshold, deletes files with safe extensions 
    in cleanup_paths.
    """
    # Check disk usage of the drive where the first path resides
    # For simplicity, checking root '/' or the drive of the first path
    if not cleanup_paths:
        return

    first_path = cleanup_paths[0]
    drive = os.path.splitdrive(os.path.abspath(first_path))[0]
    if not drive:
        drive = '/'
    
    usage = psutil.disk_usage(drive).percent
    
    if usage > threshold_percent:
        print(f"Disk usage {usage}% > {threshold_percent}%. Starting cleanup...")
        for path in cleanup_paths:
            if os.path.isdir(path):
                for root, dirs, files in os.walk(path):
                    for file in files:
                        _, ext = os.path.splitext(file)
                        if ext.lower() in SAFE_EXTENSIONS:
                            full_path = os.path.join(root, file)
                            try:
                                os.remove(full_path)
                                print(f"Deleted: {full_path}")
                            except Exception as e:
                                print(f"Failed to delete {full_path}: {e}")
    else:
        print(f"Disk usage {usage}% is safe.")
