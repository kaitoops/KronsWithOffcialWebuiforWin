#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试验证API的脚本
"""

import requests
import json
import sys
import os

# 添加项目路径到系统路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from integrated_webui import validate_symbol_type

def test_direct_validation():
    """直接测试验证函数"""
    print("=== 直接验证测试 ===")
    
    test_codes = ['510300', '159915', '510300.SH', '159915.SZ', '000001', '600000', '999999']
    
    for code in test_codes:
        print(f"\n测试代码: {code}")
        try:
            # 直接调用验证函数
            result = validate_symbol_type(code)
            print(f"验证结果: {json.dumps(result, ensure_ascii=False, indent=2)}")
        except Exception as e:
            print(f"验证失败: {e}")

def test_edge_cases():
    """测试边界情况"""
    print("\n=== 边界情况测试 ===")
    
    edge_cases = [
        '510050',  # 常见ETF
        '159919',  # 常见ETF
        '000002',  # 常见股票
        '600036',  # 常见股票
        '123456',  # 6位数字但不是常见代码
        '12345',   # 5位数字
        '1234567', # 7位数字
        'abc123',  # 非纯数字
        'sh510300', # 带前缀
        'sz159915', # 带前缀
    ]
    
    for code in edge_cases:
        print(f"\n测试代码: {code}")
        try:
            result = validate_symbol_type(code)
            print(f"验证结果: {json.dumps(result, ensure_ascii=False, indent=2)}")
        except Exception as e:
            print(f"验证失败: {e}")

if __name__ == "__main__":
    print("开始调试验证功能...")
    test_direct_validation()
    test_edge_cases()