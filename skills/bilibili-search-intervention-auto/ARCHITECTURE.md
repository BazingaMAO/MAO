# B站搜索干预自动投放系统 - 架构设计与风险规避方案

## 一、整体架构优化

### 1.1 当前架构问题

```
[手动准备] → [运行脚本] → [API调用] → [完成]
    ↑            ↓           ↓
   易错       无状态      无回滚
```

**问题：**
- 无状态管理：不知道执行到哪一步
- 无幂等性：可能重复创建
- 无回滚：失败后无法恢复
- 无验证：不知道是否成功

### 1.2 优化架构（状态机驱动）

```
┌─────────────────────────────────────────────────────┐
│                    预检查阶段                         │
│  [Cookie检查] → [权限校验] → [物料预检] → [配置校验]   │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│                    准备阶段                          │
│  [图片上传] → [卡片创建] → [ID记录] → [快照保存]      │
│     ↓            ↓           ↓           ↓          │
│   成功         成功        成功       成功          │
│     └───────────┴───────────┴───────────┘           │
│                    ↓                                 │
│              [状态：READY]                           │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│                    投放阶段                          │
│  [干预创建] → [生效验证] → [监控埋点]                │
│     ↓            ↓           ↓                      │
│   成功         成功        成功                     │
│     └───────────┴──────────┘                        │
│                    ↓                                 │
│              [状态：DEPLOYED]                        │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│                    验证阶段                          │
│  [配置检查] → [效果截图] → [报告生成]                │
└─────────────────────────────────────────────────────┘
```

## 二、核心优化点

### 2.1 状态机管理

每个项目有一个状态文件：

```json
{
  "project": "笑晚2026",
  "state": "READY",  // INIT → UPLOADING → CREATING → READY → DEPLOYING → DEPLOYED → VERIFIED
  "version": "1.0.0",
  "created_at": "2026-03-12T21:00:00",
  "steps": {
    "upload": {
      "status": "completed",
      "items": [{"file": "preheat.jpg", "url": "xxx", "id": null}],
      "completed_at": "2026-03-12T21:05:00"
    },
    "create_cards": {
      "status": "completed", 
      "items": [{"name": "预热卡", "id": 187755}],
      "completed_at": "2026-03-12T21:10:00"
    },
    "deploy": {
      "status": "pending",
      "items": [],
      "started_at": null
    }
  },
  "snapshot": {
    "pre_state": {},  // 投放前状态快照，用于回滚
    "created_resources": [187755, 187756]
  }
}
```

**好处：**
- 断点续传：中断后可从任意步骤恢复
- 可观测：随时查看执行进度
- 可回滚：记录创建的资源ID，支持一键回滚

### 2.2 幂等性设计

**当前问题：** 重复执行会创建重复资源

**优化方案：**

#### A. 标题唯一性约束
```python
def create_card(title, ...):
    # 1. 先查询
    existing = find_by_title(title)
    if existing:
        return existing.id  # 直接返回已存在的ID
    
    # 2. 再创建（带分布式锁，防止并发）
    with lock(f"create_card:{title}"):
        existing = find_by_title(title)  # 双重检查
        if existing:
            return existing.id
        return api_create(...)
```

#### B. 资源ID映射表
```yaml
# resources.yaml
project: 笑晚2026
cards:
  preheat:
    title: "笑晚-预热期"
    id: 187755  # 创建后写入，下次直接使用
  live:
    title: "笑晚-直播期" 
    id: null    # 未创建
```

#### C. 干预投放去重
```python
def deploy_intervention(query, card_id, ...):
    # 检查是否已存在相同配置
    existing = search_intervention(query=query, card_id=card_id)
    if existing:
        # 检查时间是否重叠
        if time_overlap(existing, new_config):
            print("配置已存在且时间重叠，跳过")
            return existing.id
        else:
            # 时间不重叠，可以创建新的（如不同时间段）
            pass
```

### 2.3 事务与回滚

**问题：** 创建10个卡片，第5个失败，前4个成了孤儿资源

**解决方案：**

```python
class Transaction:
    def __init__(self):
        self.created_resources = []
        
    def create_card(self, ...):
        try:
            card_id = api_create(...)
            self.created_resources.append({"type": "card", "id": card_id})
            return card_id
        except:
            self.rollback()
            raise
    
    def rollback(self):
        """回滚所有已创建资源"""
        for resource in reversed(self.created_resources):
            if resource["type"] == "card":
                delete_card(resource["id"])
            elif resource["type"] == "intervention":
                delete_intervention(resource["id"])
```

