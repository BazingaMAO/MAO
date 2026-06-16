# 异化卡物料类型配置参数汇总表

## 一、氛围图样式（cover_type）

| 类型 | cover_type | 尺寸 | 必填参数 | 可选参数 | 使用场景 |
|-----|-----------|------|---------|---------|---------|
| **顶Bar** | 2 | 1920×540 | title, cover_pic_url, theme_color | jump_url, is_jump | 搜索结果页顶部横幅，不占高 |
| **氛围图** | 1 | 1920×738 | title, cover_pic_url, theme_color | jump_url, is_jump | 搜索结果页中部，占高展示 |
| **倒计时** | 3 | 1920×738/816 | title, cover_pic_url, theme_color, countdown_time, button_type | reserve_type, reserve_value, countdown_pic_url | 活动倒计时，带预约功能 |

---

## 二、内容区子类型（child_type）

| child_type | 名称 | child_value | 获取方式 | 示例 | 常用样式 |
|-----------|------|-------------|---------|------|---------|
| **6** | 论坛/社区/课程 | 小站ID | 管理后台-论坛管理 | 165275 (影游小站) | game_style=2 |
| **14** | 视频/稿件 | aid (av号) | BV号转aid / 视频详情页 | 501554611 | hang_style=1 |
| **16** | 专题/活动 | 活动ID | 管理后台-活动中心 | 115955879382903 | title_style=2, game_style=1 |
| **17** | 特殊内容 | 待确认 | - | 21738461 | title_style=2 |
| **18** | OGV/剧集 | 剧集ID | OGV管理系统 | 2801753 | title_style=2, game_style=1 |
| **20** | 卡片/模块 | 卡片ID | 管理后台-卡片管理 | 183058, 183633 | 默认样式 |
| **29** | 合集 | 合集ID | APP分享合集链接 | 1467002680 | game_style=1 |
| **32** | 游戏小站 | 小站ID | 管理后台-游戏小站 | 187731 (月亮计划) | game_style=1 |
| **33** | 其他/自定义 | 自定义ID | 根据业务定义 | 183492 | game_style=1 |

---

## 三、倒计时模式详细配置（cover_type=3）

| 参数 | 类型 | 必填 | 说明 | 示例 |
|-----|------|-----|------|------|
| **cover_type** | int | ✅ | 固定为3 | 3 |
| **cover_pic_url** | string | ✅ | 倒计时氛围图 | http://i0.hdslb.com/... |
| **theme_color** | string | ✅ | 专题色 | #D53221 |
| **countdown_time** | int | ✅ | 目标时间戳(秒) | 1771243200 |
| **countdown_pic_url** | string | ❌ | 倒计时图(可复用封面) | 同cover_pic_url |
| **countdown_num_pic_url** | string | ❌ | 数字框图片 | http://i0.hdslb.com/... |
| **countdown_num_color** | string | ❌ | 数字颜色 | #CF070A |
| **countdown_time_color** | string | ❌ | 时间颜色 | #FFFFFF |
| **button_type** | int | ✅ | 1=无, 2=展示, 3=预约 | 3 |
| **reserve_type** | int | 条件 | 预约类型: 1=OGV, 2=直播 | 2 |
| **reserve_value** | string | 条件 | 预约ID/room_id | 5314301 |
| **button_pic_url** | string | ❌ | 预约按钮图 | http://i0.hdslb.com/... |
| **reserve_button_pic_url** | string | ❌ | 已预约按钮图 | http://i0.hdslb.com/... |

---

## 四、内容区子项样式参数

| 参数 | 类型 | 可选值 | 说明 |
|-----|------|-------|------|
| **child_title_style** | int | 0=默认, 2=特殊(带标签) | 标题样式 |
| **child_game_style** | int | 0=默认, 1=游戏模式, 2=特殊游戏 | 游戏样式 |
| **child_hang_style** | int | 0=单行, 1=多行, 2=特殊行 | 行样式 |
| **publish_status** | int | 0=草稿, 1=已发布 | 发布状态 |
| **is_fold** | bool | true/false | 是否折叠 |

---

## 五、完整配置示例对比

### 示例1：纯倒计时（无内容区）
```json
{
  "title": "活动倒计时",
  "cover_type": 3,
  "cover_pic_url": "http://.../cover.jpg",
  "theme_color": "#D53221",
  "countdown_time": 1771243200,
  "button_type": 3,
  "reserve_type": 2,
  "reserve_value": "5314301",
  "extra_info": {
    "content": []  // 空数组
  }
}
```

### 示例2：倒计时+5模块
```json
{
  "title": "春晚异化卡",
  "cover_type": 3,
  "cover_pic_url": "http://.../cover.jpg",
  "theme_color": "#9C0D06",
  "countdown_time": 1771243200,
  "button_type": 3,
  "reserve_type": 2,
  "reserve_value": "5314301",
  "extra_info": {
    "content": [
      {"child_type": 20, "child_value": "183058"},
      {"child_type": 16, "child_value": "115982102234601"},
      {"child_type": 29, "child_value": "1467002680"},
      {"child_type": 14, "child_value": "501554611"},
      {"child_type": 33, "child_value": "183492"}
    ]
  }
}
```

### 示例3：顶Bar+4模块（OGV）
```json
{
  "title": "联欢会顶Bar",
  "cover_type": 1,
  "cover_pic_url": "http://.../topbar.png",
  "theme_color": "#D43120",
  "extra_info": {
    "content": [
      {"child_type": 20, "child_value": "183058", "child_game_style": 2},
      {"child_type": 18, "child_value": "2801753", "child_title_style": 2},
      {"child_type": 14, "child_value": "489412051", "child_hang_style": 2},
      {"child_type": 14, "child_value": "1822369923", "child_hang_style": 1, "is_fold": true}
    ]
  }
}
```

---

## 六、工具命令速查

| 任务 | 命令 |
|-----|------|
| **上传图片** | `python upload_image.py --file cover.png` |
| **获取专题色** | `python get_theme_color.py --url http://.../cover.jpg` |
| **BV转aid** | `python bv2av.py BV1xx411c7mD` |
| **创建异化卡** | `python create_alienation.py --config config.json` |
| **配置向导** | `python config_wizard.py --template config.json` |

---

## 七、child_value获取方式汇总

| child_type | 获取方式 | 工具/路径 |
|-----------|---------|----------|
| 6 (论坛) | 管理后台-论坛管理 | - |
| 14 (视频) | BV号转aid | `python bv2av.py BVxxx` |
| 16 (活动) | 管理后台-活动中心 | 活动中心列表 |
| 18 (OGV) | OGV管理系统 | 剧集管理 |
| 20 (卡片) | 管理后台-卡片管理 | 异化卡列表 |
| 29 (合集) | APP分享链接 | 提取URL数字 |
| 32 (游戏站) | 管理后台-游戏小站 | 游戏小站列表 |
| 33 (自定义) | 业务定义 | - |
