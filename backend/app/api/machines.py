from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta

from app.models.database import get_db
from app.models.models import Machine, MachineMetric
from app.api.schemas import MachineCreate, MachineResponse, MachineMetricResponse

router = APIRouter(prefix="/machines", tags=["machines"])


@router.get("/", response_model=List[MachineResponse])
def get_machines(db: Session = Depends(get_db)):
    """获取所有机器列表"""
    return db.query(Machine).all()


@router.get("/{machine_id}", response_model=MachineResponse)
def get_machine(machine_id: int, db: Session = Depends(get_db)):
    """获取单个机器详情"""
    machine = db.query(Machine).filter(Machine.id == machine_id).first()
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")
    return machine


@router.post("/", response_model=MachineResponse)
def create_machine(machine: MachineCreate, db: Session = Depends(get_db)):
    """创建机器"""
    db_machine = Machine(**machine.dict(), status="unknown")
    db.add(db_machine)
    db.commit()
    db.refresh(db_machine)
    return db_machine


@router.get("/{machine_id}/metrics", response_model=List[MachineMetricResponse])
def get_machine_metrics(
    machine_id: int,
    hours: int = 24,
    db: Session = Depends(get_db)
):
    """获取机器历史指标"""
    since = datetime.utcnow() - timedelta(hours=hours)
    return db.query(MachineMetric).filter(
        MachineMetric.machine_id == machine_id,
        MachineMetric.recorded_at >= since
    ).order_by(MachineMetric.recorded_at).all()


@router.delete("/{machine_id}")
def delete_machine(machine_id: int, db: Session = Depends(get_db)):
    """删除机器"""
    machine = db.query(Machine).filter(Machine.id == machine_id).first()
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")
    db.delete(machine)
    db.commit()
    return {"message": "Machine deleted"}