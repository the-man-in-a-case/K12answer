# 果绒儿童测评答题系统 🌼

面向 3–12 岁孩子家长的「兴趣测评 → AI 报告 → 公众号转化」漏斗系统。
表面是趣味问答 + 个性化成长报告；内核是在专业可信的测评体验中，自然引导家长认识
「孩子适合通过 Scratch 编程学习成长」，沉淀到公众号私域并完成课程转化。

> 设计主线：**可爱 → 专业可信 → 引导认知 → 沉淀私域(公众号) → 转化**。

---

## 目录结构

```
guorong-quiz/
├── backend/              # FastAPI + SQLAlchemy + SQLite(WAL)
│   ├── app/
│   │   ├── main.py          # 入口、建表、初始化管理员
│   │   ├── core/            # 配置、数据库、安全(JWT/报告token)
│   │   ├── models/          # SQLAlchemy 模型
│   │   ├── schemas/         # Pydantic 模型
│   │   ├── api/             # quiz / result / admin / wechat 路由
│   │   ├── services/        # 评分、火山大模型、报告生成、知识库BM25、公众号
│   │   └── data/            # SQLite 文件
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend-quiz/        # C 端孩子答题前端（可爱，Vue3+Vite+TS）
├── frontend-admin/       # B 端管理后台（Element Plus）
├── assets/characters/    # 16 张果绒 IP 图（按 README 命名放入）
├── nginx/                # Nginx 反代配置
├── deploy/               # 部署脚本、systemd、导入模板
└── docker-compose.yml
```

---

## 技术栈

| 层 | 选型 | 说明 |
|---|---|---|
| 后端 | Python + FastAPI | 轻量异步，自带 OpenAPI 文档 |
| 数据库 | SQLite + WAL | 单机零运维，SQLAlchemy ORM 便于日后迁 PostgreSQL |
| 前端 | Vue3 + Vite + TS | 构建为静态文件，CSS + ECharts 动效 |
| 大模型 | 火山方舟(豆包) OpenAI 兼容 | **仅后端调用**，环境变量配置 |
| 公众号 | 微信公众平台服务器配置 | 校验 + 消息事件 + 答题码领取 |

针对阿里云 2C2G：uvicorn 单 worker、报告生成走 `BackgroundTasks`、知识库用 BM25
（不上向量库）、SQLite WAL。

---

## 本地开发

### 1. 后端

```bash
cd backend
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # 按需填入 ARK / 公众号 / 密钥
uvicorn app.main:app --reload --port 8000
```

- 启动时自动建表，并按 `.env` 的 `ADMIN_USERNAME/ADMIN_PASSWORD` 创建初始管理员。
- API 文档：http://localhost:8000/api/docs
- **未配置火山 ARK 时**，报告生成会走「兜底报告」，整个流程仍可跑通（便于先联调）。

### 2. C 端答题前端

```bash
cd frontend-quiz
npm install && npm run dev     # http://localhost:5173 （已代理 /api 到 8000）
```

### 3. B 端管理后台

```bash
cd frontend-admin
npm install && npm run dev     # http://localhost:5174
```

用 `.env` 里的管理员账号登录。

---

## 核心流程

```
家长打开 C 端 → 填昵称/年龄/性别 → 答题(四种题型) → 提交
   → 后端评分 + 后台异步调用火山大模型生成报告
   → 结果引导页展示「公众号二维码 + 答题码 GR-XXXXX」
   → 家长关注公众号，把答题码发给果绒
   → 后端校验并绑定 openid，回复带 token 的报告 H5 链接
   → 家长打开 H5 看到雷达图 + 能力分析 + Scratch 建议 + 转化 CTA
```

### 四种题型

| type | 渲染 | 结果来源 |
|---|---|---|
| `text_choice` | 大圆角选项卡片 | 选中的 option key → 后端按 `dimension_scores` 评分 |
| `image_choice` | 图片选项 | 同上 |
| `html_animation` | `<iframe sandbox>` 内联 HTML | iframe `postMessage` 回传维度分 |
| `html_embed` | `<iframe sandbox>` 外部整套 HTML | 同上 postMessage 协议 |

**postMessage 协议**（HTML 题在答完后回传给父页面）：

```js
window.parent.postMessage({
  type: 'GR_QUIZ_ANSWER',
  questionId: '...',
  payload: { /* 选择/拖拽/绘制等结构化结果 */ },
  dimensionScores: { 逻辑: 3, 创造: 5 }
}, '*')
```

---

## 报告生成（系统的灵魂）

`backend/app/services/report.py`：

1. 取套卷主题、孩子信息、各维度得分与作答；
2. 用 BM25 从知识库按主题召回学习路径/兴趣培养片段（RAG）；
3. 拼装 prompt，调用火山豆包，要求返回严格 JSON（schema 见下）；
4. 校正补全后写回 `answer_session.report`，状态置 `report_ready`。

