# 搜索干预物料创建接口

## 异化卡 (Alienation Card)

**统一接口**: `POST https://manager.bilibili.co/x/admin/feed/card/alienation/add`

异化卡支持：
- ✅ 带内容区（最多5个子模块）或 纯氛围图
- ✅ 3种氛围图样式：氛围图(占高)、顶Bar(不占高)、倒计时

---

## 氛围图样式

| 模式 | cover_type | 说明 | 图片尺寸 |
|------|-----------|------|---------|
| topbar | 1 | 顶Bar（不占高），搜索结果页顶部展示 | 1920×540 |
| atmosphere | 2 | 氛围图（占高），搜索结果页中部展示 | 1920×738 |
| countdown | 3 | 倒计时，带倒计时功能和预约按钮 | 1920×738/816 |

---

## 使用方法

### 创建脚本

```bash
cd ~/.openclaw/workspace/skills/bilibili-search-intervention-auto/materials
python3 create_alienation.py [参数]
```

### 1. 纯氛围图（无内容区）

#### 顶Bar（不占高）
```bash
python3 create_alienation.py \
  --mode topbar \
  --title "XX晚会预热顶Bar" \
  --pic-url "http://i0.hdslb.com/bfs/archive/xxx.jpg" \
  --color "#1f082f"
```

#### 氛围图（占高）
```bash
python3 create_alienation.py \
  --mode atmosphere \
  --title "XX晚会预热氛围图" \
  --pic-url "http://i0.hdslb.com/bfs/archive/xxx.jpg" \
  --color "#FF6B9D"
```

#### 倒计时
```bash
python3 create_alienation.py \
  --mode countdown \
  --title "XX晚会倒计时" \
  --pic-url "http://i0.hdslb.com/bfs/archive/xxx.jpg" \
  --color "#FF6B9D" \
  --countdown-time 1739782800
```

### 2. 带内容区的异化卡

#### 顶Bar + 内容区
```bash
python3 create_alienation.py \
  --mode topbar \
  --title "春晚异化卡" \
  --pic-url "http://i0.hdslb.com/bfs/archive/xxx.png" \
  --color "#1f082f" \
  --content content_5items.json
```

#### 氛围图 + 内容区
```bash
python3 create_alienation.py \
  --mode atmosphere \
  --title "XX晚会异化卡" \
  --pic-url "http://i0.hdslb.com/bfs/archive/xxx.jpg" \
  --color "#FF6B9D" \
  --content content_5items.json
```

### 3. 使用配置文件

```bash
python3 create_alienation.py --config alienation_card_config.json
```

---

## 参数说明

### 通用参数

| 参数 | 必填 | 说明 |
|------|------|------|
| `--mode` | ✅ | 氛围图样式: atmosphere/topbar/countdown |
| `--title` | ✅ | 卡片标题（运营定位用，不对外展示） |
| `--pic-url` | ✅ | 图片URL |
| `--color` | ✅ | 主题色（如 #FF6B9D） |
| `--content` | ❌ | 内容区配置文件（JSON），带内容区时使用 |
| `--jump-url` | ❌ | 点击跳转链接 |
| `--is-jump` | ❌ | 是否可点击: 0=否, 1=是 |
| `--fold-mode` | ❌ | 折叠模式: 0=无折叠, 1=有折叠（默认） |
| `--countdown-time` | ❌ | 倒计时时间戳（秒级，仅countdown模式） |
| `--config` | ❌ | 完整配置文件（JSON） |

### 内容区子项参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `child_type` | int | 子类型: 14=视频, 16=专题, 18=OGV, 20=卡片, 29=合集, 33=其他 |
| `child_value` | string | 子内容ID/值 |
| `child_title_style` | int | 标题样式: 0=默认, 2=特殊 |
| `child_game_style` | int | 游戏样式: 0=默认, 1=游戏, 2=特殊游戏 |
| `child_hang_style` | int | 行样式: 0=单行, 1=多行, 2=特殊 |
| `publish_status` | int | 发布状态: 0=草稿, 1=已发布 |
| `is_fold` | bool | 是否折叠 |

### 折叠模式

