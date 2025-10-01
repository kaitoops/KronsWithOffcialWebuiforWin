#!/usr/bin/env python3
"""
使用AKShare下载588000.SH ETF的分钟级数据
"""

import akshare as ak
import pandas as pd
import datetime
import os
import time

def download_etf_minute_data():
    """下载ETF分钟级数据"""
    
    # 创建数据目录
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    os.makedirs(data_dir, exist_ok=True)
    
    # 计算日期范围（近一周）
    end_date = datetime.datetime.now()
    start_date = end_date - datetime.timedelta(days=7)
    
    print(f"📊 下载588000.SH ETF数据")
    print(f"时间范围: {start_date.strftime('%Y-%m-%d')} 到 {end_date.strftime('%Y-%m-%d')}")
    
    # 尝试不同的股票代码格式
    stock_formats = [
        "588000.SH",  # 原始格式
        "588000",     # 纯数字
        "sh588000",   # akshare常见格式
        "SH588000"    # 大写格式
    ]
    
    df = None
    error_messages = []
    
    for stock_code in stock_formats:
        try:
            print(f"\n🔄 尝试股票代码格式: {stock_code}")
            
            # 下载分钟级数据 - 根据AKShare官方文档修正
            df = ak.stock_zh_a_hist_min_em(
                symbol=stock_code.replace('.SH', '').replace('.SZ', ''),  # 移除交易所后缀
                start_date=start_date.strftime('%Y%m%d'),
                end_date=end_date.strftime('%Y%m%d'),
                period="1",
                adjust="hfq"  # 添加复权参数
            )
            
            if df is not None and not df.empty:
                print(f"✅ 成功下载数据，共 {len(df)} 条记录")
                break
            else:
                print(f"⚠️ 数据为空")
                
        except Exception as e:
            error_msg = f"❌ {stock_code} 失败: {str(e)}"
            print(error_msg)
            error_messages.append(error_msg)
            continue
    
    if df is None or df.empty:
        print("\n❌ 所有格式都失败，尝试其他方法...")
        
        # 尝试使用股票列表查找正确的代码
        try:
            print("🔍 获取ETF列表...")
            etf_list = ak.fund_etf_category_sina(symbol="ETF基金")
            
            if '代码' in etf_list.columns:
                target_etf = etf_list[etf_list['代码'].str.contains('588000')]
                if not target_etf.empty:
                    correct_code = target_etf.iloc[0]['代码']
                    print(f"🎯 找到正确代码: {correct_code}")
                    
                    # 使用正确代码重新下载
                    df = ak.stock_zh_a_hist_min_em(
                        symbol=correct_code.replace('.SH', '').replace('.SZ', ''),  # 移除交易所后缀
                        start_date=start_date.strftime('%Y%m%d'),
                        end_date=end_date.strftime('%Y%m%d'),
                        period="1",
                        adjust="hfq"  # 添加复权参数
                    )
                    
                    if df is not None and not df.empty:
                        print(f"✅ 使用正确代码成功下载数据，共 {len(df)} 条记录")
                    
        except Exception as e:
            print(f"❌ ETF列表获取失败: {e}")
    
    if df is not None and not df.empty:
        # 重命名列以匹配WebUI要求
        column_mapping = {
            '时间': 'timestamps',
            '开盘': 'open',
            '收盘': 'close',
            '最高': 'high',
            '最低': 'low',
            '成交量': 'volume',
            '成交额': 'amount'
        }
        
        # 只映射存在的列
        available_mapping = {k: v for k, v in column_mapping.items() if k in df.columns}
        df = df.rename(columns=available_mapping)
        
        # 确保必需的列存在
        required_cols = ['open', 'high', 'low', 'close']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            print(f"❌ 缺少必需的列: {missing_cols}")
            print(f"可用的列: {df.columns.tolist()}")
            return None
        
        # 转换时间格式
        if 'timestamps' in df.columns:
            df['timestamps'] = pd.to_datetime(df['timestamps'])
        
        # 确保数值列是数值类型
        for col in ['open', 'high', 'low', 'close', 'volume', 'amount']:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # 删除包含NaN的行
        df = df.dropna(subset=required_cols)
        
        print(f"\n📈 数据处理完成:")
        print(f"记录数: {len(df)}")
        print(f"时间范围: {df['timestamps'].min()} 到 {df['timestamps'].max()}")
        print(f"价格范围: {df['close'].min():.2f} - {df['close'].max():.2f}")
        
        # 保存为CSV文件
        filename = f"588000_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}.csv"
        filepath = os.path.join(data_dir, filename)
        
        df.to_csv(filepath, index=False)
        print(f"\n✅ 数据已保存到: {filepath}")
        
        # 显示前5行数据
        print("\n📋 数据预览:")
        print(df.head())
        
        return filepath
        
    else:
        print("\n❌ 无法下载数据")
        if error_messages:
            print("错误信息:")
            for msg in error_messages:
                print(f"  - {msg}")
        return None

def test_alternative_methods():
    """尝试其他下载方法"""
    print("\n🔄 尝试替代方法...")
    
    try:
        # 方法1: 使用股票分时数据
        print("尝试股票分时数据...")
        df = ak.stock_zh_a_spot_em()
        
        # 筛选588000
        if '代码' in df.columns:
            target_stock = df[df['代码'] == '588000']
            if not target_stock.empty:
                print("✅ 找到588000的实时数据")
                print(target_stock)
                return target_stock
        
        # 方法2: 使用ETF实时数据
        print("尝试ETF实时数据...")
        etf_df = ak.fund_etf_spot_em()
        
        if '代码' in etf_df.columns:
            target_etf = etf_df[etf_df['代码'].str.contains('588000')]
            if not target_etf.empty:
                print("✅ 找到588000的ETF实时数据")
                print(target_etf)
                return target_etf
                
    except Exception as e:
        print(f"❌ 替代方法失败: {e}")
    
    return None

if __name__ == "__main__":
    print("🚀 开始下载588000.SH ETF数据")
    
    # 主要下载方法
    result = download_etf_minute_data()
    
    if result is None:
        print("\n🔄 尝试替代方法...")
        test_alternative_methods()
    
    print("\n✅ 下载任务完成")