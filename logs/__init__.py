"""
AI Judge System — Logging Configuration
"""
import logging
import os
from logging.handlers import RotatingFileHandler

def setup_logging(log_level: str = "INFO", log_dir: str = "logs") -> None:
    """Tizim logging sozlamalarini ishga tushirish"""
    os.makedirs(log_dir, exist_ok=True)

    fmt = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    root = logging.getLogger()
    root.setLevel(getattr(logging, log_level.upper(), logging.INFO))

    # Konsol
    ch = logging.StreamHandler()
    ch.setFormatter(fmt)
    root.addHandler(ch)

    # Fayl (rotating)
    fh = RotatingFileHandler(
        os.path.join(log_dir, "system_logs", "system.log"),
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=30,
        encoding="utf-8",
    )
    fh.setFormatter(fmt)
    root.addHandler(fh)

    # Dalillar log
    ev_logger = logging.getLogger("evidence")
    ev_fh = RotatingFileHandler(
        os.path.join(log_dir, "evidence_logs", "evidence.log"),
        maxBytes=10 * 1024 * 1024,
        backupCount=30,
        encoding="utf-8",
    )
    ev_fh.setFormatter(fmt)
    ev_logger.addHandler(ev_fh)

    # Chat log
    chat_logger = logging.getLogger("chat")
    chat_fh = RotatingFileHandler(
        os.path.join(log_dir, "chat_logs", "chat.log"),
        maxBytes=5 * 1024 * 1024,
        backupCount=10,
        encoding="utf-8",
    )
    chat_fh.setFormatter(fmt)
    chat_logger.addHandler(chat_fh)
