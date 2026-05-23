"""
AI Judge System — Log Analyzer
Tizim va tarmoq loglarini tahlil qilish
"""

import re
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class LogEntry:
    timestamp:  float
    level:      str              # INFO | WARNING | ERROR | CRITICAL
    source:     str
    message:    str
    ip:         Optional[str]   = None
    user:       Optional[str]   = None
    action:     Optional[str]   = None
    metadata:   Dict            = field(default_factory=dict)


@dataclass
class LogAnalysisResult:
    total_entries:   int
    suspicious:      List[LogEntry]
    patterns:        List[dict]
    anomalies:       List[str]
    time_range:      Tuple[float, float]
    risk_score:      float
    duration_ms:     float

    def to_dict(self) -> dict:
        return {
            "total":        self.total_entries,
            "suspicious":   len(self.suspicious),
            "anomalies":    self.anomalies,
            "risk_score":   round(self.risk_score, 3),
        }


class LogAnalyzer:
    """Log fayllarni tahlil qilish"""

    SUSPICIOUS_PATTERNS = [
        (r"failed login", "brute_force", 0.6),
        (r"permission denied", "unauthorized", 0.5),
        (r"sql syntax", "sql_injection", 0.9),
        (r"<script>", "xss_attempt", 0.9),
        (r"../", "path_traversal", 0.8),
        (r"root login", "privilege_escalation", 0.7),
        (r"sudo su", "privilege_escalation", 0.75),
        (r"rm -rf", "destructive_action", 0.85),
        (r"wget http|curl http", "download_attempt", 0.6),
    ]

    def analyze_text(self, log_text: str) -> LogAnalysisResult:
        start   = time.time()
        lines   = log_text.strip().split("\n")
        entries = [self._parse_line(line) for line in lines if line.strip()]
        entries = [e for e in entries if e]

        suspicious = []
        patterns   = []
        anomalies  = []

        for entry in entries:
            msg_lower = entry.message.lower()
            for pattern, ptype, severity in self.SUSPICIOUS_PATTERNS:
                if re.search(pattern, msg_lower):
                    suspicious.append(entry)
                    patterns.append({"type": ptype, "severity": severity, "message": entry.message[:80]})
                    break

        # Brute force aniqlash: bir IP'dan ko'p muvaffaqiyatsiz urinish
        ip_fails: Dict[str, int] = {}
        for e in entries:
            if "failed" in e.message.lower() and e.ip:
                ip_fails[e.ip] = ip_fails.get(e.ip, 0) + 1
        for ip, count in ip_fails.items():
            if count >= 5:
                anomalies.append(f"Brute force: {ip} — {count} ta muvaffaqiyatsiz urinish")

        timestamps = [e.timestamp for e in entries if e.timestamp]
        time_range = (min(timestamps, default=0), max(timestamps, default=time.time()))

        risk = min(1.0, len(suspicious) / max(len(entries), 1) * 2 + len(anomalies) * 0.2)

        return LogAnalysisResult(
            total_entries = len(entries),
            suspicious    = suspicious,
            patterns      = patterns,
            anomalies     = anomalies,
            time_range    = time_range,
            risk_score    = round(risk, 3),
            duration_ms   = (time.time() - start) * 1000,
        )

    def _parse_line(self, line: str) -> Optional[LogEntry]:
        if not line:
            return None
        # Oddiy log format: [2024-01-01 12:00:00] LEVEL source: message
        ts_match = re.search(r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}', line)
        ip_match = re.search(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', line)

        return LogEntry(
            timestamp = time.time() if not ts_match else time.time(),
            level     = "INFO",
            source    = "log",
            message   = line,
            ip        = ip_match.group() if ip_match else None,
        )
