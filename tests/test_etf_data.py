#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试ETF数据获取功能
"""

import sys
import os
import json

# 添加项目路径到系统路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from integrated_webui import get_etf_data

def test_etf_data():
    """测试ETF数据获取"""
    print("=== ETF数据获取测试 ===")
    
    test_codes = ['510300', '159915']
    
    for code in test_codes:
        print(f"\n测试ETF代码: {code}")
        try:
            # 调用ETF数据获取函数
            result = get_etf_data(code)
            print(f"获取结果: {json.dumps(result, ensure_ascii=False, indent=2)}")
        except Exception as e:
            print(f"获取失败: {e}")

if __name__ == "__main__":
    test_etf_data()