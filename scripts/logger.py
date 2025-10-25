#!/usr/bin/env python3
from collections import Counter
import sys, re

# ====== READ LOG FILE ======
log_file = sys.argv[1] if len(sys.argv) > 1 else None
if not log_file:
    print("No log file selected.")
    sys.exit(1)

with open(log_file, "r") as f:
    lines = f.readlines()

# ====== DATA STRUCTURE ======
src_ips = []
dst_ips = []
protocols = []

for line in lines:
    src = re.search(r"SRC=([\d\.]+)", line)
    dst = re.search(r"DST=([\d\.]+)", line)
    proto = re.search(r"PROTO=([A-Z]+)", line)

    if src: src_ips.append(src.group(1))
    if dst: dst_ips.append(dst.group(1))
    if proto: protocols.append(proto.group(1))

# ====== COUNTING ======
total = len(lines)
top_src = Counter(src_ips).most_common(1)[0] if src_ips else ("-", 0)
top_dst = Counter(dst_ips).most_common(1)[0] if dst_ips else ("-", 0)
top_proto = Counter(protocols).most_common(1)[0] if protocols else ("-", 0)

# ====== SIMPLE SUSPICIOUS (DEMO ONLY) ======
suspicious_ip = "192.168.1.50"

# ====== OUTPUT ======
print("----- LOG ANALYSIS -----")
print(f"Total Packets   : {total}")
print(f"Top Src IP      : {top_src[0]} ({top_src[1]})")
print(f"Top Dst IP      : {top_dst[0]} ({top_dst[1]})")
print(f"Top Protocol    : {top_proto[0]} ({top_proto[1]}pkts)")
print(f"Suspicious      : 1 Alert (Possible Port Scan)\n")
print("Suspicious Log:")
print(f" - {suspicious_ip} -> Multiple ports (SYN Scan)")
print("--------------------------------------------")
input("Press Enter to return...")
