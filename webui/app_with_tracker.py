import os
import pandas as pd
import numpy as np
import json
import plotly.graph_objects as go
import plotly.utils
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import sys
import warnings
import datetime
import time
import traceback
from functools import wraps
import torch
warnings.filterwarnings('ignore')

# Add project root directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import model loading tracker
try:
    from model_loading_tracker import get_model_loading_tracker, track_model_loading
    TRACKING_AVAILABLE = True
    print("✅ Model loading tracker available")
except ImportError:
    TRACKING_AVAILABLE = False
    print("⚠️ Model loading tracker not available")

# Import local model configuration
try:
    from local_models_config import LOCAL_MODEL_CONFIG, get_local_model_config, check_model_available, AVAILABLE_MODELS
    LOCAL_MODELS_AVAILABLE = len(AVAILABLE_MODELS) > 0
    print(f"✅ Local model config loaded, available models: {AVAILABLE_MODELS}")
except ImportError:
    try:
        from local_model_config import LOCAL_MODEL_CACHE, check_model_exists_locally, get_local_model_path
        LOCAL_MODELS_AVAILABLE = len(LOCAL_MODEL_CACHE) > 0
        print(f"✅ Using cached model config, available models: {list(LOCAL_MODEL_CACHE.keys()) if LOCAL_MODEL_CACHE else 'None'}")
    except ImportError:
        LOCAL_MODEL_CACHE = {}
        LOCAL_MODELS_AVAILABLE = False
        print("⚠️ Local model config file not found, will use online models")

try:
    from model import Kronos, KronosTokenizer, KronosPredictor
    MODEL_AVAILABLE = True
    print("✅ Kronos model library available")
except ImportError as e:
    MODEL_AVAILABLE = False
    print(f"❌ Kronos model cannot be imported: {e}")
    if TRACKING_AVAILABLE:
        track_model_loading("error", "import", message=f"Kronos import failed: {e}", error=e)

app = Flask(__name__)
CORS(app)

# Global variables to store models
tokenizer = None
model = None
predictor = None

def load_data_file(file_path):
    """Load data file and return DataFrame"""
    try:
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        elif file_path.endswith('.feather'):
            df = pd.read_feather(file_path)
        else:
            return None, f"Unsupported file format: {file_path}"
        
        # Ensure required columns exist
        required_cols = ['open', 'high', 'low', 'close']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            return None, f"Missing required columns: {missing_cols}"
        
        # Convert timestamp column if exists
        if 'timestamp' in df.columns:
            df['timestamps'] = pd.to_datetime(df['timestamp'])
            df = df.drop('timestamp', axis=1)
        elif 'timestamps' in df.columns:
            df['timestamps'] = pd.to_datetime(df['timestamps'])
        
        # Convert numeric columns
        for col in ['open', 'high', 'low', 'close']:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        if 'volume' in df.columns:
            df['volume'] = pd.to_numeric(df['volume'], errors='coerce')
        
        # Process amount column (optional, but not used for prediction)
        if 'amount' in df.columns:
            df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
        
        # Remove rows containing NaN values
        df = df.dropna()
        
        return df, None
        
    except Exception as e:
        return None, f"Failed to load file: {str(e)}"

def detect_timeframe(df):
    """Detect data timeframe"""
    if 'timestamps' not in df.columns or len(df) < 2:
        return 'unknown'
    
    time_diff = df['timestamps'].iloc[1] - df['timestamps'].iloc[0]
    
    if time_diff.total_seconds() < 60:
        return 'seconds'
    elif time_diff.total_seconds() < 3600:
        return 'minutes'
    elif time_diff.total_seconds() < 86400:
        return 'hours'
    else:
        return 'days'

