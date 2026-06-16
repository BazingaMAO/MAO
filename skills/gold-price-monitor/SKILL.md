---
name: gold-price-monitor
description: Monitor international and domestic gold prices, provide price difference analysis and purchase suggestions. Use when: (1) User wants to track gold price trends, (2) User plans to buy gold and needs price comparison, (3) User needs gold investment analysis and advice, (4) Monitoring price difference between international and domestic gold markets. Supports real-time price fetching, trend analysis, and investment guidance.
---

# 黄金价格监控助手

帮你监控国际金价和国内金价，分析价差，提供购买建议。

## 功能

1. **实时金价监控**
   - 国际金价（伦敦金，美元/盎司）
   - 国内金价（上海黄金交易所，人民币/克）
   - 自动计算价差

2. **价差分析**
   - 国内外金价对比
   - 溢价/折价提醒
   - 购买渠道建议

3. **投资参考**
   - 影响金价的因素
   - 投资渠道对比
   - 购买时机建议

## 使用方法

### 查看实时金价
```bash
python3 scripts/gold_monitor.py
```

### 获取投资建议
参考 `references/gold_investment_guide.md`

## 数据来源

- 国际金价：新浪财经（伦敦金）
- 国内金价：金投网（上海黄金交易所 AU9999）
- 更新频率：实时

## 注意事项

- 数据仅供参考，不构成投资建议
- 投资有风险，入市需谨慎
- 建议结合多方面信息做决策