| 值 | 说明 |
|----|------|
| `0` | 无折叠 |
| `1` | 有折叠 |
| `2` | 增强折叠模式 |

### 额外信息参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `is_avoidance` | bool | true=禁用自然召回(只显示干预卡片), false=保留自然召回(干预+搜索结果) |
| `is_show_title` | bool | 是否显示标题 |
| `publish_status` | int | 0=草稿, 1=已发布 |

**is_avoidance 使用场景**:
- `true` (默认): 预热期/点播期，只展示干预卡片
- `false`: 直播期，保留搜索自然结果，干预卡片+自然结果混排

---

## 内容区配置示例

### 5模块示例 (content_5items.json)

```json
[
  {"child_type": 20, "child_value": "183633", "child_title_style": 0},
  {"child_type": 16, "child_value": "115955879382903", "child_title_style": 2},
  {"child_type": 29, "child_value": "1467002680"},
  {"child_type": 14, "child_value": "501554611"},
  {"child_type": 33, "child_value": "183492"}
]
```

### 完整配置示例 (alienation_card_config.json)

```json
{
  "title": "春晚异化卡",
  "mode": "topbar",
  "pic_url": "http://i0.hdslb.com/bfs/archive/xxx.png",
  "theme_color": "#1f082f",
  "content": [
    {"child_type": 20, "child_value": "183633"},
    {"child_type": 16, "child_value": "115955879382903"},
    {"child_type": 29, "child_value": "1467002680"},
    {"child_type": 14, "child_value": "501554611"},
    {"child_type": 33, "child_value": "183492"}
  ]
}
```

---

## 内容区子类型说明

| child_type | 含义 | 示例 |
|-----------|------|------|
| 6 | 论坛/社区/课程 | 【影游小站】【学OpenClaw】|
| 14 | 视频/稿件 | 具体视频ID |
| 16 | 专题/活动 | 活动页面ID |
| 17 | 特殊内容 | 待确认 |
| 18 | OGV/剧集 | 剧集/电影ID |
| 20 | 卡片/模块 | 卡片ID |
| 29 | 合集 | 合集ID |
| 32 | 游戏小站 | 【月亮计划】【特摄】【鸣潮】|
| 33 | 其他/自定义 | 自定义内容 |

---

## 响应结果

创建成功返回：
```json
{
  "code": 0,
  "data": {
    "id": 162560
  }
}
```

结果会保存到 `alienation_{mode}_{id}.json` 文件。

---

## 常见问题

### Q1: 如何获取视频的 child_value？

视频使用 child_type=14，需要视频的 aid（不是BV号）：

```bash
# 方法1: 使用 bv2av 工具转换
python3 bv2av.py BV1xx411c7mD
# 输出: "child_value": "2"

# 方法2: 从视频页面URL获取
# 打开视频 https://www.bilibili.com/video/av170001
# av号 170001 就是 child_value
```

### Q2: 如何获取直播间ID？

直播间ID用于预约按钮（reserve_value）：

```
打开直播间: https://live.bilibili.com/12345
直播间ID就是: 12345
```

### Q3: 如何获取专题活动ID？

```
1. 登录B站管理后台
2. 进入【活动中心】
3. 找到对应活动，复制活动ID
4. 填入 child_value（child_type=16）
```

### Q4: 专题色应该填什么？

```bash
# 自动从图片获取
python3 get_theme_color.py --config my_card.json

# 或使用设计推荐的色值
"theme_color": "#D53221"
```

### Q5: 如何批量填写配置？

```bash
# 生成检查清单
python3 config_wizard.py --template my_card.json --checklist

# 或完全交互式填写
python3 config_wizard.py --template my_card.json --interactive
```

---

## 文件清单

| 文件 | 说明 |
|------|------|
| `create_alienation.py` | 统一创建脚本（支持所有模式） |
| `alienation_card.yaml` | 异化卡完整模板 |
| `alienation_card_config.json` | 完整配置示例 |
| `content_5items.json` | 5模块内容区示例 |
| `examples/alienation_183622_chunwan.json` | 春晚异化卡实际物料 |
| `examples/alienation_countdown_cny.json` | 倒计时模式实际物料 |

