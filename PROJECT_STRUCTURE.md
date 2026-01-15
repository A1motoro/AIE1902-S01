# 项目结构说明

## 目录结构

```
AIE1902/
├── app/                          # Flask应用主目录
│   ├── __init__.py              # Flask应用初始化，创建app实例
│   ├── config.py                # 配置管理（环境变量、API配置等）
│   │
│   ├── routes/                   # 路由模块（API端点）
│   │   ├── __init__.py
│   │   ├── api_routes.py        # API调用相关路由
│   │   │   ├── /api/health              # 健康检查
│   │   │   ├── /api/chat/single         # 单次API调用
│   │   │   ├── /api/chat/context        # 上下文对话
│   │   │   ├── /api/chat/batch          # 批量调用
│   │   │   ├── /api/chat/sessions       # 会话管理
│   │   │   └── /api/chat/sessions/<id>  # 会话操作
│   │   │
│   │   └── eval_routes.py        # 评估相关路由
│   │       ├── /api/eval/classification  # 分类评估
│   │       ├── /api/eval/regression      # 回归评估
│   │       └── /api/eval/continuous      # 连续生成评估
│   │
│   └── services/                 # 业务逻辑层（服务层）
│       ├── __init__.py
│       ├── zhipu_service.py      # Zhipu API调用服务
│       │   ├── extract_core_prompt()    # 提取prompt核心内容
│       │   ├── single_call()             # 单次API调用
│       │   └── batch_call()              # 批量API调用
│       │
│       ├── eval_service.py       # 评估服务
│       │   ├── evaluate_classification()  # 分类评估
│       │   ├── evaluate_regression()      # 回归评估
│       │   ├── evaluate_continuous()      # 连续生成评估
│       │   └── 各种指标计算函数
│       │
│       └── session_manager.py    # 会话管理服务
│           ├── create_session()           # 创建会话
│           ├── get_history()             # 获取历史
│           ├── add_message()             # 添加消息
│           └── clear_session()           # 清除会话
│
├── API/                          # 原有API调用脚本（保留，向后兼容）
│   ├── answer_API.py            # 单次调用示例
│   ├── talking_API.py           # 上下文对话示例
│   └── API_calling.py            # 批量调用脚本
│
├── Eval/                         # 原有评估脚本（保留，向后兼容）
│   ├── Classification/           # 分类任务评估
│   ├── Continuous/               # 连续生成任务评估
│   └── Regression/               # 回归任务评估
│
├── run.py                        # Flask应用启动文件
├── test_api.py                   # API测试脚本
├── requirements.txt              # Python依赖列表
├── .env.example                  # 环境变量配置示例
├── .gitignore                    # Git忽略文件配置
├── README.md                     # 项目说明文档
└── PROJECT_STRUCTURE.md          # 本文件

```

## 架构设计说明

### 1. 分层架构

- **路由层 (routes/)**: 处理HTTP请求和响应，参数验证
- **服务层 (services/)**: 封装业务逻辑，可复用
- **配置层 (config.py)**: 统一管理配置信息

### 2. 服务层说明

#### ZhipuService
- 封装了Zhipu API的所有调用逻辑
- 支持单次调用、批量调用
- 自动识别和处理多种prompt类型

#### EvaluationService
- 封装了三种评估任务的逻辑
- 分类：准确率、精确率、召回率、F1、混淆矩阵
- 回归：MAE、MSE、RMSE、R²
- 连续生成：BLEU-4、ROUGE-L、LCS、Pass@K

#### SessionManager
- 管理多用户的对话会话
- 支持会话创建、历史管理、过期清理
- 当前使用内存存储（可扩展为Redis/数据库）

### 3. API设计原则

- RESTful风格
- JSON格式请求/响应
- 统一的错误处理
- 清晰的响应结构

### 4. 向后兼容

- 保留了原有的命令行脚本
- 原有脚本可以继续独立使用
- Flask应用和原有脚本共享服务层逻辑（未来可重构）

## 使用流程

### 开发环境

1. 安装依赖: `pip install -r requirements.txt`
2. 配置环境变量: 复制 `.env.example` 为 `.env` 并修改
3. 启动应用: `python run.py`
4. 测试API: `python test_api.py`

### 生产环境

1. 设置环境变量（不使用.env文件）
2. 使用WSGI服务器（如gunicorn）
3. 配置反向代理（如Nginx）
4. 启用HTTPS

## 扩展建议

1. **数据持久化**: 将会话存储改为Redis或数据库
2. **异步任务**: 批量调用使用Celery处理
3. **认证授权**: 添加用户认证和API密钥管理
4. **监控日志**: 集成日志系统和性能监控
5. **API限流**: 添加请求频率限制
6. **WebSocket**: 支持流式输出和实时对话
