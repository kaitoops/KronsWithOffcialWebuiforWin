#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
sys.path.append(r"C:\Program Files\Python310\Lib\site-packages")
import akshare as ak

def test_etf_interfaces():
    """测试AKShare的ETF接口"""
    print("AKShare版本:", ak.__version__)
    print("测试ETF接口...\n")
    
    test_codes = ['510300', '510300.SH', 'sz159915', '159915', '159915.SZ']
    
    for code in test_codes:
        print(f"测试代码: {code}")
        
        # 测试fund_etf_hist_em接口
        try:
            df = ak.fund_etf_hist_em(symbol=code, period="daily")
            if df is not None and not df.empty:
                print(f"  fund_etf_hist_em成功，数据行数: {len(df)}")
                print(f"  列名: {list(df.columns)}")
                print(f"  前3行数据:")
                print(df.head(3))
            else:
                print(f"  fund_etf_hist_em数据为空")
        except Exception as e:
            print(f"  fund_etf_hist_em失败: {str(e)[:200]}")
        
        # 测试fund_etf_hist_sina接口
        try:
            df = ak.fund_etf_hist_sina(symbol=code)
            if df is not None and not df.empty:
                print(f"  fund_etf_hist_sina成功，数据行数: {len(df)}")
                print(f"  列名: {list(df.columns)}")
                print(f"  前3行数据:")
                print(df.head(3))
            else:
                print(f"  fund_etf_hist_sina数据为空")
        except Exception as e:
            print(f"  fund_etf_hist_sina失败: {str(e)[:200]}")
        
        print("-" * 50)

if __name__ == "__main__":
    test_etf_interfaces()