"""
AI Judge System — Network Analyzer
Tarmoq trafigini tahlil qilish
"""

import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class NetworkFlow:
    src_ip:    str
    dst_ip:    str
    src_port:  int
    dst_port:  int
    protocol:  str
    bytes_sent: int
    packets:   int
    duration_ms: float
    flags:     List[str] = field(default_factory=list)


@dataclass
class NetworkAnalysisResult:
    flows:          List[NetworkFlow]
    top_talkers:    List[dict]
    suspicious_ips: List[str]
    open_ports:     List[int]
    anomalies:      List[str]
    risk_score:     float
    duration_ms:    float

    def to_dict(self) -> dict:
        return {
            "flows":           len(self.flows),
            "suspicious_ips":  self.suspicious_ips,
            "open_ports":      self.open_ports[:10],
            "anomalies":       self.anomalies,
            "risk_score":      round(self.risk_score, 3),
        }


class NetworkAnalyzer:
    """Tarmoq trafigini forensik tahlil qilish"""

    SUSPICIOUS_PORTS = {
        4444: "Metasploit default",
        1337: "Leet/hacker port",
        31337: "Elite port",
        8080: "HTTP proxy",
        9001: "Tor relay",
        6667: "IRC (botnet)",
    }

    def __init__(self):
        self._threat_intel: Dict[str, str] = {}

    async def analyze(self, pcap_data: bytes = None, flows: List[dict] = None) -> NetworkAnalysisResult:
        start = time.time()

        # Real tizimda: scapy yoki dpkt bilan pcap tahlil
        # from scapy.all import rdpcap
        # packets = rdpcap(io.BytesIO(pcap_data))

        demo_flows = [
            NetworkFlow("192.168.1.100", "10.0.0.1", 54321, 443, "TCP", 15000, 120, 250.0),
            NetworkFlow("192.168.1.100", "1.2.3.4",  54322, 4444, "TCP", 500, 5, 50.0,
                        ["SYN", "suspicious"]),
        ]

        suspicious_ips = [f.dst_ip for f in demo_flows if 4444 in [f.dst_port, f.src_port]]
        open_ports     = list({f.dst_port for f in demo_flows})
        anomalies      = []

        for flow in demo_flows:
            if flow.dst_port in self.SUSPICIOUS_PORTS:
                anomalies.append(
                    f"{flow.src_ip} → {flow.dst_ip}:{flow.dst_port} "
                    f"({self.SUSPICIOUS_PORTS[flow.dst_port]})"
                )

        top_talkers = sorted(
            [{"ip": f.src_ip, "bytes": f.bytes_sent} for f in demo_flows],
            key=lambda x: x["bytes"], reverse=True
        )[:10]

        risk = min(1.0, len(anomalies) * 0.3 + len(suspicious_ips) * 0.2)

        return NetworkAnalysisResult(
            flows          = demo_flows,
            top_talkers    = top_talkers,
            suspicious_ips = suspicious_ips,
            open_ports     = open_ports,
            anomalies      = anomalies,
            risk_score     = round(risk, 3),
            duration_ms    = (time.time() - start) * 1000,
        )

    def enrich_ip(self, ip: str) -> dict:
        """IP manzil haqida ma'lumot olish (threat intelligence)"""
        return {
            "ip":         ip,
            "country":    "Unknown",
            "is_tor":     False,
            "is_vpn":     False,
            "reputation": "unknown",
        }
