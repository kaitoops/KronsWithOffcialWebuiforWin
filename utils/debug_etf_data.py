#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
详细调试ETF数据获取功能
"""

import sys
import os
import json
import tempfile
import subprocess

# 添加项目路径到系统路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from integrated_webui import AKSHARE_CONFIG

def debug_etf_data():
    """详细调试ETF数据获取"""
    print("=== ETF数据获取详细调试 ===")
    
    symbol = "510300"
    
    # 创建简单的Python脚本获取ETF数据
    etf_script = """# -*- coding: utf-8 -*-
import sys
sys.path.append(r"C:\\Program Files\\Python310\\Lib\\site-packages")
import akshare as ak
import pandas as pd
import json

symbol = "510300"
print("Start getting ETF data...")
print("Symbol: " + symbol)

try:
    # Try multiple ETF code formats
    etf_codes_to_try = [
        symbol,  # original code
        "sz" + symbol,  # Shenzhen ETF format
        "sh" + symbol,  # Shanghai ETF format
        symbol + ".SZ",  # Shenzhen suffix format
        symbol + ".SH"   # Shanghai suffix format
    ]
    
    print("Trying formats: " + str(etf_codes_to_try))
    
    df = None
    used_code = symbol
    
    for etf_code in etf_codes_to_try:
        print("Trying code: " + etf_code)
        try:
            # Try fund_etf_hist_em interface
            print("Trying fund_etf_hist_em interface...")
            temp_df = ak.fund_etf_hist_em(symbol=etf_code, period="daily")
            print("fund_etf_hist_em result: " + str(type(temp_df)))
            if temp_df is not None and not temp_df.empty:
                print("Success! Rows: " + str(len(temp_df)))
                df = temp_df
                used_code = etf_code
                break
            else:
                print("Data is empty")
        except Exception as em_e:
            print("fund_etf_hist_em failed: " + str(em_e))
            
        try:
            # Try fund_etf_hist_sina interface
            print("Trying fund_etf_hist_sina interface...")
            temp_df = ak.fund_etf_hist_sina(symbol=etf_code)
            print("fund_etf_hist_sina result: " + str(type(temp_df)))
            if temp_df is not None and not temp_df.empty:
                print("Success! Rows: " + str(len(temp_df)))
                df = temp_df
                used_code = etf_code
                break
            else:
                print("Data is empty")
        except Exception as sina_e:
            print("fund_etf_hist_sina failed: " + str(sina_e))
    
    if df is None or df.empty:
        print("All interfaces failed, cannot get data")
        error_result = {
            'success': False,
            'error': 'Cannot get ETF data. Tried formats: ' + str(etf_codes_to_try)
        }
        print(json.dumps(error_result))
    else:
        print("Success! Used code: " + used_code)
        print("Data shape: " + str(df.shape))
        print("Columns: " + str(list(df.columns)))
        
        # Return basic info
        result = {
            'success': True,
            'file_path': 'test.csv',
            'records': len(df),
            'columns': list(df.columns),
            'used_code': used_code
        }
        print(json.dumps(result))
    
except Exception as e:
    print("Overall exception: " + str(e))
    error_result = {
        'success': False,
        'error': str(e)
    }
    print(json.dumps(error_result))
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
        f.write(etf_script)
        temp_file = f.name
    
    print("Temporary file: " + temp_file)
    
    try:
        result = subprocess.run([AKSHARE_CONFIG['python_path'], temp_file], 
                              capture_output=True, text=True, encoding='utf-8')
        
        print("Return code: " + str(result.returncode))
        print("Standard output:\n" + result.stdout)
        print("Standard error:\n" + result.stderr)
        
    except Exception as e:
        print("Execution failed: " + str(e))
    finally:
        os.unlink(temp_file)

if __name__ == "__main__":
    debug_etf_data()