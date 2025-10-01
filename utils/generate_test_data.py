#!/usr/bin/env python3
"""
创建588000.SH ETF的示例分钟级数据用于WebUI测试
基于实时数据生成模拟的历史数据
"""

import pandas as pd
import numpy as np
import datetime
import os

def generate_sample_etf_data():
    """生成示例ETF分钟级数据"""
    
    # 创建数据目录
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    os.makedirs(data_dir, exist_ok=True)
    
    # 基于实时数据生成模拟数据
    # 588000是科创50ETF，当前价格大约在1.0-1.2元区间
    base_price = 1.1  # 基础价格
    volatility = 0.002  # 波动率
    
    # 生成7天的分钟级数据（每天240分钟，7天共1680个数据点）
    np.random.seed(42)  # 固定随机种子以获得一致的结果
    
    # 生成时间序列（最近7天）
    end_date = datetime.datetime.now()
    start_date = end_date - datetime.timedelta(days=7)
    
    # 生成分钟级时间戳（假设每天9:30-11:30, 13:00-15:00交易）
    timestamps = []
    current_date = start_date.date()
    
    while current_date <= end_date.date():
        if current_date.weekday() < 5:  # 周一到周五
            # 上午交易时段：9:30-11:30
            morning_start = datetime.datetime.combine(current_date, datetime.time(9, 30))
            for i in range(120):  # 120分钟
                timestamps.append(morning_start + datetime.timedelta(minutes=i))
            
            # 下午交易时段：13:00-15:00
            afternoon_start = datetime.datetime.combine(current_date, datetime.time(13, 0))
            for i in range(120):  # 120分钟
                timestamps.append(afternoon_start + datetime.timedelta(minutes=i))
        
        current_date += datetime.timedelta(days=1)
    
    # 生成价格数据
    n_points = len(timestamps)
    returns = np.random.normal(0, volatility, n_points)
    
    # 生成收盘价（随机游走）
    close_prices = np.zeros(n_points)
    close_prices[0] = base_price
    for i in range(1, n_points):
        close_prices[i] = close_prices[i-1] * (1 + returns[i])
    
    # 生成OHLC数据
    df = pd.DataFrame({
        'timestamps': timestamps,
        'close': close_prices
    })
    
    # 生成开高低价格
    df['open'] = df['close'] * (1 + np.random.normal(0, volatility * 0.5, n_points))
    df['high'] = df[['open', 'close']].max(axis=1) * (1 + np.abs(np.random.normal(0, volatility, n_points)))
    df['low'] = df[['open', 'close']].min(axis=1) * (1 - np.abs(np.random.normal(0, volatility, n_points)))
    
    # 确保高低价格的合理性
    df['high'] = df[['open', 'high', 'close']].max(axis=1)
    df['low'] = df[['open', 'low', 'close']].min(axis=1)
    
    # 生成成交量（随机，但有一些模式）
    base_volume = 1000000  # 基础成交量
    volume_noise = np.random.normal(0, 0.3, n_points)
    df['volume'] = base_volume * (1 + volume_noise)
    df['volume'] = df['volume'].abs().astype(int)
    
    # 生成成交额
    df['amount'] = df['volume'] * df['close']
    
    # 确保所有价格都是正数且合理
    for col in ['open', 'high', 'low', 'close']:
        df[col] = df[col].abs()
        # 限制价格在合理范围内（0.5-2.0元）
        df[col] = np.clip(df[col], 0.5, 2.0)
    
    # 重新确保OHLC关系
    df['high'] = df[['open', 'high', 'low', 'close']].max(axis=1)
    df['low'] = df[['open', 'high', 'low', 'close']].min(axis=1)
    
    # 删除包含NaN的行
    df = df.dropna()
    
    print(f"📊 生成示例数据完成:")
    print(f"记录数: {len(df)}")
    print(f"时间范围: {df['timestamps'].min()} 到 {df['timestamps'].max()}")
    print(f"价格范围: {df['close'].min():.3f} - {df['close'].max():.3f}")
    print(f"平均成交量: {df['volume'].mean():,.0f}")
    
    # 保存为CSV文件
    filename = f"588000_sample_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}.csv"
    filepath = os.path.join(data_dir, filename)
    
    df.to_csv(filepath, index=False)
    print(f"\n✅ 数据已保存到: {filepath}")
    
    # 显示数据统计
    print(f"\n📈 数据统计:")
    print(f"开盘: {df['open'].min():.3f} - {df['open'].max():.3f}")
    print(f"最高: {df['high'].min():.3f} - {df['high'].max():.3f}")
    print(f"最低: {df['low'].min():.3f} - {df['low'].max():.3f}")
    print(f"收盘: {df['close'].min():.3f} - {df['close'].max():.3f}")
    
    # 显示前5行数据
    print(f"\n📋 数据预览:")
    print(df.head())
    
    return filepath

if __name__ == "__main__":
    print("🚀 生成588000.SH ETF测试数据")
    
    # 生成详细的分钟级数据
    print("\n1. 生成详细分钟级数据...")
    detailed_path = generate_sample_etf_data()
    
    print(f"\n✅ 数据生成完成!")
    print(f"数据文件: {detailed_path}")
    print(f"\n🌐 现在可以访问 http://127.0.0.1:7070 使用WebUI测试这些数据")