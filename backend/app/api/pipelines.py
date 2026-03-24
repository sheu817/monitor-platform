from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import datetime

from app.models.database import get_db
from app.models.models import Pipeline
from app.api.schemas import PipelineCreate, PipelineResponse

router = APIRouter(prefix="/pipelines", tags=["pipelines"])


@router.get("/", response_model=List[PipelineResponse])
def get_pipelines(
    status: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """获取流水线列表"""
    query = db.query(Pipeline)
    if status:
        query = query.filter(Pipeline.status == status)
    return query.order_by(desc(Pipeline.created_at)).limit(limit).all()


@router.get("/{pipeline_id}", response_model=PipelineResponse)
def get_pipeline(pipeline_id: int, db: Session = Depends(get_db)):
    """获取单个流水线详情"""
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    return pipeline


@router.post("/", response_model=PipelineResponse)
def create_pipeline(pipeline: PipelineCreate, db: Session = Depends(get_db)):
    """创建流水线"""
    db_pipeline = Pipeline(**pipeline.dict(), status="pending")
    db.add(db_pipeline)
    db.commit()
    db.refresh(db_pipeline)
    return db_pipeline


@router.put("/{pipeline_id}/status")
def update_pipeline_status(
    pipeline_id: int,
    status: str,
    duration: int = 0,
    db: Session = Depends(get_db)
):
    """更新流水线状态"""
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")

    pipeline.status = status
    pipeline.duration = duration
    if status in ["success", "failed", "cancelled"]:
        pipeline.finished_at = datetime.utcnow()
    db.commit()
    return {"message": "Status updated"}


@router.delete("/{pipeline_id}")
def delete_pipeline(pipeline_id: int, db: Session = Depends(get_db)):
    """删除流水线"""
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    db.delete(pipeline)
    db.commit()
    return {"message": "Pipeline deleted"}


@router.get("/stats/summary")
def get_pipeline_stats(db: Session = Depends(get_db)):
    """获取流水线统计"""
    total = db.query(Pipeline).count()
    success = db.query(Pipeline).filter(Pipeline.status == "success").count()
    failed = db.query(Pipeline).filter(Pipeline.status == "failed").count()
    running = db.query(Pipeline).filter(Pipeline.status == "running").count()

    return {
        "total": total,
        "success": success,
        "failed": failed,
        "running": running,
        "success_rate": round(success / total * 100, 2) if total > 0 else 0
    }