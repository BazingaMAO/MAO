---
name: bilibili-search-intervention-auto
version: 1.0
description: B站搜索干预自动投放系统。支持物料准备、API配置、批量投放全流程自动化。适用于晚会、综艺、国创等大项目的搜索干预配置。
---

# B站搜索干预自动投放系统

自动化完成搜索干预物料准备、创建、投放全流程，减少人工配置成本。

## 系统特性

- 🔄 **Cookie 自动管理**：定时检查 + 自动从 Chrome 提取，无需手动维护登录状态
- 📦 **7种物料接口**：异化卡、导航卡、APP/WEB特殊小卡、OGV聚合卡/专题卡、图片上传
- 🚀 **批量投放**：支持按项目分阶段自动配置
- ✅ **结果验证**：自动检查投放状态

## 触发条件

当用户需要以下支持时触发：
- 大项目搜索干预自动投放
- 批量创建物料（特殊小卡、导航卡、PGC卡等）
- 自动配置搜索干预位次
- 物料图片自动上传
- 批量API调用

## 系统架构

```
输入配置 → 物料准备 → API创建 → 投放验证 → 结果输出
```

## 必需信息

### 1. 项目基础信息
```json
{
  "project_name": "哔哩哔哩大年初一联欢会",
  "project_short": "笑晚",
  "level": "S+",
  "preheat_start": "2026-01-27T10:00:00",
  "live_start": "2026-02-17T18:30:00",
  "live_end": "2026-02-17T22:30:00",
  "vod_end": "2026-03-17T23:59:59",
  "official_uid": "xxx",
  "series_id": "137216"
}
```

### 2. 物料清单

#### 图片物料（本地路径或URL）
| 物料类型 | 尺寸要求 | 示例文件名 |
|---------|---------|-----------|
| 顶bar氛围图-预热 | 1125×480 | preheat_topbar.jpg |
| 顶bar氛围图-直播 | 1125×480 | live_topbar.jpg |
| 顶bar氛围图-点播 | 1125×480 | vod_topbar.jpg |
| 特殊小卡-预热 | 686×280 | preheat_card.jpg |
| 特殊小卡-直播 | 686×280 | live_card.jpg |
| 导航卡背景 | 1125×360 | nav_bg.jpg |

#### 文本物料
```json
{
  "nav_tabs": [
    {"name": "专题页", "url": "https://www.bilibili.com/blackboard/xxx.html"},
    {"name": "征稿活动", "url": "https://www.bilibili.com/blackboard/activity-xxx.html"},
    {"name": "艺人阵容", "url": "https://www.bilibili.com/blackboard/xxx.html"}
  ],
  "card_title": "哔哩哔哩大年初一联欢会",
  "card_subtitle": "2月17日18:30 直播开启"
}
```

### 3. Cookie/认证信息
```json
{
  "buvid3": "xxx",
  "buvid4": "xxx",
  "uid": "9386",
  "mng-bilibili": "xxx",
  "mng-go": "xxx",
  "SecurityProxySessionID": "xxx"
}
```

## 核心功能模块

### 模块1：物料准备

#### 1.1 图片上传
```bash
# 调用B站上传接口获取URL
curl -X POST 'https://upload.bilibili.com/x/upload/web' \
  -F 'file=@preheat_card.jpg' \
  -F 'category=archive' \
  -H 'Cookie: buvid3=xxx'
```

**返回示例**：
```json
{
  "code": 0,
  "data": {
    "url": "http://i0.hdslb.com/bfs/archive/xxx.jpg"
  }
}
```

#### 1.2 物料ID预生成
- 顶bar氛围图：183048, 183050, 183051
- 特殊小卡：通过API创建后获取
- PGC卡：复用已有剧集页ID

### 模块2：API配置

#### 2.1 创建特殊小卡（异化卡）

**API端点**：`POST https://manager.bilibili.co/x/admin/feed/card/alienation/add`

