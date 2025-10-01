"""
测试不同数据源和时间段的可用性
"""

import pandas as pd
import akshare as ak
import datetime
import time
from data_source_tracker import DataSourceTracker

def test_akshare_time_ranges():
    """测试AKshare不同时间段的可用性"""
    
    tracker = DataSourceTracker()
    
    # 测试不同的时间范围
    time_ranges = [
        {
            'name': '最近1天',
            'start_date': (datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d'),
            'end_date': datetime.datetime.now().strftime('%Y-%m-%d')
        },
        {
            'name': '最近3天',
            'start_date': (datetime.datetime.now() - datetime.timedelta(days=3)).strftime('%Y-%m-%d'),
            'end_date': datetime.datetime.now().strftime('%Y-%m-%d')
        },
        {
            'name': '最近7天',
            'start_date': (datetime.datetime.now() - datetime.timedelta(days=7)).strftime('%Y-%m-%d'),
            'end_date': datetime.datetime.now().strftime('%Y-%m-%d')
        },
        {
            'name': '最近30天',
            'start_date': (datetime.datetime.now() - datetime.timedelta(days=30)).strftime('%Y-%m-%d'),
            'end_date': datetime.datetime.now().strftime('%Y-%m-%d')
        },
        {
            'name': '本月',
            'start_date': datetime.datetime.now().replace(day=1).strftime('%Y-%m-%d'),
            'end_date': datetime.datetime.now().strftime('%Y-%m-%d')
        },
        {
            'name': '本季度',
            'start_date': datetime.datetime.now().replace(month=((datetime.datetime.now().month - 1) // 3) * 3 + 1, day=1).strftime('%Y-%m-%d'),
            'end_date': datetime.datetime.now().strftime('%Y-%m-%d')
        }
    ]
    
    # 测试不同的标的
    symbols = [
        {
            'symbol': '000001.SH',
            'name': '上证指数',
            'timeframes': ['daily']
        },
        {
            'symbol': '399001.SZ',
            'name': '深证成指',
            'timeframes': ['daily']
        },
        {
            'symbol': '000300.SH',
            'name': '沪深300',
            'timeframes': ['daily']
        },
        {
            'symbol': '000016.SH',
            'name': '上证50',
            'timeframes': ['daily']
        },
        {
            'symbol': '399006.SZ',
            'name': '创业板指',
            'timeframes': ['daily']
        }
    ]
    
    print("🔍 开始测试AKshare数据源可用性...")
    print("=" * 80)
    
    results = []
    
    for symbol_info in symbols:
        symbol = symbol_info['symbol']
        name = symbol_info['name']
        
        print(f"\n📊 测试标的: {symbol} ({name})")
        print("-" * 40)
        
        for timeframe in symbol_info['timeframes']:
            print(f"时间框架: {timeframe}")
            
            for time_range in time_ranges:
                range_name = time_range['name']
                start_date = time_range['start_date']
                end_date = time_range['end_date']
                
                print(f"  时间段: {range_name} ({start_date} 到 {end_date})")
                
                result = tracker.test_data_source(
                    data_source='akshare',
                    symbol=symbol,
                    timeframe=timeframe,
                    start_date=start_date,
                    end_date=end_date
                )
                
                results.append({
                    'symbol': symbol,
                    'name': name,
                    'timeframe': timeframe,
                    'time_range': range_name,
                    'start_date': start_date,
                    'end_date': end_date,
                    'success': result['success'],
                    'data_count': result['data_count'],
                    'duration_ms': result['duration_ms'],
                    'error': result['error']
                })
                
                if result['success']:
                    print(f"     ✅ 成功: {result['data_count']} 条记录, 耗时: {result['duration_ms']:.2f}ms")
                else:
                    print(f"     ❌ 失败: {result['error']}")
    
    # 生成详细报告
    print("\n" + "=" * 80)
    print("📋 详细测试报告")
    print("=" * 80)
    
    # 统计成功率
    total_tests = len(results)
    successful_tests = len([r for r in results if r['success']])
    success_rate = (successful_tests / total_tests) * 100
    
    print(f"总测试数: {total_tests}")
    print(f"成功数: {successful_tests}")
    print(f"成功率: {success_rate:.1f}%")
    
    # 按标的统计
    print("\n📊 按标的统计:")
    symbol_stats = {}
    for result in results:
        symbol = result['symbol']
        if symbol not in symbol_stats:
            symbol_stats[symbol] = {'total': 0, 'success': 0}
        
        symbol_stats[symbol]['total'] += 1
        if result['success']:
            symbol_stats[symbol]['success'] += 1
    
    for symbol, stats in symbol_stats.items():
        symbol_name = next((s['name'] for s in symbols if s['symbol'] == symbol), symbol)
        rate = (stats['success'] / stats['total']) * 100
        print(f"  {symbol} ({symbol_name}): {stats['success']}/{stats['total']} ({rate:.1f}%)")
    
    # 按时间段统计
    print("\n📅 按时间段统计:")
    timeframe_stats = {}
    for result in results:
        timeframe = result['time_range']
        if timeframe not in timeframe_stats:
            timeframe_stats[timeframe] = {'total': 0, 'success': 0}
        
        timeframe_stats[timeframe]['total'] += 1
        if result['success']:
            timeframe_stats[timeframe]['success'] += 1
    
    for timeframe, stats in timeframe_stats.items():
        rate = (stats['success'] / stats['total']) * 100
        print(f"  {timeframe}: {stats['success']}/{stats['total']} ({rate:.1f}%)")
    
    # 显示成功的测试用例
    print("\n✅ 成功的测试用例:")
    successful_results = [r for r in results if r['success']]
    for result in successful_results:
        print(f"  {result['symbol']} ({result['name']}) - {result['time_range']}: {result['data_count']} 条记录")
    
    # 显示失败的测试用例
    print("\n❌ 失败的测试用例:")
    failed_results = [r for r in results if not r['success']]
    for result in failed_results:
        print(f"  {result['symbol']} ({result['name']}) - {result['time_range']}: {result['error']}")
    
    # 生成可用性建议
    print("\n💡 可用性建议:")
    
    # 检查哪些标的可用
    available_symbols = set([r['symbol'] for r in results if r['success']])
    if available_symbols:
        print(f"  ✅ 可用的标的: {', '.join(available_symbols)}")
    
    # 检查哪些时间段可用
    available_timeframes = set([r['time_range'] for r in results if r['success']])
    if available_timeframes:
        print(f"  ✅ 可用的时间段: {', '.join(available_timeframes)}")
    
    # 建议
    if success_rate < 50:
        print("  ⚠️  成功率较低，建议:")
        print("     • 检查网络连接")
        print("     • 更新AKshare版本: pip install --upgrade akshare")
        print("     • 尝试其他数据源")
    
    return results

def test_alternative_akshare_methods():
    """测试AKshare的替代方法"""
    
    print("\n" + "=" * 80)
    print("🔄 测试AKshare替代方法")
    print("=" * 80)
    
    methods = [
        {
            'name': '股票实时数据',
            'function': ak.stock_zh_a_spot_em,
            'args': {}
        },
        {
            'name': 'ETF实时数据',
            'function': ak.fund_etf_spot_em,
            'args': {}
        },
        {
            'name': '指数实时数据',
            'function': ak.stock_zh_index_spot_em,
            'args': {}
        },
        {
            'name': '股票历史数据(日线)',
            'function': ak.stock_zh_a_hist,
            'args': {'symbol': '000001', 'period': 'daily', 'start_date': '20250101', 'end_date': '20250927'}
        }
    ]
    
    for method in methods:
        print(f"\n🔍 测试方法: {method['name']}")
        
        try:
            start_time = time.time()
            result = method['function'](**method['args'])
            duration = (time.time() - start_time) * 1000
            
            if result is not None and not result.empty:
                print(f"  ✅ 成功: {len(result)} 条记录, 耗时: {duration:.2f}ms")
                print(f"     列名: {list(result.columns)}")
                if len(result) > 0:
                    print(f"     示例数据:")
                    print(result.head(3).to_string())
            else:
                print(f"  ⚠️  数据为空")
                
        except Exception as e:
            print(f"  ❌ 失败: {e}")

if __name__ == "__main__":
    # 测试主要时间范围
    results = test_akshare_time_ranges()
    
    # 测试替代方法
    test_alternative_akshare_methods()
    
    # 生成最终报告
    print("\n" + "=" * 80)
    print("🎯 最终建议")
    print("=" * 80)
    
    # 基于测试结果给出建议
    successful_symbols = set([r['symbol'] for r in results if r['success']])
    
    if successful_symbols:
        print("✅ 推荐使用的标的:")
        for symbol in successful_symbols:
            print(f"  • {symbol}")
        
        print("\n📊 推荐的数据获取策略:")
        print("  1. 优先使用日线数据(daily)")
        print("  2. 选择最近7-30天的时间范围")
        print("  3. 使用上证指数(000001.SH)作为基准测试")
    else:
        print("❌ 当前AKshare数据源存在问题")
        print("💡 建议:")
        print("  1. 检查网络连接")
        print("  2. 更新AKshare: pip install --upgrade akshare")
        print("  3. 考虑使用其他数据源(如tushare、baostock等)")
        print("  4. 使用本地测试数据文件")