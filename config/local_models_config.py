"""
本地模型配置文件 - 基于复制的模型文件
"""

import os

# 本地模型路径配置
LOCAL_MODELS_DIR = r"G:\GitHubcodecollection\kronosWithOfficalWebui\local_models"

LOCAL_MODEL_CONFIG = {
    'NeoQuasar/Kronos-mini': {
        'model_path': os.path.join(LOCAL_MODELS_DIR, 'Kronos-mini'),
        'tokenizer_path': os.path.join(LOCAL_MODELS_DIR, 'Kronos-Tokenizer-base'),
        'available': True,
        'tokenizer_available': True
    },
    'NeoQuasar/Kronos-small': {
        'model_path': os.path.join(LOCAL_MODELS_DIR, 'Kronos-small'),
        'tokenizer_path': os.path.join(LOCAL_MODELS_DIR, 'Kronos-Tokenizer-base'),
        'available': True,
        'tokenizer_available': True
    },
    'NeoQuasar/Kronos-base': {
        'model_path': os.path.join(LOCAL_MODELS_DIR, 'Kronos-base'),
        'tokenizer_path': os.path.join(LOCAL_MODELS_DIR, 'Kronos-Tokenizer-base'),
        'available': True,
        'tokenizer_available': True
    }
}

def get_local_model_config(model_id):
    """获取本地模型配置"""
    if model_id in LOCAL_MODEL_CONFIG:
        config = LOCAL_MODEL_CONFIG[model_id]
        if config['available'] and config['tokenizer_available']:
            return {
                'model_path': config['model_path'],
                'tokenizer_path': config['tokenizer_path'],
                'found': True
            }
    return {'found': False}

def check_model_available(model_id):
    """检查模型是否可用"""
    config = get_local_model_config(model_id)
    return config.get('found', False)

# 自动检测可用模型
AVAILABLE_MODELS = [model_id for model_id, config in LOCAL_MODEL_CONFIG.items() 
                     if config['available'] and config['tokenizer_available']]

print(f"本地模型配置已加载")
print(f"可用模型: {AVAILABLE_MODELS}")
print(f"本地模型目录: {LOCAL_MODELS_DIR}")