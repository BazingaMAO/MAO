// 主逻辑文件 js/main.js

// 获取 Canvas 和上下文
const canvas = wx.createCanvas()
const ctx = canvas.getContext('2d')

// 屏幕尺寸
const screenWidth = canvas.width
const screenHeight = canvas.height

// 游戏状态
const GameState = {
  MENU: 'menu',
  PLAYING: 'playing',
  GAMEOVER: 'gameover'
}

let currentState = GameState.MENU
let score = 0

// 游戏对象示例 - 玩家
const player = {
  x: screenWidth / 2,
  y: screenHeight - 100,
  width: 50,
  height: 50,
  speed: 5,
  color: '#4CAF50'
}

// 游戏对象示例 - 敌人
let enemies = []

// 初始化
function init() {
  console.log('游戏初始化')
  bindEvents()
  gameLoop()
}

// 绑定触摸事件
function bindEvents() {
  // 触摸移动 - 控制玩家
  wx.onTouchMove((e) => {
    if (currentState !== GameState.PLAYING) return
    
    const touch = e.touches[0]
    player.x = touch.clientX - player.width / 2
    
    // 边界限制
    if (player.x < 0) player.x = 0
    if (player.x > screenWidth - player.width) {
      player.x = screenWidth - player.width
    }
  })
  
  // 触摸开始 - 开始游戏
  wx.onTouchStart((e) => {
    if (currentState === GameState.MENU) {
      currentState = GameState.PLAYING
      score = 0
      enemies = []
    } else if (currentState === GameState.GAMEOVER) {
      currentState = GameState.MENU
    }
  })
}

// 生成敌人
function spawnEnemy() {
  if (Math.random() < 0.02) {
    enemies.push({
      x: Math.random() * (screenWidth - 40),
      y: -40,
      width: 40,
      height: 40,
      speed: 3 + Math.random() * 2,
      color: '#F44336'
    })
  }
}

// 更新游戏逻辑
function update() {
  if (currentState !== GameState.PLAYING) return
  
  // 生成敌人
  spawnEnemy()
  
  // 更新敌人位置
  for (let i = enemies.length - 1; i >= 0; i--) {
    const enemy = enemies[i]
    enemy.y += enemy.speed
    
    // 碰撞检测
    if (checkCollision(player, enemy)) {
      currentState = GameState.GAMEOVER
      wx.vibrateShort()
    }
    
    // 移除屏幕外的敌人
    if (enemy.y > screenHeight) {
      enemies.splice(i, 1)
      score += 10
    }
  }
}

// 碰撞检测
function checkCollision(a, b) {
  return a.x < b.x + b.width &&
         a.x + a.width > b.x &&
         a.y < b.y + b.height &&
         a.y + a.height > b.y
}

// 渲染
function render() {
  // 清空画布
  ctx.fillStyle = '#87CEEB'
  ctx.fillRect(0, 0, screenWidth, screenHeight)
  
  if (currentState === GameState.MENU) {
    // 菜单画面
    ctx.fillStyle = '#333'
    ctx.font = 'bold 30px Arial'
    ctx.textAlign = 'center'
    ctx.fillText('微信小游戏', screenWidth / 2, screenHeight / 2 - 50)
    
    ctx.font = '20px Arial'
    ctx.fillText('点击屏幕开始', screenWidth / 2, screenHeight / 2 + 20)
  } else if (currentState === GameState.PLAYING) {
    // 绘制玩家
    ctx.fillStyle = player.color
    ctx.fillRect(player.x, player.y, player.width, player.height)
    
    // 绘制敌人
    enemies.forEach(enemy => {
      ctx.fillStyle = enemy.color
      ctx.fillRect(enemy.x, enemy.y, enemy.width, enemy.height)
    })
    
    // 绘制分数
    ctx.fillStyle = '#333'
    ctx.font = 'bold 24px Arial'
    ctx.textAlign = 'left'
    ctx.fillText(`分数: ${score}`, 20, 40)
  } else if (currentState === GameState.GAMEOVER) {
    // 游戏结束画面
    ctx.fillStyle = 'rgba(0, 0, 0, 0.7)'
    ctx.fillRect(0, 0, screenWidth, screenHeight)
    
    ctx.fillStyle = '#fff'
    ctx.font = 'bold 40px Arial'
    ctx.textAlign = 'center'
    ctx.fillText('游戏结束', screenWidth / 2, screenHeight / 2 - 30)
    
    ctx.font = '24px Arial'
    ctx.fillText(`得分: ${score}`, screenWidth / 2, screenHeight / 2 + 20)
    
    ctx.font = '18px Arial'
    ctx.fillText('点击重新开始', screenWidth / 2, screenHeight / 2 + 60)
  }
}

// 游戏循环
function gameLoop() {
  update()
  render()
  requestAnimationFrame(gameLoop)
}

// 启动游戏
init()