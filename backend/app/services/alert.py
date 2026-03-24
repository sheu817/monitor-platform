import asyncio
import aiohttp
from typing import Optional
from datetime import datetime

from app.config import settings
from app.models.database import SessionLocal
from app.models.models import Alert, AlertRule, Machine, Pipeline


class AlertService:
    """告警服务"""

    @staticmethod
    async def send_webhook(url: str, data: dict) -> bool:
        """发送Webhook通知"""
        if not url:
            return False
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=data, timeout=10) as resp:
                    return resp.status == 200
        except Exception as e:
            print(f"Webhook发送失败: {e}")
            return False

    @staticmethod
    async def send_dingtalk(url: str, title: str, content: str) -> bool:
        """发送钉钉通知"""
        if not url:
            return False
        data = {
            "msgtype": "markdown",
            "markdown": {
                "title": title,
                "text": f"### {title}\n\n{content}"
            }
        }
        return await AlertService.send_webhook(url, data)

    @staticmethod
    async def send_wecom(url: str, title: str, content: str) -> bool:
        """发送企业微信通知"""
        if not url:
            return False
        data = {
            "msgtype": "markdown",
            "markdown": {
                "content": f"### {title}\n\n{content}"
            }
        }
        return await AlertService.send_webhook(url, data)

    @staticmethod
    async def send_feishu(url: str, title: str, content: str) -> bool:
        """发送飞书通知"""
        if not url:
            return False
        data = {
            "msg_type": "interactive",
            "card": {
                "header": {
                    "title": {"tag": "plain_text", "content": title},
                    "template": "red"
                },
                "elements": [
                    {"tag": "markdown", "content": content}
                ]
            }
        }
        return await AlertService.send_webhook(url, data)

    @staticmethod
    def create_alert(
        alert_type: str,
        level: str,
        title: str,
        message: str,
        source: str = ""
    ) -> Alert:
        """创建告警记录"""
        db = SessionLocal()
        try:
            alert = Alert(
                type=alert_type,
                level=level,
                title=title,
                message=message,
                source=source
            )
            db.add(alert)
            db.commit()
            db.refresh(alert)
            return alert
        finally:
            db.close()

    @staticmethod
    async def check_machine_alerts(machine: Machine) -> None:
        """检查机器告警"""
        db = SessionLocal()
        try:
            rules = db.query(AlertRule).filter(
                AlertRule.enabled == True,
                AlertRule.type.in_(["machine_cpu", "machine_memory", "machine_disk"])
            ).all()

            for rule in rules:
                should_alert = False
                message = ""

                if rule.type == "machine_cpu" and machine.cpu_usage >= rule.threshold:
                    should_alert = True
                    message = f"CPU使用率 {machine.cpu_usage:.1f}% 超过阈值 {rule.threshold}%"

                elif rule.type == "machine_memory" and machine.memory_usage >= rule.threshold:
                    should_alert = True
                    message = f"内存使用率 {machine.memory_usage:.1f}% 超过阈值 {rule.threshold}%"

                elif rule.type == "machine_disk" and machine.disk_usage >= rule.threshold:
                    should_alert = True
                    message = f"磁盘使用率 {machine.disk_usage:.1f}% 超过阈值 {rule.threshold}%"

                if should_alert:
                    # 创建告警
                    alert = AlertService.create_alert(
                        alert_type="machine",
                        level="warning" if rule.threshold < 90 else "critical",
                        title=f"机器告警: {machine.name}",
                        message=message,
                        source=machine.name
                    )

                    # 发送通知
                    if rule.notify_webhook and settings.alert_webhook_url:
                        await AlertService.send_dingtalk(
                            settings.alert_webhook_url,
                            f"机器告警: {machine.name}",
                            message
                        )
        finally:
            db.close()

    @staticmethod
    async def check_pipeline_alert(pipeline: Pipeline) -> None:
        """检查流水线告警"""
        if pipeline.status == "failed":
            # 创建告警
            AlertService.create_alert(
                alert_type="pipeline",
                level="critical",
                title=f"流水线失败: {pipeline.name}",
                message=f"分支: {pipeline.branch}, 触发者: {pipeline.trigger_user}",
                source=pipeline.name
            )

            # 发送通知
            if settings.alert_webhook_url:
                await AlertService.send_dingtalk(
                    settings.alert_webhook_url,
                    f"流水线失败: {pipeline.name}",
                    f"分支: {pipeline.branch}\n触发者: {pipeline.trigger_user}\n时间: {pipeline.finished_at}"
                )