**请求参数**：
```json
{
  "id": 0,
  "title": "哔哩哔哩大年初一联欢会",
  "type": "alienation",
  "jump": {
    "jump_url": "https://www.bilibili.com/blackboard/xxx.html",
    "is_jump": 1,
    "countdown_jump_url": "",
    "countdown_is_jump": 0
  },
  "extra_info": {
    "is_show_title": false,
    "is_avoidance": true,
    "content": [],
    "publish_status": 1
  },
  "cover": {
    "cover_type": 2,
    "cover_pic_url": "http://i0.hdslb.com/bfs/archive/xxx.jpg",
    "theme_color": "#1f082f",
    "countdown_time": 0,
    "button_type": 1
  }
}
```

**响应处理**：
- 成功：记录 `card_id` 用于后续投放
- 失败：记录错误日志，人工介入

#### 2.2 创建导航卡

**API端点**：`POST https://manager.bilibili.co/x/admin/feed/card/navigation/add`

**配置界面说明**：

| 配置项 | 参数 | 说明 |
|-------|------|------|
| 卡片类型 | `type` | 固定 `3` (图文导航卡) |
| 卡片标题 | `title` | 后台定位用，不对用户展示 |
| 卡片模式 | `navigation.module_count` | 节点数量：2/3/4/5/6/8/10 |
| 卡片样式 | `style_type` | 节点背景图/自定义图/顶bar/金刚位 |
| 节点色 | `cover.color_type` | 1-8 对应8种预设颜色 |
| 展示文案 | `pic_children[i].title` | 建议2-4字，最多8字 |
| 跳转链接 | `pic_children[i].re_value` | URL地址 |
| 跳转类型 | `pic_children[i].re_type` | 1=URL, 2=视频, 3=专栏, 4=活动, 5=话题 |

**4种样式配置**：

1. **节点背景图样式**（8色任选）
```json
{
  "type": 3,
  "title": "导航卡-样式一",
  "cover": {
    "cover_type": 2,
    "color_type": 1,  // 1=紫, 2=蓝, 3=青, 4=绿, 5=黄绿, 6=黄, 7=粉, 8=淡紫
    "sun_pic": "",
    "night_pic": ""
  },
  "navigation": {
    "module_count": 4,
    "pic_children": [
      {"title": "嘉宾", "re_type": 1, "re_value": "https://...", "deletable": 0},
      {"title": "节目单", "re_type": 1, "re_value": "https://...", "deletable": 0}
    ]
  }
}
```

2. **节点自定义图样式**（上传背景图）
```json
{
  "type": 3,
  "title": "导航卡-样式二",
  "cover": {
    "cover_type": 2,
    "sun_pic": "http://i0.hdslb.com/bfs/archive/custom_bg.jpg",  // 尺寸: 1053×204
    "night_pic": "http://i0.hdslb.com/bfs/archive/custom_bg.jpg"
  },
  "navigation": {
    "module_count": 4,
    "pic_children": [...]
  }
}
```
**图片规格**：1053×204，JPG/PNG，≤5M

3. **顶bar背景图样式**
```json
{
  "type": 3,
  "title": "导航卡-顶bar",
  "cover": {
    "cover_type": 2,
    "color_type": 3  // 选用青色
  }
}
```

4. **【金刚位样式】**（每个按钮独立背景图）

   这是新增加的卡片样式，每个导航按钮需要独立上传背景图。

   **配置特点**：
   - 每个 `pic_children` 项需要单独配置 `pic_url`（背景图）
   - 不依赖 `cover.color_type`，每个按钮用自己的图
   - 图片规格：1053×204，JPG/PNG，≤5M

   **配置示例**：
   ```json
   {
     "type": 3,
     "title": "导航卡-金刚位",
     "cover": {
       "cover_type": 2
       // 注意：金刚位样式不需要设置 color_type
     },
     "navigation": {
       "module_count": 4,
       "pic_children": [
         {
           "title": "嘉宾",
           "re_type": 1,
           "re_value": "https://www.bilibili.com/blackboard/xxx.html",
           "pic_url": "http://i0.hdslb.com/bfs/archive/btn1_bg.jpg",  // 按钮1背景图
           "deletable": 0
         },
         {
           "title": "节目单",
           "re_type": 1,
           "re_value": "https://www.bilibili.com/blackboard/yyy.html",
           "pic_url": "http://i0.hdslb.com/bfs/archive/btn2_bg.jpg",  // 按钮2背景图
           "deletable": 0
         },
         {
           "title": "二创",
           "re_type": 1,
           "re_value": "https://www.bilibili.com/topic/zzz.html",
           "pic_url": "http://i0.hdslb.com/bfs/archive/btn3_bg.jpg",  // 按钮3背景图
           "deletable": 0
         },
         {
           "title": "讨论",
           "re_type": 1,
           "re_value": "https://www.bilibili.com/v/topic/detail?topic_id=xxx",
           "pic_url": "http://i0.hdslb.com/bfs/archive/btn4_bg.jpg",  // 按钮4背景图
           "deletable": 0
         }
       ]
     }
   }
   ```

   **金刚位 vs 其他样式对比**：

   | 样式 | 背景图配置位置 | 颜色/图片 |
   |------|---------------|-----------|
   | 节点背景图 | `cover.color_type` | 8色任选 |
   | 节点自定义图 | `cover.sun_pic/night_pic` | 统一背景图 |
   | 顶bar背景图 | `cover.color_type` | 8色任选 |
   | **【金刚位】** | **每个按钮的 `pic_url`** | **每个按钮独立图** |