---

## 实际物料示例

### 春晚异化卡（物料ID: 183622）

**配置**: `examples/alienation_183622_chunwan.json`

**界面效果**:
- 顶部：顶Bar氛围图 "一起看春晚"
- 下方：5个Tab模块
  - 兴趣房间 (child_type=20)
  - 二创投稿 (child_type=16)
  - 春晚官方 (child_type=29)
  - 春节活动 (child_type=14)
  - 春晚话题 (child_type=33)
- 再下方：视频内容区

**使用示例**:
```bash
python3 create_alienation.py --config examples/alienation_183622_chunwan.json
```

### 倒计时模式（CNY春晚预热）

**配置**: `examples/alienation_countdown_cny.json`

**界面效果**:
```
┌─────────────────────────────┐
│ [倒计时氛围图] 11天09时50分12秒 │
│        [已预约 按钮]         │
├─────────────────────────────┤
│ 预约 │ 二创 │ 春节 │ 春晚 │  ← 4个Tab模块
│ 直播 │ 投稿 │ 活动 │ 话题 │
└─────────────────────────────┘
```

**核心配置**:
- `countdown_time`: Unix时间戳（秒级）
- `countdown_pic_url`: 倒计时氛围图
- `countdown_num_pic_url`: 倒计时数字框
- `countdown_num_color`: 数字颜色
- `countdown_time_color`: 时分秒颜色
- `button_type`: 3=预约按钮
- `reserve_type`: 2=直播
- `reserve_value`: 预约ID

**时间戳转换**:
```python
import datetime
dt = datetime.datetime.fromtimestamp(1771243200)
print(dt)  # 2026-02-17 20:00:00
```

**使用示例**:
```bash
python3 create_alienation.py --config examples/alienation_countdown_cny.json
```

### 顶Bar + OGV + 增强折叠（联欢会）

**配置**: `examples/alienation_topbar_ogv_fold.json`

**界面效果**:
- 顶部：顶Bar氛围图（不占高，1920×540）
- 下方：4个Tab模块（含折叠）
  - 卡片模块 (child_type=20, game_style=2)
  - OGV剧集 (child_type=18) ⭐ 新类型
  - 视频-特殊行样式 (child_hang_style=2)
  - 视频-折叠 (is_fold=true)

**新参数发现**:
- `child_type: 18` = OGV/剧集
- `child_game_style: 2` = 特殊游戏模式
- `child_hang_style: 2` = 特殊行样式
- `fold_mode: 2` = 增强折叠模式

**使用示例**:
```bash
python3 create_alienation.py --config examples/alienation_topbar_ogv_fold.json
```

### 倒计时 + 占高氛围图（联欢会预热）

**配置**: `examples/alienation_countdown_atmosphere.json`

**界面效果**:
- 顶部：倒计时氛围图（占高）
- 显示：倒计时时间 + 预约按钮
- 下方：4个Tab模块
  - 卡片模块
  - 特殊类型17 (child_type=17) ⭐ 新发现
  - 视频-特殊行样式
  - 视频-折叠

**倒计时目标**: 1771327800 = 2026-02-18 19:30:00

**使用示例**:
```bash
python3 create_alienation.py --config examples/alienation_countdown_atmosphere.json
```

### 占高氛围图-直播期（不禁用自然召回）

**配置**: `examples/alienation_atmosphere_live.json`

**关键区别**:
- `is_avoidance: false` - 不禁用前排垂类避让
- 这意味着自然召回的内容会显示在卡片下方
- 适用于直播期需要保留搜索自然结果的场景

**对比**:
```yaml
# 预热期/点播期 - 禁用自然召回
is_avoidance: true   # 只显示干预卡片

# 直播期 - 保留自然召回  
is_avoidance: false  # 显示干预卡片 + 自然搜索结果
```

### 论坛小站/游戏小站（child_type=6,32）

**配置示例**: `examples/fetched/`

**新发现类型**:
- `child_type=6` - 论坛/社区/课程
  - 【B站论坛】影游小站
  - 上B站学OpenClaw
  
