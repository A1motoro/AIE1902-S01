# AIE1902 - 大模型API调用与评估系统

## 项目简介

本项目是一个基于Flask的大模型API调用与评估系统，整合了Zhipu API调用功能和多种评估任务（分类、回归、连续生成）。

## 项目结构

```
AIE1902/
├── app/                    # Flask应用主目录
│   ├── __init__.py        # Flask应用初始化
│   ├── config.py          # 配置文件
│   ├── routes/            # 路由模块
│   │   ├── api_routes.py  # API调用相关路由
│   │   └── eval_routes.py # 评估相关路由
│   └── services/          # 业务逻辑层
│       ├── zhipu_service.py    # Zhipu API调用服务
│       ├── eval_service.py     # 评估服务
│       └── session_manager.py  # 会话管理服务
├── API/                   # 原有API调用脚本（保留）
├── Eval/                  # 原有评估脚本（保留）
├── run.py                 # Flask应用启动文件
├── requirements.txt       # Python依赖
├── .env.example          # 环境变量示例
└── README.md             # 项目说明
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并修改配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的Zhipu API Key。

### 3. 初始化NLTK数据（首次运行需要）

```bash
python -c "import nltk; nltk.download('punkt')"
```

### 4. 启动Flask应用

```bash
python run.py
```

应用将在 `http://localhost:5000` 启动。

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

## 注意事项

1. **API Key安全**：不要将API Key提交到版本控制系统，使用 `.env` 文件管理
2. **会话管理**：当前会话存储在内存中，重启服务会丢失。生产环境建议使用Redis或数据库
3. **批量调用限制**：批量API调用限制为最多100个prompt，避免超时
4. **NLTK数据**：首次运行评估功能需要下载NLTK数据

## 许可证

MIT License