**节点色对照表**：
| color_type | 颜色 | 色值 |
|-----------|------|------|
| 1 | 紫色 | #8B7CB3 |
| 2 | 蓝色 | #6B8EC7 |
| 3 | 青色 | #7AB8C7 |
| 4 | 绿色 | #7BC4A8 |
| 5 | 黄绿 | #B8C47B |
| 6 | 黄色 | #C4A87B |
| 7 | 粉色 | #C47B8E |
| 8 | 淡紫 | #B8A8C4 |

**跳转类型对照**：
| re_type | 含义 | 示例值 |
|---------|------|--------|
| 1 | URL链接 | `https://www.bilibili.com/...` |
| 2 | 视频 | 视频URL或BV号 |
| 3 | 专栏 | 专栏URL |
| 4 | 活动 | 活动页面URL |
| 5 | 话题 | `https://www.bilibili.com/v/topic/detail?topic_id=xxx` |

**完整配置示例**（见 `materials/navigation_card.yaml`）

#### 2.3 APP 特殊小卡

**API端点**：`POST https://manager.bilibili.co/x/admin/ai/mgr/basic/special/add`

**配置界面说明**：

| 配置项 | 参数 | 说明 |
|-------|------|------|
| 卡片类型 | `card` | 固定 `1` (特殊小卡) |
| 标题 | `title` | 30字以内，中英字符均计入 |
| 描述 | `desc` | 10字以内，中英字符均计入 |
| 卡片封面 | `cover` | 1000×625，PNG/JPG/JPEG，≤5M |
| 单列小图封面 | `scover` | 336×336，PNG/JPG/JPEG，≤5M（选填） |
| GIF封面 | `gifcover` | 640×400，GIF，≤4M（选填） |
| 跳转类型 | `re_type` | 0=URL, 1=视频, 2=专栏, 3=活动, 4=话题, 5=空间 |
| 跳转链接 | `re_value` | URL地址（不含空格） |
| 预约ID | `reserve_id` | 活动/直播预约ID（选填） |
| 角标文字 | `corner` | 4字以内，重大项目使用 |
| 强化角标 | `info` | 开关+图案上传 |

**图片规格**：

| 图片类型 | 尺寸 | 格式 | 大小限制 | 必填 |
|---------|------|------|---------|------|
| 卡片封面 | 1000×625 | PNG/JPG/JPEG | ≤5M | ✅ 是 |
| 单列小图封面 | 336×336 | PNG/JPG/JPEG | ≤5M | ❌ 否 |
| GIF封面 | 640×400 | GIF | ≤4M | ❌ 否 |

**配置示例**：
```json
{
  "card": 1,
  "title": "2026哔哩哔哩大年初一联欢会",
  "desc": "2月17日直播开启",
  "cover": "http://i0.hdslb.com/bfs/archive/cover_1000x625.jpg",
  "scover": "http://i0.hdslb.com/bfs/archive/scover_336x336.jpg",
  "gifcover": "http://i0.hdslb.com/bfs/archive/gifcover_640x400.gif",
  "re_type": 3,
  "re_value": "https://www.bilibili.com/blackboard/era/xxx.html",
  "corner": "直播中",
  "reserve_id": 12345678
}
```

