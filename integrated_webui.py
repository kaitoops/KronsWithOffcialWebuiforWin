import os
import pandas as pd
import numpy as np
import json
import plotly.graph_objects as go
import plotly.utils
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import subprocess
import sys
import tempfile
import shutil
import warnings
import traceback
import time
warnings.filterwarnings('ignore')

# 导入数据拉取日志系统
try:
    from data_pull_logger import get_data_pull_logger
    DATA_PULL_LOGGER_AVAILABLE = True
    data_pull_logger = get_data_pull_logger()
except ImportError as e:
    DATA_PULL_LOGGER_AVAILABLE = False
    print(f"Warning: Data pull logger not available: {e}")
    # 创建虚拟日志器
    class DummyDataPullLogger:
        def log_data_pull(self, *args, **kwargs): pass
        def get_recent_logs(self, *args, **kwargs): return []
        def get_statistics(self, *args, **kwargs): return {}
    
    data_pull_logger = DummyDataPullLogger()

# 导入错误追踪器
try:
    from integrated_error_tracker import get_error_tracker, IntegratedErrorTracker
    ERROR_TRACKER_AVAILABLE = True
    # 使用全局错误追踪器实例
    error_tracker = get_error_tracker()
except ImportError as e:
    ERROR_TRACKER_AVAILABLE = False
    print(f"Warning: Error tracker not available: {e}")
    # 创建虚拟错误追踪器
    class DummyErrorTracker:
        def track_error(self, *args, **kwargs): pass
        def track_model_error(self, *args, **kwargs): pass
        def track_prediction_error(self, *args, **kwargs): pass
        def track_akshare_error(self, *args, **kwargs): pass
        def track_r_error(self, *args, **kwargs): pass
        def track_api_error(self, *args, **kwargs): pass
        def get_recent_errors(self, *args, **kwargs): return []
        def get_error_statistics(self, *args, **kwargs): return {}
        def generate_error_report(self): return "Error tracker not available"
    
    error_tracker = DummyErrorTracker()
    get_error_tracker = lambda: error_tracker

# Add project root directory to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_root)

# 导入Kronos模型相关模块
try:
    from model.kronos import Kronos, KronosPredictor, KronosTokenizer
    MODEL_AVAILABLE = True
except ImportError as e:
    MODEL_AVAILABLE = False
    print(f"Warning: Kronos model library not available: {e}")
    print("Will use simulated data for demonstration")

# 导入本地模型配置
try:
    from config.local_model_config import LOCAL_MODEL_CONFIG
except ImportError:
    LOCAL_MODEL_CONFIG = {}

# 导入本地模型路径配置
try:
    from local_models_config import get_local_model_config, check_model_available
    LOCAL_MODELS_AVAILABLE = True
except ImportError:
    LOCAL_MODELS_AVAILABLE = False
    print("Warning: Local models configuration not available")

# 配置模板路径
template_dir = os.path.join(os.path.dirname(__file__), 'webui', 'templates')
app = Flask(__name__, template_folder=template_dir)
CORS(app)

# Global variables to store models
tokenizer = None
model = None
predictor = None

# Available model configurations
AVAILABLE_MODELS = {
    'kronos-mini': {
        'name': 'Kronos Mini (4.1M)',
        'model_id': 'NeoQuasar/Kronos-mini',
        'tokenizer_id': 'NeoQuasar/Kronos-Tokenizer-base',
        'params': '4.1M',
        'context_length': 2048,
        'description': '轻量级预测模型，适合快速预测'
    },
    'kronos-small': {
        'name': 'Kronos Small (24.7M)',
        'model_id': 'NeoQuasar/Kronos-small',
        'tokenizer_id': 'NeoQuasar/Kronos-Tokenizer-base',
        'params': '24.7M',
        'context_length': 2048,
        'description': '小型预测模型，平衡性能与速度'
    },
    'kronos-base': {
        'name': 'Kronos Base (102.3M)',
        'model_id': 'NeoQuasar/Kronos-base',
        'tokenizer_id': 'NeoQuasar/Kronos-Tokenizer-base',
        'params': '102.3M',
        'context_length': 2048,
        'description': '基础预测模型，提供最佳预测精度'
    }
}

# AKShare和R集成配置
AKSHARE_CONFIG = {
    'python_path': r"C:\Program Files\Python310\python.exe",
    'r_path': r"C:\Program Files\R\R-4.5.1\bin\Rscript.exe",
    'akshare_version': '1.17.57'
}

# 临时文件目录
TEMP_DIR = tempfile.mkdtemp()

# 数据文件目录
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

# 预测结果目录
PREDICTION_RESULTS_DIR = os.path.join(os.path.dirname(__file__), 'prediction_results')
if not os.path.exists(PREDICTION_RESULTS_DIR):
    os.makedirs(PREDICTION_RESULTS_DIR)

# ========== 数据文件管理功能 ==========

def load_data_files():
    """加载可用的数据文件"""
    data_files = []
    
    # 检查数据目录
    if os.path.exists(DATA_DIR):
        for filename in os.listdir(DATA_DIR):
            if filename.endswith('.csv') or filename.endswith('.json'):
                file_path = os.path.join(DATA_DIR, filename)
                file_size = os.path.getsize(file_path)
                
                # 获取文件基本信息
                try:
                    if filename.endswith('.csv'):
                        df = pd.read_csv(file_path)
                        records = len(df)
                        columns = list(df.columns)
                    else:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        records = len(data) if isinstance(data, list) else 1
                        columns = list(data.keys()) if isinstance(data, dict) else ['data']
                    
                    data_files.append({
                        'filename': filename,
                        'file_path': file_path,
                        'size': file_size,
                        'records': records,
                        'columns': columns,
                        'type': 'csv' if filename.endswith('.csv') else 'json'
                    })
                except Exception as e:
                    print(f"Error loading file {filename}: {e}")
    
    return data_files

def load_data_file(file_path):
    """加载指定数据文件"""
    try:
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
            return df.to_dict('records'), list(df.columns)
        elif file_path.endswith('.json'):
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if isinstance(data, list):
                return data, list(data[0].keys()) if data else []
            else:
                return [data], list(data.keys())
        else:
            return [], []
    except Exception as e:
        print(f"Error loading data file {file_path}: {e}")
        return [], []

def save_prediction_results(file_path, prediction_type, prediction_results, actual_data=None, input_data=None, prediction_params=None):
    """保存预测结果"""
    try:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        result_file = os.path.join(PREDICTION_RESULTS_DIR, f'prediction_{timestamp}.json')
        
        result_data = {
            'timestamp': timestamp,
            'prediction_type': prediction_type,
            'prediction_results': prediction_results,
            'actual_data': actual_data or [],
            'input_data': input_data.to_dict('records') if input_data is not None else [],
            'prediction_params': prediction_params or {},
            'source_file': file_path
        }
        
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(result_data, f, ensure_ascii=False, indent=2)
        
        return result_file
    except Exception as e:
        print(f"Error saving prediction results: {e}")
        return None