**使用：**
```python
with Transaction() as tx:
    card1 = tx.create_card(...)
    card2 = tx.create_card(...)  # 如果失败，自动删除card1
    tx.deploy_intervention(...)
```

### 2.4 预检查机制

执行前全面检查，避免中途失败：

```python
def pre_check():
    checks = {
        "cookie": check_cookie_valid(),
        "permission": check_permission(),
        "materials": check_materials_exist(),
        "materials_size": check_materials_size(),
        "config": check_config_valid(),
        "time": check_time_logic(),  # 时间是否冲突
        "api": check_api_available(),
    }
    
    failed = [k for k, v in checks.items() if not v]
    if failed:
        raise PreCheckFailed(failed)
```

### 2.5 灰度发布

**问题：** 全量投放后发现问题，影响面太大

**优化：** 先灰度测试，再全量

```yaml
# 配置示例
deploy_strategy: "canary"  # all_at_once / canary / rolling

canary:
  stage1:
    queries: ["笑晚"]  # 只投放1个query
    duration: "1h"     # 观察1小时
    auto_rollback: true  # 异常自动回滚
  
  stage2:
    queries: ["笑晚", "2026笑晚"]  # 扩大到2个
    duration: "30m"
  
  stage3:
    queries: "all"  # 全部query
```

## 三、风险识别与规避

### 3.1 认证层风险

| 风险 | 影响 | 规避方案 |
|------|------|---------|
| Cookie过期 | 所有API失败 | 前置检查，过期提醒，自动刷新（如支持） |
| 权限不足 | 部分API403 | 预检查权限，分级报错 |
| 账号被封 | 完全不可用 | 备用账号机制 |

**实现：**
```python
def check_cookie():
    response = call_test_api()
    if response.code == -101:
        raise CookieExpired("Cookie已过期，请更新")
    if response.code == -403:
        raise PermissionDenied("权限不足，请检查账号权限")
```

### 3.2 API层风险

| 风险 | 影响 | 规避方案 |
|------|------|---------|
| 限流 | 请求被拒绝 | 指数退避重试，限速器 |
| 超时 | 状态未知 | 查询确认，幂等重试 |
| 服务降级 | 部分功能不可用 | 熔断器，降级策略 |
| 数据不一致 | 显示与实际不符 | 验证环节，对账机制 |

**限流器实现：**
```python
import time
from functools import wraps

def rate_limit(max_calls=10, period=60):
    """每分钟最多10次调用"""
    calls = []
    
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            # 清理过期记录
            calls[:] = [c for c in calls if now - c < period]
            
            if len(calls) >= max_calls:
                sleep_time = period - (now - calls[0])
                print(f"触发限流，等待{sleep_time:.1f}秒...")
                time.sleep(sleep_time)
            
            calls.append(time.time())
            return func(*args, **kwargs)
        return wrapper
    return decorator

@rate_limit(max_calls=10, period=60)
def api_call(...):
    pass
```

### 3.3 配置层风险

| 风险 | 影响 | 规避方案 |
|------|------|---------|
| 配置错误 | 投放错误物料 | Schema校验，预检查 |
| 时间冲突 | 同一query多配置冲突 | 时间区间检测 |
| Query拼写错误 | 搜索不到 | 预搜索验证 |
| 物料ID错误 | 显示异常 | ID存在性检查 |

**配置校验：**
```python
from pydantic import BaseModel, validator

class DeployConfig(BaseModel):
    query: str
    start_time: datetime
    end_time: datetime
    card_id: int
    
    @validator('end_time')
    def end_after_start(cls, v, values):
        if v <= values['start_time']:
            raise ValueError('结束时间必须晚于开始时间')
        return v
    
    @validator('card_id')
    def card_exists(cls, v):
        if not check_card_exists(v):
            raise ValueError(f'卡片{v}不存在')
        return v
```

### 3.4 物料层风险

| 风险 | 影响 | 规避方案 |
|------|------|---------|
| 图片审核不通过 | 卡片无法显示 | 预审机制，敏感检测 |
| 尺寸不符 | 显示异常 | 自动裁剪/压缩 |
| 链接失效 | 跳转404 | 链接可达性检查 |
| 版权问题 | 法律风险 | 版权检查（人工） |

