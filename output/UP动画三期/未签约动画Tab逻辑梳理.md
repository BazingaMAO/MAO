# UP动画三期 - 【未签约动画】Tab 逻辑梳理

## 一、页面结构（从截图 + HTML 对照）

```
┌─────────────────────────────────────────┐
│  未签约动画 | 已签约动画 | 签约福利        │  ← Tab 栏
│                              [发布视频] [创建合集] │  ← 右上角操作
├─────────────────────────────────────────┤
│                                         │
│  ┌─────┐  标题                           │
│  │封面 │  ▶ 12.5万  💬 856  📝 328        │  ← 卡片信息区
│  │ ▶28m│  [状态标签]                      │
│  └─────┘  [编辑信息] [集数管理] [申请签约] │  ← 操作按钮区
│  发布 → 审核 → 上架 → 签约 → 推荐 → 完结   │  ← 时间线
│                                         │
├─────────────────────────────────────────┤
│  ... 更多卡片 ...                        │
├─────────────────────────────────────────┤
│  共 8 个作品  ← 1 2 3 ... →              │  ← 分页
├─────────────────────────────────────────┤
│  ┌──────────┐  ┌──────────┐             │
│  │ 优质案例  │  │ 创作教程  │  ← 底部推荐区 │
│  └──────────┘  └──────────┘             │
│  ... bangumi 黑白名单内容 ...            │
└─────────────────────────────────────────┘
│  [?] 遇到问题                            │  ← 右下角悬浮按钮
└─────────────────────────────────────────┘
```

---

## 二、合集/视频卡片数据结构（HTML 实际实现）

### 2.1 卡片类型
| 类型 | 判断条件 | 展示差异 |
|------|---------|---------|
| 合集卡片 | `card.type !== 'video' && !!card.episodes` | 显示"共 N 个稿件" |
| 视频卡片 | `card.type === 'video'` | 显示时长标签（如 28min） |

### 2.2 卡片数据字段
```javascript
card = {
    id: string,
    type: 'video' | 'collection',  // 视频 or 合集
    status: 'locked' | 'apply' | 'pending' | 'signed',
    hasApplied: boolean,           // 是否已提交过申请
    isApproved: boolean,           // B端是否审核通过
    disabled: boolean,             // 是否禁用点击
    title: string,
    emoji: string,                 // 封面emoji
    views: string,                 // 播放量（如 "12.5万"）
    comments: string,                // 评论数
    danmu: string,                 // 弹幕数
    duration: string,              // 视频时长（如 "28min"）- 仅视频卡片
    episodes: number,              // 合集集数 - 仅合集卡片
    lockReason: string,            // 锁定原因（如 "集数不足3集"）
    rejectReason: string,          // 驳回原因
}
```

---

## 三、状态机逻辑（HTML 实际代码 vs PRD 对照）

### 3.1 状态判断逻辑（代码实现）

```javascript
// 实际状态计算（HTML 代码）
let actualStatus = card.status;
let actualStatusText = statusMap[card.status];

// 特殊状态覆盖
if (card.status === 'apply' && card.hasApplied && card.isApproved) {
    actualStatus = 'apply';           // 仍用 apply 样式
    actualStatusText = '待签署合同';   // 但文案变"待签署合同"
}
if (card.status === 'apply' && card.hasApplied && !card.isApproved) {
    actualStatus = 'rejected';         // 样式变为 rejected
    actualStatusText = '申请被驳回';   // 文案"申请被驳回"
}
```

### 3.2 完整状态对照表