def save_prediction_results(file_path, prediction_type, prediction_results, actual_data, input_data, prediction_params):
    """Save prediction results to file"""
    try:
        # Create prediction results directory
        results_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prediction_results')
        os.makedirs(results_dir, exist_ok=True)
        
        # Generate filename
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'prediction_{timestamp}.json'
        filepath = os.path.join(results_dir, filename)
        
        # Prepare data for saving
        save_data = {
            'timestamp': datetime.datetime.now().isoformat(),
            'file_path': file_path,
            'prediction_type': prediction_type,
            'prediction_params': prediction_params,
            'input_data_summary': {
                'rows': len(input_data),
                'columns': list(input_data.columns),
                'price_range': {
                    'open': {'min': float(input_data['open'].min()), 'max': float(input_data['open'].max())},
                    'high': {'min': float(input_data['high'].min()), 'max': float(input_data['high'].max())},
                    'low': {'min': float(input_data['low'].min()), 'max': float(input_data['low'].max())},
                    'close': {'min': float(input_data['close'].min()), 'max': float(input_data['close'].max())}
                },
                'last_values': {
                    'open': float(input_data['open'].iloc[-1]),
                    'high': float(input_data['high'].iloc[-1]),
                    'low': float(input_data['low'].iloc[-1]),
                    'close': float(input_data['close'].iloc[-1])
                }
            },
            'prediction_results': prediction_results,
            'actual_data': actual_data,
            'analysis': {}
        }
        
        # If actual data exists, perform comparison analysis
        if actual_data and len(actual_data) > 0:
            # Calculate continuity analysis
            if len(prediction_results) > 0 and len(actual_data) > 0:
                last_pred = prediction_results[0]  # First prediction point
                first_actual = actual_data[0]      # First actual point
                
                save_data['analysis']['continuity'] = {
                    'last_prediction': {
                        'open': last_pred['open'],
                        'high': last_pred['high'],
                        'low': last_pred['low'],
                        'close': last_pred['close']
                    },
                    'first_actual': {
                        'open': first_actual['open'],
                        'high': first_actual['high'],
                        'low': first_actual['low'],
                        'close': first_actual['close']
                    },
                    'gaps': {
                        'open_gap': abs(last_pred['open'] - first_actual['open']),
                        'high_gap': abs(last_pred['high'] - first_actual['high']),
                        'low_gap': abs(last_pred['low'] - first_actual['low']),
                        'close_gap': abs(last_pred['close'] - first_actual['close'])
                    },
                    'gap_percentages': {
                        'open_gap_pct': (abs(last_pred['open'] - first_actual['open']) / first_actual['open']) * 100,
                        'high_gap_pct': (abs(last_pred['high'] - first_actual['high']) / first_actual['high']) * 100,
                        'low_gap_pct': (abs(last_pred['low'] - first_actual['low']) / first_actual['low']) * 100,
                        'close_gap_pct': (abs(last_pred['close'] - first_actual['close']) / first_actual['close']) * 100
                    }
                }
        
        # Save to file
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(save_data, f, indent=2, ensure_ascii=False)
        
        print(f"Prediction results saved to: {filepath}")
        return filepath
        
    except Exception as e:
        print(f"Failed to save prediction results: {e}")
        return None

def create_prediction_chart(df, pred_df, lookback, pred_len, actual_df=None, historical_start_idx=0):
    """Create prediction chart"""
    # Use specified historical data start position, not always from the beginning of df
    if historical_start_idx + lookback + pred_len <= len(df):
        # Display lookback historical points + pred_len prediction points starting from specified position
        historical_df = df.iloc[historical_start_idx:historical_start_idx+lookback]
        prediction_range = range(historical_start_idx+lookback, historical_start_idx+lookback+pred_len)
    else:
        # If data is insufficient, adjust to maximum available range
        available_lookback = min(lookback, len(df) - historical_start_idx)
        available_pred_len = min(pred_len, max(0, len(df) - historical_start_idx - available_lookback))
        historical_df = df.iloc[historical_start_idx:historical_start_idx+available_lookback]
        prediction_range = range(historical_start_idx+available_lookback, historical_start_idx+available_lookback+available_pred_len)
    
    # Create chart
    fig = go.Figure()
    
    # Add historical data (candlestick chart)
    fig.add_trace(go.Candlestick(
        x=historical_df['timestamps'] if 'timestamps' in historical_df.columns else historical_df.index,
        open=historical_df['open'],
        high=historical_df['high'],
        low=historical_df['low'],
        close=historical_df['close'],
        name='Historical Data (400 data points)',
        increasing_line_color='#26A69A',
        decreasing_line_color='#EF5350'
    ))
    
    # Add prediction data (candlestick chart)
    if pred_df is not None and len(pred_df) > 0:
        # Calculate prediction data timestamps - ensure continuity with historical data
        if 'timestamps' in df.columns and len(historical_df) > 0:
            # Start from the last timestamp of historical data, create prediction timestamps with the same time interval
            last_timestamp = historical_df['timestamps'].iloc[-1]
            time_diff = df['timestamps'].iloc[1] - df['timestamps'].iloc[0] if len(df) > 1 else pd.Timedelta(hours=1)
            
            pred_timestamps = pd.date_range(
                start=last_timestamp + time_diff,
                periods=len(pred_df),
                freq=time_diff
            )
        else:
            # If no timestamps, use index
            pred_timestamps = range(len(historical_df), len(historical_df) + len(pred_df))
        
        fig.add_trace(go.Candlestick(
            x=pred_timestamps,
            open=pred_df['open'],
            high=pred_df['high'],
            low=pred_df['low'],
            close=pred_df['close'],
            name='Prediction Data (120 data points)',
            increasing_line_color='#66BB6A',
            decreasing_line_color='#FF7043'
        ))
    
    # Add actual data for comparison (if exists)
    if actual_df is not None and len(actual_df) > 0:
        fig.add_trace(go.Candlestick(
            x=actual_df['timestamps'] if 'timestamps' in actual_df.columns else actual_df.index,
            open=actual_df['open'],
            high=actual_df['high'],
            low=actual_df['low'],
            close=actual_df['close'],
            name='Actual Data',
            increasing_line_color='#42A5F5',
            decreasing_line_color='#EF5350'
        ))
    
    # Update layout
    fig.update_layout(
        title='Kronos Model Prediction',
        xaxis_title='Time',
        yaxis_title='Price',
        xaxis_rangeslider_visible=False,
        height=600
    )
    
    return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