**注意事项**：
- 标题和描述有字数限制，中英字符均计入字数
- 跳转链接不能包含空格字符
- 角标文字建议4字以内，用于重大项目，一般活动不建议使用
- GIF封面和单列小图封面为选填项

**完整配置示例**（见 `materials/app_special_card.yaml`）

#### 2.4 WEB 特殊小卡

**API端点**：`POST https://manager.bilibili.co/x/admin/feed/search/web/card/add`

**配置界面说明**：

| 配置项 | 参数 | 说明 |
|-------|------|------|
| 卡片类型 | `type` | `1`=特殊小卡, `2`=游戏卡 |
| 标题 | `title` | 30字以内，中英字符均计入 |
| 描述 | `desc` | 30字以内，中英字符均计入 |
| 卡片封面 | `cover` | 520×300，PNG/JPG/JPEG，≤5M |
| 跳转类型 | `re_type` | 0=无, 1=URL, 2=视频, 3=直播, 4=专栏, 5=活动 |
| 跳转链接 | `re_value` | URL地址（不含空格） |
| 角标文字 | `corner` | 4字以内，重大项目使用 |

**图片规格**：

| 图片类型 | 尺寸 | 格式 | 大小限制 | 必填 |
|---------|------|------|---------|------|
| 卡片封面 | 520×300 | PNG/JPG/JPEG | ≤5M | ✅ 是 |

**配置示例**：
```json
{
  "type": 1,
  "title": "2026哔哩哔哩大年初一联欢会",
  "desc": "2月17日18:30直播开启",
  "cover": "http://i0.hdslb.com/bfs/archive/web_cover_520x300.jpg",
  "re_type": 5,
  "re_value": "https://www.bilibili.com/blackboard/era/xxx.html",
  "corner": "直播中"
}
```

**APP端 vs Web端对比**：

| 配置项 | APP端 | Web端 |
|-------|-------|-------|
| 标题限制 | 30字 | 30字 |
| 描述限制 | 10字 | 30字 |
| 封面尺寸 | 1000×625 | 520×300 |
| 单列小图封面 | ✅ 支持 | ❌ 不支持 |
| GIF封面 | ✅ 支持 | ❌ 不支持 |
| 预约ID | ✅ 支持 | ❌ 不支持 |
| 角标文字 | ✅ 支持 | ✅ 支持 |

**完整配置示例**（见 `materials/web_special_card.yaml`）

#### 2.5 OGV 结构化聚合卡

**API端点**：`POST https://manager.bilibili.co/x/admin/feed/card/structured/ogv/add`

**三种卡片样式**：

| 样式 | 富态内容模块 | 聚合内容模块 | 适用场景 |
|------|-------------|-------------|---------|
| **富态内容聚合卡** | ✅ 有 | ✅ 有 | 复杂内容展示 |
| **聚合卡** | ❌ 无 | ✅ 有 | 纯内容列表 |
| **富态内容卡** | ✅ 有 | ❌ 无 | 单内容展示 |

**配置界面说明**：

| 配置项 | 参数 | 说明 |
|-------|------|------|
| 卡片样式 | `card_style` | 1=富态内容聚合卡, 2=聚合卡, 3=富态内容卡 |
| 卡片标题 | `title` | 15字以内，后台用，用户不可见 |
| **富态内容-标题** | `richtext.title` | 15字以内，用户可见，非必填 |
| **内容类型** | `richtext.child_type` | 18=PGC单卡, 9=OGV-inline, 19=漫画 |
| **inline标题** | `richtext.inline_title_type` | 0=不展示, 1=仅内容, 2=展示标题区 |
| **内容id** | `richtext.child_value` | ssid/epid/comic_id |
| **聚合内容-标题** | `aggregation.group_title` | 15字以内，用户可见，必填 |
| **结构化筛选** | `aggregation.filter_level` | 0=无, 1=1级, 2=2级 |
| **最大展示行数** | `aggregation.display_rows` | 1=1行, 2=2行 |
| **内容** | `aggregation.group_content` | 类型,英文逗号,ID，一行一条 |

**内容类型对照**：

