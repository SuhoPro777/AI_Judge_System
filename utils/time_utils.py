"""AI Judge System — Time Utils"""
import time
from datetime import datetime, timezone
from typing import Optional

def now() -> float:
    return time.time()

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def ts_to_str(ts: float, fmt: str = "%d.%m.%Y %H:%M:%S") -> str:
    return datetime.fromtimestamp(ts).strftime(fmt)

def str_to_ts(s: str, fmt: str = "%d.%m.%Y %H:%M:%S") -> float:
    return datetime.strptime(s, fmt).timestamp()

def time_ago(ts: float) -> str:
    diff = time.time() - ts
    if diff < 60:     return f"{int(diff)} soniya oldin"
    if diff < 3600:   return f"{int(diff/60)} daqiqa oldin"
    if diff < 86400:  return f"{int(diff/3600)} soat oldin"
    return f"{int(diff/86400)} kun oldin"

def duration_str(seconds: float) -> str:
    if seconds < 60:   return f"{seconds:.1f}s"
    if seconds < 3600: return f"{int(seconds//60)}m {int(seconds%60)}s"
    return f"{int(seconds//3600)}h {int((seconds%3600)//60)}m"
