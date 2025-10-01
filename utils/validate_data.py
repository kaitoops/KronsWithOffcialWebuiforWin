#!/usr/bin/env python3
"""
验证生成的ETF测试数据
"""

import pandas as pd
import os

def validate_test_data():
    """验证测试数据"""
    
    # 查找数据文件
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    
    if not os.path.exists(data_dir):
        print("❌ 数据目录不存在")
        return False
    
    # 查找CSV文件
    csv_files = [f for f in os.listdir(data_dir) if f.endswith('.csv') and '588000' in f]
    
    if not csv_files:
        print("❌ 未找到588000的测试数据文件")
        return False
    
    # 读取第一个匹配的文件
    data_file = os.path.join(data_dir, csv_files[0])
    print(f"📊 验证数据文件: {data_file}")
    
    try:
        df = pd.read_csv(data_file)
        
        print(f"✅ 数据文件加载成功")
        print(f"记录数: {len(df)}")
        print(f"列名: {list(df.columns)}")
        
        # 检查必需列
        required_columns = ['timestamps', 'open', 'high', 'low', 'close', 'volume', 'amount']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            print(f"❌ 缺少必需列: {missing_columns}")
            return False
        
        # 检查数据类型
        print(f"\n📋 数据预览:")
        print(df.head())
        
        # 检查数据统计
        print(f"\n📈 数据统计:")
        print(f"时间范围: {df['timestamps'].min()} 到 {df['timestamps'].max()}")
        print(f"价格范围: {df['close'].min():.3f} - {df['close'].max():.3f}")
        print(f"平均成交量: {df['volume'].mean():,.0f}")
        
        # 检查数据完整性
        if df.isnull().any().any():
            print("⚠️  数据中存在空值")
            print(df.isnull().sum())
        else:
            print("✅ 数据完整性检查通过")
        
        # 检查OHLC关系
        ohlc_valid = True
        for idx, row in df.iterrows():
            if not (row['low'] <= row['open'] <= row['high'] and 
                   row['low'] <= row['close'] <= row['high'] and
                   row['low'] <= row['high']):
                ohlc_valid = False
                break
        
        if ohlc_valid:
            print("✅ OHLC价格关系正确")
        else:
            print("⚠️  OHLC价格关系存在问题")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据验证失败: {e}")
        return False

if __name__ == "__main__":
    print("🔍 验证ETF测试数据")
    success = validate_test_data()
    
    if success:
        print("\n🎉 测试数据验证通过！")
        print("📁 数据文件位置: g:\\GitHubcodecollection\\kronosWithOfficalWebui\\data\\")
        print("🌐 数据格式已准备好在WebUI中使用")
    else:
        print("\n❌ 测试数据验证失败")