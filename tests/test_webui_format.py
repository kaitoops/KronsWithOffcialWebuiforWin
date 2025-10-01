#!/usr/bin/env python3
"""
WebUI测试脚本 - 使用生成的ETF数据
"""

import pandas as pd
import os
import json

def test_webui_data_format():
    """测试WebUI数据格式"""
    
    print("🧪 WebUI数据格式测试")
    
    # 读取生成的数据
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    csv_files = [f for f in os.listdir(data_dir) if f.endswith('.csv') and '588000' in f]
    
    if not csv_files:
        print("❌ 未找到测试数据文件")
        return False
    
    data_file = os.path.join(data_dir, csv_files[0])
    df = pd.read_csv(data_file)
    
    print(f"📊 加载数据: {len(df)} 条记录")
    
    # 模拟WebUI所需的数据格式
    # 假设WebUI需要特定的JSON格式
    
    # 转换时间格式
    df['timestamps'] = pd.to_datetime(df['timestamps'])
    
    # 创建WebUI格式的数据
    webui_data = {
        "symbol": "588000.SH",
        "data": []
    }
    
    # 转换数据格式
    for _, row in df.iterrows():
        webui_data["data"].append({
            "timestamp": row['timestamps'].strftime('%Y-%m-%d %H:%M:%S'),
            "open": float(row['open']),
            "high": float(row['high']),
            "low": float(row['low']),
            "close": float(row['close']),
            "volume": int(row['volume']),
            "amount": float(row['amount'])
        })
    
    print(f"✅ 数据格式转换完成")
    print(f"数据点数量: {len(webui_data['data'])}")
    
    # 显示前几个数据点
    print(f"\n📋 数据格式示例:")
    for i, point in enumerate(webui_data['data'][:3]):
        print(f"点{i+1}: {point}")
    
    # 保存为JSON格式（WebUI常用格式）
    json_file = os.path.join(data_dir, '588000_webui_format.json')
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(webui_data, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ WebUI格式数据已保存: {json_file}")
    
    # 测试数据质量
    print(f"\n📈 数据质量检查:")
    
    # 检查价格连续性
    prices = [point['close'] for point in webui_data['data']]
    price_changes = [prices[i] - prices[i-1] for i in range(1, len(prices))]
    max_change = max(abs(change) for change in price_changes)
    avg_change = sum(abs(change) for change in price_changes) / len(price_changes)
    
    print(f"最大价格变化: {max_change:.4f}")
    print(f"平均价格变化: {avg_change:.4f}")
    
    # 检查成交量
    volumes = [point['volume'] for point in webui_data['data']]
    avg_volume = sum(volumes) / len(volumes)
    max_volume = max(volumes)
    min_volume = min(volumes)
    
    print(f"成交量范围: {min_volume:,} - {max_volume:,}")
    print(f"平均成交量: {avg_volume:,.0f}")
    
    print(f"\n🎉 WebUI数据格式测试完成！")
    print(f"数据文件: {json_file}")
    print(f"原始CSV文件: {data_file}")
    
    return True

if __name__ == "__main__":
    test_webui_data_format()