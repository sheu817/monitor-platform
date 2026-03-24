# 监控平台 (Monitor Platform)

一个全栈监控平台，用于监控机器健康状态、流水线运行状态和测试结果。

## 功能特性

- **机器监控**: 实时监控CPU、内存、磁盘、网络等指标
- **流水线监控**: 追踪构建状态、成功率、耗时等
- **测试结果展示**: 测试通过率、失败用例详情、趋势分析
- **告警系统**: 支持Web页面提醒和IM机器人通知

## 技术栈

### 前端
- Vue 3 + TypeScript
- Vite
- Element Plus
- ECharts
- Pinia
- Vue Router

### 后端
- Python FastAPI
- SQLAlchemy
- SQLite
- APScheduler

## 项目结构

```
monitor-platform/
├── frontend/           # 前端项目
│   ├── src/
│   │   ├── views/     # 页面组件
│   │   ├── components/# 通用组件
│   │   ├── api/       # API请求
│   │   ├── stores/    # Pinia状态管理
│   │   └── router/    # 路由配置
│   └── package.json
│
├── backend/            # 后端项目
│   ├── app/
│   │   ├── api/       # API路由
│   │   ├── models/    # 数据模型
│   │   ├── services/  # 业务逻辑
│   │   └── tasks/     # 定时任务
│   ├── main.py
│   └── requirements.txt
│
└── README.md
```

## 快速开始

### 后端启动

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 启动服务
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 访问

- 前端: http://localhost:5173
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

## API 接口

### 机器监控
- `GET /api/machines/` - 获取机器列表
- `GET /api/machines/{id}` - 获取机器详情
- `GET /api/machines/{id}/metrics` - 获取历史指标
- `POST /api/machines/` - 添加机器

### 流水线监控
- `GET /api/pipelines/` - 获取流水线列表
- `GET /api/pipelines/stats/summary` - 获取统计

### 测试结果
- `GET /api/tests/` - 获取测试结果列表
- `GET /api/tests/stats/summary` - 获取统计

### 告警
- `GET /api/alerts/` - 获取告警列表
- `PUT /api/alerts/{id}/read` - 标记已读
- `PUT /api/alerts/{id}/resolve` - 解决告警
- `GET /api/alerts/stats` - 获取统计

## 告警配置

在 `.env` 文件中配置IM机器人Webhook：

```
ALERT_WEBHOOK_URL=https://oapi.dingtalk.com/robot/send?access_token=xxx
```

支持钉钉、企业微信、飞书等Webhook通知。

## License

MIT