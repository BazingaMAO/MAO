# 案例参考：AI创作者入驻系统

## 项目背景
制作一套完整的 AI 创作者入驻 + 激励系统页面，包含 C 端用户流程和 B 端运营后台。

## 需求输入
用户提供了以下需求：
1. AI 创作者入驻流程（身份选择 → 实名认证 → 填写资料 → 签署协议）
2. 激励系统（申请分成、查看收益）
3. B 端审核后台（入驻审核、稿件审核）
4. 风格参考：B 站后台风格

## 制作流程

### Step 1: 需求分析
- 页面类型：C 端表单 + B 端后台
- 用户角色：创作者（C端）、运营人员（B端）
- 核心流程：入驻申请 → 审核 → 激励参与

### Step 2: 结构规划
```
【C端】AI创作者入驻页
├── 身份选择 (AI_creator_identity_select.html)
├── 个人认证 (AI_creator_personal_cert.html)
├── 机构认证 (AI_creator_company_cert.html)
├── 创作者信息 (AI_creator_step2.html)
├── 协议签署 (AI_creator_step3.html)
└── 提交成功 (AI_creator_step3_success.html)

【B端】入驻审核运营后台
├── 入驻审核后台 (AI_creator_audit_page.html)
└── 稿件审核后台 (AI_creator_B_audit.html)

AI创作者激励扶持
├── 激励计划 - 申请分成 (AI_creator_C_apply.html)
└── 我的激励稿件 (AI_creator_C_list.html)
```

### Step 3: 视觉风格
- 主色：#00b5e5 (B站蓝)
- 辅色：#00a1d6
- 背景：渐变蓝白
- 圆角：16px (卡片), 12px (按钮), 50% (头像)
- 阴影：0 8px 32px rgba(0,0,0,0.1)

### Step 4: 逐个页面制作

#### C 端页面特点：
- 步骤进度条展示
- 表单分组清晰
- 大按钮引导下一步
- 移动端适配优先

#### B 端页面特点：
- 左侧导航栏
- 表格展示数据
- 筛选搜索功能
- 弹窗操作（审核通过/驳回）

### Step 5: 导航索引
创建 `【导航目录页】index.html`，按模块分类展示所有页面入口。

### Step 6: 打包交付
```
AI创作者入驻+激励系统/
├── 【导航目录页】index.html
├── AI_creator_identity_select.html
├── AI_creator_personal_cert.html
├── AI_creator_company_cert.html
├── AI_creator_step2.html
├── AI_creator_step3.html
├── AI_creator_step3_success.html
├── AI_creator_audit_page.html
├── AI_creator_B_audit.html
├── AI_creator_C_apply.html
└── AI_creator_C_list.html

AI创作者入驻+激励系统.zip
```

### Step 7: 手机预览
启动本地服务器，提供局域网访问地址。

## 关键设计决策

1. **单文件 vs 多文件**：每个页面独立 HTML，方便单独查看和链接跳转
2. **内联 CSS**：不使用外部样式表，确保单个文件可独立运行
3. **命名规范**：使用前缀区分页面类型（AI_creator_）
4. **导航结构**：按用户角色分类（C端/B端），而非按流程步骤

## 复用模式

### 通用布局模式
```css
.container { max-width: 800px; margin: 0 auto; padding: 40px 20px; }
.card { background: white; border-radius: 16px; padding: 32px; box-shadow: 0 8px 32px rgba(0,0,0,0.1); }
```

### 通用组件模式
- 主按钮：蓝底白字，8px 圆角
- 次按钮：白底灰边，hover 变蓝
- 状态标签：彩色背景 + 圆角
- 表单输入：1px 边框，focus 变蓝

### 页面跳转模式
```html
<button onclick="window.location.href='next-step.html'">下一步</button>
```