# Available model configurations
AVAILABLE_MODELS = {
    'kronos-mini': {
        'name': 'Kronos-mini',
        'model_id': 'NeoQuasar/Kronos-mini',
        'tokenizer_id': 'NeoQuasar/Kronos-Tokenizer-2k',
        'context_length': 2048,
        'params': '4.1M',
        'description': 'Lightweight model, suitable for fast prediction'
    },
    'kronos-small': {
        'name': 'Kronos-small',
        'model_id': 'NeoQuasar/Kronos-small',
        'tokenizer_id': 'NeoQuasar/Kronos-Tokenizer-base',
        'context_length': 512,
        'params': '24.7M',
        'description': 'Small model, balanced performance and speed'
    },
    'kronos-base': {
        'name': 'Kronos-base',
        'model_id': 'NeoQuasar/Kronos-base',
        'tokenizer_id': 'NeoQuasar/Kronos-Tokenizer-base',
        'context_length': 512,
        'params': '102.3M',
        'description': 'Base model, provides better prediction quality'
    }
}

# Initialize tracker
tracker = get_model_loading_tracker() if TRACKING_AVAILABLE else None

def track_loading_performance(func):
    """装饰器：追踪模型加载性能"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not TRACKING_AVAILABLE:
            return func(*args, **kwargs)
        
        start_time = time.time()
        model_key = kwargs.get('model_key', 'unknown')
        
        try:
            track_model_loading("start", model_key=model_key, message=f"Starting {func.__name__}")
            result = func(*args, **kwargs)
            
            duration_ms = (time.time() - start_time) * 1000
            track_model_loading("success", model_key=model_key, message=f"Completed {func.__name__}", duration_ms=duration_ms)
            
            return result
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            track_model_loading("error", model_key=model_key, message=f"Failed {func.__name__}", error=e, duration_ms=duration_ms)
            raise
    
    return wrapper

@app.route('/')
def index():
    """主页 - 支持语言切换"""
    # 检测语言参数，默认为中文
    lang = request.args.get('lang', 'zh')
    
    if lang == 'en':
        return render_template('index.html')
    else:
        return render_template('index_zh.html')

@app.route('/api/available-models')
def get_available_models():
    """获取可用模型列表 - 增强版，包含追踪"""
    try:
        if TRACKING_AVAILABLE:
            track_model_loading("info", "system", message="Getting available models list")
        
        return jsonify({
            'model_available': MODEL_AVAILABLE,
            'local_models_available': LOCAL_MODELS_AVAILABLE,
            'tracking_available': TRACKING_AVAILABLE,
            'models': AVAILABLE_MODELS
        })
    except Exception as e:
        error_msg = f"Failed to get available models: {e}"
        if TRACKING_AVAILABLE:
            track_model_loading("error", "system", message=error_msg, error=e)
        return jsonify({'error': error_msg}), 500

@app.route('/api/model-status')
def get_model_status():
    """获取模型状态 - 增强版"""
    try:
        if TRACKING_AVAILABLE:
            track_model_loading("info", "system", message="Getting model status")
        
        if predictor is not None:
            return jsonify({
                'loaded': True,
                'model_name': getattr(predictor, 'model_name', 'unknown'),
                'device': str(next(predictor.model.parameters()).device) if hasattr(predictor, 'model') else 'unknown',
                'model_available': MODEL_AVAILABLE,
                'local_models_available': LOCAL_MODELS_AVAILABLE,
                'tracking_available': TRACKING_AVAILABLE
            })
        else:
            # 检查GPU是否可用
            import torch
            gpu_available = torch.cuda.is_available()
            
            return jsonify({
                'loaded': False,
                'available': gpu_available,  # 添加available字段用于前端设备检测
                'model_available': MODEL_AVAILABLE,
                'local_models_available': LOCAL_MODELS_AVAILABLE,
                'tracking_available': TRACKING_AVAILABLE
            })
    except Exception as e:
        error_msg = f"Failed to get model status: {e}"
        if TRACKING_AVAILABLE:
            track_model_loading("error", "system", message=error_msg, error=e)
        return jsonify({'error': error_msg}), 500

@app.route('/api/load-model', methods=['POST'])
@track_loading_performance
def load_model(model_key: str = None):
    """加载模型 - 增强版，包含详细追踪"""
    global tokenizer, model, predictor
    
    try:
        if not MODEL_AVAILABLE:
            error_msg = "Kronos model library not available"
            if TRACKING_AVAILABLE:
                track_model_loading("error", "system", message=error_msg)
            return jsonify({'error': error_msg}), 400
        
        data = request.get_json()
        model_key = data.get('model_key', 'kronos-small')
        use_local = data.get('use_local', True)
        
        # 强制使用GPU（如果可用），否则使用CPU
        import torch
        if torch.cuda.is_available():
            device = 'cuda'
            if TRACKING_AVAILABLE:
                track_model_loading("info", model_key=model_key, message="Using CUDA device (GPU)")
        else:
            device = 'cpu'
            if TRACKING_AVAILABLE:
                track_model_loading("warning", model_key=model_key, message="CUDA not available, falling back to CPU")
        
        if TRACKING_AVAILABLE:
            track_model_loading("info", model_key=model_key, message=f"Loading model with device: {device}, local: {use_local}")
        
        if model_key not in AVAILABLE_MODELS:
            error_msg = f"Unsupported model: {model_key}"
            if TRACKING_AVAILABLE:
                track_model_loading("error", model_key=model_key, message=error_msg)
            return jsonify({'error': error_msg}), 400
        
        model_config = AVAILABLE_MODELS[model_key]
        model_id = model_config['model_id']
        tokenizer_id = model_config['tokenizer_id']
        
        # 检查是否使用本地模型
        load_source = "online"
        if use_local and LOCAL_MODELS_AVAILABLE:
            try:
                local_info = get_local_model_config(model_id)
                if local_info['found']:
                    if TRACKING_AVAILABLE:
                        track_model_loading("info", model_key=model_key, message=f"Using local model: {local_info['model_path']}")
                    
                    # 加载本地模型
                    tokenizer = KronosTokenizer.from_pretrained(local_info['tokenizer_path'])
                    model = Kronos.from_pretrained(local_info['model_path'])
                    load_source = "local"
                    
                    if TRACKING_AVAILABLE:
                        track_model_loading("info", model_key=model_key, message="Local model loaded successfully")
                else:
                    if TRACKING_AVAILABLE:
                        track_model_loading("warning", model_key=model_key, message=f"Local model not found, falling back to online: {model_id}")
                    # 回退到在线模型
                    tokenizer = KronosTokenizer.from_pretrained(tokenizer_id)
                    model = Kronos.from_pretrained(model_id)
                    load_source = "online"
            except Exception as e:
                if TRACKING_AVAILABLE:
                    track_model_loading("warning", model_key=model_key, message=f"Failed to load local model, trying online: {e}", error=e)
                # 回退到在线模型
                tokenizer = KronosTokenizer.from_pretrained(tokenizer_id)
                model = Kronos.from_pretrained(model_id)
                load_source = "online"
        else:
            # 使用在线模型
            if TRACKING_AVAILABLE:
                track_model_loading("info", model_key=model_key, message=f"Using online model: {model_id}")
            
            tokenizer = KronosTokenizer.from_pretrained(tokenizer_id)
            model = Kronos.from_pretrained(model_id)
            load_source = "online"
        
        # 创建预测器
        if TRACKING_AVAILABLE:
            track_model_loading("info", model_key=model_key, message="Creating predictor")
        
        predictor = KronosPredictor(model, tokenizer, device=device, max_context=model_config['context_length'])
        
        success_msg = f"Model loaded successfully: {model_config['name']} ({model_config['params']}) on {device} [{load_source}]"
        
        if TRACKING_AVAILABLE:
            track_model_loading("success", model_key=model_key, message=success_msg, 
                              load_source=load_source,
                              context_length=model_config['context_length'],
                              params_count=model_config['params'])
        
        return jsonify({
            'success': True,
            'message': success_msg,
            'model_info': {
                'name': model_config['name'],
                'params': model_config['params'],
                'context_length': model_config['context_length'],
                'description': model_config['description'],
                'load_source': load_source,
                'device': device
            },
            'tracking_available': TRACKING_AVAILABLE
        })
        
    except Exception as e:
        error_msg = f"Model loading failed: {str(e)}"
        if TRACKING_AVAILABLE:
            track_model_loading("error", model_key=model_key, message=error_msg, error=e, 
                              model_id=model_config.get('model_id', '') if 'model_config' in locals() else '',
                              tokenizer_id=model_config.get('tokenizer_id', '') if 'model_config' in locals() else '',
                              device=device if 'device' in locals() else 'unknown')
        
        return jsonify({'error': error_msg}), 500

@app.route('/api/loading-statistics')
def get_loading_statistics():
    """获取模型加载统计信息"""
    if not TRACKING_AVAILABLE:
        return jsonify({'error': 'Model loading tracker not available'}), 400
    
    try:
        stats = tracker.get_statistics()
        return jsonify({
            'success': True,
            'statistics': stats,
            'session_id': tracker.current_session_id if tracker else None
        })
    except Exception as e:
        return jsonify({'error': f"Failed to get statistics: {e}"}), 500

@app.route('/api/data-source-status')
def get_data_source_status():
    """获取数据源状态信息"""
    try:
        # 导入数据源追踪器
        sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from data_source_tracker import DataSourceTracker
        
        tracker = DataSourceTracker()
        
        # 获取最近的下载事件
        log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data_source_logs')
        events = []
        
        if os.path.exists(log_dir):
            # 获取最新的会话文件
            session_files = [f for f in os.listdir(log_dir) if f.startswith('session_') and f.endswith('.jsonl')]
            if session_files:
                latest_file = max(session_files)
                latest_file_path = os.path.join(log_dir, latest_file)
                
                with open(latest_file_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        if line.strip():
                            event = json.loads(line.strip())
                            events.append(event)
        
        # 统计成功和失败
        success_count = len([e for e in events if e.get('success', False)])
        error_count = len([e for e in events if not e.get('success', False) and e.get('event_type') in ['download_error', 'test_error']])
        
        # 按数据源统计
        data_source_stats = {}
        for event in events:
            data_source = event.get('data_source', 'unknown')
            if data_source not in data_source_stats:
                data_source_stats[data_source] = {'success': 0, 'error': 0, 'total': 0}
            
            if event.get('success', False):
                data_source_stats[data_source]['success'] += 1
            elif event.get('event_type') in ['download_error', 'test_error']:
                data_source_stats[data_source]['error'] += 1
            data_source_stats[data_source]['total'] += 1
        
        # 获取最近的错误
        recent_errors = [e for e in events if not e.get('success', False) and e.get('event_type') in ['download_error', 'test_error']][-10:]
        
        # 获取成功的数据源
        successful_sources = []
        for event in events:
            if event.get('success', False) and event.get('data_source') and event.get('symbol'):
                source_info = {
                    'data_source': event['data_source'],
                    'symbol': event['symbol'],
                    'timeframe': event.get('timeframe', 'unknown'),
                    'data_count': event.get('data_count', 0),
                    'timestamp': event['timestamp']
                }
                if source_info not in successful_sources:
                    successful_sources.append(source_info)
        
        return jsonify({
            'success': True,
            'status': {
                'total_events': len(events),
                'success_count': success_count,
                'error_count': error_count,
                'success_rate': (success_count / len(events) * 100) if events else 0,
                'data_source_stats': data_source_stats,
                'recent_errors': recent_errors,
                'successful_sources': successful_sources
            }
        })
        
    except Exception as e:
        return jsonify({'error': f"Failed to get data source status: {e}"}), 500

@app.route('/api/recent-errors')
def get_recent_errors():
    """获取最近的模型加载错误"""
    if not TRACKING_AVAILABLE:
        return jsonify({'error': 'Model loading tracker not available'}), 400
    
    try:
        limit = request.args.get('limit', 10, type=int)
        errors = tracker.get_recent_errors(limit)
        
        return jsonify({
            'success': True,
            'errors': errors,
            'count': len(errors)
        })
    except Exception as e:
        return jsonify({'error': f"Failed to get recent errors: {e}"}), 500

@app.route('/api/data-files')
def get_data_files():
    """获取数据文件列表"""
    try:
        data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        files = []
        
        if os.path.exists(data_dir):
            for file in os.listdir(data_dir):
                if file.endswith(('.csv', '.json', '.feather')):
                    file_path = os.path.join(data_dir, file)
                    file_size = os.path.getsize(file_path)
                    files.append({
                        'name': file,
                        'path': file_path,
                        'size': f"{file_size / 1024:.1f}KB"
                    })
        
        return jsonify(files)
    except Exception as e:
        return jsonify({'error': f"Failed to get data files: {e}"}), 500

@app.route('/api/load-data', methods=['POST'])
def load_data():
    """加载数据文件"""
    try:
        data = request.get_json()
        file_path = data.get('file_path')
        
        if not file_path or not os.path.exists(file_path):
            return jsonify({'error': 'Invalid file path'}), 400
        
        # 实际加载数据文件
        df, error = load_data_file(file_path)
        if error:
            return jsonify({'error': error}), 400
        
        # 返回数据信息
        data_info = {
            'rows': len(df),
            'columns': list(df.columns),
            'start_date': df['timestamps'].min().isoformat() if 'timestamps' in df.columns else 'N/A',
            'end_date': df['timestamps'].max().isoformat() if 'timestamps' in df.columns else 'N/A',
            'price_range': {
                'min': float(df[['open', 'high', 'low', 'close']].min().min()),
                'max': float(df[['open', 'high', 'low', 'close']].max().max())
            },
            'prediction_columns': ['open', 'high', 'low', 'close'] + (['volume'] if 'volume' in df.columns else []),
            'timeframe': detect_timeframe(df)
        }
        
        return jsonify({
            'success': True,
            'data_info': data_info,
            'message': f'Successfully loaded data, total {len(df)} rows'
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to load data: {str(e)}'}), 500

@app.route('/api/predict', methods=['POST'])
def predict():
    """Perform prediction"""
    try:
        data = request.get_json()
        file_path = data.get('file_path')
        lookback = int(data.get('lookback', 400))
        pred_len = int(data.get('pred_len', 120))
        
        # Get prediction quality parameters
        temperature = float(data.get('temperature', 1.0))
        top_p = float(data.get('top_p', 0.9))
        sample_count = int(data.get('sample_count', 1))
        
        if not file_path:
            return jsonify({'error': 'File path cannot be empty'}), 400
        
        # Load data
        df, error = load_data_file(file_path)
        if error:
            return jsonify({'error': error}), 400
        
        if len(df) < lookback:
            return jsonify({'error': f'Insufficient data length, need at least {lookback} rows'}), 400
        
        # Perform prediction
        if MODEL_AVAILABLE and predictor is not None:
            try:
                # Use real Kronos model
                # Only use necessary columns: OHLCV, excluding amount
                required_cols = ['open', 'high', 'low', 'close']
                if 'volume' in df.columns:
                    required_cols.append('volume')
                
                # Process time period selection
                start_date = data.get('start_date')
                
                if start_date:
                    # Custom time period - fix logic: use data within selected window
                    start_dt = pd.to_datetime(start_date)
                    
                    # Find data after start time
                    mask = df['timestamps'] >= start_dt
                    time_range_df = df[mask]
                    
                    # Ensure sufficient data: lookback + pred_len
                    if len(time_range_df) < lookback + pred_len:
                        return jsonify({'error': f'Insufficient data from start time {start_dt.strftime("%Y-%m-%d %H:%M")}, need at least {lookback + pred_len} data points, currently only {len(time_range_df)} available'}), 400
                    
                    # Use first lookback data points within selected window for prediction
                    x_df = time_range_df.iloc[:lookback][required_cols]
                    x_timestamp = time_range_df.iloc[:lookback]['timestamps']
                    
                    # Use last pred_len data points within selected window as actual values
                    y_timestamp = time_range_df.iloc[lookback:lookback+pred_len]['timestamps']
                    
                    # Calculate actual time period length
                    start_timestamp = time_range_df['timestamps'].iloc[0]
                    end_timestamp = time_range_df['timestamps'].iloc[lookback+pred_len-1]
                    time_span = end_timestamp - start_timestamp
                    
                    prediction_type = f"Kronos model prediction (within selected window: first {lookback} data points for prediction, last {pred_len} data points for comparison, time span: {time_span})"
                else:
                    # Use latest data
                    x_df = df.iloc[:lookback][required_cols]
                    x_timestamp = df.iloc[:lookback]['timestamps']
                    y_timestamp = df.iloc[lookback:lookback+pred_len]['timestamps']
                    prediction_type = "Kronos model prediction (latest data)"
                
                # Ensure timestamps are Series format, not DatetimeIndex, to avoid .dt attribute error in Kronos model
                if isinstance(x_timestamp, pd.DatetimeIndex):
                    x_timestamp = pd.Series(x_timestamp, name='timestamps')
                if isinstance(y_timestamp, pd.DatetimeIndex):
                    y_timestamp = pd.Series(y_timestamp, name='timestamps')
                
                pred_df = predictor.predict(
                    df=x_df,
                    x_timestamp=x_timestamp,
                    y_timestamp=y_timestamp,
                    pred_len=pred_len,
                    T=temperature,
                    top_p=top_p,
                    sample_count=sample_count
                )
                
            except Exception as e:
                return jsonify({'error': f'Kronos model prediction failed: {str(e)}'}), 500
        else:
            return jsonify({'error': 'Kronos model not loaded, please load model first'}), 400
        
        # Prepare actual data for comparison (if exists)
        actual_data = []
        actual_df = None
        
        if start_date:  # Custom time period
            # Fix logic: use data within selected window
            # Prediction uses first 400 data points within selected window
            # Actual data should be last 120 data points within selected window
            start_dt = pd.to_datetime(start_date)
            
            # Find data starting from start_date
            mask = df['timestamps'] >= start_dt
            time_range_df = df[mask]
            
            if len(time_range_df) >= lookback + pred_len:
                # Get last 120 data points within selected window as actual values
                actual_df = time_range_df.iloc[lookback:lookback+pred_len]
                
                for i, (_, row) in enumerate(actual_df.iterrows()):
                    actual_data.append({
                        'timestamp': row['timestamps'].isoformat(),
                        'open': float(row['open']),
                        'high': float(row['high']),
                        'low': float(row['low']),
                        'close': float(row['close']),
                        'volume': float(row['volume']) if 'volume' in row else 0,
                        'amount': float(row['amount']) if 'amount' in row else 0
                    })
        else:  # Latest data
            # Prediction uses first 400 data points
            # Actual data should be 120 data points after first 400 data points
            if len(df) >= lookback + pred_len:
                actual_df = df.iloc[lookback:lookback+pred_len]
                for i, (_, row) in enumerate(actual_df.iterrows()):
                    actual_data.append({
                        'timestamp': row['timestamps'].isoformat(),
                        'open': float(row['open']),
                        'high': float(row['high']),
                        'low': float(row['low']),
                        'close': float(row['close']),
                        'volume': float(row['volume']) if 'volume' in row else 0,
                        'amount': float(row['amount']) if 'amount' in row else 0
                    })
        
        # Create chart - pass historical data start position
        if start_date:
            # Custom time period: find starting position of historical data in original df
            start_dt = pd.to_datetime(start_date)
            mask = df['timestamps'] >= start_dt
            historical_start_idx = df[mask].index[0] if len(df[mask]) > 0 else 0
        else:
            # Latest data: start from beginning
            historical_start_idx = 0
        
        chart_json = create_prediction_chart(df, pred_df, lookback, pred_len, actual_df, historical_start_idx)
        
        # Prepare prediction result data - fix timestamp calculation logic
        if 'timestamps' in df.columns:
            if start_date:
                # Custom time period: use selected window data to calculate timestamps
                start_dt = pd.to_datetime(start_date)
                mask = df['timestamps'] >= start_dt
                time_range_df = df[mask]
                
                if len(time_range_df) >= lookback:
                    # Calculate prediction timestamps starting from last time point of selected window
                    last_timestamp = time_range_df['timestamps'].iloc[lookback-1]
                    time_diff = df['timestamps'].iloc[1] - df['timestamps'].iloc[0]
                    future_timestamps = pd.date_range(
                        start=last_timestamp + time_diff,
                        periods=pred_len,
                        freq=time_diff
                    )
                else:
                    future_timestamps = []
            else:
                # Latest data: calculate from last time point of entire data file
                last_timestamp = df['timestamps'].iloc[-1]
                time_diff = df['timestamps'].iloc[1] - df['timestamps'].iloc[0]
                future_timestamps = pd.date_range(
                    start=last_timestamp + time_diff,
                    periods=pred_len,
                    freq=time_diff
                )
        else:
            future_timestamps = range(len(df), len(df) + pred_len)
        
        prediction_results = []
        for i, (_, row) in enumerate(pred_df.iterrows()):
            prediction_results.append({
                'timestamp': future_timestamps[i].isoformat() if i < len(future_timestamps) else f"T{i}",
                'open': float(row['open']),
                'high': float(row['high']),
                'low': float(row['low']),
                'close': float(row['close']),
                'volume': float(row['volume']) if 'volume' in row else 0,
                'amount': float(row['amount']) if 'amount' in row else 0
            })
        
        # Save prediction results to file
        try:
            save_prediction_results(
                file_path=file_path,
                prediction_type=prediction_type,
                prediction_results=prediction_results,
                actual_data=actual_data,
                input_data=x_df,
                prediction_params={
                    'lookback': lookback,
                    'pred_len': pred_len,
                    'temperature': temperature,
                    'top_p': top_p,
                    'sample_count': sample_count,
                    'start_date': start_date if start_date else 'latest'
                }
            )
        except Exception as e:
            print(f"Failed to save prediction results: {e}")
        
        return jsonify({
            'success': True,
            'prediction_type': prediction_type,
            'chart': chart_json,
            'prediction_results': prediction_results,
            'actual_data': actual_data,
            'has_comparison': len(actual_data) > 0,
            'message': f'Prediction completed, generated {pred_len} prediction points' + (f', including {len(actual_data)} actual data points for comparison' if len(actual_data) > 0 else '')
        })
        
    except Exception as e:
        return jsonify({'error': f'Prediction failed: {str(e)}'}), 500

@app.route('/health')
def health_check():
    """健康检查端点"""
    return jsonify({
        'status': 'healthy',
        'model_available': MODEL_AVAILABLE,
        'local_models_available': LOCAL_MODELS_AVAILABLE,
        'tracking_available': TRACKING_AVAILABLE,
        'predictor_loaded': predictor is not None,
        'timestamp': datetime.datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("🚀 Starting Enhanced Kronos Web UI with Model Loading Tracker...")
    print(f"📊 Model availability: {MODEL_AVAILABLE}")
    print(f"📈 Local models available: {LOCAL_MODELS_AVAILABLE}")
    print(f"🔍 Tracking available: {TRACKING_AVAILABLE}")
    
    if MODEL_AVAILABLE:
        print("💡 Tip: Enhanced model loading with detailed tracking and error analysis")
    else:
        print("💡 Tip: Will use simulated data for demonstration")
    
    if TRACKING_AVAILABLE:
        print("📋 Model loading tracker active - detailed logs will be saved")
    
    try:
        app.run(debug=False, host='0.0.0.0', port=7070)
    finally:
        if tracker:
            tracker.stop()
            print("🛑 Model loading tracker stopped")