# ========== AKShare R集成功能 ==========

def check_akshare_environment():
    """检查AKShare环境是否正常"""
    try:
        # 检查Python环境
        result = subprocess.run([AKSHARE_CONFIG['python_path'], '--version'], 
                              capture_output=True, text=True)
        if result.returncode != 0:
            return False, f"Python环境检查失败: {result.stderr}"
        
        # 检查AKShare是否可用
        check_script = f"""# -*- coding: utf-8 -*-
import sys
sys.path.append(r"C:\\Program Files\\Python310\\Lib\\site-packages")
try:
    import akshare as ak
    print("AKShare version: " + str(ak.__version__))
    print("SUCCESS")
except ImportError as e:
    print("ERROR: " + str(e))
"""
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(check_script)
            temp_file = f.name
        
        try:
            result = subprocess.run([AKSHARE_CONFIG['python_path'], temp_file], 
                              capture_output=True, text=True)
            os.unlink(temp_file)
            
            if "SUCCESS" in result.stdout:
                return True, "AKShare环境正常"
            else:
                # 更详细的错误信息，包括stdout和stderr
                error_info = f"stdout: {result.stdout}, stderr: {result.stderr}"
                return False, f"AKShare导入失败: {error_info}"
        except Exception as e:
            return False, f"检查过程出错: {e}"
            
    except Exception as e:
        return False, f"环境检查异常: {e}"

def validate_symbol_type(symbol):
    """验证代码类型并返回类型信息"""
    try:
        # 简化验证逻辑 - 直接使用已知的ETF代码格式
        # 常见的ETF代码格式
        etf_formats = [
            symbol,  # 原代码
            f'sz{symbol}',  # 深市ETF格式
            f'sh{symbol}',  # 沪市ETF格式
            f'{symbol}.SZ',  # 深市后缀格式
            f'{symbol}.SH'   # 沪市后缀格式
        ]
        
        # 常见的ETF代码列表
        common_etf_codes = [
            '510300', '159915', '510050', '159919', '510500',
            '512100', '512000', '512010', '512880', '512800'
        ]
        
        # 常见的股票代码列表
        common_stock_codes = [
            '000001', '000002', '600000', '600036', '601318'
        ]
        
        # 检查是否是常见ETF代码
        if symbol in common_etf_codes:
            return {
                'success': True,
                'symbol': symbol,
                'type': 'etf',
                'message': 'ETF代码验证成功（基于常见代码列表）'
            }
        
        # 检查是否是常见股票代码
        if symbol in common_stock_codes:
            return {
                'success': True,
                'symbol': symbol,
                'type': 'stock',
                'message': '股票代码验证成功（基于常见代码列表）'
            }
        
        # 检查代码格式
        # ETF代码通常是6位数字
        if symbol.isdigit() and len(symbol) == 6:
            # 沪市ETF代码通常以51开头，深市ETF代码通常以15开头
            if symbol.startswith('51') or symbol.startswith('15'):
                return {
                    'success': True,
                    'symbol': symbol,
                    'type': 'etf',
                    'message': 'ETF代码验证成功（基于代码格式）'
                }
            else:
                return {
                    'success': True,
                    'symbol': symbol,
                    'type': 'stock',
                    'message': '股票代码验证成功（基于代码格式）'
                }
        
        # 检查带交易所后缀的格式
        if symbol.endswith('.SH') or symbol.endswith('.SZ'):
            code_part = symbol[:-3]
            if code_part.isdigit() and len(code_part) == 6:
                if code_part.startswith('51') or code_part.startswith('15'):
                    return {
                        'success': True,
                        'symbol': symbol,
                        'type': 'etf',
                        'message': 'ETF代码验证成功（基于交易所后缀格式）'
                    }
                else:
                    return {
                        'success': True,
                        'symbol': symbol,
                        'type': 'stock',
                        'message': '股票代码验证成功（基于交易所后缀格式）'
                    }
        
        # 检查带交易所前缀的格式
        if symbol.startswith('sh') or symbol.startswith('sz'):
            code_part = symbol[2:]
            if code_part.isdigit() and len(code_part) == 6:
                if code_part.startswith('51') or code_part.startswith('15'):
                    return {
                        'success': True,
                        'symbol': symbol,
                        'type': 'etf',
                        'message': 'ETF代码验证成功（基于交易所前缀格式）'
                    }
                else:
                    return {
                        'success': True,
                        'symbol': symbol,
                        'type': 'stock',
                        'message': '股票代码验证成功（基于交易所前缀格式）'
                    }
        
        # 如果无法识别，返回未知类型
        return {
            'success': False,
            'symbol': symbol,
            'type': 'unknown',
            'message': '无法识别代码类型，请检查代码格式是否正确。ETF代码通常是6位数字（如510300、159915）'
        }
            
    except Exception as e:
        return {'success': False, 'type': 'unknown', 'message': f"代码验证异常: {e}"}