**图片预检：**
```python
def check_image(file_path):
    from PIL import Image
    
    img = Image.open(file_path)
    width, height = img.size
    
    # 检查尺寸
    if not validate_dimensions(width, height):
        # 自动裁剪或提示
        suggested = suggest_crop(width, height)
        raise ImageDimensionError(f"尺寸不符，建议: {suggested}")
    
    # 检查文件大小
    size_mb = os.path.getsize(file_path) / 1024 / 1024
    if size_mb > 1:
        # 自动压缩
        compress_image(file_path, max_size=1)
```

### 3.5 运行时风险

| 风险 | 影响 | 规避方案 |
|------|------|---------|
| 网络中断 | 任务失败 | 断点续传，状态保存 |
| 进程崩溃 | 状态丢失 | 持久化状态，可恢复 |
| 磁盘满了 | 无法保存日志 | 磁盘检查，日志轮转 |
| 并发冲突 | 数据不一致 | 分布式锁，队列机制 |

**断点续传：**
```python
def deploy_with_resume(project_dir):
    state_file = os.path.join(project_dir, 'state.json')
    
    # 加载之前的状态
    if os.path.exists(state_file):
        with open(state_file) as f:
            state = json.load(f)
        print(f"检测到未完成的状态: {state['current_step']}")
    else:
        state = {'current_step': 'init'}
    
    steps = ['upload', 'create_cards', 'deploy', 'verify']
    current_idx = steps.index(state['current_step'])
    
    for step in steps[current_idx:]:
        try:
            execute_step(step)
            state['current_step'] = step
            save_state(state_file, state)  # 每步保存
        except Exception as e:
            print(f"步骤{step}失败: {e}")
            print(f"可从该步骤恢复，状态已保存到: {state_file}")
            raise
```

## 四、完整优化后的系统架构

```
┌──────────────────────────────────────────────────────────────┐
│                         用户层                               │
│  CLI / Web UI / API                                          │
└──────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────┐
│                       配置管理层                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │
│  │ 配置解析    │  │ Schema校验  │  │ 版本管理    │          │
│  │(Excel/YAML) │  │ (Pydantic)  │  │ (Git-like)  │          │
│  └─────────────┘  └─────────────┘  └─────────────┘          │
└──────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────┐
│                       预检查层                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │
│  │ Cookie检查  │  │ 物料检查    │  │ 配置检查    │          │
│  └─────────────┘  └─────────────┘  └─────────────┘          │
└──────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────┐
│                       执行引擎层                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │
│  │ 状态机      │  │ 事务管理    │  │ 限流器      │          │
│  │ (StateMgr)  │  │ (Tx/Rollback)│  │ (RateLimit) │          │
│  └─────────────┘  └─────────────┘  └─────────────┘          │
│                                                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │
│  │ 图片上传    │  │ 卡片创建    │  │ 干预投放    │          │
│  │ (Uploader)  │  │ (CardMgr)   │  │ (Deployer)  │          │
│  └─────────────┘  └─────────────┘  └─────────────┘          │
└──────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────┐
│                       验证监控层                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │
│  │ 配置核对    │  │ 效果截图    │  │ 监控告警    │          │
│  └─────────────┘  └─────────────┘  └─────────────┘          │
└──────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────┐
│                       数据存储层                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │
│  │ 状态文件    │  │ 资源映射    │  │ 日志记录    │          │
│  │ (JSON)      │  │ (YAML)      │  │ (Log)       │          │
│  └─────────────┘  └─────────────┘  └─────────────┘          │
└──────────────────────────────────────────────────────────────┘
```

## 五、实施建议

### Phase 1: 核心功能（本周）
- [ ] 状态机管理
- [ ] 幂等性检查（已完成）
- [ ] 基础回滚
- [ ] 预检查

### Phase 2: 健壮性（下周）
- [ ] 限流重试
- [ ] 断点续传
- [ ] 配置校验
- [ ] 事务管理

### Phase 3: 高级功能（后续）
- [ ] 灰度发布
- [ ] 自动验证
- [ ] 监控告警
- [ ] Web UI

## 六、下一步行动

1. 你决定是否要重构为状态机架构
2. 还是先基于现有脚本继续完善（加预检查、事务）
3. 优先实现哪些风险规避点？