#!/usr/bin/env python3
"""
live_capture.py
Simple live capture that saves pcap and a text summary into logs/.
Fixed: ensures pcap/ and logs/ directories exist and filenames include extension.
Uses scapy (requires root to capture on live interface).
"""
import os
import time
from datetime import datetime
from collections import Counter

from scapy.all import sniff, wrpcap, IP

# Configuration
IFACE = "eth0"            # change if needed
DURATION = 10             # seconds

def ensure_dirs():
    os.makedirs("pcap", exist_ok=True)
    os.makedirs("logs", exist_ok=True)

def live_capture(iface=IFACE, duration=DURATION):
    print("=== NSM Live Capture ===")
    print(f"Interface : {iface}")
    print(f"Capturing for {duration} seconds...\n")
    # Capture packets
    packets = sniff(iface=iface, timeout=duration)
    return packets

def save_results(packets, ts):
    ensure_dirs()
    pcap_file = f"pcap/live_{ts}.pcap"
    log_file  = f"logs/live_{ts}.log"

    # Write PCAP
    try:
        wrpcap(pcap_file, packets)
    except Exception as e:
        raise RuntimeError(f"Failed to write pcap '{pcap_file}': {e}")

    # Build simple summary
    total = len(packets)
    srcs = Counter()
    dsts = Counter()
    ports = Counter()
    dns_queries = set()
    http_hosts = set()

    for p in packets:
        try:
            if IP in p:
                srcs[p[IP].src] += 1
                dsts[p[IP].dst] += 1
            # try TCP/UDP ports
            if hasattr(p, 'sport'):
                ports[('src', getattr(p, 'sport'))] += 1
            if hasattr(p, 'dport'):
                ports[('dst', getattr(p, 'dport'))] += 1
            # basic extraction for DNS/HTTP (best-effort)
            if p.haslayer("DNS") and getattr(p.getlayer("DNS"), "qd", None):
                try:
                    qname = p.getlayer("DNS").qd.qname.decode(errors="ignore").rstrip('.')
                    if qname:
                        dns_queries.add(qname)
                except Exception:
                    pass
            if p.haslayer("HTTP"):
                try:
                    h = p.getlayer("HTTP")
                    # HTTP Host header might be in h.Host or as raw; this is best-effort
                    if hasattr(h, "Host"):
                        host = h.Host.decode() if isinstance(h.Host, bytes) else h.Host
                        if host:
                            http_hosts.add(host)
                except Exception:
                    pass
        except Exception:
            # best-effort - ignore individual packet parsing errors
            continue

    # top items
    top_src = srcs.most_common(1)
    top_dst = dsts.most_common(1)
    # choose most common destination port (dst, numeric) if present
    dst_port_counts = Counter()
    for (t, port), c in ports.items():
        if t == 'dst':
            dst_port_counts[port] += c
    top_port = dst_port_counts.most_common(1)

    # Build text report
    report_lines = []
    report_lines.append("----- LIVE CAPTURE REPORT -----")
    report_lines.append(f"Duration   : {DURATION} seconds")
    report_lines.append(f"Interface  : {IFACE}")
    report_lines.append(f"Total Pkts : {total}")
    report_lines.append("")
    if top_src:
        report_lines.append(f"Top Src IP : {top_src[0][0]} ({top_src[0][1]} packets)")
    else:
        report_lines.append("Top Src IP : -")
    if top_dst:
        report_lines.append(f"Top Dst IP : {top_dst[0][0]} ({top_dst[0][1]} packets)")
    else:
        report_lines.append("Top Dst IP : -")
    if top_port:
        # guess protocol by common port numbers (best-effort)
        p = top_port[0][0]
        proto = "TCP/UDP"
        if p == 80:
            proto = "TCP 80 (HTTP)"
        elif p == 443:
            proto = "TCP 443 (HTTPS)"
        report_lines.append(f"Top Port   : {proto} ({top_port[0][0]})")
    else:
        report_lines.append("Top Port   : -")
    report_lines.append("")
    if dns_queries:
        report_lines.append("DNS Query  :")
        for q in sorted(dns_queries):
            report_lines.append(f"  - {q}")
    else:
        report_lines.append("DNS Query  : -")
    if http_hosts:
        report_lines.append("")
        report_lines.append("HTTP Host  :")
        for h in sorted(http_hosts):
            report_lines.append(f"  - {h}")
    report_lines.append("--------------------------------")
    report_lines.append(f"Saved PCAP  : {pcap_file}")
    report_lines.append(f"Saved LOG   : {log_file}")
    report_lines.append("--------------------------------")

    # write log file
    try:
        with open(log_file, "w") as fh:
            fh.write("\n".join(report_lines) + "\n")
    except Exception as e:
        raise RuntimeError(f"Failed to write log '{log_file}': {e}")

    # also print to stdout
    print("\n".join(report_lines))
    return pcap_file, log_file

def main():
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    try:
        packets = live_capture()
    except PermissionError:
        print("Error: Live capture requires root privileges. Run with sudo or run as root.")
        return
    except Exception as e:
        print("Capture error:", e)
        return

    try:
        pcap_file, log_file = save_results(packets, ts)
    except Exception as e:
        print("Saving error:", e)
        return

if __name__ == "__main__":
    main()