- `child_type=32` - 游戏小站
  - 【B站论坛】月亮计划小站
  - 【B站论坛】特摄小站
  - 【B站论坛】鸣潮小站

**使用场景**: 游戏/社区/课程的专属入口卡片

---

## 搜索干预投放管理

### 接口信息
- **List**: `GET /x/admin/manager/search/spread/list`

### 参数说明

| 参数 | 说明 |
|------|------|
| `platform` | 1=APP, 2=WEB |
| `card_type` | 4=OGV, 6=导航卡, 17=特殊小卡 |
| `position` | -2=顶Bar, 1=rk1, 2=rk2, 4=rk4 |
| `deliver_status` | 0=待投放, 1=投放中, 2=已结束 |
| `check` | 1=待审核, 5=已通过 |
| `queries` | 搜索词列表 |

### 示例数据

```json
{
  "spread_id": 1263003,
  "card_type": 17,
  "title": "《鸣潮》3.2版本前瞻通讯",
  "queries": ["鸣潮3.2版本前瞻通讯"],
  "position": -2,
  "platform": 1,
  "start_time": "2026-03-13 19:00:00",
  "end_time": "2026-03-13 20:30:00",
  "deliver_status": 1,
  "check": 5
}
```

### 分析统计

从当前数据看出：
- **card_type=6** (导航卡) 是最常用的类型
- **position=4** (rk4) 是最常用的位置
- 主要投放平台是 **APP (platform=1)**

---

## 图片上传接口

### 接口信息
- **Upload**: `POST /x/admin/upload/file/upload/v2`

### 使用方法

#### 命令行
```bash
# 上传图片
python3 upload_image.py --file /path/to/image.png

# 指定存储桶
python3 upload_image.py --file image.jpg --bucket archive

# 预览模式（不实际上传）
python3 upload_image.py --file image.png --dry-run
```

#### Python 调用
```python
from upload_image import upload_image

url = upload_image("/path/to/image.png")
print(f"上传后的URL: {url}")
# 输出: http://i0.hdslb.com/bfs/archive/xxx.png
```

### 支持的格式
- image/jpeg
- image/png
- image/gif
- image/webp

### 响应示例
```json
{
  "code": 0,
  "data": {
    "url": "http://i0.hdslb.com/bfs/archive/xxx.png"
  }
}
```

---

## 配置参考文档

| 文档 | 内容 |
|------|------|
| **CONFIG_REFERENCE.md** | 完整的异化卡配置参数表格 |
| **alienation_template_fillable.json** | 可填写的配置模板（带步骤说明） |
| **color_analysis.md** | 专题色选择指南 |
| **simple_cards.md** | UP主卡/直播卡说明 |

---

## 快速开始（3步创建异化卡）

### 第1步：准备素材
```bash
# 上传封面图片
python upload_image.py --file cover.png
# 返回: http://i0.hdslb.com/bfs/archive/xxx.png
```

### 第2步：获取配置参数
```bash
# 方式A：使用向导
python config_wizard.py --template alienation_template_fillable.json

# 方式B：手动填写（参考 CONFIG_REFERENCE.md）
# 1. 填写cover_pic_url
# 2. 获取专题色: python get_theme_color.py --url 图片URL
# 3. 填写child_value（使用bv2av.py转换BV号）
```

### 第3步：创建卡片
```bash
python create_alienation.py --config my_card.json
```

---

## 完整接口列表

### 1. 物料创建接口（7种）

| 序号 | 卡片类型 | 模板文件 | 关键参数 | 数据量 |
|-----|---------|---------|---------|--------|
| 1 | **异化卡** | `alienation_card.yaml` | cover_type, child_type, is_avoidance | 588 |
| 2 | **导航卡** | `navigation_card.yaml` | pic_children, module_count | 1,658 |
| 3 | **APP特殊小卡** | `app_special_card.yaml` | re_type, cover, corner | 16万+ |
| 4 | **WEB特殊小卡** | `web_special_card.yaml` | re_type, corner(热搜) | 4万+ |
| 5 | **OGV聚合卡** | `ogv_aggregate_card.yaml` | child_type=9, group_content | - |
| 6 | **OGV专题卡(旧)** | `ogv_topic_card_old.yaml` | color, pgc_ids | 846 |
| 7 | **图片上传** | `image_upload.yaml` | content_type, bucket, file | - |