| 类型值 | 名称 | ID字段 | 示例 |
|-------|------|--------|------|
| 18 | PGC单卡 | ssid | 2801753 |
| 9 | OGV-inline | epid | 2801755 |
| 19 | 漫画 | comic_id | 36970 |

**批量添加格式**：
```
OGV,1234
OGV,2345
漫画,36970
```

**配置示例**（富态内容聚合卡）：
```json
{
  "title": "笑晚OGV富态聚合卡",
  "card_style": 1,
  "richtext": {
    "title": "春晚正片",
    "child_type": 9,
    "child_value": "2801755",
    "inline_title_type": 1
  },
  "aggregation": {
    "group_title": "春晚系列内容",
    "filter_level": 0,
    "display_rows": 2,
    "group_content": [
      {"child_type": 9, "child_value": "2801753"},
      {"child_type": 9, "child_value": "2801754"},
      {"child_type": 19, "child_value": "36970"}
    ]
  }
}
```

**完整配置示例**（见 `materials/ogv_aggregate_card.yaml`）

#### 2.6 搜索干预投放

**API端点**：`POST https://manager.bilibili.co/x/admin/manager/search/spread/app/add`

**请求参数**：
```json
{
  "card": 2,
  "search_group": "main_search",
  "plat_ver": [
    {"plat": "0", "conditions": "gt", "build": "5210020"},
    {"plat": "1", "conditions": "gt", "build": "6510"}
  ],
  "plan_id": 0,
  "group_id": 166,
  "labels": ["12"],
  "card_type": 31,
  "batch_data": [
    {
      "id": "187836",
      "position": 1,
      "cover": "{\"cover_type\":2,\"cover_pic_url\":\"\",\"theme_color\":\"#d53221\",...}",
      "is_cycle": 0
    }
  ],
  "is_cycle": 0,
  "queries": ["笑晚", "2026笑晚"],
  "start_time": 1776700800,
  "end_time": 1776704400,
  "rec_reason": "",
  "apply_reason": "自动投放",
  "extra_info": {...}
}
```

**关键字段说明**：
| 字段 | 类型 | 说明 |
|------|------|------|
| `card` | int | 固定值 2 |
| `search_group` | string | 搜索分组，固定 "main_search" |
| `plat_ver` | array | 平台版本限制 |
| `group_id` | int | 业务组ID，如 166 |
| `labels` | array | 标签，如 ["12"] |
| `card_type` | int | 卡片类型，如 31 |
| `batch_data` | array | 投放批次数据，包含卡片ID、位置、封面配置 |
| `queries` | array | 搜索词列表 |
| `start_time` | int | 开始时间戳 |
| `end_time` | int | 结束时间戳 |

**查询列表 API**：`GET https://manager.bilibili.co/x/admin/manager/search/spread/list`

### 模块3：批量投放

#### 3.1 配置模板
```yaml
# config.yaml
project:
  name: "哔哩哔哩大年初一联欢会"
  
materials:
  topbar:
    preheat: {id: 183048, file: "preheat_topbar.jpg"}
    live: {id: 183050, file: "live_topbar.jpg"}
    vod: {id: 183051, file: "vod_topbar.jpg"}
  
  cards:
    - type: "alienation"
      phase: "preheat"
      file: "preheat_card.jpg"
      url: "https://www.bilibili.com/blackboard/xxx.html"
    
interventions:
  - word_type: "项目词"
    queries: ["笑晚", "2026笑晚", "b站笑晚"]
    phases:
      preheat:
        app: [{pos: "rk1", card: 183048}, {pos: "rk3", up主卡: "official"}]
        web: [{pos: "rk1", card: "special_appointment"}]
      live:
        app: [{pos: "rk1", card: 183050}]
```

#### 3.2 执行流程

```bash
# 1. 上传所有图片
python upload_materials.py --config config.yaml

# 2. 创建所有卡片
python create_cards.py --config config.yaml

# 3. 投放搜索干预
python deploy_interventions.py --config config.yaml

# 4. 验证投放结果
python verify_deployment.py --config config.yaml
```

### 模块4：结果验证

#### 4.1 API验证
```bash
# 查询干预配置状态
curl 'https://manager.bilibili.co/x/admin/search/intervention/list?query=笑晚'
```

