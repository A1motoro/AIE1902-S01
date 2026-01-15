# 前端重构说明

## 改动概述

本次更新将前端从自定义CSS重构为 Tailwind CSS，并集成 ECharts 进行数据可视化。

## 主要变更

### 1. 样式系统迁移到 Tailwind CSS

#### 新增配置文件
- `tailwind.config.js` - Tailwind配置
- `postcss.config.js` - PostCSS配置

#### 更新的依赖
```json
{
  "devDependencies": {
    "tailwindcss": "^3.4.0",
    "autoprefixer": "^10.4.16",
    "postcss": "^8.4.32"
  },
  "dependencies": {
    "echarts": "^5.4.3",
    "echarts-for-react": "^3.0.2"
  }
}
```

#### 删除的CSS文件
所有自定义CSS文件已删除：
- `src/App.css`
- `src/pages/Home.css`
- `src/pages/SingleChat.css`
- `src/pages/ContextChat.css`
- `src/pages/BatchCall.css`
- `src/pages/Evaluation.css`

### 2. ECharts 可视化集成

#### 新增图表组件
`src/components/Charts.js` 包含三种评估图表：

1. **ClassificationCharts** - 分类评估图表
   - 准确率仪表盘
   - 各类别指标对比柱状图
   - 混淆矩阵热力图

2. **RegressionCharts** - 回归评估图表
   - 评估指标雷达图
   - 预测值vs真实值散点图

3. **ContinuousCharts** - 连续生成评估图表
   - 生成质量指标柱状图
   - 各样本得分分布折线图

### 3. 组件重写

所有页面组件已重写，使用Tailwind CSS类：

- `src/App.js` - 主应用，使用Tailwind布局
- `src/pages/Home.js` - 首页，卡片式布局
- `src/pages/SingleChat.js` - 单次对话
- `src/pages/ContextChat.js` - 上下文对话
- `src/pages/BatchCall.js` - 批量调用
- `src/pages/Evaluation.js` - 评估功能（含图表）

### 4. 样式规范

#### Tailwind设计系统

**颜色主题：**
- Primary: `#667eea` (紫色系)
- Secondary: `#764ba2` (深紫色)
- 渐变: `from-primary-600 to-secondary-600`

**常用类组合：**
```jsx
// 按钮
className="px-8 py-3 bg-gradient-to-r from-primary-600 to-secondary-600 text-white font-semibold rounded-lg hover:shadow-lg transition-all duration-200"

// 卡片
className="bg-white rounded-xl shadow-md p-8"

// 输入框
className="w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-primary-600 focus:outline-none"

// 标题
className="text-3xl font-bold text-primary-600 border-b-4 border-primary-600 pb-3 mb-6"
```

## 安装与使用

### 安装 pnpm

```bash
npm install -g pnpm
```

### 安装依赖

```bash
cd frontend
pnpm install
```

### 启动开发服务器

```bash
pnpm start
```

### 构建生产版本

```bash
pnpm build
```

## 优势

### Tailwind CSS
- ✅ 无需编写自定义CSS
- ✅ 一致的设计系统
- ✅ 响应式设计开箱即用
- ✅ 生产构建自动优化
- ✅ 易于维护和扩展

### ECharts集成
- ✅ 强大的数据可视化能力
- ✅ 交互式图表
- ✅ 多种图表类型支持
- ✅ 响应式布局适配
- ✅ 丰富的主题和样式配置

## 兼容性

- React 18+
- Node.js 14+
- 现代浏览器（Chrome, Firefox, Safari, Edge）

## 迁移清单

- [x] 安装Tailwind CSS和相关依赖
- [x] 配置Tailwind和PostCSS
- [x] 重写App.js使用Tailwind
- [x] 重写所有页面组件
- [x] 删除所有自定义CSS文件
- [x] 安装ECharts依赖
- [x] 创建图表组件
- [x] 集成图表到评估页面
- [x] 更新README文档
- [x] 测试所有功能

## 注意事项

1. 项目使用 pnpm 作为包管理器，需要先安装：`npm install -g pnpm`
2. 首次启动需要安装依赖：`pnpm install`
3. Tailwind需要PostCSS支持，已在配置中包含
4. ECharts图表在评估页面，需要提交评估数据才会显示
5. 所有颜色和间距遵循Tailwind设计系统
6. 生产构建会自动移除未使用的Tailwind类
7. pnpm 相比 npm 更快，节省磁盘空间

## 后续优化建议

1. 添加暗色模式支持
2. 实现图表导出功能
3. 添加更多图表类型
4. 优化移动端显示
5. 添加加载骨架屏
6. 实现图表数据缓存
