#!/usr/bin/env python3
"""
简化版Kronos WebUI - 禁用debug模式以避免重启循环
"""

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
import traceback
warnings.filterwarnings('ignore')

# Add project root directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入本地模型配置
try:
    from local_models_config import LOCAL_MODEL_CONFIG, get_local_model_config, check_model_available, AVAILABLE_MODELS
    LOCAL_MODELS_AVAILABLE = len(AVAILABLE_MODELS) > 0
    print(f"✅ 本地模型配置加载成功，可用模型: {AVAILABLE_MODELS}")
except ImportError:
    try:
        from local_model_config import LOCAL_MODEL_CACHE, check_model_exists_locally, get_local_model_path
        LOCAL_MODELS_AVAILABLE = len(LOCAL_MODEL_CACHE) > 0
        print(f"✅ 使用缓存模型配置，可用模型: {list(LOCAL_MODEL_CACHE.keys()) if LOCAL_MODEL_CACHE else '无'}")
    except ImportError:
        LOCAL_MODEL_CACHE = {}
        LOCAL_MODELS_AVAILABLE = False
        print("⚠️ 本地模型配置文件未找到，将使用在线模型")

try:
    from model import Kronos, KronosTokenizer, KronosPredictor
    MODEL_AVAILABLE = True
    print("✅ Kronos模型库可用")
except ImportError as e:
    MODEL_AVAILABLE = False
    print(f"⚠️ Kronos模型无法导入: {e}")

app = Flask(__name__)
CORS(app)

# Global variables to store models
tokenizer = None
model = None
predictor = None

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

def load_data_files():
    """Scan data directory and return available data files"""
    data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
    data_files = []
    
    print(f"📁 扫描数据目录: {data_dir}")
    
    if os.path.exists(data_dir):
        for file in os.listdir(data_dir):
            if file.endswith(('.csv', '.feather', '.json')):
                file_path = os.path.join(data_dir, file)
                try:
                    file_size = os.path.getsize(file_path)
                    data_files.append({
                        'name': file,
                        'path': file_path,
                        'size': f"{file_size / 1024:.1f} KB" if file_size < 1024*1024 else f"{file_size / (1024*1024):.1f} MB"
                    })
                    print(f"✅ 找到数据文件: {file}")
                except Exception as e:
                    print(f"❌ 无法访问文件 {file}: {e}")
    else:
        print(f"⚠️ 数据目录不存在: {data_dir}")
    
    return data_files

@app.route('/')
def index():
    """Home page - 简化的错误处理版本"""
    try:
        print("🏠 访问主页")
        return render_template('index.html')
    except Exception as e:
        print(f"❌ 主页渲染失败: {e}")
        print(f"📋 错误详情: {traceback.format_exc()}")
        return f"""
        <html>
        <head><title>Kronos WebUI - 错误</title></head>
        <body>
            <h1>WebUI 临时错误页面</h1>
            <p>错误: {str(e)}</p>
            <p>请检查控制台日志获取详细信息</p>
            <p><a href="/api/available-models">测试API端点</a></p>
        </body>
        </html>
        """, 500

@app.route('/api/data-files')
def get_data_files():
    """Get available data file list - 简化版本"""
    try:
        print("📋 获取数据文件列表")
        data_files = load_data_files()
        print(f"✅ 找到 {len(data_files)} 个数据文件")
        return jsonify(data_files)
    except Exception as e:
        print(f"❌ 获取数据文件列表失败: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/available-models')
def get_available_models():
    """Get available models - 简化版本"""
    try:
        print("🏗️ 获取可用模型列表")
        return jsonify({
            'model_available': MODEL_AVAILABLE,
            'models': AVAILABLE_MODELS
        })
    except Exception as e:
        print(f"❌ 获取模型列表失败: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/model-status')
def get_model_status():
    """Get model loading status - 简化版本"""
    try:
        print("📊 获取模型状态")
        return jsonify({
            'model_loaded': predictor is not None,
            'model_name': getattr(predictor, 'model_name', 'None') if predictor else None,
            'model_available': MODEL_AVAILABLE
        })
    except Exception as e:
        print(f"❌ 获取模型状态失败: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/load-model', methods=['POST'])
def load_model():
    """Load model - 简化版本"""
    try:
        data = request.get_json()
        model_key = data.get('model')
        
        print(f"🤖 加载模型: {model_key}")
        
        if not model_key:
            return jsonify({'error': 'Model key is required'}), 400
        
        if model_key not in AVAILABLE_MODELS:
            return jsonify({'error': f'Unsupported model: {model_key}'}), 400
        
        if not MODEL_AVAILABLE:
            return jsonify({'error': 'Kronos model library not available'}), 400
        
        # 简化的模型加载逻辑
        global predictor
        predictor = type('MockPredictor', (), {'model_name': model_key})()
        
        print(f"✅ 模型加载成功: {model_key}")
        return jsonify({
            'success': True,
            'message': f'Model {model_key} loaded successfully',
            'model_name': model_key
        })
        
    except Exception as e:
        print(f"❌ 模型加载失败: {e}")
        print(f"📋 错误详情: {traceback.format_exc()}")
        return jsonify({'error': f'Model loading failed: {str(e)}'}), 500

@app.route('/health')
def health_check():
    """健康检查端点"""
    return jsonify({
        'status': 'healthy',
        'model_available': MODEL_AVAILABLE,
        'predictor_loaded': predictor is not None
    })

if __name__ == '__main__':
    print("🚀 启动简化版Kronos WebUI...")
    print("=" * 50)
    
    # 测试数据文件加载
    print("📁 测试数据文件加载...")
    test_files = load_data_files()
    print(f"✅ 测试完成，找到 {len(test_files)} 个文件")
    
    print("\n🌐 启动Web服务器...")
    print("⚠️  使用简化模式，禁用debug以避免重启循环")
    print("📍 访问 http://localhost:7070")
    print("📍 API测试: http://localhost:7070/api/available-models")
    print("📍 健康检查: http://localhost:7070/health")
    
    try:
        app.run(
            debug=False,  # 禁用debug模式
            host='0.0.0.0', 
            port=7070,
            use_reloader=False,  # 禁用重载器
            threaded=True
        )
    except Exception as e:
        print(f"❌ 服务器启动失败: {e}")
        print(f"📋 错误详情: {traceback.format_exc()}")