#### 4.2 效果验证
- 搜索测试：模拟搜索词，验证返回结果
- 截图对比：与预期配置对比

## 安全与权限

### Cookie管理
- Cookie存储在加密文件（如 `~/.bilibili_cookies.enc`）
- 定期更新（设置提醒）
- 不记录敏感信息到日志

### 操作审计
- 记录所有API调用
- 保留配置变更历史
- 支持回滚操作

## 错误处理

### 常见错误
| 错误码 | 含义 | 处理方案 |
|-------|------|---------|
| -101 | Cookie失效 | 提示更新Cookie |
| -403 | 权限不足 | 检查账号权限 |
| -500 | 系统错误 | 重试或人工介入 |
| 物料尺寸不符 | 图片不符合规范 | 自动裁剪或提示 |

### 重试机制
- 网络错误：3次指数退避重试
- API限流：等待后重试
- 最终失败：记录到待处理队列

## 输出交付物

### 1. 投放报告
```markdown
# 哔哩哔哩大年初一联欢会 搜索干预投放报告

## 投放时间：2026-01-27 10:00:00

## 物料创建
| 类型 | 名称 | ID | 状态 |
|-----|------|-----|------|
| 特殊小卡 | 预热预约卡 | 162560 | ✅ 成功 |
| 导航卡 | 笑晚导航 | 22413 | ✅ 成功 |

## 搜索干预配置
| 词包 | 平台 | 阶段 | 位次 | 物料ID | 状态 |
|-----|------|------|------|--------|------|
| 项目词 | APP | 预热期 | rk1 | 183048 | ✅ 已生效 |

## 异常记录
- 无
```

### 2. 物料清单（含真实ID）
```json
{
  "materials": {
    "preheat_topbar": {"id": 183048, "url": "http://i0.hdslb.com/xxx.jpg"},
    "preheat_card": {"id": 162560, "url": "http://i0.hdslb.com/yyy.jpg"}
  }
}
```

### 3. 验证截图
- 搜索干预后台配置截图
- 客户端效果截图

## 使用示例

### 步骤0：配置 Cookie 自动管理（⚠️ 必需前置步骤）

**必须先完成此步骤，否则后续 API 调用会因 Cookie 过期而失败。**

```bash
cd ~/.openclaw/workspace/skills/bilibili-search-intervention-auto

# 1. 安装依赖（首次）
pip3 install cryptography

# 2. 安装定时任务（每天自动检查和更新 Cookie）
./cron_manager.sh install

# 3. 查看状态确认安装成功
./cron_manager.sh status

# 预期输出：
# ✅ 定时任务: 已安装
# 任务详情:
#   0 9,18 * * * /Users/.../check_cookie.sh ...
# 🔐 Cookie 状态:
#   文件存在: 是
#   有效性:   ✅ 有效
```

**首次使用 Chrome Cookie 提取需要授权**：
1. 确保 Chrome 已登录 B站管理后台
2. 运行 `python3 extract_chrome_cookie.py`
3. 在弹出的 Keychain 窗口点击"始终允许"
4. 验证 Cookie 是否有效：`./cron_manager.sh status`

### 步骤1：准备配置文件
```bash
# 创建项目配置目录
mkdir -p ~/projects/笑晚2026/config
mkdir -p ~/projects/笑晚2026/materials

# 放置图片物料
cp preheat_*.jpg ~/projects/笑晚2026/materials/

# 创建配置文件
cat > ~/projects/笑晚2026/config/project.yaml << 'EOF'
project:
  name: "哔哩哔哩大年初一联欢会"
  short_name: "笑晚"
  level: "S+"
  
time:
  preheat: "2026-01-27T10:00:00"
  live_start: "2026-02-17T18:30:00"
  live_end: "2026-02-17T22:30:00"
  vod_end: "2026-03-17T23:59:59"
EOF
```

### 步骤2：执行自动投放
```bash
# 运行自动投放脚本
openclaw run bilibili-search-intervention-auto \
  --project ~/projects/笑晚2026 \
  --cookie-file ~/.bilibili_cookies.enc \
  --dry-run  # 先预览，不实际执行

# 确认无误后执行
openclaw run bilibili-search-intervention-auto \
  --project ~/projects/笑晚2026 \
  --cookie-file ~/.bilibili_cookies.enc
```

