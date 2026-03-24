from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.models.database import init_db
from app.api import machines, pipelines, tests, alerts


def create_app():
    """创建FastAPI应用"""
    app = FastAPI(
        title=settings.app_name,
        description="监控平台API - 机器监控、流水线监控、测试结果展示",
        version="1.0.0"
    )

    # 配置CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 生产环境应限制具体域名
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 注册路由
    app.include_router(machines.router, prefix="/api")
    app.include_router(pipelines.router, prefix="/api")
    app.include_router(tests.router, prefix="/api")
    app.include_router(alerts.router, prefix="/api")

    return app


app = create_app()


@app.on_event("startup")
async def startup_event():
    """应用启动时初始化"""
    # 初始化数据库
    init_db()
    print("数据库初始化完成")

    # 生成模拟数据(可选)
    from app.services.mock_data import MockDataService
    MockDataService.init_mock_data()


@app.get("/")
def root():
    """根路径"""
    return {
        "name": settings.app_name,
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    """健康检查"""
    return {"status": "healthy"}