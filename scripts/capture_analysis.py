import sys
from collections import Counter
import pyshark
from scapy.all import rdpcap, IP
from logger import save_log

def summary_with_pyshark(pcap_path):
    print(f"[PyShark] Analyzing {pcap_path}")
    proto_counter = Counter()
    count = 0
    try:
        cap = pyshark.FileCapture(pcap_path, keep_packets=False)
        for pkt in cap:
            try:
                proto = pkt.highest_layer
            except:
                proto = "UNKNOWN"
            proto_counter[proto] += 1
            count += 1
        cap.close()
    except Exception as e:
        print("PyShark error:", e)
        return None, None

    summary = f"[PyShark]\n  Packets scanned: {count}\n  Top protocols: {proto_counter.most_common(10)}\n"
    print("  Packets scanned:", count)
    print("  Top protocols:", proto_counter.most_common(10))
    return summary, proto_counter

def summary_with_scapy(pcap_path):
    print(f"[Scapy] Analyzing {pcap_path}")
    try:
        pkts = rdpcap(pcap_path)
    except Exception as e:
        print("Scapy error:", e)
        return None, None
    ips = Counter()
    proto_simple = Counter()
    for p in pkts:
        if IP in p:
            ips[p[IP].src] += 1
            proto_simple[p.payload.__class__.__name__] += 1
    summary = (
        f"[Scapy]\n  Total packets: {len(pkts)}\n"
        f"  Top source IPs: {ips.most_common(10)}\n"
        f"  Protocol breakdown: {proto_simple.most_common(10)}\n"
    )
    print("  Total packets:", len(pkts))
    print("  Top source IPs:", ips.most_common(10))
    print("  Protocol breakdown:", proto_simple.most_common(10))
    return summary, ips

def main():
    pcap = "pcap/sample.pcap"
    if len(sys.argv) > 1:
        pcap = sys.argv[1]
    print("==== NSM Projack - basic pcap summary ====")
    
    pyshark_summary, pyshark_data = summary_with_pyshark(pcap)
    print()
    scapy_summary, scapy_data = summary_with_scapy(pcap)

    report = "==== NSM Projack - Analysis Report ====\n"
    if pyshark_summary:
        report += pyshark_summary + "\n"
    if scapy_summary:
        report += scapy_summary + "\n"
    report += "==== End of Report ====\n"

    save_log(report)
    print("==== done ====")

if __name__ == "__main__":
    main()

