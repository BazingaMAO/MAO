# B 站 Cookie 自动管理

## 功能

- ✅ **自动检查**: 每天定时检查 Cookie 是否过期
- 🔄 **自动更新**: 过期时尝试从 Chrome 自动提取新 Cookie
- 📝 **手动备份**: 自动提取失败时可手动更新

## 文件说明

| 文件 | 用途 |
|------|------|
| `cookie.json` | 存储当前有效的 Cookie |
| `check_cookie.sh` | 检查 Cookie 是否有效 |
| `auto_update_cookie.sh` | 自动/手动更新 Cookie |
| `extract_chrome_cookie.py` | 从 Chrome 提取 Cookie（需要权限） |

## 使用方法

### 1. 手动更新 Cookie

如果自动提取失败，使用手动方式：

```bash
~/.openclaw/workspace/skills/bilibili-search-intervention-auto/auto_update_cookie.sh
```

按提示粘贴 Chrome 的 curl 命令即可。

### 2. 检查 Cookie 状态

```bash
~/.openclaw/workspace/skills/bilibili-search-intervention-auto/check_cookie.sh
```

### 3. 设置定时检查

添加到 crontab（每天早上 9 点检查）：

```bash
crontab -e

# 添加以下行
0 9 * * * /Users/mao/.openclaw/workspace/skills/bilibili-search-intervention-auto/check_cookie.sh >> /tmp/bili_cookie_check.log 2>&1
```

查看日志：
```bash
tail -f /tmp/bili_cookie_check.log
```

## Cookie 有效期

| Cookie | 有效期 |
|--------|--------|
| `_AJSESSIONID` | 24小时 |
| `mng-bilibili` | 7天 |
| `mng-go` | 7天 |
| `SecurityProxySessionID` | 与登录态同步 |
| `buvid3/4` | 长期有效 |

## 自动提取注意事项

从 Chrome 自动提取 Cookie 需要：

1. **macOS Keychain 权限**: 首次运行时会弹窗请求访问"Chrome Safe Storage"
2. **Chrome 已登录**: 必须在 Chrome 中登录 manager.bilibili.co
3. **Python 依赖**: 需要安装 `cryptography` 库

安装依赖：
```bash
pip3 install cryptography
```

## 流程图

```
定时检查 (每天9点)
       │
       ▼
  Cookie 有效? ──Yes──> 结束
       │ No
       ▼
  尝试自动提取
       │
       ├─ 成功 ──> 验证 ──> 结束
       │
       └─ 失败 ──> 发送通知 ──> 等待手动更新
```

## 故障排查

### "无法访问 Chrome Cookie 数据库"
- 确保 Chrome 已安装
- 检查路径：`~/Library/Application Support/Google/Chrome/Default/Cookies`

### "无法解密 Cookie"
- Chrome 版本较新可能使用 v11 加密格式
- 使用手动更新方式

### "Cookie 验证失败"
- 检查网络连接
- 确认已在 Chrome 中登录 manager.bilibili.co
