#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试ETF数据获取的容错机制
"""

import sys
import os

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from integrated_webui import get_etf_data

def test_etf_robust():
    """测试ETF数据获取的容错机制"""
    print("=== 测试ETF数据获取容错机制 ===")
    
    # 测试多个ETF代码
    test_codes = ['510300', '159915', '512880', '512000']
    
    for symbol in test_codes:
        print(f"\n--- 测试ETF代码: {symbol} ---")
        
        try:
            result = get_etf_data(symbol, start_date='2024-01-01', end_date='2024-12-31')
            
            if result.get('success'):
                print(f"✓ 成功获取ETF数据: {symbol}")
                print(f"   文件路径: {result.get('file_path')}")
                print(f"   记录数: {result.get('records')}")
                print(f"   使用的代码格式: {result.get('used_code')}")
            else:
                print(f"✗ 获取ETF数据失败: {symbol}")
                print(f"   错误信息: {result.get('error')}")
                print("   注意: 这是数据源问题，不是脚本问题，程序会继续处理其他数据")
                
        except Exception as e:
            print(f"✗ 执行异常: {symbol}")
            print(f"   异常信息: {e}")
    
    print("\n=== 测试完成 ===")
    print("总结: 程序应该能够优雅地处理数据源不可用的情况，并继续处理其他ETF数据")

if __name__ == "__main__":
    test_etf_robust()