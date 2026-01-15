# AIE1902 启动指南

## 完整启动步骤

### 第一步：准备环境

1. 确保已安装 Python 3.8+ 和 Node.js 14+
2. 克隆或下载项目到本地

### 第二步：配置后端

1. 打开第一个终端，进入项目根目录：
```bash
cd d:\AIE1902
```

2. 安装Python依赖：
```bash
pip install -r requirements.txt
```

3. 配置API Key：
   - 打开 `d:\AIE1902\.env` 文件
   - 找到 `ZHIPU_API_KEY=your_api_key_here`
   - 将 `your_api_key_here` 替换为你的实际API Key
   - 保存文件

4. 初始化NLTK数据（首次运行）：
```bash
python -c "import nltk; nltk.download('punkt')"
```

5. 启动Flask后端：
```bash
python run.py
```

看到以下信息表示后端启动成功：
```
🚀 Flask应用启动中...
📍 访问地址: http://0.0.0.0:5000
🔧 调试模式: True
```

### 第三步：启动前端

1. 打开第二个终端，进入前端目录：
```bash
cd d:\AIE1902\frontend
```

2. 安装 pnpm（如未安装）：
```bash
npm install -g pnpm
```

3. 安装前端依赖（首次运行）：
```bash
pnpm install
```

这可能需要几分钟，请耐心等待。

4. 启动React前端：
```bash
pnpm start
```

几秒钟后，浏览器会自动打开 `http://localhost:3000`

如果浏览器没有自动打开，手动访问：`http://localhost:3000`

### 第四步：开始使用

1. 浏览器打开 `http://localhost:3000`
2. 首页会显示服务状态（应该是绿色的 ✅ 服务正常运行）
3. 点击导航栏的不同功能开始使用

## 常见问题

### 1. 后端启动失败

**问题：** 提示模块未找到
**解决：** 确保已安装所有依赖：`pip install -r requirements.txt`

**问题：** 端口被占用
**解决：** 修改 `.env` 文件中的 `FLASK_PORT` 为其他端口（如5001）

### 2. 前端启动失败

**问题：** pnpm 未安装
**解决：** 
```bash
npm install -g pnpm
```

**问题：** pnpm install 失败
**解决：** 
```bash
pnpm store prune
pnpm install --force
```

**问题：** 端口3000被占用
**解决：** 当提示时，输入 `y` 使用其他端口

### 3. API调用失败

**问题：** 前端显示"网络错误"
**解决：** 
- 确保Flask后端正在运行
- 检查 `.env` 文件中的API Key是否正确
- 查看Flask终端是否有错误信息

### 4. 页面显示异常

**问题：** 页面加载不完整
**解决：** 
- 清除浏览器缓存
- 按 Ctrl+Shift+R 强制刷新页面

## 停止服务

### 停止Flask后端
在后端终端按 `Ctrl+C`

### 停止React前端
在前端终端按 `Ctrl+C`

## 开发模式 vs 生产模式

当前配置为开发模式：
- Flask使用开发服务器
- React使用开发服务器
- 自动重载
- 显示详细错误信息

生产部署请参考 `README.md` 中的生产环境配置。

## 需要帮助？

如有问题，请检查：
1. Flask终端的错误信息
2. React终端的错误信息
3. 浏览器控制台的错误信息（按F12打开）
