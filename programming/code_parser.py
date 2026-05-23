"""
AI Judge System — Code Parser & Vulnerability Analysis
Zararli kodni aniqlash va tahlil qilish
"""

import re
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class VulnType(Enum):
    SQL_INJECTION    = "sql_injection"
    XSS              = "xss"
    BUFFER_OVERFLOW  = "buffer_overflow"
    HARDCODED_SECRET = "hardcoded_secret"
    BACKDOOR         = "backdoor"
    KEYLOGGER        = "keylogger"
    DATA_EXFIL       = "data_exfiltration"
    CRYPTO_MINER     = "crypto_miner"
    RANSOMWARE_LOGIC = "ransomware_logic"
    UNKNOWN          = "unknown"


@dataclass
class CodeVulnerability:
    vuln_type:   VulnType
    severity:    str             # critical | high | medium | low
    line_num:    Optional[int]
    code_snippet: str
    description: str
    confidence:  float


@dataclass
class CodeAnalysisResult:
    language:        str
    total_lines:     int
    vulnerabilities: List[CodeVulnerability]
    malicious:       bool
    risk_score:      float
    summary:         str
    duration_ms:     float

    def to_dict(self) -> dict:
        return {
            "language":    self.language,
            "lines":       self.total_lines,
            "malicious":   self.malicious,
            "risk_score":  round(self.risk_score, 3),
            "vuln_count":  len(self.vulnerabilities),
            "summary":     self.summary,
        }


class CodeParser:
    """Dasturlash tili va kod tuzilmasini tahlil qilish"""

    LANG_SIGNATURES = {
        "python":     [r"def\s+\w+", r"import\s+\w+", r"print\("],
        "javascript": [r"function\s+\w+", r"const\s+\w+", r"console\.log"],
        "java":       [r"public\s+class", r"System\.out", r"void\s+main"],
        "php":        [r"<\?php", r"\$\w+\s*=", r"echo\s+"],
        "bash":       [r"#!/bin/bash", r"echo\s+", r"grep\s+"],
        "sql":        [r"SELECT\s+", r"INSERT\s+INTO", r"DROP\s+TABLE"],
        "csharp":     [r"using\s+System", r"Console\.Write", r"namespace\s+"],
    }

    def detect_language(self, code: str) -> str:
        for lang, patterns in self.LANG_SIGNATURES.items():
            if sum(1 for p in patterns if re.search(p, code, re.IGNORECASE)) >= 2:
                return lang
        return "unknown"

    def count_lines(self, code: str) -> int:
        return len([l for l in code.split("\n") if l.strip()])

    def extract_functions(self, code: str, language: str) -> List[str]:
        if language == "python":
            return re.findall(r'def\s+(\w+)\s*\(', code)
        if language == "javascript":
            return re.findall(r'function\s+(\w+)\s*\(', code)
        return []


class VulnerabilityAnalyzer:
    """Kod zaifliklarini aniqlash"""

    PATTERNS: Dict[VulnType, List] = {
        VulnType.SQL_INJECTION: [
            (r"f['\"].*SELECT.*{", "F-string SQL — SQL injection xavfi", "critical"),
            (r"query\s*=\s*['\"].*\+", "String concatenation SQL — xavfli", "high"),
        ],
        VulnType.HARDCODED_SECRET: [
            (r"password\s*=\s*['\"][^'\"]{4,}", "Hardcoded parol", "critical"),
            (r"api_key\s*=\s*['\"][^'\"]{8,}", "Hardcoded API kalit", "critical"),
            (r"secret\s*=\s*['\"][^'\"]{4,}", "Hardcoded secret", "high"),
        ],
        VulnType.BACKDOOR: [
            (r"eval\s*\(\s*base64_decode", "Base64 eval backdoor", "critical"),
            (r"exec\s*\(\s*\$_", "Shell exec backdoor (PHP)", "critical"),
            (r"os\.system\s*\(.*input\b", "OS system injection", "high"),
        ],
        VulnType.DATA_EXFIL: [
            (r"requests\.post.*password|requests\.post.*secret", "Ma'lumot yuborish", "high"),
            (r"socket\.send|socket\.connect", "Tarmoq ulanish", "medium"),
        ],
        VulnType.CRYPTO_MINER: [
            (r"stratum\+tcp|mining_pool|xmrig|monero", "Kripto miner belgisi", "critical"),
            (r"hashrate|nonce|difficulty.*block", "Miner algoritm belgisi", "high"),
        ],
    }

    def __init__(self):
        self._parser = CodeParser()

    async def analyze(self, code: str, filename: str = "") -> CodeAnalysisResult:
        start    = time.time()
        language = self._parser.detect_language(code)
        lines    = self._parser.count_lines(code)
        vulns    = []

        for vuln_type, patterns in self.PATTERNS.items():
            for pattern, desc, severity in patterns:
                for m in re.finditer(pattern, code, re.IGNORECASE | re.MULTILINE):
                    line_num = code[:m.start()].count("\n") + 1
                    vulns.append(CodeVulnerability(
                        vuln_type    = vuln_type,
                        severity     = severity,
                        line_num     = line_num,
                        code_snippet = code[max(0,m.start()-20):m.end()+20].strip()[:100],
                        description  = desc,
                        confidence   = 0.85,
                    ))

        critical = [v for v in vulns if v.severity == "critical"]
        malicious = len(critical) > 0
        risk = min(1.0, len(vulns) * 0.1 + len(critical) * 0.3)

        summary = (
            f"{language} kodi — {lines} qator. "
            f"{len(vulns)} zaiflik ({len(critical)} kritik). "
            f"{'⚠ Zararli kod belgilari aniqlandi' if malicious else 'Kritik muammo topilmadi'}."
        )

        return CodeAnalysisResult(
            language        = language,
            total_lines     = lines,
            vulnerabilities = vulns,
            malicious       = malicious,
            risk_score      = round(risk, 3),
            summary         = summary,
            duration_ms     = (time.time() - start) * 1000,
        )
