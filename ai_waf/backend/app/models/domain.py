from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from .base import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)

class RequestLog(Base):
    __tablename__ = "request_logs"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    ip_address = Column(String, index=True)
    method = Column(String)
    path = Column(String)
    headers = Column(Text)
    body_length = Column(Integer)
    is_malicious = Column(Boolean, default=False)
    attack_type = Column(String, nullable=True) # e.g., SQLi, XSS, DDoS, DoS
    confidence = Column(Float, nullable=True)
    action_taken = Column(String) # ALLOW, MONITOR, BLOCK
    
class IPReputation(Base):
    __tablename__ = "ip_reputation"
    id = Column(Integer, primary_key=True, index=True)
    ip_address = Column(String, unique=True, index=True)
    score = Column(Float, default=100.0) # 100 = safe, 0 = highly malicious
    is_blocked = Column(Boolean, default=False)
    last_attack_time = Column(DateTime(timezone=True), nullable=True)
    total_attacks = Column(Integer, default=0)


class Explanation(Base):
    __tablename__ = "explanations"
    id = Column(Integer, primary_key=True, index=True)
    request_log_id = Column(Integer, ForeignKey("request_logs.id"))
    feature_importance = Column(Text) # JSON string of feature: value
    summary = Column(Text)

class SystemSetting(Base):
    __tablename__ = "system_settings"
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, index=True)
    value = Column(String)