| 状态码 | 条件组合 | C端显示文案 | C端按钮 | 样式class | 说明 |
|--------|---------|------------|---------|----------|------|
| `locked` | `status='locked'` | 待解锁签约 | 编辑信息 + 集数管理（无主按钮） | `status-locked` | 未达标，显示 lockReason |
| `apply` | `status='apply'` + !hasApplied | 可申请签约 | 编辑信息 + 集数管理 + **申请签约** | `status-apply` | 初始状态，满足条件 |
| `pending` | `status='pending'` | 签约审核中 | 编辑信息 + 集数管理 + **签约管理** | `status-pending` | 已提交，B端审核中 |
| `apply+hasApplied+isApproved` | `status='apply'` + hasApplied + isApproved | **待签署合同** | 编辑信息 + 集数管理 + **签署合同** | `status-apply` | B端已通过，等UP签署 |
| `apply+hasApplied+!isApproved` | `status='apply'` + hasApplied + !isApproved | **申请被驳回** | 编辑信息 + 集数管理 + **重新申请** | `status-rejected` | B端驳回 |
| `signed` | `status='signed'` | 已签约 | 编辑信息 + 集数管理 + **签约管理** | `status-signed` | 签约完成 |

### 3.3 ⚠️ PRD 与 HTML 实现差异

| PRD 定义 | HTML 实现 | 差异说明 |
|----------|----------|---------|
| `b-approved` (B端审核通过) | ❌ **未单独实现** | 被合并到 `pending` 状态，文案仍为"签约审核中" |
| `generating` (合同生成中) | ❌ **未单独实现** | 被合并到 `pending` 状态 |
| `generated` (合同已生成) | ✅ 用 `apply+hasApplied+isApproved` 表示 | 文案显示"待签署合同" |
| `rejected` (已驳回) | ✅ 用 `apply+hasApplied+!isApproved` 表示 | 文案"申请被驳回"，按钮"重新申请" |
| 三次打回永久禁止 | ❓ **待确认** | HTML 代码中有 `rejectCount` 字段但未看到限制逻辑 |

**结论：** PRD 定义了 8 种状态，但 HTML 实际只实现了 6 种展示态（`locked/apply/pending/待签署合同/申请被驳回/signed`）。`b-approved` 和 `generating` 在 PRD 中是独立状态，但在当前 HTML 中没有对应的独立 UI 展示，被合并到了 `pending` 中。

---

## 四、时间线（Timeline）展示逻辑

### 4.1 时间线步骤
```javascript
const steps = ['发布','审核','上架','签约','推荐','完结'];
```

### 4.2 时间线状态计算
| card.status | tlDone | tlCurrent | 时间线展示 |
|------------|--------|-----------|-----------|
| `apply` (可申请) | 2 | 2 | 发布✓ 审核✓ 上架○ **签约**○ 推荐○ 完结○ |
| `pending` (审核中) | 3 | 3 | 发布✓ 审核✓ 上架✓ **签约**○ 推荐○ 完结○ |
| `signed` (已签约) | 4 | -1 | 发布✓ 审核✓ 上架✓ 签约✓ 推荐○ 完结○ |
| `locked` (待解锁) | 2 | 2 | 同 apply |
| 待签署合同 | 2 | 2 | 同 apply |
| 申请被驳回 | 2 | 2 | 同 apply |

---

## 五、锁定原因（lockReason）

### 5.1 截图中展示的原因
- `集数不足3集`
- `时长不足3分钟`

### 5.2 PRD 要求的门槛
| 维度 | 门槛 | 对应 lockReason |
|------|------|----------------|
| 时长 | ≥ 3min | 时长不足3分钟 |
| 播放量 | ≥ 1000 | 播放量不足1000 |
| 集数（合集） | ≥ 3集 | 集数不足3集 |

---

## 六、操作按钮逻辑

### 6.1 按钮组合规则
```javascript
// 基础按钮：编辑信息/编辑管理
const editBtn = isCollection 
    ? `<button>编辑管理</button>`
    : `<button>编辑管理</button>`;

// 状态决定主按钮
if (apply + hasApplied + isApproved)    → "签署合同"（primary）
if (apply + hasApplied + !isApproved)   → "重新申请"（primary）
if (apply + !hasApplied)               → "申请签约"（primary）
if (pending)                            → "签约管理"（普通按钮）
if (signed)                             → "签约管理"（普通按钮）
if (locked)                             → 无主按钮
```

