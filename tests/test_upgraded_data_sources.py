"""
测试升级后的数据源
验证新数据源与修复代码的兼容性
"""

import sys
import os
import pandas as pd
import datetime
import time
from typing import Dict, List, Any

# 添加项目路径到系统路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from akshare_fixed_implementation import AKShareFixed
from data_source_tracker import DataSourceTracker

def test_upgraded_data_sources():
    """测试升级后的数据源"""
    
    print("🚀 开始测试升级后的数据源")
    print("=" * 60)
    
    # 初始化修复后的AKShare实现
    ak_fixed = AKShareFixed(max_retries=3, retry_delay=2.0)
    
    # 初始化数据源追踪器
    tracker = DataSourceTracker()
    
    # 测试用例配置
    test_cases = [
        {
            'name': '股票日线数据 - 上证指数',
            'symbol': '000001.SH',
            'timeframe': 'daily',
            'start_date': '2025-09-01',
            'end_date': '2025-09-27',
            'test_type': 'daily_stock'
        },
        {
            'name': '股票日线数据 - 沪深300',
            'symbol': '000300.SH',
            'timeframe': 'daily',
            'start_date': '2025-09-01',
            'end_date': '2025-09-27',
            'test_type': 'daily_stock'
        },
        {
            'name': 'ETF日线数据 - 科创50ETF',
            'symbol': '588000.SH',
            'timeframe': 'daily',
            'start_date': '2025-09-01',
            'end_date': '2025-09-27',
            'test_type': 'daily_etf'
        },
        {
            'name': '指数日线数据 - 上证指数',
            'symbol': 'sh000001',
            'timeframe': 'daily',
            'start_date': '2025-09-01',
            'end_date': '2025-09-27',
            'test_type': 'daily_index'
        },
        {
            'name': '实时数据 - 股票',
            'symbol': '000001.SH',
            'timeframe': 'realtime',
            'start_date': '',
            'end_date': '',
            'test_type': 'realtime_stock'
        }
    ]
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📊 测试用例 {i}: {test_case['name']}")
        print(f"   标的: {test_case['symbol']}")
        print(f"   时间框架: {test_case['timeframe']}")
        
        start_time = time.time()
        
        # 开始测试事件
        test_event = tracker.start_download(
            data_source='akshare',
            symbol=test_case['symbol'],
            timeframe=test_case['timeframe'],
            start_date=test_case['start_date'],
            end_date=test_case['end_date']
        )
        
        try:
            # 根据测试类型调用不同的方法
            if test_case['test_type'] == 'daily_stock':
                df = ak_fixed.get_stock_daily_data(
                    test_case['symbol'],
                    test_case['start_date'],
                    test_case['end_date']
                )
            elif test_case['test_type'] == 'daily_etf':
                df = ak_fixed.get_etf_daily_data(
                    test_case['symbol'],
                    test_case['start_date'],
                    test_case['end_date']
                )
            elif test_case['test_type'] == 'daily_index':
                df = ak_fixed.get_index_daily_data(test_case['symbol'])
            elif test_case['test_type'] == 'realtime_stock':
                df = ak_fixed.get_realtime_data('stock')
            else:
                df = None
            
            duration_ms = (time.time() - start_time) * 1000
            
            if df is not None and not df.empty:
                # 记录成功
                tracker.download_success(
                    test_event,
                    data_count=len(df),
                    file_path=f"test_data_{test_case['symbol']}.csv",
                    duration_ms=duration_ms
                )
                
                result = {
                    'test_case': test_case['name'],
                    'symbol': test_case['symbol'],
                    'success': True,
                    'data_count': len(df),
                    'duration_ms': duration_ms,
                    'error': None,
                    'columns': list(df.columns),
                    'sample_data': df.head(3).to_dict('records') if len(df) > 0 else []
                }
                
                print(f"    ✅ 成功: {len(df)} 条记录")
                print(f"    ⏱️  耗时: {duration_ms:.2f}ms")
                print(f"    📊 列名: {list(df.columns)}")
                
            else:
                # 记录失败
                error_msg = "数据为空"
                tracker.download_error(test_event, Exception(error_msg))
                
                result = {
                    'test_case': test_case['name'],
                    'symbol': test_case['symbol'],
                    'success': False,
                    'data_count': 0,
                    'duration_ms': duration_ms,
                    'error': error_msg,
                    'columns': [],
                    'sample_data': []
                }
                
                print(f"    ❌ 失败: {error_msg}")
                
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            
            # 记录错误
            tracker.download_error(test_event, e)
            
            result = {
                'test_case': test_case['name'],
                'symbol': test_case['symbol'],
                'success': False,
                'data_count': 0,
                'duration_ms': duration_ms,
                'error': str(e),
                'columns': [],
                'sample_data': []
            }
            
            print(f"    ❌ 错误: {str(e)}")
        
        results.append(result)
    
    # 生成测试报告
    print("\n" + "=" * 60)
    print("📋 升级数据源测试报告")
    print("=" * 60)
    
    # 统计结果
    total_tests = len(results)
    successful_tests = len([r for r in results if r['success']])
    failed_tests = total_tests - successful_tests
    success_rate = (successful_tests / total_tests) * 100
    
    print(f"总测试数: {total_tests}")
    print(f"成功数: {successful_tests}")
    print(f"失败数: {failed_tests}")
    print(f"成功率: {success_rate:.1f}%")
    
    # 详细结果
    print("\n📊 详细结果:")
    for result in results:
        status = "✅ 成功" if result['success'] else "❌ 失败"
        print(f"  {result['test_case']}: {status}")
        if result['success']:
            print(f"    记录数: {result['data_count']}")
            print(f"    耗时: {result['duration_ms']:.2f}ms")
        else:
            print(f"    错误: {result['error']}")
    
    # 生成数据源可用性报告
    print("\n📈 数据源可用性报告:")
    availability_report = tracker.generate_availability_report()
    
    print(f"生成时间: {availability_report['generated_at']}")
    
    if availability_report['error_statistics']:
        print("\n⚠️  错误统计:")
        for data_source, errors in availability_report['error_statistics'].items():
            print(f"  {data_source}:")
            for error_type, count in errors.items():
                print(f"    {error_type}: {count} 次")
    
    if availability_report['recommendations']:
        print("\n💡 建议:")
        for rec in availability_report['recommendations']:
            print(f"  [{rec['priority'].upper()}] {rec['message']}")
            print(f"    操作: {rec['action']}")
    
    # 返回测试结果
    return {
        'total_tests': total_tests,
        'successful_tests': successful_tests,
        'failed_tests': failed_tests,
        'success_rate': success_rate,
        'results': results,
        'availability_report': availability_report
    }

def compare_with_previous_results():
    """与之前的结果进行比较"""
    
    print("\n🔄 与之前测试结果比较")
    print("=" * 60)
    
    # 这里可以添加与之前测试结果的比较逻辑
    # 例如：读取之前的日志文件或测试结果进行比较
    
    # 暂时返回简单的比较信息
    return {
        'comparison': '需要实现具体的比较逻辑',
        'improvement': '待评估'
    }

if __name__ == "__main__":
    # 运行测试
    test_results = test_upgraded_data_sources()
    
    # 进行比较
    comparison_results = compare_with_previous_results()
    
    print("\n🎯 测试完成")
    print("=" * 60)
    print(f"最终成功率: {test_results['success_rate']:.1f}%")
    
    # 根据测试结果给出建议
    if test_results['success_rate'] >= 80:
        print("✅ 数据源升级效果良好，可以继续WebUI整合")
    elif test_results['success_rate'] >= 50:
        print("⚠️  数据源升级效果一般，建议进一步优化后再整合")
    else:
        print("❌ 数据源升级效果不佳，需要重新检查数据源配置")
        
    print("\n📝 下一步: 根据测试结果决定是否继续WebUI整合")