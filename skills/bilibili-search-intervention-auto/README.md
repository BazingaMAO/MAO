# B站搜索干预自动投放系统

自动化完成大项目搜索干预物料上传、卡片创建、投放配置全流程。

## 📋 系统要求

- Python 3.7+
- pip
- 有效的B站管理后台Cookie
- 对应项目的操作权限

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install requests pyyaml
```

### 2. 准备Cookie

1. 登录 [B站管理后台](https://manager.bilibili.co)
2. 打开浏览器开发者工具（F12）
3. 刷新页面，在 Network 中找到一个请求
4. 复制 Request Headers 中的 Cookie 值
5. 创建 `cookie.json` 文件：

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

### 3. 准备项目目录

```bash
mkdir -p ~/projects/笑晚2026/{config,materials,output}
```

**物料图片要求：**

| 图片用途 | 建议尺寸 | 文件名示例 |
|---------|---------|-----------|
| 预热顶bar | 1125×480 | preheat_topbar.jpg |
| 直播顶bar | 1125×480 | live_topbar.jpg |
| 预热特殊小卡 | 686×280 | preheat_card.jpg |
| 直播特殊小卡 | 686×280 | live_card.jpg |
| 导航卡背景 | 1125×360 | nav_bg.jpg |

### 4. 创建配置文件

复制 `config_example.yaml` 到项目目录：

```bash
cp config_example.yaml ~/projects/笑晚2026/config/project.yaml
```

编辑配置文件，修改项目信息、时间、链接等。

### 5. 执行投放（预览模式）

```bash
python auto_deploy.py \
  --project ~/projects/笑晚2026 \
  --cookie ./cookie.json \
  --dry-run
```

### 6. 正式执行

```bash
python auto_deploy.py \
  --project ~/projects/笑晚2026 \
  --cookie ./cookie.json
```

## 📁 脚本说明

| 脚本 | 功能 | 独立使用 |
|------|------|---------|
| `auto_deploy.py` | 主控脚本，一键完成全流程 | ✅ |
| `upload_materials.py` | 图片上传 | ✅ |
| `create_cards.py` | 创建特殊小卡/导航卡 | ✅ |
| `deploy_interventions.py` | 投放搜索干预 | ✅ |

### 独立使用示例

**上传图片：**
```bash
python upload_materials.py \
  --cookie ./cookie.json \
  --dir ~/projects/笑晚2026/materials \
  --output ~/projects/笑晚2026/output/uploaded.json
```

**创建异化卡：**
```bash
python create_cards.py \
  --cookie ./cookie.json \
  --type alienation \
  --title "笑晚预热预约卡" \
  --cover "http://i0.hdslb.com/xxx.jpg" \
  --jump-url "https://www.bilibili.com/xxx"
```

**创建导航卡：**
```bash
python create_cards.py \
  --cookie ./cookie.json \
  --type navigation \
  --title "笑晚导航卡" \
  --tabs-file ./tabs.json
```

**投放干预：**
```bash
python deploy_interventions.py \
  --cookie ./cookie.json \
  --query "笑晚;2026笑晚;b站笑晚" \
  --platform app \
  --position rk1 \
  --card 183048 \
  --start "2026-01-27 10:00:00" \
  --end "2026-02-17 18:29:59"
```

**批量投放（配置文件）：**
```bash
python deploy_interventions.py \
  --cookie ./cookie.json \
  --config ~/projects/笑晚2026/config/deploy.json \
  --output ~/projects/笑晚2026/output/report.json
```

## 📊 输出文件

执行完成后在 `output/` 目录生成：

| 文件 | 说明 |
|------|------|
| `uploaded_materials.json` | 上传后的图片URL列表 |
| `created_cards.json` | 创建的卡片ID列表 |
| `deploy_report_*.json` | 投放结果报告 |
| `REPORT.md` | 完整投放报告（Markdown） |

## ⚠️ 注意事项

### Cookie 安全
- Cookie 包含登录凭证，**不要泄露**
- 建议存储在加密文件或环境变量
- 定期更新（Cookie 会过期）

### 限流与重试
- 批量操作会触发 API 限流
- 脚本已内置指数退避重试
- 如频繁失败，请降低并发或人工介入

### 权限检查
- 确保账号有对应项目的操作权限
- 建议先在测试环境验证

### 物料规范
- 图片尺寸需符合平台要求
- 文件大小建议 < 500KB
- 支持格式：jpg, png, gif, webp

## 🔧 常见问题

### Q1: Cookie 过期怎么办？
重新登录管理后台，复制新的 Cookie。

### Q2: 图片上传失败？
- 检查图片格式和大小
- 检查 Cookie 是否有效
- 检查网络连接

### Q3: 投放后没有生效？
- 检查时间配置是否正确
- 检查卡片ID是否正确
- 在管理后台手动验证

### Q4: 如何只投放部分配置？
修改 `project.yaml` 中的 `interventions` 列表，注释掉不需要的部分。

## 📝 更新日志

### v1.0.0 (2026-03-12)
- 初始版本
- 支持图片上传、卡片创建、干预投放
- 支持批量配置和预览模式

## 🔒 安全声明

此工具仅用于合法的内部运营操作，请：
- 遵守 B站相关规范
- 不要滥用 API
- 妥善保管 Cookie 和敏感信息

## 📧 支持

如遇问题，请检查：
1. Cookie 是否有效
2. 物料图片是否符合规范
3. 配置文件是否正确
4. 网络连接是否正常