from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import datetime

from app.models.database import get_db
from app.models.models import Alert, AlertRule
from app.api.schemas import AlertCreate, AlertResponse, AlertRuleCreate, AlertRuleResponse, StatsResponse
from app.models.models import Machine, Pipeline, TestResult

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("/", response_model=List[AlertResponse])
def get_alerts(
    is_read: Optional[bool] = None,
    level: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """获取告警列表"""
    query = db.query(Alert)
    if is_read is not None:
        query = query.filter(Alert.is_read == is_read)
    if level:
        query = query.filter(Alert.level == level)
    return query.order_by(desc(Alert.created_at)).limit(limit).all()


@router.post("/", response_model=AlertResponse)
def create_alert(alert: AlertCreate, db: Session = Depends(get_db)):
    """创建告警"""
    db_alert = Alert(**alert.dict())
    db.add(db_alert)
    db.commit()
    db.refresh(db_alert)
    return db_alert


@router.put("/{alert_id}/read")
def mark_alert_read(alert_id: int, db: Session = Depends(get_db)):
    """标记告警已读"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert.is_read = True
    db.commit()
    return {"message": "Alert marked as read"}


@router.put("/{alert_id}/resolve")
def resolve_alert(alert_id: int, db: Session = Depends(get_db)):
    """解决告警"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert.is_resolved = True
    alert.resolved_at = datetime.utcnow()
    db.commit()
    return {"message": "Alert resolved"}


@router.put("/read-all")
def mark_all_read(db: Session = Depends(get_db)):
    """标记所有告警已读"""
    db.query(Alert).filter(Alert.is_read == False).update({"is_read": True})
    db.commit()
    return {"message": "All alerts marked as read"}


# ===== 告警规则 =====
@router.get("/rules", response_model=List[AlertRuleResponse])
def get_alert_rules(db: Session = Depends(get_db)):
    """获取告警规则"""
    return db.query(AlertRule).all()


@router.post("/rules", response_model=AlertRuleResponse)
def create_alert_rule(rule: AlertRuleCreate, db: Session = Depends(get_db)):
    """创建告警规则"""
    db_rule = AlertRule(**rule.dict())
    db.add(db_rule)
    db.commit()
    db.refresh(db_rule)
    return db_rule


@router.put("/rules/{rule_id}")
def update_alert_rule(rule_id: int, enabled: bool, db: Session = Depends(get_db)):
    """更新告警规则状态"""
    rule = db.query(AlertRule).filter(AlertRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    rule.enabled = enabled
    db.commit()
    return {"message": "Rule updated"}


@router.delete("/rules/{rule_id}")
def delete_alert_rule(rule_id: int, db: Session = Depends(get_db)):
    """删除告警规则"""
    rule = db.query(AlertRule).filter(AlertRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    db.delete(rule)
    db.commit()
    return {"message": "Rule deleted"}


# ===== 统计信息 =====
@router.get("/stats", response_model=StatsResponse)
def get_stats(db: Session = Depends(get_db)):
    """获取首页统计"""
    total_machines = db.query(Machine).count()
    online_machines = db.query(Machine).filter(Machine.status == "online").count()
    warning_machines = db.query(Machine).filter(Machine.status == "warning").count()

    total_pipelines = db.query(Pipeline).count()
    success_pipelines = db.query(Pipeline).filter(Pipeline.status == "success").count()
    failed_pipelines = db.query(Pipeline).filter(Pipeline.status == "failed").count()

    total_tests = db.query(TestResult).count()
    passed_tests = db.query(TestResult).filter(TestResult.status == "success").count()
    failed_tests = db.query(TestResult).filter(TestResult.status == "failed").count()

    unread_alerts = db.query(Alert).filter(Alert.is_read == False).count()

    return StatsResponse(
        total_machines=total_machines,
        online_machines=online_machines,
        warning_machines=warning_machines,
        total_pipelines=total_pipelines,
        success_pipelines=success_pipelines,
        failed_pipelines=failed_pipelines,
        total_tests=total_tests,
        passed_tests=passed_tests,
        failed_tests=failed_tests,
        unread_alerts=unread_alerts
    )