### 2. 直接使用（2种）

| 卡片类型 | 使用方式 | 说明 | 文档 |
|---------|---------|------|------|
| **UP主卡** | 直接录入 `up_mid` | 展示UP主信息 | `simple_cards.md` |
| **直播卡** | 直接录入 `room_id` | 展示直播间信息 | `simple_cards.md` |

### 3. 投放管理（1种）

| 接口 | 模板文件 | 关键参数 | 用途 |
|-----|---------|---------|------|
| **搜索干预投放** | `search_intervention_deployment.yaml` | spread_id, card_type, position, queries | 将物料配置到搜索词 |

---

## 使用工具脚本

| 脚本 | 功能 | 用法 |
|-----|------|------|
| `create_alienation.py` | 创建异化卡 | `python create_alienation.py --config xxx.json` |
| `upload_image.py` | 上传图片 | `python upload_image.py --file xxx.png` |
| `get_theme_color.py` | 自动获取专题色 | `python get_theme_color.py --config xxx.json` |
| `config_wizard.py` | 交互式配置向导 | `python config_wizard.py --template xxx.json` |
| `bv2av.py` | BV号转aid | `python bv2av.py BV1xx411c7mD` |
| `analyze_screenshot.py` | 截图反向分析 | `python analyze_screenshot.py --full` |
| `fetch_alienation_list.py` | 获取异化卡列表 | `python fetch_alienation_list.py --parse` |
| `fetch_navigation.py` | 获取导航卡列表 | `python fetch_navigation.py --list` |

---

## 示例文件目录

```
materials/
├── 模板文件（7个YAML）
│   ├── alienation_card.yaml
│   ├── navigation_card.yaml
│   ├── app_special_card.yaml
│   ├── web_special_card.yaml
│   ├── ogv_aggregate_card.yaml
│   ├── ogv_topic_card_old.yaml
│   └── search_intervention_deployment.yaml
│
├── 工具脚本（4个Python）
│   ├── create_alienation.py
│   ├── upload_image.py
│   ├── fetch_alienation_list.py
│   └── fetch_navigation.py
│
├── 使用文档（3个MD）
│   ├── README.md              # 本文档
│   ├── simple_cards.md        # UP主/直播卡说明
│   └── FETCH_LIST_README.md   # 列表获取说明
│
└── examples/                  # 示例文件（60+个）
    ├── alienation/            # 异化卡示例
    ├── navigation/            # 导航卡示例
    ├── app_special/           # APP特殊小卡示例
    ├── web_special/           # WEB特殊小卡示例
    ├── ogv/                   # OGV聚合卡示例
    ├── ogv_topic_old/         # OGV专题卡示例
    ├── fetched/               # 批量获取的示例
    └── intervention_deployment/ # 投放配置示例
```

---

## 关键参数速查

### 异化卡 cover_type
| 值 | 含义 | 尺寸 |
|---|------|------|
| 1 | 顶Bar（不占高） | 1920×540 |
| 2 | 氛围图（占高） | 1920×738 |
| 3 | 倒计时 | 1920×738/816 |

### 异化卡 child_type
| 值 | 含义 | 示例 |
|---|------|------|
| 6 | 论坛/社区/课程 | 【影游小站】【学OpenClaw】|
| 14 | 视频/稿件 | 具体视频ID |
| 16 | 专题/活动 | 活动页面ID |
| 17 | 特殊内容 | - |
| 18 | OGV/剧集 | 剧集/电影ID |
| 20 | 卡片/模块 | 卡片ID |
| 29 | 合集 | 合集ID |
| 32 | 游戏小站 | 【月亮计划】【特摄】|
| 33 | 其他/自定义 | 自定义内容 |

### 搜索干预位置
| 值 | 位置 |
|---|------|
| -2 | 顶Bar |
| 1 | rk1 |
| 2 | rk2 |
| 3 | rk3 |
| 4 | rk4 |
| 7 | rk7 |

