# 功能模块文档

> 版本：v0.2.0 | 更新日期：2026-05-21
> 适用系统：AI 内容生成器（短视频脚本 + 小红书图文）

---

## 一、系统架构概览

```
├── 前端 (Next.js 14 + Tailwind CSS)
│   ├── 短视频脚本生成页
│   ├── 小红书图文生成页
│   └── 标签导航 / 配额显示
├── 后端 (FastAPI + Python)
│   ├── 认证与权限
│   ├── 内容生成引擎
│   ├── 支付与订阅
│   ├── 历史记录存储
│   └── 多 AI 提供商适配
└── AI 模型层
    ├── Anthropic Claude
    └── OpenAI GPT (兼容 API)
```

---

## 二、认证与权限模块

### 2.1 功能定位
管理用户身份识别、访问控制和资源配额分配。采用 Token 认证机制，无状态设计，便于横向扩展。

### 2.2 核心功能

| 功能 | 端点 | 说明 |
|------|------|------|
| 用户注册 | `POST /auth/register` | 用户名(2-50字) + 密码(6-100字)，内存存储 |
| 用户登录 | `POST /auth/login` | 返回 32 位 URL-safe Token |
| 获取当前用户 | `GET /auth/me` | 返回用户基本信息 |
| 查询配额 | `GET /auth/quota` | 返回今日已用/总额度/重置时间 |

### 2.3 配额策略

```
免费用户：3 次/天
付费用户：30 次/天

配额维度：
- 脚本生成（消耗 1 次）
- 脚本拆解（消耗 1 次）
- 热点选题（消耗 1 次）
- 小红书图文生成（消耗 1 次）

重置规则：每日 00:00 自动重置
超额响应：HTTP 429 + "今日配额已用完，请升级会员或明日再来"
```

### 2.4 实现文件
- `api/auth.py` — 用户注册、登录、Token 验证、配额管理
- `api/models.py` — UserRegisterRequest, UserResponse, QuotaResponse 等数据模型

---

## 三、内容生成引擎

### 3.1 功能定位
核心业务模块，基于 AI 大模型生成多平台内容。支持两种内容形态：短视频口播脚本和小红书图文笔记。

### 3.2 短视频脚本生成

**输入参数**
```json
{
  "template_type": "pain_reverse",  // pain_reverse | price_anchor | scene | trust
  "product_name": "便携式挂烫机",
  "selling_points": "3秒出蒸汽，巴掌大小，不伤真丝衣物",
  "target_audience": "租房党、出差族、精致宝妈",
  "price": "79",
  "duration": "60s",                // 30s | 60s | 3min
  "tone": "亲切推荐"                // 亲切推荐 | 紧迫促单 | 专业权威 | 轻松随意
}
```

**输出结构**
```json
{
  "product_name": "...",
  "template_type": "pain_reverse",
  "versions": [
    {
      "version": "版本 A",
      "style": "痛点反转型（激进）",
      "content": "完整口播脚本（含语气标注、动作提示、停顿标记）",
      "rating": 78,
      "tips": ["拍摄建议1", "拍摄建议2", "拍摄建议3"],
      "structure": "痛点恐吓 → 场景共鸣 → 产品演示 → 价格锚定 → 限时逼单"
    }
  ]
}
```

**4 种模板风格**

| 模板 | 核心策略 | 适用场景 |
|------|---------|---------|
| 痛点反转型 | 反向恐吓开头，激进促单 | 高转化带货直播 |
| 价格锚定型 | 原价对比，制造捡漏感 | 促销/清仓活动 |
| 场景代入型 | 描绘场景，温和种草 | 品牌种草/养号 |
| 信任背书型 | 数据权威，建立信任 | 高客单价产品 |

**评分引擎**
不依赖 AI，基于规则计算预估完播率（0-100 分）：
- 开头钩子强度（+20 分）
- "你"字句使用（+10 分）
- 紧迫感促单（+15 分）
- 时长控制合理性（+15 分）
- 动作标注（+10 分）
- 具体数字/价格（+10 分）
- 语气变化丰富度（+10 分）
- 明确 CTA（+10 分）

### 3.3 脚本拆解分析

**功能**：用户粘贴任意爆款脚本，AI 反推其结构公式。

**输出**：
- 预估时长与结构类型
- 时间轴拆解（每段作用 + 技巧）
- 可复用模板公式
- 金句提取（3 句 + 替换方式）
- 适用品类推荐
- 改进建议（3 条）

### 3.4 热点选题切入

**功能**：基于当前热点话题，为产品生成 3 个切入角度。

**输出**：
- 切入角度标题
- 为什么能火（逻辑分析）
- 脚本框架（钩子→内容→产品→CTA）
- 预估互动率（高/中/低）

