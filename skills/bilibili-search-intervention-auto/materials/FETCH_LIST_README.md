# 异化卡列表获取工具使用说明

## 接口信息

**地址**: `GET https://manager.bilibili.co/x/admin/feed/card/alienation/list`

**参数**:
- `id` - 按ID筛选（可选）
- `title` - 按标题筛选（可选）
- `c_uname` - 创建者（可选）
- `m_uname` - 修改者（可选）
- `pn` - 页码（默认1）
- `ps` - 每页数量（默认20）

## 使用方法

```bash
cd ~/.openclaw/workspace/skills/bilibili-search-intervention-auto/materials

# 获取列表（可能需要额外权限）
python3 fetch_alienation_list.py --parse

# 指定分页
python3 fetch_alienation_list.py --page 1 --page-size 50

# 保存所有物料
python3 fetch_alienation_list.py --save-all --output ./examples/
```

## 已知问题

⚠️ 当前可能返回 `{"code":-401,"message":"非法访问"}`

**可能原因**:
1. list 接口需要额外的权限校验
2. 需要特定的 referer 或 origin
3. 可能需要额外的 session token

**解决方案**:
- 在浏览器中先打开管理后台页面
- 或者手动复制 curl 结果到本地解析

## 手动解析方法

如果自动获取失败，可以：

1. 在浏览器中打开 list 接口
2. 复制响应结果保存为 JSON 文件
3. 使用脚本解析：

```bash
python3 -c "
import json
with open('list_response.json') as f:
    data = json.load(f)
    for item in data['data']['list']:
        print(f\"ID: {item['id']}, 标题: {item['title']}\")
"
```

## 当前状态

由于权限限制，暂时通过手动方式录入示例物料。

已录入示例：
- alienation_183622_chunwan.json
- alienation_countdown_cny.json
- alienation_topbar_ogv_fold.json
- alienation_countdown_atmosphere.json
- alienation_atmosphere_live.json
