# 测试文档索引

## 目录结构

```
docs/test/
├── 00_index.md          # 本文件 - 测试文档索引
├── 01_unit_tests.md     # 单元测试用例
├── 02_business_tests.md # 业务测试用例
└── 03_test_execution.md # 测试执行指南
```

---

## 文档概览

### 01_unit_tests.md - 单元测试用例

包含 API 功能性测试，覆盖所有接口：

| 模块 | 测试用例数 | 覆盖功能 |
|------|-----------|----------|
| 认证 (Auth) | 10 | 注册、登录、获取用户、Token 验证 |
| 孩子管理 (Children) | 11 | CRUD、列表、权限验证 |
| 任务模板 (Templates) | 10 | CRUD、权限验证 |
| 每日任务 (Tasks) | 14 | 获取、加载、记录、筛选 |
| 统计 (Statistics) | 7 | 当日、周、历史统计 |
| 限流 (Rate Limit) | 2 | 注册/登录限流 |
| 边界值 (Boundary) | 4 | 长度边界、分值边界 |

**优先级说明：**
- P0：核心功能，必须通过
- P1：重要功能，建议通过
- P2：边界情况，视情况通过

---

### 02_business_tests.md - 业务测试用例

包含端到端业务流程测试：

| 场景 | 场景描述 |
|------|----------|
| BT-FLOW-001 | 完整任务管理流程（注册→登录→创建孩子→模板→任务→统计） |
| BT-OPT-001 | 可选任务添加与完成 |
| BT-WEEK-001 | 多天任务统计累计 |
| BT-MULTI-001 | 多孩子数据隔离 |
| BT-CASCADE-001 | 删除孩子级联删除 |
| BT-SNAP-001 | 模板快照隔离 |
| BT-HIST-001 | 历史统计累积 |
| BT-STATUS-001 | 任务状态对统计的影响 |
| BT-AUTH-001 | Token 过期处理 |
| BT-CONC-001 | 并发加载任务冲突 |
| BT-UPD-001 | 任务记录更新 |
| BT-LIST-001 | 孩子列表显示今日进度 |
| BT-WEEK-002 | 周统计空日期处理 |
| BT-SCORE-001 | 奖励分和扣分统计 |
| BT-AUTH-002 | 用户数据隔离 |

---

### 03_test_execution.md - 测试执行指南

包含：

1. **测试环境准备**
   - 依赖安装
   - 环境配置
   - 服务器启动

2. **API 测试命令**
   - 使用 curl 进行手动测试
   - 各模块测试命令示例

3. **自动化测试**
   - httpx + pytest 示例代码
   - fixture 使用方法

4. **业务测试检查清单**
   - 核心流程验证点
   - 多孩子隔离验证

5. **性能测试要点**
   - 并发测试方法
   - 响应时间基准

---

## 快速开始

### 1. 运行单个 API 测试

```bash
# 启动服务器
uvicorn app.main:app --reload --port 8000

# 测试注册
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username": "test", "password": "test123"}'
```

### 2. 运行完整业务流程

参考 `03_test_execution.md` 中的 BT-FLOW-001 测试流程。

### 3. 运行自动化测试

```bash
cd src/backend
pytest tests/ -v
```

---

## 测试覆盖率目标

| 模块 | 目标覆盖率 |
|------|-----------|
| API Routes | 90%+ |
| Services | 80%+ |
| Models | 70%+ |

---

## 问题排查

| 问题 | 可能原因 | 解决方案 |
|------|----------|----------|
| 导入错误 | 依赖未安装 | `pip install -r requirements.txt` |
| 数据库错误 | SQLite 权限问题 | 检查 data 目录权限 |
| Token 无效 | JWT_SECRET 未设置 | 检查 .env 配置 |
| CORS 错误 | 端口不在白名单 | 修改 CORS_ORIGINS |
