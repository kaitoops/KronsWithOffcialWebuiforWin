"""
测试修复后的AKShare API调用
根据官方文档验证正确的API使用方法
"""

import akshare as ak
import pandas as pd
import datetime
import os

def test_akshare_apis():
    """测试AKShare各种API的正确使用方法"""
    
    print("🚀 开始测试AKShare API调用")
    print("=" * 60)
    
    # 测试1: 股票历史数据
    print("\n📊 测试1: 股票历史数据 (stock_zh_a_hist)")
    try:
        df = ak.stock_zh_a_hist(
            symbol="000001",  # 纯数字代码
            period="daily",
            start_date="20240101",
            end_date="20240110",
            adjust="hfq"  # 后复权
        )
        print(f"✅ 成功获取数据，记录数: {len(df)}")
        print(f"列名: {df.columns.tolist()}")
        print(f"数据预览:")
        print(df.head(3))
    except Exception as e:
        print(f"❌ 失败: {e}")
    
    # 测试2: 指数历史数据
    print("\n📈 测试2: 指数历史数据 (stock_zh_index_daily)")
    try:
        df = ak.stock_zh_index_daily(symbol="sh000001")  # 上证指数
        print(f"✅ 成功获取数据，记录数: {len(df)}")
        print(f"列名: {df.columns.tolist()}")
        print(f"数据预览:")
        print(df.head(3))
    except Exception as e:
        print(f"❌ 失败: {e}")
    
    # 测试3: 股票分钟数据
    print("\n⏱️  测试3: 股票分钟数据 (stock_zh_a_hist_min_em)")
    try:
        df = ak.stock_zh_a_hist_min_em(
            symbol="000001",  # 纯数字代码
            start_date="20240101",
            end_date="20240102",
            period="1",
            adjust="hfq"  # 后复权
        )
        print(f"✅ 成功获取数据，记录数: {len(df)}")
        print(f"列名: {df.columns.tolist()}")
        if len(df) > 0:
            print(f"数据预览:")
            print(df.head(3))
    except Exception as e:
        print(f"❌ 失败: {e}")
    
    # 测试4: 实时数据
    print("\n📡 测试4: 实时数据 (stock_zh_a_spot_em)")
    try:
        df = ak.stock_zh_a_spot_em()
        print(f"✅ 成功获取数据，记录数: {len(df)}")
        print(f"列名: {df.columns.tolist()}")
        # 查找特定股票
        target = df[df['代码'] == '000001']
        if not target.empty:
            print(f"平安银行实时数据:")
            print(target.iloc[0])
    except Exception as e:
        print(f"❌ 失败: {e}")
    
    # 测试5: ETF数据
    print("\n💰 测试5: ETF数据 (fund_etf_spot_em)")
    try:
        df = ak.fund_etf_spot_em()
        print(f"✅ 成功获取数据，记录数: {len(df)}")
        print(f"列名: {df.columns.tolist()}")
        # 查找588000相关ETF
        target = df[df['代码'].str.contains('588000', na=False)]
        if not target.empty:
            print(f"588000相关ETF:")
            print(target[['代码', '名称', '最新价', '涨跌幅']])
    except Exception as e:
        print(f"❌ 失败: {e}")
    
    # 测试6: 指数实时数据
    print("\n📊 测试6: 指数实时数据 (stock_zh_index_spot_em)")
    try:
        df = ak.stock_zh_index_spot_em()
        print(f"✅ 成功获取数据，记录数: {len(df)}")
        print(f"列名: {df.columns.tolist()}")
        # 查找上证指数
        target = df[df['代码'] == 'sh000001']
        if not target.empty:
            print(f"上证指数实时数据:")
            print(target.iloc[0])
    except Exception as e:
        print(f"❌ 失败: {e}")

def test_588000_specific():
    """专门测试588000.SH ETF数据"""
    
    print("\n" + "=" * 60)
    print("🎯 专门测试588000.SH ETF数据")
    print("=" * 60)
    
    # 测试不同的代码格式
    test_codes = [
        "588000",      # 纯数字
        "sh588000",    # 小写
        "SH588000",    # 大写
        "588000.SH"    # 带后缀
    ]
    
    for code in test_codes:
        print(f"\n🔄 测试代码格式: {code}")
        
        # 尝试实时数据
        try:
            df = ak.fund_etf_spot_em()
            target = df[df['代码'].str.contains('588000', na=False)]
            if not target.empty:
                print(f"✅ 找到588000 ETF: {target['名称'].iloc[0]}")
                print(f"   最新价: {target['最新价'].iloc[0]}")
                break
        except Exception as e:
            print(f"❌ 实时数据失败: {e}")
        
        # 尝试历史数据
        try:
            clean_code = code.replace('.SH', '').replace('.SZ', '')
            df = ak.stock_zh_a_hist(
                symbol=clean_code,
                period="daily",
                start_date="20240101",
                end_date="20240110",
                adjust="hfq"
            )
            print(f"✅ 历史数据成功，记录数: {len(df)}")
            break
        except Exception as e:
            print(f"❌ 历史数据失败: {e}")

def check_akshare_version():
    """检查AKShare版本和可用API"""
    
    print("\n" + "=" * 60)
    print("🔍 检查AKShare版本和API")
    print("=" * 60)
    
    try:
        # 检查版本
        import akshare
        print(f"AKShare版本: {akshare.__version__}")
        
        # 列出可用的API函数
        print("\n📋 可用的AKShare API函数:")
        api_functions = [func for func in dir(ak) if not func.startswith('_')]
        
        # 分类显示
        stock_apis = [f for f in api_functions if 'stock' in f.lower()]
        fund_apis = [f for f in api_functions if 'fund' in f.lower()]
        index_apis = [f for f in api_functions if 'index' in f.lower()]
        
        print(f"股票相关API ({len(stock_apis)}个): {stock_apis[:10]}...")
        print(f"基金相关API ({len(fund_apis)}个): {fund_apis[:10]}...")
        print(f"指数相关API ({len(index_apis)}个): {index_apis[:10]}...")
        
    except Exception as e:
        print(f"❌ 检查失败: {e}")

if __name__ == "__main__":
    # 检查版本和API
    check_akshare_version()
    
    # 测试各种API
    test_akshare_apis()
    
    # 专门测试588000
    test_588000_specific()
    
    print("\n" + "=" * 60)
    print("✅ AKShare API测试完成")
    print("=" * 60)