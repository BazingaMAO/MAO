# 微信小游戏 API 参考

## 渲染

### Canvas

```javascript
// 创建 Canvas
const canvas = wx.createCanvas()

// 获取 2D 上下文
const ctx = canvas.getContext('2d')

// 屏幕尺寸
const width = canvas.width
const height = canvas.height
```

### WebGL

```javascript
const gl = canvas.getContext('webgl')
// 或
const gl2 = canvas.getContext('webgl2')
```

## 触摸事件

```javascript
// 触摸开始
wx.onTouchStart(callback)

// 触摸移动
wx.onTouchMove(callback)

// 触摸结束
wx.onTouchEnd(callback)

// 取消触摸
wx.onTouchCancel(callback)

// 回调参数格式
{
  touches: [{
    identifier: 0,
    clientX: 100,
    clientY: 200,
    pageX: 100,
    pageY: 200
  }],
  changedTouches: [...],
  timeStamp: 1234567890
}
```

## 音频

### 内部音频

```javascript
const audio = wx.createInnerAudioContext()
audio.src = 'audio/bgm.mp3'
audio.volume = 0.5
audio.loop = true
audio.play()

audio.onPlay(() => console.log('播放开始'))
audio.onError((err) => console.log('播放错误', err))
```

### 音频池（性能优化）

```javascript
// 预加载音频
const audioPool = new Map()

function preloadAudio(name, path) {
  const audio = wx.createInnerAudioContext()
  audio.src = path
  audioPool.set(name, audio)
}

function playSound(name) {
  const audio = audioPool.get(name)
  if (audio) {
    audio.seek(0)
    audio.play()
  }
}
```

## 图片

```javascript
const img = wx.createImage()
img.src = 'images/player.png'
img.onload = () => {
  ctx.drawImage(img, x, y)
}
img.onerror = () => {
  console.log('图片加载失败')
}
```

## 本地存储

```javascript
// 同步存储
wx.setStorageSync('key', value)
const value = wx.getStorageSync('key')
wx.removeStorageSync('key')

// 异步存储
wx.setStorage({ key: 'key', data: value }).then(...)
wx.getStorage({ key: 'key' }).then(res => res.data)

// 获取所有 keys
const keys = wx.getStorageInfoSync().keys
```

## 系统信息

```javascript
const info = wx.getSystemInfoSync()

// 常用属性
info.screenWidth      // 屏幕宽度
info.screenHeight     // 屏幕高度
info.windowWidth      // 可用宽度
info.windowHeight     // 可用高度
info.pixelRatio       // 设备像素比
info.platform         // 平台 ios/android/devtools
info.version          // 微信版本
info.SDKVersion       // 基础库版本
```

## 震动

```javascript
// 短震动 (15ms)
wx.vibrateShort({
  type: 'light'  // light/medium/heavy
})

// 长震动 (400ms)
wx.vibrateLong()
```

## 网络

```javascript
// HTTP 请求
wx.request({
  url: 'https://api.example.com/data',
  method: 'GET',
  data: { key: 'value' },
  header: { 'content-type': 'application/json' },
  success: (res) => console.log(res.data),
  fail: (err) => console.log(err)
})

// WebSocket
const ws = wx.connectSocket({ url: 'wss://example.com/ws' })
ws.onOpen(() => console.log('连接打开'))
ws.onMessage((res) => console.log('收到消息', res.data))
ws.send({ data: 'hello' })
```

## 开放数据（排行榜）

```javascript
// 获取开放数据域
const openDataContext = wx.getOpenDataContext()

// 向开放域发送消息
openDataContext.postMessage({
  action: 'setScore',
  score: 1000
})

// 提交用户数据到云
wx.setUserCloudStorage({
  KVDataList: [
    { key: 'score', value: '1000' }
  ]
})

// 获取好友排行榜
wx.getFriendCloudStorage({
  keyList: ['score']
}).then(res => {
  console.log(res.data)
})
```

## 广告

```javascript
// 创建激励视频广告
const rewardedVideoAd = wx.createRewardedVideoAd({
  adUnitId: 'your-ad-unit-id'
})

// 加载广告
rewardedVideoAd.load()

// 显示广告
rewardedVideoAd.show()

// 监听关闭
rewardedVideoAd.onClose((res) => {
  if (res && res.isEnded) {
    // 用户完整观看了广告，给予奖励
  }
})
```

## 分享

```javascript
// 主动分享
wx.shareAppMessage({
  title: '快来挑战我的高分！',
  imageUrl: canvas.toTempFilePathSync()
})

// 监听右上角分享
wx.onShareAppMessage(() => {
  return {
    title: '我在玩这个超好玩的游戏！',
    imageUrl: 'images/share.png'
  }
})
```

## 性能优化

```javascript
// 设置目标帧率
wx.setPreferredFramesPerSecond(60)

// 性能面板
const perf = wx.getPerformance()

// 获取当前时间（高精度）
const now = perf.now()
```

## 常用工具

```javascript
// 获取随机整数
function randomInt(min, max) {
  return Math.floor(Math.random() * (max - min + 1)) + min
}

// 两点距离
function distance(x1, y1, x2, y2) {
  return Math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
}

// 角度转弧度
function toRad(deg) {
  return deg * Math.PI / 180
}

// 弧度转角度
function toDeg(rad) {
  return rad * 180 / Math.PI
}
```