### 步骤3：验证结果
```bash
# 生成验证报告
openclaw run bilibili-search-intervention-verify \
  --project ~/projects/笑晚2026 \
  --output ~/projects/笑晚2026/report.md
```

## 模块5：Cookie 自动管理

自动检查和更新 Cookie，确保 API 调用始终有效。这是系统的核心基础设施，必须先配置好才能进行物料创建和投放操作。

### 5.1 功能特性

- ✅ **自动检查**：每天定时验证 Cookie 有效性
- 🔄 **自动提取**：Cookie 过期时自动从 Chrome 获取新 Cookie
- 📝 **手动备份**：自动提取失败时可手动更新
- 📧 **状态报告**：检查日志记录每次验证结果

### 5.2 定时任务设置（必需）

首次使用前必须安装定时任务：

```bash
cd ~/.openclaw/workspace/skills/bilibili-search-intervention-auto

# 1. 安装依赖（首次）
pip3 install cryptography

# 2. 安装定时任务（每天9:00和18:00自动检查）
./cron_manager.sh install

# 3. 查看状态确认安装成功
./cron_manager.sh status
```

**定时任务详情**：
- **执行频率**：每天 09:00 和 18:00
- **检查内容**：验证 Cookie 是否能正常调用管理后台 API
- **自动处理**：如过期，自动从 Chrome 提取新 Cookie
- **日志位置**：`/tmp/bili_cookie_check.log`

### 5.3 定时任务管理命令

```bash
# 查看当前状态（Cookie是否有效、任务是否运行）
./cron_manager.sh status

# 立即运行一次检查
./cron_manager.sh run-now

# 查看最近检查日志
./cron_manager.sh logs

# 卸载定时任务（如不再需要）
./cron_manager.sh uninstall
```

### 5.4 Cookie 自动提取（从 Chrome）

系统会自动从 Chrome 浏览器提取已登录的 B站管理后台 Cookie：

**工作原理**：
```
定时任务触发 → 检查Cookie有效性 → 如过期 → 从Chrome提取新Cookie → 保存到cookie.json
```

**依赖**：
- macOS Keychain 访问权限（首次需要授权）
- Python cryptography 库

**首次使用授权**：
1. 运行提取脚本时会弹出 Keychain 授权窗口
2. 点击"始终允许"访问 Chrome Safe Storage
3. 授权一次后，之后自动提取无需再授权

### 5.5 手动更新（备用方案）

如果自动提取失败，使用手动方式：

```bash
./auto_update_cookie.sh
```

然后按提示粘贴 Chrome 开发者工具中复制的 Cookie 信息。

### 5.6 Cookie 有效期参考

| Cookie | 有效期 | 说明 |
|--------|--------|------|
| `_AJSESSIONID` | 24小时 | 会话凭证，最容易过期 |
| `mng-bilibili` | 7天 | 管理后台凭证 |
| `mng-go` | 7天 | API 调用凭证 |
| `SecurityProxySessionID` | 与登录态同步 | 安全代理会话 |
| `buvid3/4` | 长期有效 | 设备标识 |

### 5.7 相关文件清单

| 文件 | 用途 | 是否必需 |
|------|------|---------|
| `cookie.json` | 存储当前有效 Cookie | ✅ 必需 |
| `cron_manager.sh` | 定时任务管理主控 | ✅ 必需 |
| `check_cookie.sh` | Cookie 有效性检查 | ✅ 必需 |
| `auto_update_cookie.sh` | 自动/手动更新 Cookie | ✅ 必需 |
| `extract_chrome_cookie.py` | 从 Chrome 提取 Cookie | ✅ 必需 |
| `COOKIE_README.md` | Cookie 管理详细文档 | 📖 参考 |

### 5.8 故障排查

| 问题 | 检查项 | 解决方案 |
|------|--------|---------|
| Cookie 检查失败 | 定时任务是否运行 | `./cron_manager.sh status` |
| 自动提取失败 | Chrome 是否已登录 | 确保 Chrome 登录了管理后台 |
| Keychain 拒绝访问 | 授权状态 | 运行 `extract_chrome_cookie.py` 重新授权 |
| 权限不足 | Cookie 是否过期 | `./auto_update_cookie.sh` 手动更新 |