def get_stock_data(symbol, time_range='recent_minute', custom_start_date=None, custom_end_date=None):
    """获取股票历史数据"""
    try:
        # 根据时间范围确定日期
        end_date = datetime.now().strftime('%Y%m%d')
        
        if time_range == 'recent_minute':
            # 最近一日分钟级数据
            start_date = datetime.now().strftime('%Y%m%d')
            period = '1'
            expected_records = 240  # 假设交易日有240分钟
        elif time_range == 'week_minute':
            # 一周分钟级数据
            start_date = (datetime.now() - timedelta(days=7)).strftime('%Y%m%d')
            period = '1'
            expected_records = 240 * 5  # 假设一周5个交易日
        elif time_range == 'month_daily':
            # 一个月内日级数据
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y%m%d')
            period = 'daily'
            expected_records = 30  # 一个月约30天
        elif time_range == 'custom' and custom_start_date and custom_end_date:
            # 自定义日期范围
            start_date = custom_start_date
            end_date = custom_end_date
            period = 'daily'
            expected_records = 0  # 自定义范围不预设期望记录数
        else:
            return {'success': False, 'error': '无效的时间范围或日期参数'}
        
        # 创建Python脚本获取股票数据
        stock_script = f"""# -*- coding: utf-8 -*-
import sys
sys.path.append(r"C:\\Program Files\\Python310\\Lib\\site-packages")
import akshare as ak
import pandas as pd
import json

try:
    # 获取股票数据
    df = ak.stock_zh_a_hist(symbol='{symbol}', period='{period}', 
                           start_date='{start_date}', end_date='{end_date}')
    
    # 保存为CSV文件
    output_file = r"{DATA_DIR}\\stock_{symbol}_{start_date}_{end_date}.csv"
    df.to_csv(output_file, index=False)
    
    # 返回基本信息
    result = {
        'success': True,
        'file_path': output_file,
        'records': len(df),
        'columns': list(df.columns),
        'date_range': {
            'start': df['日期'].min() if '日期' in df.columns else 'N/A',
            'end': df['日期'].max() if '日期' in df.columns else 'N/A'
        }
    }
    print(json.dumps(result))
    
except Exception as e:
    error_result = {
        'success': False,
        'error': str(e)
    }
    print(json.dumps(error_result))
"""
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
            f.write(stock_script)
            temp_file = f.name
        
        result = subprocess.run([AKSHARE_CONFIG['python_path'], temp_file], 
                              capture_output=True, text=True, encoding='utf-8')
        os.unlink(temp_file)
        
        # 解析JSON输出
        try:
            output_lines = result.stdout.strip().split('\n')
            json_output = None
            for line in output_lines:
                if line.startswith('{'):
                    json_output = json.loads(line)
                    break
            
            if json_output and json_output.get('success'):
                # 记录成功日志
                records_pulled = json_output.get('records', 0)
                data_pull_logger.log_data_pull(
                    symbol=symbol,
                    data_type='stock',
                    time_range=time_range,
                    success=True,
                    records_pulled=records_pulled,
                    records_expected=expected_records if expected_records > 0 else records_pulled,
                    details=json_output
                )
                return json_output
            else:
                error_msg = json_output.get('error', '未知错误') if json_output else 'JSON解析失败或返回空结果'
                # 记录失败日志
                data_pull_logger.log_data_pull(
                    symbol=symbol,
                    data_type='stock',
                    time_range=time_range,
                    success=False,
                    records_pulled=0,
                    records_expected=expected_records if expected_records > 0 else 1,
                    error_message=error_msg
                )
                return {'success': False, 'error': error_msg}
                
        except json.JSONDecodeError:
            error_msg = f"JSON解析失败: {result.stdout}"
            # 记录失败日志
            data_pull_logger.log_data_pull(
                symbol=symbol,
                data_type='stock',
                time_range=time_range,
                success=False,
                records_pulled=0,
                records_expected=expected_records if expected_records > 0 else 1,
                error_message=error_msg
            )
            return {'success': False, 'error': error_msg}
            
    except Exception as e:
        error_msg = f"获取股票数据异常: {e}"
        # 记录失败日志
        data_pull_logger.log_data_pull(
            symbol=symbol,
            data_type='stock',
            time_range=time_range,
            success=False,
            records_pulled=0,
            records_expected=expected_records if expected_records > 0 else 1,
            error_message=error_msg
        )
        return {'success': False, 'error': error_msg}

def get_etf_data(symbol, time_range='recent_minute', custom_start_date=None, custom_end_date=None):
    """获取ETF数据"""
    try:
        from datetime import datetime, timedelta
        
        # 根据时间范围设置日期参数
        if time_range == 'recent_minute':
            # 最近一日分钟级数据
            start_date = datetime.now().strftime('%Y%m%d')
            end_date = datetime.now().strftime('%Y%m%d')
            period = 'daily'  # ETF通常只有日级数据
            expected_records = 1  # 一天数据
        elif time_range == 'week_minute':
            # 一周分钟级数据
            start_date = (datetime.now() - timedelta(days=7)).strftime('%Y%m%d')
            end_date = datetime.now().strftime('%Y%m%d')
            period = 'daily'
            expected_records = 7  # 一周约7天
        elif time_range == 'month_daily':
            # 一个月内日级数据
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y%m%d')
            end_date = datetime.now().strftime('%Y%m%d')
            period = 'daily'
            expected_records = 30  # 一个月约30天
        elif time_range == 'custom' and custom_start_date and custom_end_date:
            # 自定义日期范围
            start_date = custom_start_date
            end_date = custom_end_date
            period = 'daily'
            expected_records = 0  # 自定义范围不预设期望记录数
        else:
            return {'success': False, 'error': '无效的时间范围或日期参数'}
        
        # 创建Python脚本获取ETF数据
        etf_script = """# -*- coding: utf-8 -*-
import sys
sys.path.append(r"C:\\Program Files\\Python310\\Lib\\site-packages")
import akshare as ak
import pandas as pd
import json
import time

symbol = """ + str(symbol) + """
start_date = """ + str(start_date) + """
end_date = """ + str(end_date) + """
DATA_DIR = """ + str(DATA_DIR) + """

try:
    # 尝试多种ETF代码格式
    etf_codes_to_try = [
        symbol,  # 原代码
        "sz" + symbol,  # 深市ETF格式
        "sh" + symbol,  # 沪市ETF格式
        symbol + ".SZ",  # 深市后缀格式
        symbol + ".SH"   # 沪市后缀格式
    ]
    
    df = None
    used_code = symbol
    
    # 数据源接口列表
    api_functions = [
        ("fund_etf_hist_em", ak.fund_etf_hist_em),
        ("fund_etf_hist_sina", ak.fund_etf_hist_sina)
    ]
    
    # 尝试获取数据，最多重试2次
    max_retries = 2
    retry_count = 0
    
    while retry_count <= max_retries and df is None:
        for etf_code in etf_codes_to_try:
            for api_name, api_func in api_functions:
                try:
                    if api_name == "fund_etf_hist_em":
                        temp_df = api_func(symbol=etf_code, period="daily")
                    else:
                        temp_df = api_func(symbol=etf_code)
                    
                    if temp_df is not None and not temp_df.empty:
                        df = temp_df
                        used_code = etf_code
                        break
                except Exception as api_e:
                    # 如果是网络连接错误，记录并继续尝试
                    error_str = str(api_e)
                    if "Connection" in error_str or "Remote" in error_str:
                        print(f"数据源接口 {api_name} 连接失败: {error_str}")
                    continue
            
            if df is not None:
                break
        
        if df is None or df.empty:
            error_result = {
                'success': False,
                'error': '数据源暂时不可用，请稍后重试或检查网络连接。尝试的ETF代码格式: ' + str(etf_codes_to_try)
            }
            print(json.dumps(error_result))
            return
    
    # 如果提供了日期范围，过滤数据
    if start_date and end_date:
        # 确保日期列存在
        if '日期' in df.columns:
            df['日期'] = pd.to_datetime(df['日期'])
            df = df[(df['日期'] >= pd.to_datetime(start_date)) & 
                    (df['日期'] <= pd.to_datetime(end_date))]
        elif 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            df = df[(df['date'] >= pd.to_datetime(start_date)) & 
                    (df['date'] <= pd.to_datetime(end_date))]
    
    # 保存为CSV文件
    output_file = DATA_DIR + "\\etf_" + symbol + "_" + start_date + "_" + end_date + ".csv" if start_date and end_date else DATA_DIR + "\\etf_" + symbol + ".csv"
    df.to_csv(output_file, index=False)
    
    # 返回基本信息
    result = {
        'success': True,
        'file_path': output_file,
        'records': len(df),
        'columns': list(df.columns),
        'used_code': used_code
    }
    print(json.dumps(result))
    
except Exception as e:
    error_result = {
        'success': False,
        'error': str(e)
    }
    print(json.dumps(error_result))
"""
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
            f.write(etf_script)
            temp_file = f.name
        
        # 尝试多种编码方式处理子进程输出
        result = subprocess.run([AKSHARE_CONFIG['python_path'], temp_file], 
                              capture_output=True, text=False)  # 使用二进制模式
        os.unlink(temp_file)
        
        # 尝试多种编码解码
        stdout_text = None
        encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']
        
        for encoding in encodings:
            try:
                stdout_text = result.stdout.decode(encoding)
                break
            except UnicodeDecodeError:
                continue
        
        if stdout_text is None:
            # 如果所有编码都失败，使用错误忽略模式
            stdout_text = result.stdout.decode('utf-8', errors='ignore')
        
        # 解析JSON输出
        try:
            output_lines = stdout_text.strip().split('\n')
            json_output = None
            for line in output_lines:
                if line.startswith('{'):
                    json_output = json.loads(line)
                    break
            
            if json_output and json_output.get('success'):
                # 记录成功日志
                records_pulled = json_output.get('records', 0)
                data_pull_logger.log_data_pull(
                    symbol=symbol,
                    data_type='etf',
                    time_range=time_range,
                    success=True,
                    records_pulled=records_pulled,
                    records_expected=expected_records if expected_records > 0 else records_pulled,
                    details=json_output
                )
                return json_output
            else:
                error_msg = json_output.get('error', '数据源暂时不可用') if json_output else '数据源接口无响应'
                # 记录失败日志
                data_pull_logger.log_data_pull(
                    symbol=symbol,
                    data_type='etf',
                    time_range=time_range,
                    success=False,
                    records_pulled=0,
                    records_expected=expected_records if expected_records > 0 else 1,
                    error_message=error_msg
                )
                return {'success': False, 'error': error_msg}
                
        except json.JSONDecodeError:
            error_msg = '数据源返回格式异常，请检查网络连接后重试'
            # 记录失败日志
            data_pull_logger.log_data_pull(
                symbol=symbol,
                data_type='etf',
                time_range=time_range,
                success=False,
                records_pulled=0,
                records_expected=expected_records if expected_records > 0 else 1,
                error_message=error_msg
            )
            return {'success': False, 'error': error_msg}
            
    except Exception as e:
        error_msg = f"获取ETF数据异常: {e}"
        # 记录失败日志
        data_pull_logger.log_data_pull(
            symbol=symbol,
            data_type='etf',
            time_range=time_range,
            success=False,
            records_pulled=0,
            records_expected=expected_records if expected_records > 0 else 1,
            error_message=error_msg
        )
        return {'success': False, 'error': error_msg}

