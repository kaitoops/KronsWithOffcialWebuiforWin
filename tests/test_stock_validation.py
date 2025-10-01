# -*- coding: utf-8 -*-
import sys
sys.path.append(r"C:\Program Files\Python310\Lib\site-packages")
import akshare as ak
import json

# 测试股票代码验证
try:
    stock_df = ak.stock_zh_a_hist(symbol='000001', period='daily', start_date='20240101', end_date='20240102')
    if stock_df is not None and not stock_df.empty:
        result = {
            'success': True,
            'symbol': '000001',
            'type': 'stock',
            'message': '股票代码验证成功'
        }
        print(json.dumps(result))
        print("股票数据预览:")
        print(stock_df.head())
    else:
        print('股票数据为空')
except Exception as e:
    print(f'股票验证错误: {e}')

# 测试其他ETF代码
try:
    etf_df = ak.fund_etf_hist_sina(symbol='159915')
    if etf_df is not None and not etf_df.empty:
        result = {
            'success': True,
            'symbol': '159915',
            'type': 'etf',
            'message': 'ETF代码验证成功'
        }
        print(json.dumps(result))
        print("ETF数据预览:")
        print(etf_df.head())
    else:
        print('ETF数据为空')
except Exception as e:
    print(f'ETF验证错误: {e}')