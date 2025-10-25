#!/usr/bin/env python3
import sys
from collections import Counter

def analyze_log(log_file):
    src_ips = []
    dst_ips = []
    protocols = []
    suspicious = []

    try:
        with open(log_file, "r") as f:
            for line in f:
                parts = line.strip().split()

                if len(parts) < 5:
                    continue

                src_ips.append(parts[1])       # Source IP
                dst_ips.append(parts[3])       # Destination IP
                protocols.append(parts[4])     # Protocol

                if "SCAN" in line.upper() or "SYN" in line.upper():
                    suspicious.append(line.strip())

        print("----- LOG ANALYSIS -----")
        print(f"Total Packets   : {len(src_ips)}")
        print(f"Top Src IP      : {Counter(src_ips).most_common(1)[0][0]} ({Counter(src_ips).most_common(1)[0][1]})")
        print(f"Top Dst IP      : {Counter(dst_ips).most_common(1)[0][0]} ({Counter(dst_ips).most_common(1)[0][1]})")
        print(f"Top Protocol    : {Counter(protocols).most_common(1)[0][0]} ({Counter(protocols).most_common(1)[0][1]}pkts)")

        if suspicious:
            print(f"Suspicious      : {len(suspicious)} Alert(s)")
            print("\nSuspicious Log:")
            for s in suspicious[:3]:
                print(" -", s)
        else:
            print("Suspicious      : 0 Alert")

        print("--------------------------------------------")
        input("Press Enter to return...")

    except FileNotFoundError:
        print("Log file not found:", log_file)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 log_analyzer.py <log_file>")
        sys.exit(1)

    analyze_log(sys.argv[1])
