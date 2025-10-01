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
warnings.filterwarnings('ignore')

# Add project root directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入本地模型配置
try:
    from config.local_model_config import LOCAL_MODEL_CONFIG
except ImportError:
    LOCAL_MODEL_CONFIG = {}

app = Flask(__name__)
CORS(app)

# Global variables to store models
tokenizer = None
model = None
predictor = None

# Available model configurations
AVAILABLE_MODELS = {
    'kronos-mini': {'name': 'Kronos Mini', 'description': '轻量级预测模型'},
    'kronos-small': {'name': 'Kronos Small', 'description': '小型预测模型'},
    'kronos-base': {'name': 'Kronos Base', 'description': '基础预测模型'}
}

# 检查模型可用性
MODEL_AVAILABILITY = {}
for model_id in AVAILABLE_MODELS:
    model_path = LOCAL_MODEL_CONFIG.get(model_id, {}).get('path', '')
    MODEL_AVAILABILITY[model_id] = os.path.exists(model_path) if model_path else False

# AKShare和R集成配置
AKSHARE_CONFIG = {
    'python_path': r"C:\Program Files\Python310\python.exe",
    'r_path': r"C:\Program Files\R\R-4.5.1\bin\Rscript.exe",
    'akshare_version': '1.17.57'
}

# 临时文件目录
TEMP_DIR = tempfile.mkdtemp()

# 数据文件目录
DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

# AKShare R集成功能函数
def check_akshare_environment():
    """检查AKShare环境是否正常"""
    try:
        # 检查Python环境
        result = subprocess.run([AKSHARE_CONFIG['python_path'], '--version'], 
                              capture_output=True, text=True)
        if result.returncode != 0:
            return False, f"Python环境检查失败: {result.stderr}"
        
        # 检查AKShare是否可用
        check_script = f"""
import sys
sys.path.append(r"C:\\Program Files\\Python310\\Lib\\site-packages")
try:
    import akshare as ak
    print(f"AKShare版本: {{ak.__version__}}")
    print("SUCCESS")
except ImportError as e:
    print(f"ERROR: {{e}}")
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
                return False, f"AKShare导入失败: {result.stdout}"
        except Exception as e:
            return False, f"检查过程出错: {e}"
            
    except Exception as e:
        return False, f"环境检查异常: {e}"

def get_stock_data(symbol, start_date, end_date, period='daily'):
    """获取股票历史数据"""
    try:
        # 创建Python脚本获取股票数据
        stock_script = f"""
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
    result = {{
        'success': True,
        'file_path': output_file,
        'records': len(df),
        'columns': list(df.columns),
        'date_range': {{
            'start': df['日期'].min() if '日期' in df.columns else 'N/A',
            'end': df['日期'].max() if '日期' in df.columns else 'N/A'
        }}
    }}
    print(json.dumps(result))
    
except Exception as e:
    error_result = {{
        'success': False,
        'error': str(e)
    }}
    print(json.dumps(error_result))
"""
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(stock_script)
            temp_file = f.name
        
        result = subprocess.run([AKSHARE_CONFIG['python_path'], temp_file], 
                              capture_output=True, text=True)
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
                return json_output
            else:
                return {'success': False, 'error': json_output.get('error', '未知错误')}
                
        except json.JSONDecodeError:
            return {'success': False, 'error': f"JSON解析失败: {result.stdout}"}
            
    except Exception as e:
        return {'success': False, 'error': f"获取股票数据异常: {e}"}

def get_etf_data(symbol):
    """获取ETF数据"""
    try:
        # 创建Python脚本获取ETF数据
        etf_script = f"""
import sys
sys.path.append(r"C:\\Program Files\\Python310\\Lib\\site-packages")
import akshare as ak
import pandas as pd
import json

try:
    # 获取ETF数据
    df = ak.fund_etf_hist_sina(symbol='{symbol}')
    
    # 保存为CSV文件
    output_file = r"{DATA_DIR}\\etf_{symbol}.csv"
    df.to_csv(output_file, index=False)
    
    # 返回基本信息
    result = {{
        'success': True,
        'file_path': output_file,
        'records': len(df),
        'columns': list(df.columns)
    }}
    print(json.dumps(result))
    
except Exception as e:
    error_result = {{
        'success': False,
        'error': str(e)
    }}
    print(json.dumps(error_result))
