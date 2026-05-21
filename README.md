# AI 口播脚本生成器 - Phase 1 MVP

短视频带货口播脚本 AI 生成工具。

## 项目结构

```
ployer/
├── api/          # FastAPI 后端
│   ├── main.py           # FastAPI 应用入口
│   ├── models.py         # Pydantic 数据模型
│   ├── ai_service.py     # AI 调用服务（Claude API）
│   ├── prompts.py        # Prompt 模板
│   ├── config.py         # 配置管理
│   ├── requirements.txt  # Python 依赖
│   └── .env.example      # 环境变量示例
│
├── web/          # Next.js 前端
│   ├── app/              # Next.js App Router
│   │   ├── page.tsx      # 主页面
│   │   ├── layout.tsx    # 根布局
│   │   └── globals.css   # 全局样式
│   ├── components/
│   │   ├── ScriptGenerator.tsx   # 脚本生成表单
│   │   └── ScriptResult.tsx      # 结果展示
│   ├── package.json
│   └── ...
│
├── product-design.md     # 整体产品设计方案
└── phase1-design.md      # Phase 1 详细设计文档
```

## 技术栈

- **后端**: FastAPI + Anthropic Claude API
- **前端**: Next.js 14 + Tailwind CSS + TypeScript
- **AI 模型**: Claude 3.5 Sonnet

## 快速启动

### 1. 启动后端

```bash
cd api

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env，填入 ANTHROPIC_API_KEY

# 启动服务
python main.py
```

后端运行在 http://localhost:8000

### 2. 启动前端

```bash
cd web

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端运行在 http://localhost:3000

### 3. 访问

打开浏览器访问 http://localhost:3000 即可使用。

## API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | 服务状态 |
| GET | `/health` | 健康检查 |
| GET | `/templates` | 获取脚本模板列表 |
| POST | `/scripts/generate` | 生成带货口播脚本 |
| POST | `/scripts/analyze` | 拆解脚本结构 |
| POST | `/hot-topics/angles` | 热点选题切入建议 |

## 使用流程

1. 选择模板风格（痛点反转型/价格锚定型/场景代入型/信任背书型）
2. 填写产品信息（名称、卖点、目标人群、价格等）
3. 选择视频时长和语气风格
4. 点击「生成脚本」，等待 3-5 秒
5. 查看 AI 生成的 3 个版本脚本，含语气标注、拍摄建议和完播率评分
6. 复制喜欢的版本，直接拿去拍摄

## 核心功能

- **脚本生成**: 基于产品信息生成 3 种风格的带货口播脚本
- **语气标注**: 自动标注语气变化、动作提示、停顿位置
- **完播率评分**: 基于规则引擎预估脚本完播率
- **拍摄建议**: 每个版本附带 3 条实用拍摄建议
- **结构解析**: 用一句话概括脚本的爆款公式

## 环境要求

- Python 3.10+
- Node.js 18+
- Anthropic API Key
