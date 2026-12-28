import os
import glob
from datetime import datetime

d = r'C:\Users\v-mariorivas\Downloads'
files = []
for f in os.listdir(d):
    fp = os.path.join(d, f)
    if os.path.isfile(fp):
        mtime = os.path.getmtime(fp)
        files.append((mtime, f, os.path.getsize(fp)))

files.sort(reverse=True)
print("=== All files from today (2026-10-21) in Downloads ===")
for mtime, name, size in files:
    dt = datetime.fromtimestamp(mtime)
    if dt.strftime("%Y-%m-%d") == "2026-10-21":
        print(f"{dt.strftime('%H:%M:%S')} | {size:>10} bytes | {name}")
