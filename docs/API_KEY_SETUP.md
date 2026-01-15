# API Key 配置说明

## 配置位置

API Key 需要配置在项目根目录的 **`.env`** 文件中。

## 配置步骤

### 方法1：手动创建（推荐）

1. 在项目根目录 `d:\AIE1902\` 下创建文件 `.env`
2. 复制以下内容到 `.env` 文件：

```env
# Zhipu API配置
ZHIPU_API_KEY=你的API密钥粘贴在这里
DEFAULT_MODEL=glm-4
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=1024
MAX_DIALOG_ROUNDS=10

# Flask配置
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here

# 会话管理配置
SESSION_TIMEOUT=3600
```

3. **重要**：将 `ZHIPU_API_KEY=你的API密钥粘贴在这里` 这一行中的 `你的API密钥粘贴在这里` 替换为你的实际API Key

例如：
```env
ZHIPU_API_KEY=7afd5e4b2d034c7bb78f52bcae10a3c4.JQH7MaLmRaVnCLD5
```

### 方法2：从示例文件复制

如果你已经有 `.env.example` 文件，可以：

```bash
# Windows PowerShell
Copy-Item .env.example .env

# 然后编辑 .env 文件，修改 ZHIPU_API_KEY 的值
```

## 配置格式

`.env` 文件的格式要求：

- 每行一个配置项
- 格式：`变量名=值`
- **不要有空格**：`ZHIPU_API_KEY=xxx` ✅ 正确
- **不要引号**：`ZHIPU_API_KEY="xxx"` ❌ 不需要引号（除非值本身包含特殊字符）
- 以 `#` 开头的行为注释

## 验证配置

配置完成后，启动Flask应用：

```bash
python run.py
```

如果配置正确，应用会正常启动。如果API Key错误，调用API时会返回错误信息。

## 安全提示

⚠️ **重要安全提示**：

1. **不要**将 `.env` 文件提交到Git仓库（已在 `.gitignore` 中排除）
2. **不要**在代码中硬编码API Key
3. 如果API Key泄露，请立即在Zhipu平台重新生成

## 当前配置状态

当前 `app/config.py` 中有一个默认的API Key（仅用于开发测试），但**强烈建议**使用 `.env` 文件配置你自己的API Key。

如果 `.env` 文件中配置了 `ZHIPU_API_KEY`，系统会优先使用 `.env` 中的值。
