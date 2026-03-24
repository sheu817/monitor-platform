import random
from datetime import datetime, timedelta
from typing import List

from app.models.database import SessionLocal
from app.models.models import Machine, MachineMetric, Pipeline, TestResult, Alert


class MockDataService:
    """模拟数据生成服务"""

    @staticmethod
    def generate_machine_data(count: int = 5) -> List[int]:
        """生成模拟机器数据，返回机器ID列表"""
        db = SessionLocal()
        machine_ids = []
        try:
            # 检查是否已有数据
            existing = db.query(Machine).count()
            if existing > 0:
                return [m.id for m in db.query(Machine).all()]

            for i in range(count):
                machine = Machine(
                    name=f"server-{i+1:02d}",
                    ip=f"192.168.1.{i+10}",
                    status=random.choice(["online", "online", "online", "warning", "offline"]),
                    cpu_usage=random.uniform(10, 95),
                    memory_usage=random.uniform(20, 90),
                    disk_usage=random.uniform(30, 85),
                    network_in=random.uniform(100, 10000),
                    network_out=random.uniform(50, 5000)
                )
                db.add(machine)
                db.flush()  # 获取ID
                machine_ids.append(machine.id)
            db.commit()
        finally:
            db.close()
        return machine_ids

    @staticmethod
    def generate_machine_metrics(machine_id: int, hours: int = 24) -> List[MachineMetric]:
        """生成机器历史指标"""
        db = SessionLocal()
        metrics = []
        try:
            now = datetime.utcnow()
            for i in range(hours * 6):  # 每10分钟一个点
                metric = MachineMetric(
                    machine_id=machine_id,
                    cpu_usage=random.uniform(20, 80),
                    memory_usage=random.uniform(30, 70),
                    disk_usage=random.uniform(40, 60),
                    network_in=random.uniform(500, 5000),
                    network_out=random.uniform(200, 2000),
                    recorded_at=now - timedelta(minutes=i*10)
                )
                db.add(metric)
                metrics.append(metric)
            db.commit()
        finally:
            db.close()
        return metrics

    @staticmethod
    def generate_pipeline_data(count: int = 20) -> List[Pipeline]:
        """生成模拟流水线数据"""
        db = SessionLocal()
        pipelines = []
        try:
            branches = ["main", "develop", "feature/auth", "bugfix/login", "release/v1.0"]
            users = ["zhangsan", "lisi", "wangwu", "zhaoliu"]
            stages_list = [
                ["checkout", "build", "test", "deploy"],
                ["checkout", "lint", "build", "test", "deploy"],
                ["checkout", "build", "deploy"],
            ]

            for i in range(count):
                status = random.choices(
                    ["success", "failed", "running", "pending", "cancelled"],
                    weights=[50, 20, 10, 10, 10]
                )[0]

                import json
                stages = stages_list[i % len(stages_list)]
                stage_info = []
                for stage in stages:
                    stage_info.append({
                        "name": stage,
                        "status": random.choice(["success", "success", "success", "failed"]) if status != "running" else "running",
                        "duration": random.randint(10, 300)
                    })

                pipeline = Pipeline(
                    name=f"build-{i+1:03d}",
                    status=status,
                    branch=random.choice(branches),
                    trigger_user=random.choice(users),
                    duration=random.randint(60, 1800) if status in ["success", "failed"] else 0,
                    stages=json.dumps(stage_info),
                    created_at=datetime.utcnow() - timedelta(hours=random.randint(0, 168)),
                    finished_at=datetime.utcnow() - timedelta(hours=random.randint(0, 100)) if status in ["success", "failed"] else None
                )
                db.add(pipeline)
                pipelines.append(pipeline)
            db.commit()
        finally:
            db.close()
        return pipelines

    @staticmethod
    def generate_test_data(count: int = 30) -> List[TestResult]:
        """生成模拟测试数据"""
        db = SessionLocal()
        results = []
        try:
            test_names = [
                "单元测试", "集成测试", "E2E测试", "性能测试",
                "API测试", "UI测试", "安全测试", "回归测试"
            ]

            for i in range(count):
                total = random.randint(50, 500)
                failed = random.randint(0, int(total * 0.1))
                passed = total - failed - random.randint(0, 10)

                import json
                cases = []
                for j in range(min(10, failed)):
                    cases.append({
                        "name": f"test_case_{j+1}",
                        "status": "failed",
                        "duration": random.randint(100, 5000),
                        "error": f"AssertionError: expected true but got false"
                    })

                result = TestResult(
                    name=f"{random.choice(test_names)}-{i+1:03d}",
                    total=total,
                    passed=passed,
                    failed=failed,
                    skipped=total - passed - failed,
                    duration=random.randint(30, 600),
                    status="success" if failed == 0 else "failed",
                    details=json.dumps(cases),
                    created_at=datetime.utcnow() - timedelta(hours=random.randint(0, 168))
                )
                db.add(result)
                results.append(result)
            db.commit()
        finally:
            db.close()
        return results

    @staticmethod
    def generate_alert_data(count: int = 15) -> List[Alert]:
        """生成模拟告警数据"""
        db = SessionLocal()
        alerts = []
        try:
            alert_types = [
                ("machine", "CPU使用率过高", "server-01 CPU使用率达到85%"),
                ("machine", "内存不足", "server-02 内存使用率达到92%"),
                ("machine", "磁盘空间不足", "server-03 磁盘使用率达到95%"),
                ("pipeline", "流水线构建失败", "build-001 构建失败，请检查"),
                ("pipeline", "流水线超时", "build-002 执行超过30分钟"),
                ("test", "测试失败", "单元测试-005 有5个用例失败"),
            ]

            for i in range(count):
                alert_type, title, message = alert_types[i % len(alert_types)]
                alert = Alert(
                    type=alert_type,
                    level=random.choice(["critical", "warning", "info"]),
                    title=title,
                    message=message,
                    source=title.split(":")[0] if ":" in title else "",
                    is_read=random.choice([True, False]),
                    is_resolved=random.choice([True, False]),
                    created_at=datetime.utcnow() - timedelta(hours=random.randint(0, 72))
                )
                db.add(alert)
                alerts.append(alert)
            db.commit()
        finally:
            db.close()
        return alerts

    @staticmethod
    def init_mock_data():
        """初始化所有模拟数据"""
        print("正在生成模拟数据...")
        machine_ids = MockDataService.generate_machine_data(8)
        print(f"  - 生成 {len(machine_ids)} 台机器")

        for machine_id in machine_ids:
            MockDataService.generate_machine_metrics(machine_id, 24)
        print("  - 生成机器历史指标")

        pipelines = MockDataService.generate_pipeline_data(25)
        print(f"  - 生成 {len(pipelines)} 条流水线记录")

        tests = MockDataService.generate_test_data(30)
        print(f"  - 生成 {len(tests)} 条测试记录")

        alerts = MockDataService.generate_alert_data(20)
        print(f"  - 生成 {len(alerts)} 条告警记录")

        print("模拟数据生成完成!")