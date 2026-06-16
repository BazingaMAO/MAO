---
name: webpage-creator
description: 根据需求描述、竞品参考或设计图，制作完整的 HTML 网页系统。支持从需求分析、结构设计、页面制作到打包交付的全流程。使用场景：制作产品原型页面、活动页面、后台管理系统、入驻流程页面等。触发条件：用户要求制作网页、HTML页面、前端原型、界面设计，或提供竞品链接/参考图片要求复刻。
---

# 网页制作助手

## 工作流程

制作网页系统遵循以下步骤，不要跳过：

### 1. 需求理解
- 分析用户输入：文字描述 / 竞品链接 / 参考图片
- 明确目标：页面类型（C端/B端）、风格偏好、功能复杂度
- 确认输出范围：单页 / 多页系统 / 是否需要导航索引

### 2. 结构规划
- 列出所有需要制作的页面
- 设计页面间的跳转关系
- 确定导航结构（如有多个页面）

### 3. 视觉风格确定
- 参考竞品或用户提供的图片确定配色方案
- 默认使用现代简洁风格（类似 B 站：主色 #00b5e5，辅色 #00a1d6）
- 确定组件风格（圆角、阴影、按钮样式等）

### 4. 页面制作
- 使用语义化 HTML5
- CSS 使用 Flexbox/Grid 布局
- 添加必要的交互动效（hover、transition）
- 确保移动端响应式适配
- 每个页面独立保存为 .html 文件

### 5. 导航索引（多页面系统）
- 创建 `【导航目录页】index.html`
- 分类展示所有页面入口
- 标注页面用途和流程顺序

### 6. 打包交付
- 所有文件放入统一文件夹：`[项目名]/`
- 打包为 zip：`[项目名].zip`
- 告知用户文件位置和打开方式

### 7. 手机预览（可选）
- 询问是否需要手机预览
- 如需要，启动本地服务器并告知访问地址

---

## 输出规范

### 文件组织
```
output/
├── [项目名]/
│   ├── 【导航目录页】index.html  (导航首页)
│   ├── page1.html
│   ├── page2.html
│   └── ...
└── [项目名].zip  (交付包)
```

### HTML 模板规范
每个页面包含：
- 标准 HTML5 结构
- viewport meta 标签（移动端适配）
- 内联 CSS（单个文件可独立运行）
- 中文 lang 属性

### CSS 规范
- 使用 CSS Reset：`* { margin: 0; padding: 0; box-sizing: border-box; }`
- 字体栈：`-apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", sans-serif`
- 主色调变量（如有）：建议使用 #00b5e5 作为主色
- 响应式：使用 max-width 和 flex-wrap

---

## 常用组件样式参考

### 按钮
```css
.btn {
    padding: 8px 20px;
    border-radius: 4px;
    cursor: pointer;
    border: none;
    font-size: 14px;
    transition: all 0.3s;
}
.btn-primary { background: #00b5e5; color: white; }
.btn-default { background: white; color: #666; border: 1px solid #d9d9d9; }
```

### 卡片
```css
.card {
    background: white;
    border-radius: 16px;
    padding: 32px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.1);
}
```

### 表单输入
```css
.input {
    padding: 8px 12px;
    border: 1px solid #d9d9d9;
    border-radius: 4px;
    width: 100%;
}
.input:focus { outline: none; border-color: #00b5e5; }
```

### 状态标签
```css
.status-tag {
    padding: 4px 12px;
    border-radius: 4px;
    font-size: 12px;
    display: inline-block;
}
.status-pending { background: #e6f7ff; color: #1890ff; }
.status-approved { background: #f6ffed; color: #52c41a; }
.status-rejected { background: #fff1f0; color: #ff4d4f; }
```

---

## 交互增强

### 常见动效
- Hover 效果：`transition: all 0.3s;`
- 页面切换：按钮点击后 `window.location.href`
- 弹窗：使用 fixed 定位 + flex 居中

### 移动端适配
- 使用 viewport meta
- 主要宽度使用百分比或 max-width
- 小屏幕使用媒体查询调整布局

---

## 复盘与迭代

制作完成后：
1. 询问用户是否满意
2. 记录修改意见
3. 如需修改，精确编辑对应文件
4. 更新 zip 包

---

## 示例：AI创作者入驻系统结构

```
【C端】AI创作者入驻页
├── Step 1: 身份选择
├── Step 2: 资质认证（个人/机构二选一）
├── Step 3: 创作者信息
├── Step 4: 协议签署
└── Step 5: 提交成功

【B端】入驻审核运营后台
├── B1: 入驻审核后台
└── B2: 稿件审核后台

AI创作者激励扶持
├── C1: 激励计划 - 申请分成
└── C2: 我的激励稿件
```
