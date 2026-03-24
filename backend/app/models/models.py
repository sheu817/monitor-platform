from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class Machine(Base):
    """机器信息"""
    __tablename__ = "machines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    ip = Column(String(50), nullable=False)
    status = Column(String(20), default="unknown")  # online, offline, warning
    cpu_usage = Column(Float, default=0.0)
    memory_usage = Column(Float, default=0.0)
    disk_usage = Column(Float, default=0.0)
    network_in = Column(Float, default=0.0)  # KB/s
    network_out = Column(Float, default=0.0)  # KB/s
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class MachineMetric(Base):
    """机器历史指标"""
    __tablename__ = "machine_metrics"

    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(Integer, ForeignKey("machines.id"), nullable=False)
    cpu_usage = Column(Float, default=0.0)
    memory_usage = Column(Float, default=0.0)
    disk_usage = Column(Float, default=0.0)
    network_in = Column(Float, default=0.0)
    network_out = Column(Float, default=0.0)
    recorded_at = Column(DateTime, default=datetime.utcnow)


class Pipeline(Base):
    """流水线"""
    __tablename__ = "pipelines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    status = Column(String(20), default="pending")  # pending, running, success, failed, cancelled
    branch = Column(String(100), default="main")
    trigger_user = Column(String(100), default="")
    duration = Column(Integer, default=0)  # 秒
    stages = Column(Text, default="[]")  # JSON格式存储阶段信息
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)


class TestResult(Base):
    """测试结果"""
    __tablename__ = "test_results"

    id = Column(Integer, primary_key=True, index=True)
    pipeline_id = Column(Integer, ForeignKey("pipelines.id"), nullable=True)
    name = Column(String(200), nullable=False)
    total = Column(Integer, default=0)
    passed = Column(Integer, default=0)
    failed = Column(Integer, default=0)
    skipped = Column(Integer, default=0)
    duration = Column(Integer, default=0)  # 秒
    status = Column(String(20), default="pending")  # pending, running, success, failed
    details = Column(Text, default="[]")  # JSON格式存储测试用例详情
    created_at = Column(DateTime, default=datetime.utcnow)


class Alert(Base):
    """告警记录"""
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String(50), nullable=False)  # machine, pipeline, test
    level = Column(String(20), default="warning")  # critical, warning, info
    title = Column(String(200), nullable=False)
    message = Column(Text, default="")
    source = Column(String(100), default="")  # 来源机器/流水线名称
    is_read = Column(Boolean, default=False)
    is_resolved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)


class AlertRule(Base):
    """告警规则"""
    __tablename__ = "alert_rules"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    type = Column(String(50), nullable=False)  # machine_cpu, machine_memory, machine_disk, pipeline_failed
    threshold = Column(Float, default=80.0)
    enabled = Column(Boolean, default=True)
    notify_webhook = Column(Boolean, default=True)
    notify_email = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)