### 3.5 小红书图文生成

**输入参数**
```json
{
  "template_type": "emotional",     // emotional | dry_goods | suspense
  "product_name": "便携式挂烫机",
  "selling_points": "3秒出蒸汽，巴掌大小，不伤真丝衣物",
  "target_audience": "租房党、出差族",
  "price": "79"
}
```

**输出结构**
```json
{
  "product_name": "...",
  "titles": [
    {
      "version": "版本 A",
      "style": "情绪化标题",
      "title": "救命！这个挂烫机我真的会无限回购！",
      "hook_analysis": "用'救命'引发好奇，'无限回购'建立信任"
    }
  ],
  "content": "完整正文（含开头钩子、干货主体、结尾互动）",
  "tags": [
    {"tag": "挂烫机推荐", "category": "核心词", "heat": "高"}
  ],
  "image_suggestions": [
    {
      "image_number": 1,
      "title": "封面图",
      "description": "...",
      "composition": "居中构图，留白充足",
      "color_tone": "暖色调，温馨感",
      "text_layout": "标题大字居中"
    }
  ]
}
```

**3 种标题风格**

| 风格 | 策略 | 示例 |
|------|------|------|
| 情绪化 | 强烈情绪引发共鸣 | "救命！这个真的..." |
| 干货型 | 数字+结果承诺价值 | "3个方法让..." |
| 悬念型 | 反常识留悬念 | "用了3年才知道..." |

### 3.6 实现文件
- `api/ai_service.py` — 所有生成逻辑 + 评分引擎 + Mock 数据
- `api/prompts.py` — 所有 Prompt 模板（脚本/拆解/热点/小红书）
- `api/models.py` — ScriptGenerateRequest, XiaohongshuGenerateRequest 等模型

---

## 四、支付与订阅模块

### 4.1 功能定位
实现商业化闭环，支持用户购买会员升级配额。

### 4.2 订阅计划

| 计划 | 价格 | 时长 | 权益 |
|------|------|------|------|
| 月度会员 | ¥49 | 30 天 | 30 条脚本/天 + 脚本拆解 + 热点推送 |
| 年度会员 | ¥299 | 365 天 | 无限脚本生成 + 全部功能 + 优先支持 |

### 4.3 支付流程

```
1. 前端选择计划 → POST /payments/create
2. 后端创建订单，返回微信支付参数
3. 前端调起微信支付 JSAPI
4. 微信回调 POST /payments/notify
5. 后端验证签名 → 标记订单已支付 → 升级用户订阅
```

### 4.4 Mock 支付（测试用）
- `POST /payments/mock-pay?order_id=xxx`
- 跳过真实微信支付，直接标记订单为已支付
- 自动升级用户为付费会员

### 4.5 实现文件
- `api/payment_service.py` — 订单管理、微信支付参数生成、签名验证
- `api/models.py` — CreatePaymentRequest, PaymentResponse 等模型

---

## 五、历史记录模块

### 5.1 功能定位
自动保存用户生成的内容，支持回顾、收藏和删除。

### 5.2 核心功能

| 功能 | 端点 | 说明 |
|------|------|------|
| 自动保存 | 伴随生成 | 每次生成后自动存入历史 |
| 查询历史 | `GET /history` | 支持按类型筛选（script / xiaohongshu） |
| 查看收藏 | `GET /history/favorites` | 仅返回收藏项 |
| 切换收藏 | `POST /history/favorite` | 切换收藏状态 |
| 删除记录 | `DELETE /history/{id}` | 物理删除 |

### 5.3 数据结构
```json
{
  "id": "adf03e0b1a5957fbed6d7959",
  "content_type": "script",         // script | xiaohongshu
  "title": "便携式挂烫机 - 口播脚本",
  "content_preview": "前100字摘要...",
  "full_content": { /* 完整生成结果 */ },
  "is_favorite": false,
  "created_at": "2026-05-21T10:00:00"
}
```

### 5.4 实现文件
- `api/storage.py` — 内存存储（生产环境建议替换为数据库）
- `api/models.py` — HistoryItem, ToggleFavoriteRequest 等模型

---

## 六、多 AI 提供商适配模块

### 6.1 功能定位
解耦 AI 模型依赖，支持自由切换不同提供商，支持代理和自托管模型。

### 6.2 支持的提供商

| 提供商 | 配置项 | 默认模型 |
|--------|--------|---------|
| Anthropic | `ANTHROPIC_API_KEY` | claude-3-5-sonnet-20241022 |
| OpenAI | `OPENAI_API_KEY` | gpt-4o |
| 兼容 API | `OPENAI_BASE_URL` | 任意 OpenAI 格式模型 |

### 6.3 配置方式