---

## 快速开始（配置向导）

### 方法1: 使用交互式向导（推荐）

```bash
# 1. 启动配置向导
python3 config_wizard.py --template alienation_template_fillable.json

# 2. 按提示填写参数
# - 上传图片获取URL
# - 自动获取专题色
# - 填写直播间ID、活动ID等

# 3. 向导自动生成完整配置
```

### 方法2: 使用可填写模板

```bash
# 1. 复制模板
cp alienation_template_fillable.json my_card.json

# 2. 编辑模板，填写带 ★ 标记的参数
vim my_card.json

# 3. 自动获取专题色
python3 get_theme_color.py --config my_card.json

# 4. 创建卡片
python3 create_alienation.py --config my_card.json
```

### 方法3: 截图反向分析

```bash
# 根据APP截图自动生成配置
python3 analyze_screenshot.py --full --output my_card.json

# 然后使用向导填写
python3 config_wizard.py --template my_card.json
```

---

## 常见问题

### 1. 创建异化卡
```bash
cd ~/.openclaw/workspace/skills/bilibili-search-intervention-auto/materials

# 使用配置创建
python3 create_alienation.py --config examples/alienation/alienation_card_config.json
```

### 2. 上传图片
```bash
# 上传本地图片
python3 upload_image.py --file ./my_image.png

# 返回: http://i0.hdslb.com/bfs/archive/xxx.png
```

### 3. 配置搜索干预
```yaml
# 在投放管理界面配置
- spread_id: 自动分配
  card_type: 6          # 导航卡
  title: "我的导航卡"
  queries: ["关键词1", "关键词2"]
  position: 4           # rk4
  platform: 1           # APP
  start_time: "2026-03-13 00:00:00"
  end_time: "2026-03-20 23:59:59"
```

---

**所有接口已录入完成！** 🎉

### 需要创建物料的卡片（已录入）

| 卡片类型 | 接口文件 | 关键参数 | 示例数量 |
|---------|---------|---------|---------|
| **异化卡** | `alienation_card.yaml` | cover_type, child_type, is_avoidance | 5+ |
| **导航卡** | `navigation_card.yaml` | pic_children, module_count | 5+ |
| **APP特殊小卡** | `app_special_card.yaml` | re_type, cover, corner | 5+ |
| **WEB特殊小卡** | `web_special_card.yaml` | re_type, corner(热搜) | 5+ |
| **OGV聚合卡** | `ogv_aggregate_card.yaml` | child_type=9, group_content | 3+ |
| **OGV专题卡(旧)** | `ogv_topic_card_old.yaml` | color, pgc_ids | 5+ |

### 不需要创建物料的卡片

| 卡片类型 | 使用方式 | 说明 |
|---------|---------|------|
| **UP主卡** | 直接录入 `up_mid` | 展示UP主信息 |
| **直播卡** | 直接录入 `room_id` | 展示直播间信息 |

详见 `simple_cards.md`

### 所有接口汇总

```
materials/
├── 需要创建物料/
│   ├── alienation_card.yaml       # 异化卡 - 3种氛围图样式
│   ├── navigation_card.yaml       # 导航卡 - 图片导航
│   ├── app_special_card.yaml      # APP特殊小卡
│   ├── web_special_card.yaml      # WEB特殊小卡
│   ├── ogv_aggregate_card.yaml    # OGV聚合卡
│   └── ogv_topic_card_old.yaml    # OGV专题卡(旧版)
│
├── 不需要创建物料/
│   └── simple_cards.md            # UP主卡 & 直播卡说明
│
└── examples/                      # 所有示例文件
    ├── alienation/                # 异化卡示例
    ├── navigation/                # 导航卡示例
    ├── app_special/               # APP特殊小卡示例
    ├── web_special/               # WEB特殊小卡示例
    ├── ogv/                       # OGV聚合卡示例
    └── ogv_topic_old/             # OGV专题卡示例
```

---

## 待补充接口

- [ ] 搜索干预投放接口（将物料配置到搜索词）
- [ ] 图片上传接口
