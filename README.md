# AIE1902 - 大模型API调用与评估系统

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![React 18](https://img.shields.io/badge/react-18-blue.svg)](https://reactjs.org/)
[![pnpm](https://img.shields.io/badge/pnpm-8-orange.svg)](https://pnpm.io/)

## 项目简介

本项目是一个基于Flask的大模型API调用与评估系统，整合了Zhipu API调用功能和多种评估任务（分类、回归、连续生成）。

### 核心特性

- 🤖 **智能对话**: 支持单次和多轮上下文对话
- 📦 **批量处理**: 高效的批量API调用
- 📊 **可视化评估**: 分类、回归、连续生成任务评估，带ECharts图表
- 🎨 **现代化UI**: 基于Tailwind CSS的响应式界面
- ⚡ **高性能**: 使用pnpm包管理器，安装速度快50%+
- 🔧 **易于部署**: Docker支持（计划中）

## 项目结构

> 📁 **完整项目结构说明请查看 [项目结构文档](docs/PROJECT_STRUCTURE.md)**

```
AIE1902/
├── app/                    # Flask应用主目录
│   ├── __init__.py        # Flask应用初始化
│   ├── config.py          # 配置文件
│   ├── routes/            # 路由模块
│   └── services/          # 业务逻辑层
├── frontend/              # React前端应用
│   ├── public/            # 静态资源
│   ├── src/               # 源代码
│   │   ├── components/    # 公共组件（ECharts图表）
│   │   ├── pages/         # 页面组件
│   │   └── services/      # API服务
│   └── package.json       # 前端依赖配置
├── docs/                  # 📚 项目文档
│   ├── START_GUIDE.md     # 启动指南
│   ├── API_KEY_SETUP.md   # API密钥配置
│   ├── PROJECT_STRUCTURE.md  # 项目结构详解
│   ├── FRONTEND_MIGRATION.md # 前端重构说明
│   └── PNPM_MIGRATION.md  # pnpm迁移指南
├── API/                   # 原有API调用脚本（保留）
├── Eval/                  # 原有评估脚本（保留）
├── run.py                 # Flask应用启动文件
├── requirements.txt       # Python依赖
└── .env.example          # 环境变量示例
```

## 快速开始

> 💡 **详细启动步骤请查看 [启动指南](docs/START_GUIDE.md)**

### 后端启动

#### 1. 安装依赖

```bash
pip install -r requirements.txt
```

#### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并修改配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的Zhipu API Key。详见 [API密钥配置文档](docs/API_KEY_SETUP.md)。

#### 3. 初始化NLTK数据（首次运行需要）

```bash
python -c "import nltk; nltk.download('punkt')"
```

#### 4. 启动Flask应用

```bash
python run.py
```

Flask后端将在 `http://localhost:5000` 启动。

### 前端启动

#### 1. 安装 pnpm（如未安装）

```bash
npm install -g pnpm
```

#### 2. 进入前端目录

```bash
cd frontend
```

#### 3. 安装前端依赖

```bash
pnpm install
```

#### 4. 启动React开发服务器

```bash
pnpm start
```

React前端将在 `http://localhost:3000` 启动，并自动打开浏览器。

**注意：** 前端和后端需要同时运行。前端通过代理连接后端API。项目使用 pnpm 作为包管理器。

## API接口文档

### 健康检查

```http
GET /api/health
```

### API调用接口

#### 1. 单次API调用

```http
POST /api/chat/single
Content-Type: application/json

{
    "prompt": "请介绍一下人工智能",
    "temperature": 0.7,
    "max_tokens": 1024
}
```

#### 2. 带上下文的对话

```http
POST /api/chat/context
Content-Type: application/json

{
    "session_id": "可选，不提供则创建新会话",
    "message": "你好",
    "temperature": 0.7
}
```

#### 3. 批量API调用

```http
POST /api/chat/batch
Content-Type: application/json

{
    "prompts": [
        "第一个问题",
        "第二个问题",
        {"prompt": "第三个问题"}
    ],
    "temperature": 0.7
}
```

#### 4. 会话管理

- `GET /api/chat/sessions` - 获取所有会话列表
- `GET /api/chat/sessions/<session_id>` - 获取指定会话历史
- `DELETE /api/chat/sessions/<session_id>` - 删除会话
- `POST /api/chat/sessions/<session_id>/clear` - 清除会话历史

### 评估接口

#### 1. 分类任务评估

```http
POST /api/eval/classification
Content-Type: application/json

{
    "response_list": [
        {
            "prompt_index": 1,
            "input_text": "今天天气真好",
            "true_label": "积极",
            "model_answer": "积极",
            "status": "success"
        }
    ],
    "valid_labels": ["积极", "消极", "中性"]
}
```

#### 2. 回归任务评估

```http
POST /api/eval/regression
Content-Type: application/json

{
    "response_list": [
        {
            "prompt_index": 1,
            "input_text": "评价这段文本",
            "true_label": 8.5,
            "model_answer": "评分：8.2",
            "status": "success"
        }
    ]
}
```

#### 3. 连续生成任务评估

```http
POST /api/eval/continuous
Content-Type: application/json

{
    "response_list": [
        {
            "prompt_index": 1,
            "input_text": "用户问题",
            "true_response": "参考回答",
            "model_answer": "模型回答",
            "status": "success"
        }
    ]
}
```

## 使用示例

### Python示例

```python
import requests

# 单次调用
response = requests.post('http://localhost:5000/api/chat/single', json={
    "prompt": "你好"
})
print(response.json())

# 上下文对话
session_response = requests.post('http://localhost:5000/api/chat/context', json={
    "message": "你好"
})
session_id = session_response.json()['session_id']

response = requests.post('http://localhost:5000/api/chat/context', json={
    "session_id": session_id,
    "message": "继续对话"
})
print(response.json())
```

### cURL示例

```bash
# 健康检查
curl http://localhost:5000/api/health

# 单次调用
curl -X POST http://localhost:5000/api/chat/single \
  -H "Content-Type: application/json" \
  -d '{"prompt": "你好"}'
```

## 原有脚本使用

原有的命令行脚本仍然可以使用：

```bash
# API批量调用
python API/API_calling.py --prompt_json_path ./prompts.json

# 分类评估
python Eval/Classification/eval_class.py --response_json_path ./results.json

# 连续生成评估
python Eval/Continuous/eval_SingleRound.py --response_path ./results.json

# 回归评估
python Eval/Regression/eval_regression.py --response_json_path ./results.json
```

## 开发说明

- Flask应用代码位于 `app/` 目录
- 服务层封装了业务逻辑，便于复用和维护
- 原有脚本代码保留在 `API/` 和 `Eval/` 目录，确保向后兼容
- 配置通过环境变量管理，便于部署

## 前端功能

访问 `http://localhost:3000` 使用Web界面：

- **首页**：系统概览和服务状态
- **单次对话**：快速进行单次API调用
- **上下文对话**：支持多轮对话，保持上下文
- **批量调用**：批量处理多个问题，支持导出结果
- **评估功能**：分类、回归、连续生成任务评估，带可视化图表

### 前端技术栈

- React 18 + React Router 6
- Tailwind CSS 3 - 原子化CSS框架
- ECharts 5 - 数据可视化图表
- Axios - HTTP客户端

### 可视化图表

评估功能集成了 ECharts 图表：
- **分类评估**：准确率仪表盘、指标对比柱状图、混淆矩阵热力图
- **回归评估**：指标雷达图、预测vs真实散点图
- **连续生成评估**：质量指标柱状图、样本得分分布图

## 注意事项

1. **API Key安全**：不要将API Key提交到版本控制系统，使用 `.env` 文件管理
2. **会话管理**：当前会话存储在内存中，重启服务会丢失。生产环境建议使用Redis或数据库
3. **批量调用限制**：批量API调用限制为最多100个prompt，避免超时
4. **NLTK数据**：首次运行评估功能需要下载NLTK数据
5. **前后端同时运行**：前端需要后端API支持，两者需要同时启动

## 文档

所有详细文档位于 `docs/` 目录：

- **[启动指南](docs/START_GUIDE.md)** - 完整启动步骤和常见问题
- **[API密钥配置](docs/API_KEY_SETUP.md)** - Zhipu API Key配置说明
- **[项目结构](docs/PROJECT_STRUCTURE.md)** - 详细的项目架构和目录说明
- **[前端重构说明](docs/FRONTEND_MIGRATION.md)** - Tailwind CSS和ECharts集成
- **[pnpm迁移指南](docs/PNPM_MIGRATION.md)** - pnpm包管理器使用说明

## 贡献

欢迎贡献！请查看 [贡献指南](CONTRIBUTING.md) 了解详情。

## 更新日志

查看 [CHANGELOG.md](CHANGELOG.md) 了解所有版本的更新内容。

## 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 联系方式

- 项目主页: [GitHub Repository](#)
- 问题反馈: [Issues](#)
- 文档: [docs/](docs/)

---

**版本**: v1.0.0  
**最后更新**: 2026-01-15