```bash
# 切换为 Anthropic
AI_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-api03-xxx
ANTHROPIC_BASE_URL=              # 可选

# 切换为 OpenAI
AI_PROVIDER=openai
OPENAI_API_KEY=sk-xxx
OPENAI_BASE_URL=                 # 可选，用于代理

# 切换为第三方兼容 API（如 Azure、自托管）
AI_PROVIDER=openai
OPENAI_API_KEY=your-key
OPENAI_BASE_URL=https://your-proxy.com/v1
```

### 6.4 统一调用层
```python
async def _call_ai(prompt: str, temperature: float = None) -> str:
    if provider == "openai":
        # 调用 OpenAI SDK
    else:
        # 调用 Anthropic SDK
```

所有生成入口（脚本/拆解/热点/小红书）共用 `_call_ai()`，接入新模型零改动。

### 6.5 Mock 模式
- 无需任何 API Key，设置 `MOCK_AI_MODE=true`
- 返回预置的高质量模板数据
- 适合开发测试、演示环境

### 6.6 实现文件
- `api/config.py` — 多提供商配置管理
- `api/ai_service.py` — `_call_ai()` 统一调用层

---

## 七、前端页面模块

### 7.1 页面结构

```
/├── Header（品牌 Logo + Phase 标识）
├── Hero（标题 + 副标题）
├── Tab Navigation（短视频脚本 | 小红书图文）
├── Form Area（输入表单）
├── Quota Bar（配额提示）
├── Generate Button
├── Result Area（结果展示）
└── Footer
```

### 7.2 短视频脚本页
- 4 种模板风格卡片选择
- 表单：产品名称、卖点、人群、价格、时长、语气
- 一键填入示例数据
- 结果展示：3 个版本（带评分、复制、拍摄建议）

### 7.3 小红书图文页
- 3 种标题风格卡片选择
- 表单：产品名称、卖点、人群、价格
- 结果展示：封面标题（3 版本）、正文、标签（带热度）、配图建议

### 7.4 响应式设计
- 移动端优先（max-w-3xl 居中布局）
- 所有交互元素适配触摸操作
- 适配微信内置浏览器

### 7.5 实现文件
- `web/app/page.tsx` — 主页面（Tab 导航）
- `web/components/ScriptGenerator.tsx` — 短视频脚本表单 + 结果
- `web/components/ScriptResult.tsx` — 脚本结果展示组件
- `web/components/XiaohongshuGenerator.tsx` — 小红书图文表单 + 结果

---

## 八、部署模块

### 8.1 Docker 部署

```bash
docker-compose up -d
```

自动启动：
- API 服务（端口 8000）
- Web 服务（端口 3000）

### 8.2 环境要求

| 组件 | 版本 |
|------|------|
| Python | 3.12+ |
| Node.js | 18+ |
| AI Provider | Anthropic 或 OpenAI API Key |

### 8.3 实现文件
- `docker-compose.yml` — 编排配置
- `api/Dockerfile` — Python 运行时
- `web/Dockerfile` — Node.js 运行时

---

## 九、API 端点总览

| 方法 | 路径 | 认证 | 消耗配额 | 说明 |
|------|------|------|---------|------|
| GET | `/` | 否 | 否 | 服务状态 |
| GET | `/health` | 否 | 否 | 健康检查 |
| GET | `/templates` | 否 | 否 | 脚本模板列表 |
| GET | `/xiaohongshu/templates` | 否 | 否 | 小红书模板列表 |
| GET | `/plans` | 否 | 否 | 订阅计划列表 |
| POST | `/auth/register` | 否 | 否 | 用户注册 |
| POST | `/auth/login` | 否 | 否 | 用户登录 |
| GET | `/auth/me` | 是 | 否 | 当前用户信息 |
| GET | `/auth/quota` | 是 | 否 | 配额信息 |
| POST | `/scripts/generate` | 是 | 是 | 生成口播脚本 |
| POST | `/scripts/analyze` | 是 | 是 | 拆解脚本结构 |
| POST | `/hot-topics/angles` | 是 | 是 | 热点选题建议 |
| POST | `/xiaohongshu/generate` | 是 | 是 | 生成小红书图文 |
| GET | `/history` | 是 | 否 | 历史记录列表 |
| GET | `/history/favorites` | 是 | 否 | 收藏列表 |
| POST | `/history/favorite` | 是 | 否 | 切换收藏 |
| DELETE | `/history/{id}` | 是 | 否 | 删除记录 |
| POST | `/payments/create` | 是 | 否 | 创建支付订单 |
| POST | `/payments/notify` | 否 | 否 | 微信支付回调 |
| POST | `/payments/mock-pay` | 是 | 否 | Mock 支付 |
| GET | `/payments/orders` | 是 | 否 | 订单列表 |
