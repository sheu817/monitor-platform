from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import datetime

from app.models.database import get_db
from app.models.models import TestResult
from app.api.schemas import TestResultCreate, TestResultResponse

router = APIRouter(prefix="/tests", tags=["tests"])


@router.get("/", response_model=List[TestResultResponse])
def get_test_results(
    status: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """获取测试结果列表"""
    query = db.query(TestResult)
    if status:
        query = query.filter(TestResult.status == status)
    return query.order_by(desc(TestResult.created_at)).limit(limit).all()


@router.get("/{test_id}", response_model=TestResultResponse)
def get_test_result(test_id: int, db: Session = Depends(get_db)):
    """获取单个测试结果详情"""
    test = db.query(TestResult).filter(TestResult.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail="Test result not found")
    return test


@router.post("/", response_model=TestResultResponse)
def create_test_result(test: TestResultCreate, db: Session = Depends(get_db)):
    """创建测试结果"""
    db_test = TestResult(**test.dict(), status="pending")
    db.add(db_test)
    db.commit()
    db.refresh(db_test)
    return db_test


@router.put("/{test_id}")
def update_test_result(
    test_id: int,
    total: int,
    passed: int,
    failed: int,
    skipped: int = 0,
    duration: int = 0,
    details: str = "[]",
    db: Session = Depends(get_db)
):
    """更新测试结果"""
    test = db.query(TestResult).filter(TestResult.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail="Test result not found")

    test.total = total
    test.passed = passed
    test.failed = failed
    test.skipped = skipped
    test.duration = duration
    test.details = details
    test.status = "success" if failed == 0 else "failed"
    db.commit()
    return {"message": "Test result updated"}


@router.delete("/{test_id}")
def delete_test_result(test_id: int, db: Session = Depends(get_db)):
    """删除测试结果"""
    test = db.query(TestResult).filter(TestResult.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail="Test result not found")
    db.delete(test)
    db.commit()
    return {"message": "Test result deleted"}


@router.get("/stats/summary")
def get_test_stats(db: Session = Depends(get_db)):
    """获取测试统计"""
    total = db.query(TestResult).count()
    passed = db.query(TestResult).filter(TestResult.status == "success").count()
    failed = db.query(TestResult).filter(TestResult.status == "failed").count()

    # 计算总体通过率
    results = db.query(TestResult).all()
    total_cases = sum(r.total for r in results)
    passed_cases = sum(r.passed for r in results)
    failed_cases = sum(r.failed for r in results)

    return {
        "total_runs": total,
        "passed_runs": passed,
        "failed_runs": failed,
        "total_cases": total_cases,
        "passed_cases": passed_cases,
        "failed_cases": failed_cases,
        "pass_rate": round(passed_cases / total_cases * 100, 2) if total_cases > 0 else 0
    }