def run_r_script(r_script, **kwargs):
    """执行R脚本"""
    try:
        # 创建临时R脚本文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.R', delete=False, delete_on_close=False) as f:
            # 添加必要的库导入和配置
            f.write("# 添加必要的库导入和配置\n")
            f.write("library(ggplot2)\n")
            f.write("library(dplyr)\n")
            f.write("library(jsonlite)\n")
            f.write("library(forecast)\n")
            f.write("\n")
            
            # 添加参数
            params = []
            for key, value in kwargs.items():
                if isinstance(value, str):
                    f.write(f'{key} <- "{value}"\n')
                else:
                    f.write(f'{key} <- {value}\n')
                params.append(key)
            
            f.write("\n")
            f.write("# 用户脚本\n")
            f.write(r_script)
            f.write("\n")
            
            # 添加结果输出
            f.write("# 输出结果\n")
            f.write('cat("=== R SCRIPT OUTPUT START ===\n")\n')
            f.write('cat(toJSON(list(success = TRUE, output = result), auto_unbox = TRUE))\n')
            f.write('cat("\n=== R SCRIPT OUTPUT END ===\n")\n')
            
            temp_file = f.name
        
        # 执行R脚本
        result = subprocess.run([AKSHARE_CONFIG['r_path'], temp_file], 
                              capture_output=True, text=True)
        
        # 清理临时文件
        os.unlink(temp_file)
        
        # 解析输出
        output_lines = result.stdout.strip().split('\n')
        json_output = None
        
        for line in output_lines:
            if line.startswith('{"'):
                try:
                    json_output = json.loads(line)
                    break
                except json.JSONDecodeError:
                    continue
        
        if json_output and json_output.get('success'):
            return json_output
        else:
            return {
                'success': False,
                'error': result.stderr if result.stderr else 'R脚本执行失败',
                'stdout': result.stdout
            }
            
    except Exception as e:
        return {'success': False, 'error': f"执行R脚本异常: {e}"}

# ========== 模型预测功能 ==========

def perform_prediction(file_path, lookback=100, pred_len=30, T=1.0, top_p=0.9, top_k=0, sample_count=1, verbose=True, start_date=None):
    """执行预测"""
    try:
        if not MODEL_AVAILABLE or predictor is None:
            return None, None, "模型未加载，请先加载模型"
        
        # 加载数据
        df = pd.read_csv(file_path)
        
        # 处理时间列
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        elif '日期' in df.columns:
            df['日期'] = pd.to_datetime(df['日期'])
        
        # 选择开始日期
        if start_date and start_date != 'latest':
            if 'date' in df.columns:
                df = df[df['date'] >= pd.to_datetime(start_date)]
            elif '日期' in df.columns:
                df = df[df['日期'] >= pd.to_datetime(start_date)]
        
        # 准备输入数据
        x_df = df.tail(lookback).copy()
        
        # 使用模型进行预测
        predictions = []
        for _ in range(sample_count):
            # 准备时间戳数据
            if 'date' in x_df.columns:
                x_timestamp = pd.to_datetime(x_df['date'])
            elif '日期' in x_df.columns:
                x_timestamp = pd.to_datetime(x_df['日期'])
            else:
                # 如果没有日期列，使用索引作为时间戳
                x_timestamp = pd.date_range(start='2020-01-01', periods=len(x_df), freq='D')
            
            # 生成预测时间戳
            y_timestamp = pd.date_range(start=x_timestamp[-1] + pd.Timedelta(days=1), periods=pred_len, freq='D')
            
            pred_df = predictor.predict(
                x_df,
                x_timestamp=x_timestamp,
                y_timestamp=y_timestamp,
                pred_len=pred_len,
                T=T,  # 温度参数
                top_k=top_k,  # top-k参数
                top_p=top_p,  # top-p参数
                sample_count=1,  # 样本数量
                verbose=verbose  # 是否显示进度
            )
            predictions.append(pred_df)
        
        # 合并预测结果
        pred_df = pd.concat(predictions, ignore_index=True)
        
        # 生成图表数据
        chart_data = generate_chart_data(df, pred_df, lookback)
        
        return pred_df, chart_data, None
        
    except Exception as e:
        return None, None, f"预测失败: {str(e)}"