### 6.2 按钮点击行为
| 按钮 | 行为 |
|------|------|
| 申请签约 | 打开 `openSignFlowModal` → 步骤1（个人信息）→ 步骤2（创建合集） |
| 签署合同 | 同上，但进去后提示"请先填写作品备案"→ 打开备案表单 |
| 重新申请 | 同上 |
| 签约管理 | 展开/收起 `sign-detail-panel`，展示签约进度详情 |
| 编辑管理 | 打开合集编辑页/视频编辑页 |

---

## 七、右上角操作按钮

### 7.1 发布视频
```html
<label class="filter-action-link">
    <input type="file" accept="video/*" onchange="handleVideoUpload(this)">
    发布视频
</label>
```
- **当前实现：** 本地文件选择上传，走 `handleVideoUpload`
- **PRD 要求：** 跳转主站合集页面，自动带指定分区 `影视` + tag `UP动画剧场`
- **差异：** 当前是本地交互，PRD 要求跳转主站投稿链路

### 7.2 创建合集
```html
<a onclick="showCreateCollection(event)">创建合集</a>
```
- **当前实现：** 打开创建合集弹窗（本地 modal）
- **PRD 要求：** 跳转现有页面链接，提交后跳回【UP动画投稿】
- **差异：** 当前是本地弹窗，PRD 要求跳转外部页面

---

## 八、底部推荐区

### 8.1 优质案例 + 创作教程
```html
<div class="recommend-tabs">
    <div class="recommend-tab active" onclick="switchRecommendTab(this, 'cases')">优质案例</div>
    <div class="recommend-tab" onclick="switchRecommendTab(this, 'tutorials')">创作教程</div>
</div>
```

### 8.2 PRD 数据源
- **走 bangumi 黑白名单**
- **录入 avid 稿件 list**
- 当前 HTML 中是写死的示例数据

---

## 九、分页逻辑

### 9.1 分页展示
```javascript
// 分页信息显示
共 ${totalCards} 个作品

// 分页控件
<div class="pagination">
    <button class="page-btn">←</button>
    <button class="page-btn active">1</button>
    <button class="page-btn">2</button>
    ...
</div>
```

---

## 十、遇到的问题悬浮按钮

```html
<div class="help-float">
    <div class="help-float-btn">
        <span class="help-float-icon">?</span>
        <span class="help-float-text">遇到问题</span>
    </div>
    <div class="help-float-menu">
        <div class="help-float-item">签约问题</div>
        <div class="help-float-item">投稿问题</div>
        <div class="help-float-item">收益问题</div>
    </div>
</div>
```

---

## 十一、需要对齐的待办

### 高优先级
1. **状态机对齐：** PRD 定义 8 种状态，HTML 只实现 6 种。需要确认 `b-approved` 和 `generating` 是否要独立展示，还是继续合并到 `pending`
2. **投稿链路对齐：** 右上角【发布视频】【创建合集】当前是本地交互，PRD 要求跳转主站链路
3. **分区/tag 自动填充：** 发布视频时需要自动带 `影视` 分区 + `UP动画剧场` tag

### 中优先级
4. **三次打回永久禁止：** PRD 要求"三次申请被打回永久禁止申请签约"，需要在 HTML 中补充 `rejectCount` 限制逻辑
5. **视频卡片时长：** 截图中展示了时长标签（28min），HTML 已支持 `card.duration` 字段
6. **锁定原因文案：** 需要确认完整的 lockReason 列表（集数不足/时长不足/播放量不足）

### 低优先级
7. **优质案例数据源：** 当前是写死数据，后续需要接入 bangumi 黑白名单
8. **分页数据源：** 当前前端分页，后续确认是否后端分页

---

## 十二、文件位置

- **HTML 源码：** `/Users/mao/.openclaw/workspace/output/UP动画三期/AI_creator_C_apply_embed.html`
- **PRD 文档：** `/Users/mao/.openclaw/workspace/output/UP动画三期/UP动画三期-PRD.html`
- **本梳理文档：** `/Users/mao/.openclaw/workspace/output/UP动画三期/未签约动画Tab逻辑梳理.md`
