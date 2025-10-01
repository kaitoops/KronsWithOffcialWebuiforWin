#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单调试ETF数据获取功能
"""

import sys
import os
import json
import tempfile
import subprocess

# 添加项目路径到系统路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from integrated_webui import AKSHARE_CONFIG

def debug_etf_simple():
    """简单调试ETF数据获取"""
    print("=== ETF数据获取简单调试 ===")
    
    symbol = "510300"
    start_date = ""
    end_date = ""
    DATA_DIR = "g:\\GitHubcodecollection\\kronosWithOfficalWebui\\data"
    
    # 创建简单的Python脚本
    etf_script = """# -*- coding: utf-8 -*-
import sys
sys.path.append(r"C:\\Program Files\\Python310\\Lib\\site-packages")
import akshare as ak
import pandas as pd
import json

print("=== 开始执行ETF脚本 ===")

symbol = "510300"
print("Symbol: " + symbol)

try:
    # 尝试获取ETF数据
    print("尝试获取ETF数据...")
    df = ak.fund_etf_hist_em(symbol=symbol, period="daily")
    print("获取结果类型: " + str(type(df)))
    
    if df is not None and not df.empty:
        print("数据获取成功!")
        print("数据形状: " + str(df.shape))
        print("列名: " + str(list(df.columns)))
        
        result = {
            'success': True,
            'records': len(df),
            'columns': list(df.columns)
        }
        print(json.dumps(result))
    else:
        print("数据为空")
        result = {
            'success': False,
            'error': '数据为空'
        }
        print(json.dumps(result))
        
except Exception as e:
    print("发生异常: " + str(e))
    result = {
        'success': False,
        'error': str(e)
    }
    print(json.dumps(result))

print("=== 脚本执行结束 ===")
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
        f.write(etf_script)
        temp_file = f.name
    
    print("临时文件: " + temp_file)
    
    try:
        print("执行子进程...")
        result = subprocess.run([AKSHARE_CONFIG['python_path'], temp_file], 
                              capture_output=True, text=False)  # 使用二进制模式
        
        print("返回码: " + str(result.returncode))
        
        # 尝试不同的编码方式解码输出
        encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']
        
        stdout_decoded = None
        stderr_decoded = None
        
        for encoding in encodings:
            try:
                stdout_decoded = result.stdout.decode(encoding)
                stderr_decoded = result.stderr.decode(encoding)
                print("使用编码 " + encoding + " 成功解码")
                break
            except UnicodeDecodeError:
                continue
        
        if stdout_decoded is None:
            # 如果所有编码都失败，使用错误忽略模式
            stdout_decoded = result.stdout.decode('utf-8', errors='ignore')
            stderr_decoded = result.stderr.decode('utf-8', errors='ignore')
            print("使用错误忽略模式解码")
        
        print("标准输出:")
        print(stdout_decoded)
        print("标准错误:")
        print(stderr_decoded)
        
        # 尝试解析JSON
        if stdout_decoded:
            lines = stdout_decoded.strip().split('\n')
            for line in lines:
                if line.strip().startswith('{'):
                    try:
                        json_data = json.loads(line.strip())
                        print("解析的JSON:")
                        print(json.dumps(json_data, indent=2, ensure_ascii=False))
                    except:
                        print("无法解析为JSON: " + line)
        
    except Exception as e:
        print("执行失败: " + str(e))
    finally:
        os.unlink(temp_file)

if __name__ == "__main__":
    debug_etf_simple()