---

## 附录：示例数据

skill 包含大量真实物料示例数据，供配置参考：

### 按创建人分类的物料数据

路径: `materials/examples/by_creator/`

#### 综艺-晚会

| 创建人 | 导航卡 | APP特殊小卡 | WEB特殊小卡 | OGV专题卡旧版 | 小计 |
|-------|--------|------------|------------|--------------|------|
| **weijiaxing** | 15 | 19 | 2 | 4 | **40** |
| **wumengjiao** | 5 | - | - | - | **5** |
| **wangzihan07** | 3 | - | - | - | **3** |
| **v_yangyaping** | - | 4 | - | 14 | **18** |

#### 动画-拜年纪

| 创建人 | 导航卡 | APP特殊小卡 | WEB特殊小卡 | OGV专题卡旧版 | 小计 |
|-------|--------|------------|------------|--------------|------|
| **sunshiqi01** | 1 | 1 | - | 5 | **7** |
| **tanqisheng** | 2 | 9 | 1 | - | **12** |

#### 动画-萌战

| 创建人 | 导航卡 | APP特殊小卡 | WEB特殊小卡 | OGV专题卡旧版 | 小计 |
|-------|--------|------------|------------|--------------|------|
| **yangziwei02** | 4 | - | - | - | **4** |

#### 国创-凸变英雄

| 创建人 | 导航卡 | APP特殊小卡 | WEB特殊小卡 | OGV专题卡旧版 | 小计 |
|-------|--------|------------|------------|--------------|------|
| **qiweijing** | 2 | - | - | - | **2** |
| **huangminyuan01** | 1 | - | - | 14 | **15** |

#### 纪录片-五一开放周

| 创建人 | 导航卡 | APP特殊小卡 | WEB特殊小卡 | OGV专题卡旧版 | 小计 |
|-------|--------|------------|------------|--------------|------|
| **maruyin** | 2 | - | - | 1 | **3** |

#### 影娱-行业合作-迪士尼专项

| 创建人 | 导航卡 | APP特殊小卡 | WEB特殊小卡 | OGV专题卡旧版 | 小计 |
|-------|--------|------------|------------|--------------|------|
| **humin04** | 20 | 3 | 10 | - | **33** |

**总计**: 12 个创建人，142+ 条真实物料数据

### 其他示例数据

路径: `materials/examples/`

| 目录 | 内容 |
|------|------|
| `alienation/` | 异化卡配置示例（倒计时、顶Bar、氛围图） |
| `navigation/` | 导航卡示例 |
| `app_special/` | APP特殊小卡示例 |
| `web_special/` | WEB特殊小卡示例 |
| `ogv/` | OGV聚合卡示例 |
| `ogv_topic_old/` | OGV专题卡旧版示例 |
| `fetched/` | API批量获取的原始数据 |

### 使用示例数据

```bash
cd ~/.openclaw/workspace/skills/bilibili-search-intervention-auto/materials

# 查看 weijiaxing 的所有导航卡
cat examples/by_creator/navigation_weijiaxing.json | jq '.items[].title'

# 查看特定导航卡详情
cat examples/by_creator/navigation_weijiaxing.json | jq '.items[] | select(.card_id == 183058)'
```

---

## 待解决问题

### 问题1：图片上传
- B站图片上传需要特定接口
- 可能需要处理水印、压缩

### 问题2：Cookie有效期
- Cookie会过期，需要自动刷新或提醒

### 问题3：API限流
- 批量操作可能触发限流，需要控制速率

### 问题4：权限校验
- 不同账号权限不同，需要提前检查

## 开发计划

### Phase 1（MVP）
- [ ] 单物料上传功能
- [ ] 单卡片创建功能
- [ ] 单干预投放功能

### Phase 2
- [ ] 批量上传
- [ ] 配置文件支持
- [ ] 自动验证

### Phase 3
- [ ] 完整项目自动化
- [ ] 定时任务支持
- [ ] 异常自动处理

---

**注意**：此 skill 涉及 B站内部系统 API，需要：
1. 有效的管理后台权限
2. 有效的登录 Cookie
3. 遵守 B站操作规范