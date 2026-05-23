"""
AI Judge System — Database Schema
SQLAlchemy ORM modellari
"""
from datetime import datetime
from typing import Optional
try:
    from sqlalchemy import Column, String, Float, Boolean, Integer, DateTime, Text, JSON
    from sqlalchemy.orm import DeclarativeBase

    class Base(DeclarativeBase):
        pass

    class CaseModel(Base):
        __tablename__ = "cases"
        id          = Column(String(36), primary_key=True)
        title       = Column(String(500), nullable=False)
        description = Column(Text)
        case_type   = Column(String(50), default="general")
        status      = Column(String(50), default="open")
        parties     = Column(JSON, default=list)
        laws        = Column(JSON, default=list)
        created_at  = Column(DateTime, default=datetime.utcnow)
        updated_at  = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    class EvidenceModel(Base):
        __tablename__ = "evidence"
        id            = Column(String(36), primary_key=True)
        case_id       = Column(String(36), nullable=False)
        ev_type       = Column(String(50))
        title         = Column(String(500))
        description   = Column(Text)
        source        = Column(String(200))
        status        = Column(String(50), default="collected")
        confidence    = Column(Float, default=0.7)
        relevance     = Column(Float, default=0.7)
        reliability   = Column(Float, default=0.7)
        file_hash     = Column(String(64))
        chain         = Column(JSON, default=list)
        collected_at  = Column(DateTime, default=datetime.utcnow)

    class VerdictModel(Base):
        __tablename__ = "verdicts"
        id            = Column(String(36), primary_key=True)
        case_id       = Column(String(36), nullable=False)
        verdict_type  = Column(String(50))
        summary       = Column(Text)
        reasoning     = Column(Text)
        confidence    = Column(Float)
        applicable_laws = Column(JSON, default=list)
        recommendations = Column(JSON, default=list)
        created_at    = Column(DateTime, default=datetime.utcnow)

    class UserModel(Base):
        __tablename__ = "users"
        id         = Column(String(36), primary_key=True)
        username   = Column(String(100), unique=True, nullable=False)
        role       = Column(String(50), default="viewer")
        active     = Column(Boolean, default=True)
        created_at = Column(DateTime, default=datetime.utcnow)
        last_login = Column(DateTime)

    print("Schema yuklandi")

except ImportError:
    print("SQLAlchemy o'rnatilmagan - pip install sqlalchemy[asyncio]")
    Base = object
