---
name: wechat-minigame
description: 开发微信小游戏 (WeChat Mini Game)。当用户需要创建、开发或调试微信小游戏时使用。支持游戏项目初始化、Canvas 渲染、触摸事件、音频、物理引擎、排行榜等功能。
---

# 微信小游戏开发

## 快速开始

使用模板创建新游戏：

```bash
# 复制模板到目标目录
cp -r assets/minigame-template ./my-game
cd my-game

# 用微信开发者工具打开
```

## 项目结构

```
my-game/
├── game.js          # 游戏入口
├── game.json        # 游戏配置
├── project.config.json  # 项目配置
├── js/
│   └── main.js      # 主逻辑
└── images/          # 资源目录
```

## 核心 API

### 获取 Canvas 上下文

```javascript
const canvas = wx.createCanvas()
const ctx = canvas.getContext('2d')
```

### 触摸事件

```javascript
wx.onTouchStart((e) => {
  const { clientX, clientY } = e.touches[0]
  // 处理触摸开始
})

wx.onTouchMove((e) => {
  // 处理触摸移动
})

wx.onTouchEnd((e) => {
  // 处理触摸结束
})
```

### 音频播放

```javascript
const audio = wx.createInnerAudioContext()
audio.src = 'audio/bgm.mp3'
audio.loop = true
audio.play()
```

### 图片加载

```javascript
const img = wx.createImage()
img.src = 'images/player.png'
img.onload = () => {
  ctx.drawImage(img, x, y)
}
```

### 帧循环

```javascript
function loop() {
  requestAnimationFrame(loop)
  // 更新游戏逻辑
  // 渲染画面
}
requestAnimationFrame(loop)
```

## 常用功能

### 获取屏幕尺寸

```javascript
const sysInfo = wx.getSystemInfoSync()
const screenWidth = sysInfo.screenWidth
const screenHeight = sysInfo.screenHeight
```

### 本地存储

```javascript
wx.setStorageSync('highScore', 1000)
const score = wx.getStorageSync('highScore')
```

### 震动反馈

```javascript
wx.vibrateShort()  // 短震动
wx.vibrateLong()   // 长震动
```

### 开放数据（排行榜）

```javascript
// 提交分数
wx.setUserCloudStorage({
  KVDataList: [{ key: 'score', value: '1000' }]
})

// 获取开放数据域
const openDataContext = wx.getOpenDataContext()
openDataContext.postMessage({ action: 'getRank' })
```

## 调试技巧

1. **使用微信开发者工具** - 官方 IDE，支持真机调试
2. **开启性能面板** - 查看 FPS 和内存
3. **使用 console.log** - 输出调试信息
4. **真机调试** - 扫码在真机上测试

## 最佳实践

- 图片资源预加载
- 使用对象池管理游戏对象
- 合理分层渲染（背景层、游戏层、UI层）
- 触摸事件节流优化
- 音频资源复用

## 更多参考

- [微信小游戏官方文档](https://developers.weixin.qq.com/minigame/dev/guide/)
- 详细 API 参考：见 [references/api.md](references/api.md)
- 游戏模板：见 [assets/minigame-template/](assets/minigame-template/)