def generate_chart_data(original_df, pred_df, lookback):
    """生成图表数据 - 返回两个独立的图表：预测数据（上面）和历史数据（下面）"""
    try:
        # 准备历史数据
        hist_df = original_df.tail(lookback).copy()
        
        # 创建预测数据图表（上面框）
        pred_fig = go.Figure()
        
        # 添加预测数据
        if 'close' in pred_df.columns:
            pred_fig.add_trace(go.Scatter(
                x=pred_df.index,
                y=pred_df['close'],
                mode='lines+markers',
                name='预测数据',
                line=dict(color='red', width=2),
                marker=dict(size=4)
            ))
        
        # 更新预测图表布局
        pred_fig.update_layout(
            title='预测数据走势图',
            xaxis_title='时间',
            yaxis_title='价格',
            showlegend=True,
            height=400
        )
        
        # 创建历史数据图表（下面框）
        hist_fig = go.Figure()
        
        # 添加历史数据
        if 'close' in hist_df.columns:
            hist_fig.add_trace(go.Scatter(
                x=hist_df.index if 'date' not in hist_df.columns else hist_df['date'],
                y=hist_df['close'],
                mode='lines+markers',
                name='历史数据',
                line=dict(color='blue', width=2),
                marker=dict(size=4)
            ))
        
        # 更新历史图表布局
        hist_fig.update_layout(
            title='历史数据走势图',
            xaxis_title='时间',
            yaxis_title='价格',
            showlegend=True,
            height=400
        )
        
        # 返回两个图表的JSON数据
        return {
            'prediction_chart': json.loads(pred_fig.to_json()),
            'history_chart': json.loads(hist_fig.to_json())
        }
        
    except Exception as e:
        print(f"生成图表数据失败: {e}")
        return None

# ========== Flask路由 ==========

@app.route('/')
def index():
    """主页面"""
    return render_template('index_integrated.html')