报告 JSON 结构：`summary / dimensions[] / radar / fit_for_scratch / illustrations[] / next_step`。
系统提示词（果绒成长测评师）已内置在 service 中：温暖、基于得分、参考知识库、自然引导 Scratch、严格 JSON。

---

## 火山方舟配置

在 `backend/.env`：

```
ARK_API_KEY=你的key
ARK_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
ARK_MODEL=ep-xxxxxxxx     # 推理接入点ID或模型名
```

通过 `openai` SDK 的 OpenAI 兼容方式调用（`response_format=json_object`）。
Key **只在后端**使用，不下发前端。

---

## 微信公众号配置

1. 公众平台 → 设置与开发 → 基本配置 → 服务器配置：
   - URL：`https://你的域名/api/wechat`
   - Token：与 `.env` 的 `WECHAT_TOKEN` 一致
   - 消息加解密：明文/兼容模式（当前实现）
2. `.env` 填 `WECHAT_TOKEN / WECHAT_APPID / WECHAT_SECRET`。
3. 行为：
   - GET 校验 signature/timestamp/nonce/echostr；
   - 关注事件回复欢迎语；
   - 用户发 `GR-XXXXX` → 校验会话、绑定 openid、回复报告 H5 链接；
   - 二维码图片：把图片放到 `/assets/`，在 `.env` 设 `WECHAT_QRCODE_URL`。

---

## 批量导入题库

- **JSON**：管理后台「题库管理 → 批量导入 JSON」，或 `POST /api/admin/quiz-sets/import`，
  格式见 [`deploy/import_template.json`](deploy/import_template.json)（含四种题型各一例）。
- **Excel**：`POST /api/admin/quiz-sets/import-excel?title=...&theme=...`，
  列为 `order,type,title,content_json,options_json,correct_answer,dimension_tags_json`；
  运行 `python deploy/generate_excel_template.py` 生成 `deploy/import_template.xlsx` 示例。

---

## 部署（阿里云 2C2G / Ubuntu）

### 方式 A：systemd + Nginx（推荐，最省内存）

```bash
# clone 后
sudo bash deploy/setup.sh
```

脚本会：装依赖 → 建 venv → 装 Python 依赖 → 建库 → 构建两个前端 →
部署静态文件到 `/var/www/guorong/{quiz,admin,assets}` → 配 systemd 后端 → 配 Nginx。

之后：
- 编辑 `/var/www/guorong/backend/.env` 填真实密钥，`systemctl restart guorong-backend`；
- HTTPS：`sudo certbot --nginx -d 你的域名`。

访问：C 端 `http://IP/`，管理端 `http://IP/admin`。

### 方式 B：docker-compose

```bash
cd frontend-quiz && npm install && npm run build && cd ..
cd frontend-admin && npm install && npm run build && cd ..
docker compose up -d --build
```

### 数据备份

`deploy/backup_db.sh` 用 `sqlite3 .backup` 在线备份，建议 crontab 每日执行。

---

## 安全与儿童合规

- 所有上传/嵌入 HTML 在 `iframe sandbox="allow-scripts"` 渲染，禁顶层导航，防 XSS。
- admin 路由强制 JWT；C 端答题接口内存限流防刷。
- 报告 H5 用 HMAC 签名的 token 访问，无需登录但不可枚举。
- 儿童数据最小化：仅存昵称/年龄/性别，不收集真实姓名、住址等。
- 全站 HTTPS（certbot）；密钥全部走环境变量，不入库不入前端。

---

## API 速览

| 端 | 方法 路径 | 说明 |
|---|---|---|
| C | `GET /api/quiz/published` | 已发布套卷列表（脱敏） |
| C | `GET /api/quiz/{id}` | 套卷 + 题目（不含正确答案） |
| C | `POST /api/session/start` | 开始答题，返回答题码 |
| C | `POST /api/session/{id}/submit` | 提交作答，触发后台报告生成 |
| C | `GET /api/session/{id}/status` | 轮询报告状态 |
| C | `GET /api/session/{id}/guide` | 结果引导页（二维码+码+文案） |
| C | `GET /api/session/report/{token}` | 凭 token 看报告（公众号 H5） |
| 微信 | `GET/POST /api/wechat` | 公众号校验与消息 |
| B | `POST /api/admin/login` | 登录拿 JWT |
| B | `... /api/admin/quiz-sets` | 套卷/题目 CRUD、导入 |
| B | `... /api/admin/knowledge` | 知识库 CRUD/上传 |
| B | `GET /api/admin/sessions` | 答题列表/详情 |
| B | `GET /api/admin/dashboard` | 统计看板 |
```
