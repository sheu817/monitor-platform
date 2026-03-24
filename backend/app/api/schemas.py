from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


# ===== 机器相关 =====
class MachineBase(BaseModel):
    name: str
    ip: str


class MachineCreate(MachineBase):
    pass


class MachineResponse(MachineBase):
    id: int
    status: str
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    network_in: float
    network_out: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MachineMetricResponse(BaseModel):
    id: int
    machine_id: int
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    network_in: float
    network_out: float
    recorded_at: datetime

    class Config:
        from_attributes = True


# ===== 流水线相关 =====
class PipelineBase(BaseModel):
    name: str
    branch: str = "main"
    trigger_user: str = ""


class PipelineCreate(PipelineBase):
    pass


class PipelineResponse(PipelineBase):
    id: int
    status: str
    duration: int
    stages: str
    created_at: datetime
    updated_at: datetime
    finished_at: Optional[datetime]

    class Config:
        from_attributes = True


# ===== 测试结果相关 =====
class TestResultBase(BaseModel):
    name: str
    pipeline_id: Optional[int] = None


class TestResultCreate(TestResultBase):
    pass


class TestResultResponse(TestResultBase):
    id: int
    total: int
    passed: int
    failed: int
    skipped: int
    duration: int
    status: str
    details: str
    created_at: datetime

    class Config:
        from_attributes = True


# ===== 告警相关 =====
class AlertBase(BaseModel):
    type: str
    level: str = "warning"
    title: str
    message: str = ""
    source: str = ""


class AlertCreate(AlertBase):
    pass


class AlertResponse(AlertBase):
    id: int
    is_read: bool
    is_resolved: bool
    created_at: datetime
    resolved_at: Optional[datetime]

    class Config:
        from_attributes = True


class AlertRuleBase(BaseModel):
    name: str
    type: str
    threshold: float = 80.0
    enabled: bool = True
    notify_webhook: bool = True
    notify_email: bool = False


class AlertRuleCreate(AlertRuleBase):
    pass


class AlertRuleResponse(AlertRuleBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ===== 统计响应 =====
class StatsResponse(BaseModel):
    """首页统计"""
    total_machines: int
    online_machines: int
    warning_machines: int
    total_pipelines: int
    success_pipelines: int
    failed_pipelines: int
    total_tests: int
    passed_tests: int
    failed_tests: int
    unread_alerts: int