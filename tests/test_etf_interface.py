# -*- coding: utf-8 -*-
import sys
sys.path.append(r"C:\Program Files\Python310\Lib\site-packages")
import akshare as ak
import json

# 测试AKShare的ETF相关接口
print("测试AKShare ETF接口...")

# 测试获取ETF列表
try:
    etf_list = ak.fund_etf_spot_em()
    print("ETF列表:")
    print(etf_list.head() if etf_list is not None else "ETF列表为空")
except Exception as e:
    print(f"获取ETF列表错误: {e}")

# 测试不同的ETF代码格式
test_codes = ['510300', '510300.SH', 'sz159915', '159915', '159915.SZ']

for code in test_codes:
    print(f"\n测试代码: {code}")
    try:
        etf_df = ak.fund_etf_hist_sina(symbol=code)
        if etf_df is not None and not etf_df.empty:
            print(f"代码 {code} 验证成功，数据行数: {len(etf_df)}")
            print(etf_df.head())
        else:
            print(f"代码 {code} 数据为空")
    except Exception as e:
        print(f"代码 {code} 验证错误: {e}")

# 测试其他ETF数据接口
try:
    print("\n测试fund_etf_hist_em接口:")
    etf_em = ak.fund_etf_hist_em(symbol='159915', period="daily")
    print(etf_em.head() if etf_em is not None else "fund_etf_hist_em数据为空")
except Exception as e:
    print(f"fund_etf_hist_em错误: {e}")