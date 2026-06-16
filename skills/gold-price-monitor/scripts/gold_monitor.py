#!/usr/bin/env python3
"""
黄金价格监控脚本
获取国际金价（美元/盎司）和国内金价（人民币/克）
数据来源：金投网、新浪财经等公开API
"""

import requests
import json
from datetime import datetime

def get_international_gold_price():
    """获取国际金价（美元/盎司）"""
    try:
        # 使用新浪财经API获取伦敦金价格
        url = "https://hq.sinajs.cn/list=hf_GC"
        response = requests.get(url, timeout=10)
        response.encoding = 'gbk'
        
        # 解析返回数据
        data = response.text.split('"')[1].split(',')
        price = float(data[0])  # 最新价
        change = float(data[1])  # 涨跌额
        change_percent = float(data[2])  # 涨跌幅
        
        return {
            "price": price,
            "change": change,
            "change_percent": change_percent,
            "unit": "美元/盎司",
            "source": "伦敦金"
        }
    except Exception as e:
        return {"error": f"获取国际金价失败: {e}"}

def get_domestic_gold_price():
    """获取国内金价（人民币/克）"""
    try:
        # 使用金投网API获取上海黄金交易所价格
        url = "https://api.jijinhao.com/quoteCenter/realTime.htm"
        params = {
            "codes": "JO_92233"  # 上海金AU9999
        }
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        if data.get("data"):
            gold_data = data["data"][0]
            return {
                "price": float(gold_data["q63"]),  # 最新价
                "change": float(gold_data["q70"]),  # 涨跌额
                "change_percent": float(gold_data["q80"]),  # 涨跌幅
                "unit": "人民币/克",
                "source": "上海黄金交易所 AU9999"
            }
        else:
            return {"error": "无数据返回"}
    except Exception as e:
        return {"error": f"获取国内金价失败: {e}"}

def calculate_price_difference(intl_price, domestic_price):
    """计算国内外价差"""
    # 1盎司 = 31.1035克
    # 假设汇率 7.2（实际应该获取实时汇率）
    exchange_rate = 7.2
    
    intl_price_per_gram = intl_price / 31.1035 * exchange_rate
    difference = domestic_price - intl_price_per_gram
    difference_percent = (difference / intl_price_per_gram) * 100
    
    return {
        "intl_price_rmb_per_gram": round(intl_price_per_gram, 2),
        "domestic_price": domestic_price,
        "difference": round(difference, 2),
        "difference_percent": round(difference_percent, 2)
    }

def analyze_gold_trend():
    """简单的金价趋势分析"""
    # 这里可以接入更复杂的技术分析
    # 目前返回基础建议
    return {
        "factors": [
            "美联储利率政策",
            "美元指数走势",
            "地缘政治风险",
            "通胀预期"
        ],
        "suggestion": "建议关注美联储议息会议和美元指数变化"
    }

def main():
    print("=" * 50)
    print(f"黄金价格监控 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    # 获取国际金价
    print("\n🌍 国际金价（伦敦金）")
    intl = get_international_gold_price()
    if "error" not in intl:
        print(f"价格: ${intl['price']:.2f} / 盎司")
        print(f"涨跌: {intl['change']:+.2f} ({intl['change_percent']:+.2f}%)")
    else:
        print(f"获取失败: {intl['error']}")
    
    # 获取国内金价
    print("\n🇨🇳 国内金价（上海黄金交易所）")
    domestic = get_domestic_gold_price()
    if "error" not in domestic:
        print(f"价格: ¥{domestic['price']:.2f} / 克")
        print(f"涨跌: {domestic['change']:+.2f} ({domestic['change_percent']:+.2f}%)")
    else:
        print(f"获取失败: {domestic['error']}")
    
    # 计算价差
    if "error" not in intl and "error" not in domestic:
        print("\n📊 价差分析")
        diff = calculate_price_difference(intl['price'], domestic['price'])
        print(f"国际金价换算: ¥{diff['intl_price_rmb_per_gram']:.2f} / 克")
        print(f"国内金价: ¥{diff['domestic_price']:.2f} / 克")
        print(f"价差: ¥{diff['difference']:+.2f} ({diff['difference_percent']:+.2f}%)")
        
        if diff['difference_percent'] > 2:
            print("⚠️ 国内金价溢价较高，建议观望或选择国际渠道")
        elif diff['difference_percent'] < -1:
            print("✅ 国内金价相对便宜，可考虑买入")
        else:
            print("ℹ️ 价差正常，按需购买")
    
    # 趋势分析
    print("\n📈 关注要点")
    trend = analyze_gold_trend()
    print("影响金价的因素:")
    for factor in trend['factors']:
        print(f"  • {factor}")
    print(f"\n建议: {trend['suggestion']}")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()
