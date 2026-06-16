import json
import requests

# 读取Cookie
with open('../cookie.json', 'r') as f:
    cookies = json.load(f)

# 请求数据
data = {
    "id": 0,
    "type": 3,
    "title": "2026大年初一联欢",
    "desc": "",
    "cover": {
        "cover_type": 2,
        "sun_pic": "https://i0.hdslb.com/bfs/archive/9c0ebe3e9f12f7984e62952d550be11424c3a9d7.jpg",
        "night_pic": "https://i0.hdslb.com/bfs/archive/9c0ebe3e9f12f7984e62952d550be11424c3a9d7.jpg",
        "width": 0,
        "height": 0,
        "color_type": 0,
        "color_value": ""
    },
    "navigation": {
        "module_count": 3,
        "children": None,
        "inline_children": None,
        "pic_children": [
            {
                "title": "嘉宾阵容",
                "re_type": 1,
                "re_value": "https://www.bilibili.com/blackboard/era/Ciaayr59UueXX9NP.html?auto_media_playback=1#i3MYxrdiJi",
                "deletable": 0,
                "pic_url": ""
            },
            {
                "title": "节目单",
                "re_type": 1,
                "re_value": "https://www.bilibili.com/blackboard/era/gogWYZWDWb7xBFd5.html",
                "deletable": 0,
                "pic_url": ""
            },
            {
                "title": "节目详情",
                "re_type": 1,
                "re_value": "https://www.bilibili.com/bangumi/play/ep2801755",
                "deletable": 0,
                "pic_url": ""
            }
        ]
    }
}

# 发送请求
url = "https://manager.bilibili.co/x/admin/feed/card/navigation/add"
headers = {
    "Content-Type": "application/json",
    "Referer": "https://manager.bilibili.co/",
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
}

try:
    resp = requests.post(url, json=data, headers=headers, cookies=cookies, timeout=30)
    result = resp.json()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    if result.get("code") == 0:
        card_id = result.get("data", {}).get("id")
        print(f"\n✅ 导航卡创建成功！")
        print(f"卡片ID: {card_id}")
        print(f"标题: 2026大年初一联欢")
        # 保存结果
        with open('navigation_card_created.json', 'w') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
    else:
        print(f"\n❌ 创建失败: {result.get('message', '未知错误')}")
except Exception as e:
    print(f"\n❌ 请求失败: {e}")