"""
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(etf_script)
            temp_file = f.name
        
        result = subprocess.run([AKSHARE_CONFIG['python_path'], temp_file], 
                              capture_output=True, text=True)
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
                return json_output
            else:
                return {'success': False, 'error': json_output.get('error', '未知错误')}
                
        except json.JSONDecodeError:
            return {'success': False, 'error': f"JSON解析失败: {result.stdout}"}
            
    except Exception as e:
        return {'success': False, 'error': f"获取ETF数据异常: {e}"}

def run_r_analysis(file_path, analysis_type):
    """执行R数据分析"""
    try:
        # 创建R分析脚本
        r_script = f"""
# R数据分析脚本
library(reticulate)

# 设置Python路径
use_python("{AKSHARE_CONFIG['python_path']}")

# 加载数据
data <- read.csv("{file_path}")

# 基本统计分析函数
basic_analysis <- function(data) {{
    results <- list()
    
    # 数值列的基本统计
    numeric_cols <- sapply(data, is.numeric)
    if (any(numeric_cols)) {{
        numeric_data <- data[, numeric_cols]
        
        results$summary <- summary(numeric_data)
        results$correlation <- cor(numeric_data, use = "complete.obs")
        results$sd <- sapply(numeric_data, sd, na.rm = TRUE)
    }}
    
    return(results)
}}

# 技术指标分析函数
technical_analysis <- function(data) {{
    results <- list()
    
    # 检查是否有价格数据
    if ("收盘" %in% colnames(data) || "close" %in% tolower(colnames(data))) {{
        price_col <- ifelse("收盘" %in% colnames(data), "收盘", 
                          colnames(data)[tolower(colnames(data)) == "close"][1])
        
        prices <- data[[price_col]]
        
        # 移动平均线
        if (length(prices) >= 5) {{
            results$moving_averages <- list(
                ma_5 = mean(tail(prices, 5), na.rm = TRUE),
                ma_20 = if (length(prices) >= 20) mean(tail(prices, 20), na.rm = TRUE) else NA
            )
        }}
        
        # RSI计算（简化版）
        if (length(prices) >= 14) {{
            price_changes <- diff(prices)
            gains <- ifelse(price_changes > 0, price_changes, 0)
            losses <- ifelse(price_changes < 0, -price_changes, 0)
            
            avg_gain <- mean(tail(gains, 14), na.rm = TRUE)
            avg_loss <- mean(tail(losses, 14), na.rm = TRUE)
            
            if (avg_loss > 0) {{
                rs <- avg_gain / avg_loss
                results$rsi <- 100 - (100 / (1 + rs))
            }} else {{
                results$rsi <- 100
            }}
        }}
    }}
    
    return(results)
}}

# 执行分析
if ("{analysis_type}" == "basic") {{
    results <- basic_analysis(data)
}} else if ("{analysis_type}" == "technical") {{
    results <- technical_analysis(data)
}} else {{
    results <- list(error = "未知的分析类型")
}}

