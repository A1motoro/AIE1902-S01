# 贡献指南

感谢你考虑为 AIE1902 项目做出贡献！

## 如何贡献

### 报告Bug

如果你发现了bug，请：

1. 检查 [Issues](../../issues) 确认该问题尚未报告
2. 使用 Bug报告模板创建新的 Issue
3. 提供详细的复现步骤和环境信息

### 提出新功能

如果你有新功能的想法：

1. 在 Issues 中搜索类似的建议
2. 使用功能请求模板创建新的 Issue
3. 清晰描述功能的用途和价值

### 提交代码

#### 开发流程

1. **Fork项目**
   ```bash
   git clone https://github.com/your-username/AIE1902.git
   cd AIE1902
   ```

2. **创建分支**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **开发和测试**
   - 后端修改：运行 `python run.py` 测试
   - 前端修改：运行 `pnpm start` 测试
   - 确保代码符合项目规范

4. **提交更改**
   ```bash
   git add .
   git commit -m "描述你的更改"
   ```

5. **推送到GitHub**
   ```bash
   git push origin feature/your-feature-name
   ```

6. **创建Pull Request**
   - 填写PR模板
   - 关联相关的Issue
   - 等待代码审查

#### 代码规范

**Python代码：**
- 遵循 PEP 8 规范
- 使用有意义的变量名
- 添加必要的注释和文档字符串
- 每个函数应该有清晰的职责

**JavaScript/React代码：**
- 使用函数式组件和Hooks
- 遵循React最佳实践
- 使用Tailwind CSS类而非自定义CSS
- 组件名使用PascalCase

**提交信息规范：**
```
<type>: <subject>

<body>

<footer>
```

类型（type）：
- `feat`: 新功能
- `fix`: Bug修复
- `docs`: 文档更新
- `style`: 代码格式调整
- `refactor`: 重构
- `test`: 测试相关
- `chore`: 构建/工具链相关

示例：
```
feat: 添加用户认证功能

- 实现JWT token验证
- 添加登录/注销接口
- 更新前端登录页面

Closes #123
```

### 文档贡献

文档同样重要！你可以：

- 修正文档中的错误
- 改进现有文档的清晰度
- 添加示例和教程
- 翻译文档

文档位于 `docs/` 目录，使用Markdown格式。

### 测试

在提交PR之前，请确保：

- [ ] 后端所有API接口正常工作
- [ ] 前端所有页面可以正常访问
- [ ] 没有控制台错误
- [ ] 代码已经过本地测试

### 代码审查

所有的PR都会经过代码审查：

- 保持PR尽量小和专注
- 及时响应审查意见
- 必要时更新代码

## 开发环境设置

### 后端开发

```bash
# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件

# 启动开发服务器
python run.py
```

### 前端开发

```bash
cd frontend

# 安装依赖
pnpm install

# 启动开发服务器
pnpm start
```

### 同时开发

建议使用两个终端窗口：
- 终端1：运行后端 `python run.py`
- 终端2：运行前端 `cd frontend && pnpm start`

## 项目结构

详细的项目结构说明请查看 [PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)。

## 获取帮助

如果你有任何问题：

1. 查看 [文档目录](docs/)
2. 在 Issues 中搜索
3. 创建新的 Issue 提问

## 行为准则

- 尊重所有贡献者
- 接受建设性的批评
- 专注于对项目最有利的事情
- 展现同理心

## 许可证

通过贡献，你同意你的贡献将在 MIT 许可证下发布。

---

再次感谢你的贡献！🎉
