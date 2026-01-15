# AIE1902 前端

基于 React + Tailwind CSS + ECharts 的大模型API调用与评估系统前端应用。

## 技术栈

- **React 18** - 前端框架
- **React Router 6** - 路由管理
- **Tailwind CSS 3** - 原子化CSS框架
- **ECharts 5** - 数据可视化图表库
- **Axios** - HTTP客户端

## 功能特性

- 单次对话：快速进行单次API调用
- 上下文对话：支持多轮对话，保持上下文
- 批量调用：批量处理多个问题
- 评估功能：分类、回归、连续生成任务评估，带可视化图表

## 快速开始

### 1. 安装依赖

```bash
npm install
```

### 2. 启动开发服务器

```bash
pnpm start
```

应用将在 `http://localhost:3000` 启动。

### 3. 构建生产版本

```bash
pnpm build
```

构建文件将生成在 `build/` 目录。

## 项目结构

```
frontend/
├── public/              # 静态资源
│   └── index.html      # HTML模板
├── src/
│   ├── components/     # 公共组件
│   │   └── Charts.js   # ECharts图表组件
│   ├── pages/          # 页面组件
│   │   ├── Home.js     # 首页
│   │   ├── SingleChat.js   # 单次对话
│   │   ├── ContextChat.js  # 上下文对话
│   │   ├── BatchCall.js    # 批量调用
│   │   └── Evaluation.js   # 评估功能（含图表）
│   ├── services/       # API服务
│   │   └── api.js      # API调用封装
│   ├── App.js          # 主应用组件
│   ├── index.js        # 入口文件
│   └── index.css       # Tailwind CSS引入
├── tailwind.config.js  # Tailwind配置
├── postcss.config.js   # PostCSS配置
└── package.json        # 项目配置
```

## 可视化图表

评估功能集成了 ECharts 图表，提供直观的数据可视化：

### 分类评估图表
- 总体准确率仪表盘
- 各类别指标对比柱状图
- 混淆矩阵热力图

### 回归评估图表
- 评估指标雷达图
- 预测值 vs 真实值散点图

### 连续生成评估图表
- 生成质量指标柱状图
- 各样本得分分布折线图

## Tailwind CSS 配置

项目使用 Tailwind CSS 进行样式管理，主题配置：

```javascript
theme: {
  extend: {
    colors: {
      primary: { /* 紫色系列 */ },
      secondary: { /* 辅助色 */ }
    }
  }
}
```

## API配置

前端通过代理方式连接后端API，配置在 `package.json` 中：

```json
"proxy": "http://localhost:5000"
```

确保Flask后端在 `http://localhost:5000` 运行。

## 开发说明

- 代码遵循React Hooks规范
- 使用函数式组件
- 样式使用Tailwind原子类
- API调用统一通过axios实例管理
- 图表组件封装在 `components/Charts.js`

## 注意事项

1. 确保Flask后端服务已启动
2. 项目使用 pnpm 作为包管理器，首次运行需要 `pnpm install` 安装依赖
3. 如果系统未安装 pnpm，运行 `npm install -g pnpm` 安装
4. 开发环境使用代理连接后端
5. 生产环境需要配置Nginx反向代理
6. ECharts图表需要评估数据才会显示

## 性能优化

- 使用React.memo优化组件渲染
- ECharts图表按需加载
- Tailwind CSS生产构建会自动Tree-shaking
- 代码分割和懒加载（可扩展）