# 输出结果
cat(jsonlite::toJSON(results, auto_unbox = TRUE))
"""
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.R', delete=False) as f:
            f.write(r_script)
            temp_file = f.name
        
        result = subprocess.run([AKSHARE_CONFIG['r_path'], temp_file], 
                              capture_output=True, text=True)
        os.unlink(temp_file)
        
        # 解析JSON输出
        try:
            if result.returncode == 0:
                json_output = json.loads(result.stdout)
                return {
                    'success': True,
                    'results': json_output
                }
            else:
                return {
                    'success': False,
                    'error': f"R脚本执行失败: {result.stderr}"
                }
                
        except json.JSONDecodeError:
            return {
                'success': False,
                'error': f"R输出JSON解析失败: {result.stdout}"
            }
            
    except Exception as e:
        return {'success': False, 'error': f"R分析执行异常: {e}"}

# AKShare R集成配置
AKSHARE_R_CONFIG = {
    'python_path': r"C:\Program Files\Python310\python.exe",
    'r_script_path': r"C:\Program Files\R\R-4.5.1\bin\Rscript.exe",
    'akshare_functions': {
        'stock_history': 'get_stock_history',
        'etf_data': 'get_etf_data',
        'stock_realtime': 'get_stock_realtime'
    }
}

def run_r_script(script_content, function_name, **kwargs):
    """运行R脚本并获取结果"""
    try:
        # 创建临时R脚本文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.R', delete=False) as f:
            # 写入R脚本头部
            f.write('''
# 设置Python路径
Sys.setenv(RETICULATE_PYTHON = "''' + AKSHARE_R_CONFIG['python_path'].replace('\\', '\\\\') + '''")

# 加载reticulate包
library(reticulate)
reticulate::use_python("''' + AKSHARE_R_CONFIG['python_path'] + '''", required = TRUE)

# 定义AKShare函数
''')
            f.write(script_content)
            f.write('''

# 执行指定函数
result <- ''')
            f.write(function_name)
            f.write('(')
            
            # 添加参数
            params = []
            for key, value in kwargs.items():
                if isinstance(value, str):
                    params.append(f"{key} = '{value}'")
                else:
                    params.append(f"{key} = {value}")
            
            f.write(', '.join(params))
            f.write(')\n')
            f.write('print("R_SCRIPT_RESULT_START")\n')
            f.write('print(jsonlite::toJSON(result, auto_unbox = TRUE))\n')
            f.write('print("R_SCRIPT_RESULT_END")\n')
            
            temp_script = f.name
        
        # 运行R脚本
        result = subprocess.run(
            [AKSHARE_R_CONFIG['r_script_path'], temp_script],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        # 清理临时文件
        os.unlink(temp_script)
        
        if result.returncode == 0:
            # 解析JSON结果
            output = result.stdout
            start_idx = output.find("R_SCRIPT_RESULT_START")
            end_idx = output.find("R_SCRIPT_RESULT_END")
            
            if start_idx != -1 and end_idx != -1:
                json_str = output[start_idx + len("R_SCRIPT_RESULT_START"):end_idx].strip()
                return json.loads(json_str)
            else:
                return {'success': False, 'error': '无法解析R脚本输出'}
        else:
            return {'success': False, 'error': f"R脚本执行失败: {result.stderr}"}
            
    except Exception as e:
        return {'success': False, 'error': str(e)}

def get_akshare_stock_data(symbol, start_date, end_date, period='daily'):
    """通过AKShare获取股票数据"""
    script_content = '''
# 股票历史数据获取函数
get_stock_history <- function(symbol = "000001", start_date = "20240901", end_date = "20240927", period = "daily") {
    library(reticulate)
    
    py_code <- sprintf("""
import akshare as ak

def get_data():
    try:
        data = ak.stock_zh_a_hist(symbol='%s', period='%s', start_date='%s', end_date='%s')
        return {
            'success': True,
            'symbol': '%s',
            'period': '%s',
            'records': len(data),
            'columns': list(data.columns),
            'data': data.to_dict('records'),
            'message': '股票历史数据获取成功'
        }
    except Exception as e:
        return {'success': False, 'error': str(e), 'message': '数据获取失败'}

result = get_data()
print(result['message'])
""", symbol, period, start_date, end_date, symbol, period)
    
    result <- py_run_string(py_code)
    return(result$result)
}
'''
    
    return run_r_script(script_content, 'get_stock_history', 
                        symbol=symbol, start_date=start_date, 
                        end_date=end_date, period=period)

def get_akshare_etf_data(symbol):
    """通过AKShare获取ETF数据"""
    script_content = '''
# ETF数据获取函数
get_etf_data <- function(symbol = "588000") {
    library(reticulate)
    
    py_code <- sprintf("""
import akshare as ak

def get_etf():
    try:
        data = ak.fund_etf_hist_sina(symbol='%s')
        return {
            'success': True,
            'symbol': '%s',
            'records': len(data),
            'columns': list(data.columns),
            'data': data.to_dict('records'),
            'message': 'ETF数据获取成功'
        }
    except Exception as e:
        return {'success': False, 'error': str(e), 'message': 'ETF数据获取失败'}