@app.route('/api/data-files')
def get_data_files():
    """获取数据文件列表"""
    try:
        data_files = load_data_files()
        return jsonify({
            'success': True,
            'data_files': data_files
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/load-data')
def load_data():
    """加载数据文件"""
    try:
        file_path = request.args.get('file_path')
        if not file_path:
            return jsonify({'error': '文件路径不能为空'}), 400
        
        data, columns = load_data_file(file_path)
        return jsonify({
            'success': True,
            'data': data,
            'columns': columns
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/akshare/check-environment')
def check_akshare_env():
    """检查AKShare环境"""
    try:
        success, message = check_akshare_environment()
        return jsonify({
            'success': success,
            'message': message
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/akshare/stock-data', methods=['POST'])
def get_akshare_stock_data():
    """获取AKShare股票数据"""
    try:
        data = request.get_json()
        symbol = data.get('symbol', '000001')
        start_date = data.get('start_date', '20200101')
        end_date = data.get('end_date', '20231231')
        period = data.get('period', 'daily')
        
        # 先验证代码类型
        validation_result = validate_symbol_type(symbol)
        
        if not validation_result.get('success'):
            return jsonify({
                'success': False,
                'error': f"代码验证失败: {validation_result.get('message', '未知错误')}",
                'validation_result': validation_result
            }), 400
        
        # 检查代码类型是否匹配
        symbol_type = validation_result.get('type')
        if symbol_type != 'stock':
            return jsonify({
                'success': False,
                'error': f"代码类型不匹配: 您输入的代码 '{symbol}' 是 {symbol_type.upper()} 类型，请使用股票数据获取功能",
                'validation_result': validation_result
            }), 400
        
        # 添加日志系统
        logs = []
        logs.append(f"开始获取股票数据: {symbol}")
        logs.append(f"时间范围: {start_date} 至 {end_date}")
        logs.append(f"数据频率: {period}")
        
        result = get_stock_data(symbol, start_date, end_date, period)
        
        # 添加成功日志
        if result.get('success'):
            logs.append(f"数据获取成功，记录数: {result.get('records', 0)}")
            logs.append(f"文件保存路径: {result.get('file_path', '未知')}")
        else:
            logs.append(f"数据获取失败: {result.get('error', '未知错误')}")
        
        # 添加日志到响应
        result['logs'] = logs
        
        return jsonify(result)
    except Exception as e:
        # 添加错误日志
        logs = []
        logs.append(f"获取股票数据时发生异常: {str(e)}")
        
        error_tracker.track_akshare_error(
            error_type=type(e).__name__,
            error_message=str(e),
            error_traceback=traceback.format_exc(),
            input_data=data if 'data' in locals() else {},
            data_type='stock',
            symbol=symbol if 'symbol' in locals() else None
        )
        return jsonify({
            'success': False,
            'error': str(e),
            'logs': logs
        }), 500

@app.route('/api/akshare/etf-data', methods=['POST'])
def get_akshare_etf_data():
    """获取AKShare ETF数据"""
    try:
        data = request.get_json()
        symbol = data.get('symbol', '510300')
        start_date = data.get('start_date', '20240101')
        end_date = data.get('end_date', '20241231')
        period = data.get('period', 'daily')
        
        # 先验证代码类型
        validation_result = validate_symbol_type(symbol)
        
        if not validation_result.get('success'):
            return jsonify({
                'success': False,
                'error': f"代码验证失败: {validation_result.get('message', '未知错误')}",
                'validation_result': validation_result
            }), 400
        
        # 检查代码类型是否匹配
        symbol_type = validation_result.get('type')
        if symbol_type != 'etf':
            return jsonify({
                'success': False,
                'error': f"代码类型不匹配: 您输入的代码 '{symbol}' 是 {symbol_type.upper()} 类型，请使用ETF数据获取功能",
                'validation_result': validation_result
            }), 400
        
        # 添加日志系统
        logs = []
        logs.append(f"开始获取ETF数据: {symbol}")
        logs.append(f"时间范围: {start_date} 至 {end_date}")
        logs.append(f"数据频率: {period}")
        
        result = get_etf_data(symbol, start_date, end_date, period)
        
        # 添加成功日志
        if result.get('success'):
            logs.append(f"数据获取成功，记录数: {result.get('records', 0)}")
            logs.append(f"文件保存路径: {result.get('file_path', '未知')}")
        else:
            logs.append(f"数据获取失败: {result.get('error', '未知错误')}")
        
        # 添加日志到响应
        result['logs'] = logs
        
        return jsonify(result)
    except Exception as e:
        # 添加错误日志
        logs = []
        logs.append(f"获取ETF数据时发生异常: {str(e)}")
        
        error_tracker.track_akshare_error(
            error_type=type(e).__name__,
            error_message=str(e),
            error_traceback=traceback.format_exc(),
            input_data=data if 'data' in locals() else {},
            data_type='etf',
            symbol=symbol if 'symbol' in locals() else None
        )
        return jsonify({
            'success': False,
            'error': str(e),
            'logs': logs
        }), 500

@app.route('/api/akshare/validate-symbol', methods=['POST'])
def validate_symbol():
    """验证代码类型"""
    try:
        data = request.get_json()
        symbol = data.get('symbol', '')
        
        if not symbol:
            return jsonify({
                'success': False,
                'error': '请输入要验证的代码'
            }), 400
        
        validation_result = validate_symbol_type(symbol)
        
        # 统一响应格式，确保包含success字段
        if validation_result.get('success', False):
            return jsonify({
                'success': True,
                'type': validation_result.get('type', 'unknown'),
                'message': validation_result.get('message', '验证成功'),
                'result': {
                    'is_valid': True,
                    'symbol_type': validation_result.get('type', 'unknown'),
                    'symbol': symbol,
                    'message': validation_result.get('message', '验证成功')
                }
            })
        else:
            return jsonify({
                'success': False,
                'error': validation_result.get('error', '验证失败'),
                'message': validation_result.get('message', '验证失败'),
                'result': {
                    'is_valid': False,
                    'symbol_type': 'unknown',
                    'symbol': symbol,
                    'error': validation_result.get('error', '验证失败'),
                    'message': validation_result.get('message', '验证失败')
                }
            })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'message': str(e),
            'result': {
                'is_valid': False,
                'symbol_type': 'unknown',
                'symbol': symbol if 'symbol' in locals() else '',
                'error': str(e),
                'message': str(e)
            }
        }), 500

@app.route('/api/r/analysis', methods=['POST'])
def perform_r_analysis():
    """执行R分析"""
    try:
        data = request.get_json()
        r_script = data.get('r_script', '')
        
        if not r_script:
            error_tracker.track_r_integration_error(
                error_type='InvalidRScript',
                error_message='R脚本不能为空',
                input_data=data,
                r_script=r_script
            )
            return jsonify({'error': 'R脚本不能为空'}), 400
        
        # 提取参数
        params = {}
        for key, value in data.items():
            if key != 'r_script':
                params[key] = value
        
        result = run_r_script(r_script, **params)
        return jsonify(result)
    except Exception as e:
        error_tracker.track_r_integration_error(
            error_type=type(e).__name__,
            error_message=str(e),
            error_traceback=traceback.format_exc(),
            input_data=data if 'data' in locals() else {},
            r_script=r_script if 'r_script' in locals() else None
        )
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/predict', methods=['POST'])
def predict():
    """执行预测"""
    try:
        data = request.get_json()
        file_path = data.get('file_path')
        lookback = data.get('lookback', 100)
        pred_len = data.get('pred_len', 30)
        # 使用T参数名，兼容temperature参数名
        T = data.get('T', data.get('temperature', 1.0))
        top_p = data.get('top_p', 0.9)
        top_k = data.get('top_k', 0)
        sample_count = data.get('sample_count', 1)
        verbose = data.get('verbose', True)
        start_date = data.get('start_date')
        prediction_type = data.get('prediction_type', 'close')
        
        if not file_path:
            error_tracker.track_prediction_error(
                model_key='unknown',
                error_type='InvalidFilePath',
                error_message='文件路径不能为空',
                input_data=data,
                prediction_params={
                    'lookback': lookback,
                    'pred_len': pred_len,
                    'T': T,
                    'top_p': top_p,
                    'top_k': top_k,
                    'sample_count': sample_count,
                    'verbose': verbose,
                    'start_date': start_date,
                    'prediction_type': prediction_type
                }
            )
            return jsonify({'error': '文件路径不能为空'}), 400
        
        # 执行预测
        pred_df, chart_data, error = perform_prediction(
            file_path, lookback, pred_len, T, top_p, top_k, sample_count, verbose, start_date
        )
        
        if error:
            error_tracker.track_prediction_error(
                model_key='unknown',
                error_type='PredictionExecutionError',
                error_message=error,
                input_data=data,
                prediction_params={
                    'lookback': lookback,
                    'pred_len': pred_len,
                    'T': T,
                    'top_p': top_p,
                    'top_k': top_k,
                    'sample_count': sample_count,
                    'verbose': verbose,
                    'start_date': start_date,
                    'prediction_type': prediction_type
                }
            )
            return jsonify({'error': error}), 500
        
        # 准备返回数据
        prediction_results = []
        for i, (_, row) in enumerate(pred_df.iterrows()):
            prediction_results.append({
                'timestamp': f"T{i}",
                'open': float(row['open']) if 'open' in row else 0,
                'high': float(row['high']) if 'high' in row else 0,
                'low': float(row['low']) if 'low' in row else 0,
                'close': float(row['close']) if 'close' in row else 0,
                'volume': float(row['volume']) if 'volume' in row else 0,
                'amount': float(row['amount']) if 'amount' in row else 0
            })
        
        return jsonify({
            'success': True,
            'prediction_type': prediction_type,
            'chart': chart_data,
            'prediction_results': prediction_results,
            'message': f'预测完成，生成 {pred_len} 个预测点'
        })
        
    except Exception as e:
        error_tracker.track_prediction_error(
            model_key='unknown',
            error_type=type(e).__name__,
            error_message=str(e),
            error_traceback=traceback.format_exc(),
            input_data=data if 'data' in locals() else {},
            prediction_params={
                'lookback': data.get('lookback', 100) if 'data' in locals() else 100,
                'pred_len': data.get('pred_len', 30) if 'data' in locals() else 30,
                'T': data.get('T', data.get('temperature', 1.0)) if 'data' in locals() else 1.0,
                'top_p': data.get('top_p', 0.9) if 'data' in locals() else 0.9,
                'top_k': data.get('top_k', 0) if 'data' in locals() else 0,
                'sample_count': data.get('sample_count', 1) if 'data' in locals() else 1,
                'verbose': data.get('verbose', True) if 'data' in locals() else True,
                'start_date': data.get('start_date') if 'data' in locals() else None,
                'prediction_type': data.get('prediction_type', 'close') if 'data' in locals() else 'close'
            }
        )
        return jsonify({'error': f'预测失败: {str(e)}'}), 500

@app.route('/api/load-model', methods=['POST'])
def load_model():
    """加载Kronos模型"""
    global tokenizer, model, predictor
    
    try:
        if not MODEL_AVAILABLE:
            error_tracker.track_model_error(
                model_key='unknown',
                error_type='ModelNotAvailable',
                error_message='Kronos模型库不可用',
                request_data=request.get_json()
            )
            return jsonify({'error': 'Kronos模型库不可用'}), 400
        
        data = request.get_json()
        model_key = data.get('model_key', 'kronos-small')
        use_local = data.get('use_local', True)  # 默认使用本地模型
        
        # 强制使用GPU（如果可用），否则使用CPU
        import torch
        if torch.cuda.is_available():
            device = 'cuda'
            print("✅ 检测到GPU可用，使用CUDA设备")
        else:
            device = 'cpu'
            print("⚠️ GPU不可用，使用CPU设备")
        
        if model_key not in AVAILABLE_MODELS:
            error_tracker.track_model_error(
                model_key=model_key,
                error_type='UnsupportedModel',
                error_message=f'不支持的模型: {model_key}。可用模型: {list(AVAILABLE_MODELS.keys())}',
                request_data=data
            )
            return jsonify({'error': f'不支持的模型: {model_key}。可用模型: {list(AVAILABLE_MODELS.keys())}'}), 400
        
        model_config = AVAILABLE_MODELS[model_key]
        model_id = model_config['model_id']
        tokenizer_id = model_config['tokenizer_id']
        
        # 检查是否使用本地模型
        load_source = "在线下载"
        if use_local and LOCAL_MODELS_AVAILABLE:
            try:
                # 尝试使用新的本地模型配置
                local_info = get_local_model_config(model_id)
                if local_info['found']:
                    # 使用本地模型
                    tokenizer = KronosTokenizer.from_pretrained(local_info['tokenizer_path'])
                    model = Kronos.from_pretrained(local_info['model_path'])
                    load_source = "本地模型"
                    print(f"✅ 使用本地模型加载: {model_config['name']}")
                else:
                    # 本地模型不存在，使用在线模型
                    tokenizer = KronosTokenizer.from_pretrained(tokenizer_id)
                    model = Kronos.from_pretrained(model_id)
                    print(f"ℹ️ 本地模型未找到，使用在线模型: {model_config['name']}")
            except (NameError, AttributeError):
                # 回退到检查模型是否可用
                if check_model_available(model_id):
                    # 使用本地模型
                    local_info = get_local_model_config(model_id)
                    tokenizer = KronosTokenizer.from_pretrained(local_info['tokenizer_path'])
                    model = Kronos.from_pretrained(local_info['model_path'])
                    load_source = "本地缓存"
                    print(f"✅ 使用本地缓存模型加载: {model_config['name']}")
                else:
                    # 本地模型不存在，使用在线模型
                    tokenizer = KronosTokenizer.from_pretrained(tokenizer_id)
                    model = Kronos.from_pretrained(model_id)
                    print(f"ℹ️ 本地缓存模型未找到，使用在线模型: {model_config['name']}")
        else:
            # 使用在线模型
            tokenizer = KronosTokenizer.from_pretrained(tokenizer_id)
            model = Kronos.from_pretrained(model_id)
        
        # 创建预测器
        predictor = KronosPredictor(model, tokenizer, device=device, max_context=model_config['context_length'])
        
        return jsonify({
            'success': True,
            'message': f'模型加载成功: {model_config["name"]} ({model_config["params"]}) on {device} [{load_source}]',
            'model_info': {
                'name': model_config['name'],
                'params': model_config['params'],
                'context_length': model_config['context_length'],
                'description': model_config['description'],
                'load_source': load_source
            }
        })
        
    except Exception as e:
        error_tracker.track_model_error(
            model_key=data.get('model_key', 'unknown') if 'data' in locals() else 'unknown',
            error_type=type(e).__name__,
            error_message=str(e),
            error_traceback=traceback.format_exc(),
            request_data=data if 'data' in locals() else {}
        )
        return jsonify({'error': f'模型加载失败: {str(e)}'}), 500

@app.route('/api/available-models')
def get_available_models():
    """获取可用模型列表"""
    try:
        return jsonify({
            'models': AVAILABLE_MODELS,
            'model_available': MODEL_AVAILABLE
        })
    except Exception as e:
        # 记录错误到错误追踪器
        if ERROR_TRACKER_AVAILABLE:
            error_tracker.track_error(
                event_type='api_error',
                error_level='error',
                component='available_models_api',
                error_type='AvailableModelsError',
                error_message=f'获取可用模型列表失败: {str(e)}',
                error_traceback=str(e)
            )
        
        return jsonify({
            'error': f'获取可用模型列表时出错: {str(e)}',
            'models': {},
            'model_available': False
        }), 500

@app.route('/api/model-status')
def get_model_status():
    """获取模型状态"""
    try:
        if MODEL_AVAILABLE:
            # 获取本地模型信息
            local_models_info = {}
            if LOCAL_MODELS_AVAILABLE:
                for model_key, model_config in AVAILABLE_MODELS.items():
                    model_id = model_config['model_id']
                    try:
                        # 尝试使用新的本地模型配置
                        local_info = get_local_model_config(model_id)
                        local_models_info[model_key] = {
                            'available_locally': local_info['found'],
                            'model_path': local_info.get('model_path') if local_info['found'] else None,
                            'tokenizer_path': local_info.get('tokenizer_path') if local_info['found'] else None
                        }
                    except (NameError, AttributeError):
                        # 回退到检查模型是否可用
                        local_info = get_local_model_config(model_id)
                        local_models_info[model_key] = {
                            'available_locally': local_info['found'],
                            'model_path': local_info.get('model_path') if local_info['found'] else None,
                            'tokenizer_path': local_info.get('tokenizer_path') if local_info['found'] else None
                        }
            
            if predictor is not None:
                return jsonify({
                    'available': True,
                    'loaded': True,
                    'message': 'Kronos模型已加载并可用',
                    'current_model': {
                        'name': predictor.model.__class__.__name__,
                        'device': str(next(predictor.model.parameters()).device)
                    },
                    'local_models_available': LOCAL_MODELS_AVAILABLE,
                    'local_models_info': local_models_info
                })
            else:
                return jsonify({
                    'available': True,
                    'loaded': False,
                    'message': 'Kronos模型可用但未加载',
                    'local_models_available': LOCAL_MODELS_AVAILABLE,
                    'local_models_info': local_models_info
                })
        else:
            return jsonify({
                'available': False,
                'loaded': False,
                'message': 'Kronos模型库不可用，请安装相关依赖',
                'local_models_available': False,
                'local_models_info': {}
            })
    except Exception as e:
        # 记录错误到错误追踪器
        if ERROR_TRACKER_AVAILABLE:
            error_tracker.track_error(
                event_type='api_error',
                error_level='error',
                component='model_status_api',
                error_type='ModelStatusError',
                error_message=f'获取模型状态失败: {str(e)}',
                error_traceback=str(e)
            )
        
        return jsonify({
            'available': False,
            'loaded': False,
            'message': f'获取模型状态时出错: {str(e)}',
            'local_models_available': False,
            'local_models_info': {}
        }), 500

# ========== 错误追踪API端点 ==========

@app.route('/api/error-tracker/status')
def get_error_tracker_status():
    """获取错误追踪器状态和统计信息"""
    try:
        if not ERROR_TRACKER_AVAILABLE:
            return jsonify({
                'success': False,
                'available': False,
                'message': '错误追踪器不可用'
            })
        
        # 获取错误统计信息
        stats = error_tracker.get_error_statistics(24)  # 24小时内的统计
        
        # 计算各类错误的数量
        total_errors = stats.get('total_errors', 0)
        model_errors = stats.get('error_type_distribution', {}).get('ModelLoadingError', 0)
        prediction_errors = stats.get('error_type_distribution', {}).get('PredictionExecutionError', 0)
        akshare_errors = stats.get('error_type_distribution', {}).get('DataRetrievalError', 0)
        
        return jsonify({
            'success': True,
            'available': True,
            'session_id': error_tracker.current_session_id,
            'total_errors': total_errors,
            'model_errors': model_errors,
            'prediction_errors': prediction_errors,
            'akshare_errors': akshare_errors,
            'message': '错误追踪器运行正常'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'available': False,
            'error': str(e)
        }), 500

@app.route('/api/error-tracker/recent-errors')
def get_recent_errors():
    """获取最近的错误"""
    try:
        hours = request.args.get('hours', 24, type=int)
        limit = request.args.get('limit', 50, type=int)
        
        errors = error_tracker.get_recent_errors(hours, limit)
        
        return jsonify({
            'success': True,
            'errors': errors,
            'count': len(errors),
            'time_period_hours': hours
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/error-tracker/statistics')
def get_error_statistics():
    """获取错误统计信息"""
    try:
        hours = request.args.get('hours', 24, type=int)
        
        stats = error_tracker.get_error_statistics(hours)
        
        return jsonify({
            'success': True,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/error-tracker/report')
def get_error_report():
    """获取错误报告"""
    try:
        report = error_tracker.generate_error_report()
        
        return jsonify({
            'success': True,
            'report': report
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/error-tracker/log-error', methods=['POST'])
def log_error():
    """手动记录错误"""
    try:
        data = request.get_json()
        
        event_type = data.get('event_type', 'unknown')
        error_level = data.get('error_level', 'error')
        component = data.get('component', 'unknown')
        error_type = data.get('error_type', 'UnknownError')
        error_message = data.get('error_message', 'No message provided')
        error_traceback = data.get('error_traceback')
        request_data = data.get('request_data')
        user_info = data.get('user_info')
        
        error_tracker.track_error(
            event_type=event_type,
            error_level=error_level,
            component=component,
            error_type=error_type,
            error_message=error_message,
            error_traceback=error_traceback,
            request_data=request_data,
            user_info=user_info
        )
        
        return jsonify({
            'success': True,
            'message': '错误已记录'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/error-tracker')
def error_tracker_page():
    """错误追踪器页面"""
    return render_template('error_tracker.html')

# ========== 数据拉取日志API端点 ==========

@app.route('/api/data-pull-logs')
def get_data_pull_logs():
    """获取数据拉取日志"""
    try:
        # 获取查询参数
        limit = request.args.get('limit', 100, type=int)
        
        # 获取日志
        logs = data_pull_logger.get_recent_logs(limit=limit)
        
        # 可选过滤：按symbol和data_type
        symbol = request.args.get('symbol')
        data_type = request.args.get('data_type')
        
        if symbol:
            logs = [log for log in logs if log.get('symbol') == symbol]
        if data_type:
            logs = [log for log in logs if log.get('data_type') == data_type]
        
        return jsonify({
            'success': True,
            'logs': logs,
            'count': len(logs)
        })
    except Exception as e:
        # 记录错误到错误追踪器
        if ERROR_TRACKER_AVAILABLE:
            error_tracker.track_error(
                event_type='api_error',
                error_level='error',
                component='data_pull_logs_api',
                error_type='DataPullLogsError',
                error_message=f'获取数据拉取日志失败: {str(e)}',
                error_traceback=str(e)
            )
        
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/data-pull-stats')
def get_data_pull_stats():
    """获取数据拉取统计信息"""
    try:
        # 获取统计信息
        stats = data_pull_logger.get_statistics()
        
        return jsonify({
            'success': True,
            'stats': stats
        })
    except Exception as e:
        # 记录错误到错误追踪器
        if ERROR_TRACKER_AVAILABLE:
            error_tracker.track_error(
                event_type='api_error',
                error_level='error',
                component='data_pull_stats_api',
                error_type='DataPullStatsError',
                error_message=f'获取数据拉取统计失败: {str(e)}',
                error_traceback=str(e)
            )
        
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print("启动整合版Kronos Web UI...")
    print(f"模型可用性: {MODEL_AVAILABLE}")
    if MODEL_AVAILABLE:
        print("提示: 您可以通过 /api/load-model 端点加载Kronos模型")
    else:
        print("提示: 将使用模拟数据进行演示")
    
    print("AKShare和R集成功能已启用")
    print("访问地址: http://localhost:5000")
    
    if ERROR_TRACKER_AVAILABLE:
        print("✅ 错误追踪器已启用")
        print(f"错误追踪会话ID: {error_tracker.current_session_id}")
    else:
        print("⚠️ 错误追踪器不可用")
    
    app.run(debug=True, host='0.0.0.0', port=5000)