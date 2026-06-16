# 旅行计划字段说明

## 字段清单

### 基础信息（必填）
| 字段 | 类型 | 说明 |
|------|------|------|
| destination | string | 目的地：城市/国家/地区 |
| origin | string | 出发地 |
| start_date | string | 开始日期（YYYY-MM-DD）|
| end_date | string | 结束日期（YYYY-MM-DD）|
| days | number | 总天数（计算得出）|
| travelers | number | 总人数 |

### 人员构成
| 字段 | 类型 | 说明 |
|------|------|------|
| has_children | boolean | 是否有儿童 |
| children_ages | number[] | 儿童年龄列表 |
| has_seniors | boolean | 是否有老人 |
| has_pets | boolean | 是否带宠物 |
| special_needs | string[] | 特殊需求：wheelchair, vegetarian, allergy, etc. |

### 偏好与风格
| 字段 | 类型 | 说明 |
|------|------|------|
| trip_type | enum | 亲子游 / 情侣 / 朋友结伴 / 独自 / 家庭 / 商务休闲 |
| pace | enum | 悠闲 / 适中 / 紧凑 |
| accommodation | string | 酒店偏好 |
| transport | enum | 自驾 / 公共交通 / 包车 / 打车 |

### 兴趣与重点
| 字段 | 类型 | 说明 |
|------|------|
| must_visit | string[] | 必去景点/体验 |
| interests | string[] | 兴趣标签 |
| avoid | string[] | 避坑要求 |
| special_occasion | string | 特殊目的 |

### 已确定信息
| 字段 | 类型 | 说明 |
|------|------|------|
| booked | object | 已订项目（机票/酒店/门票/餐厅）|
| budget | string | 预算范围（可选）|

## 行程数据结构

```
itinerary: [
  {
    day: number,
    date: string,
    theme: string,
    activities: [
      {
        time: string,
        type: enum [景点, 餐厅, 交通, 酒店, 购物, 休闲],
        name: string,
        description: string,
        duration: string,
        notes: string,
        location: string
      }
    ]
  }
]
```

## 设计约束

1. **地理位置聚类**：同一天安排相近景点，减少往返
2. **时间合理性**：每个活动预留足够时间（含交通）
3. **劳逸结合**：高强度后安排轻松项目
4. **弹性预留**：每天预留1-2小时缓冲
5. **特殊需求优先**：儿童/老人/无障碍/素食等优先安排