result = get_etf()
print(result['message'])
""", symbol, symbol)
    
    result <- py_run_string(py_code)
    return(result$result)
}
'''
    
    return run_r_script(script_content, 'get_etf_data', symbol=symbol)

def perform_r_analysis(data, analysis_type='basic'):
    """使用R进行数据分析"""
    try:
        # 将数据保存为临时CSV文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            data.to_csv(f.name, index=False)
            temp_csv = f.name
        
        # R分析脚本
        script_content = f'''
# 数据分析函数
perform_analysis <- function(csv_file, analysis_type) {{
    library(dplyr)
    library(ggplot2)
    
    # 读取数据
    data <- read.csv(csv_file)
    
    if (analysis_type == "basic") {{
        # 基本统计分析
        result <- list(
            summary = summary(data),
            correlation = cor(data[, sapply(data, is.numeric)], use = "complete.obs"),
            volatility = sd(data$close, na.rm = TRUE) / mean(data$close, na.rm = TRUE) * 100
        )
    }} else if (analysis_type == "technical") {{
        # 技术指标分析
        if ("close" %in% colnames(data)) {{
            # 计算移动平均
            data$ma_5 <- zoo::rollmean(data$close, 5, fill = NA)
            data$ma_20 <- zoo::rollmean(data$close, 20, fill = NA)
            
            # 计算RSI
            calculate_rsi <- function(prices, n = 14) {{
                delta <- diff(prices)
                gain <- ifelse(delta > 0, delta, 0)
                loss <- ifelse(delta < 0, -delta, 0)
                
                avg_gain <- zoo::rollmean(gain, n, fill = NA)
                avg_loss <- zoo::rollmean(loss, n, fill = NA)
                
                rs <- avg_gain / avg_loss
                rsi <- 100 - (100 / (1 + rs))
                return(c(NA, rsi))
            }}
            
            data$rsi <- calculate_rsi(data$close)
            
            result <- list(
                technical_indicators = list(
                    moving_averages = list(
                        ma_5 = tail(data$ma_5, 1),
                        ma_20 = tail(data$ma_20, 1)
                    ),
                    rsi = tail(data$rsi, 1)
                ),
                data_with_indicators = data
            )
        }} else {{
            result <- list(error = "数据中缺少close列")
        }}
    }} else {{
        result <- list(error = "不支持的analysis_type")
    }}
    
    return(result)
}}
'''
        
        result = run_r_script(script_content, 'perform_analysis', 
                            csv_file=temp_csv, analysis_type=analysis_type)
        
        # 清理临时文件
        os.unlink(temp_csv)
        
        return result
        
    except Exception as e:
        return {'success': False, 'error': str(e)}

def load_data_files():
    """加载数据文件列表"""
    data_files = []
    if os.path.exists(DATA_DIR):
        for file in os.listdir(DATA_DIR):
            if file.endswith('.csv'):
                file_path = os.path.join(DATA_DIR, file)
                file_size = os.path.getsize(file_path)
                data_files.append({
                    'name': file,
                    'path': file_path,
                    'size': f"{file_size / 1024:.1f}KB"
                })
    return data_files

def load_data_file(file_path):
    """加载数据文件"""
    try:
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        elif file_path.endswith('.feather'):
            df = pd.read_feather(file_path)
        else:
            return None, "不支持的文件格式"
        
        # 检查必需列
        required_cols = ['open', 'high', 'low', 'close']
        if not all(col in df.columns for col in required_cols):
            return None, f"缺少必需列: {required_cols}"
        
        # 处理时间戳列
        if 'timestamps' in df.columns:
            df['timestamps'] = pd.to_datetime(df['timestamps'])
        elif 'timestamp' in df.columns:
            df['timestamps'] = pd.to_datetime(df['timestamp'])
        elif 'date' in df.columns:
            # 如果列名是'date'，重命名为'timestamps'
            df['timestamps'] = pd.to_datetime(df['date'])
        else:
            # 如果没有时间戳列，创建一个
            df['timestamps'] = pd.date_range(start='2024-01-01', periods=len(df), freq='1H')
        
        # 确保数值列是数值类型
        for col in ['open', 'high', 'low', 'close']:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # 处理成交量列（可选）
        if 'volume' in df.columns:
            df['volume'] = pd.to_numeric(df['volume'], errors='coerce')
        
        # 处理金额列（可选，但不用于预测）
        if 'amount' in df.columns:
            df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
        
        # 移除包含NaN值的行
        df = df.dropna()
        
        return df, None
        
    except Exception as e:
        return None, f"加载文件失败: {str(e)}"

@app.route('/')
def index():
    """主页面"""
    # 检查AKShare环境状态
    akshare_status, akshare_message = check_akshare_environment()
    
    return render_template('index_with_akshare_r.html',
                         available_models=AVAILABLE_MODELS,
                         model_availability=MODEL_AVAILABILITY,
                         akshare_status=akshare_status,
                         akshare_message=akshare_message)

@app.route('/api/data-files')
def api_data_files():
    """获取数据文件列表API"""
    try:
        data_files = load_data_files()
        return jsonify(data_files)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 清理函数
@app.teardown_appcontext
def cleanup(exception=None):
    """清理临时文件"""
    if os.path.exists(TEMP_DIR):
        try:
            shutil.rmtree(TEMP_DIR)
        except Exception as e:
            print(f"清理临时目录失败: {e}")

# 应用启动
if __name__ == '__main__':
    print("=" * 60)
    print("🚀 Kronos Financial Prediction Web UI - AKShare R集成版")
    print("=" * 60)
    
    # 检查环境状态
    print("📋 环境状态检查:")
    
    # 检查AKShare环境
    akshare_status, akshare_message = check_akshare_environment()
    print(f"   AKShare环境: {'✅' if akshare_status else '❌'} {akshare_message}")
    
    # 检查R环境
    r_status = False
    r_message = "R环境未检查"
    try:
        result = subprocess.run([AKSHARE_CONFIG['r_path'], '--version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            r_status = True
            r_message = "R环境正常"
        else:
            r_message = f"R环境检查失败: {result.stderr}"
    except Exception as e:
        r_message = f"R环境检查异常: {e}"
    print(f"   R环境: {'✅' if r_status else '❌'} {r_message}")
    
    # 检查数据目录
    print(f"   📁 数据目录: {DATA_DIR}")
    if os.path.exists(DATA_DIR):
        data_files = len([f for f in os.listdir(DATA_DIR) if f.endswith('.csv')])
        print(f"   📊 数据文件: {data_files} 个")
    else:
        print("   📊 数据文件: 目录不存在")
    
    print("\n🌐 启动Web服务器...")
    print(f"   访问地址: http://localhost:5000")
    print("=" * 60)
    
    # 启动Flask应用
    app.run(host='0.0.0.0', port=5000, debug=True)

@app.route('/api/akshare/stock-data', methods=['POST'])
def api_akshare_stock_data():
    """获取AKShare股票数据API"""
    try:
        symbol = request.json.get('symbol', '000001')
        start_date = request.json.get('start_date', '20240901')
        end_date = request.json.get('end_date', '20240927')
        period = request.json.get('period', 'daily')
        
        result = get_stock_data(symbol, start_date, end_date, period)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/akshare/etf-data', methods=['POST'])
def api_akshare_etf_data():
    """获取AKShare ETF数据API"""
    try:
        symbol = request.json.get('symbol', 'sh510300')
        
        result = get_etf_data(symbol)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/r/analysis', methods=['POST'])
def api_r_analysis():
    """执行R数据分析API"""
    try:
        file_path = request.json.get('file_path')
        analysis_type = request.json.get('analysis_type', 'basic')
        
        if not file_path or not os.path.exists(file_path):
            return jsonify({'success': False, 'error': '文件不存在'}), 400
        
        result = run_r_analysis(file_path, analysis_type)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/load-data', methods=['POST'])
def api_load_data():
    """加载数据文件API"""
    try:
        file_path = request.json.get('file_path')
        if not file_path or not os.path.exists(file_path):
            return jsonify({'error': '文件不存在'}), 400
        
        result = load_data_file(file_path)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/environment/status')
def api_environment_status():
    """获取环境状态API"""
    try:
        # 检查AKShare环境
        akshare_status, akshare_message = check_akshare_environment()
        
        # 检查R环境
        r_status = False
        r_message = "R环境未检查"
        try:
            result = subprocess.run([AKSHARE_CONFIG['r_path'], '--version'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                r_status = True
                r_message = "R环境正常"
            else:
                r_message = f"R环境检查失败: {result.stderr}"
        except Exception as e:
            r_message = f"R环境检查异常: {e}"
        
        return jsonify({
            'akshare': {
                'status': akshare_status,
                'message': akshare_message,
                'python_path': AKSHARE_CONFIG['python_path'],
                'akshare_version': AKSHARE_CONFIG['akshare_version']
            },
            'r': {
                'status': r_status,
                'message': r_message,
                'r_path': AKSHARE_CONFIG['r_path']
            },
            'data_dir': DATA_DIR
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 启动AKShare R集成WebUI...")
    print("✅ Python环境: C:\\Program Files\\Python310\\python.exe")
    print("✅ R环境: C:\\Program Files\\R\\R-4.5.1\\bin\\Rscript.exe")
    print("✅ AKShare版本: 1.17.57")
    print("🌐 访问地址: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)