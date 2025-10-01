"""
本地模型配置文件
用于配置C盘已有模型的路径，避免重复下载
"""

import os
from pathlib import Path

# C盘模型存储路径配置 - 使用正确的缓存路径
HUGGINGFACE_CACHE_DIR = os.path.expanduser('~/.cache/huggingface/hub')

C_DRIVE_MODEL_PATHS = {
    'NeoQuasar/Kronos-mini': {
        'model_path': os.path.join(HUGGINGFACE_CACHE_DIR, 'models--NeoQuasar--Kronos-mini', 'snapshots'),
        'tokenizer_path': os.path.join(HUGGINGFACE_CACHE_DIR, 'models--NeoQuasar--Kronos-Tokenizer-base', 'snapshots')
    },
    'NeoQuasar/Kronos-small': {
        'model_path': os.path.join(HUGGINGFACE_CACHE_DIR, 'models--NeoQuasar--Kronos-small', 'snapshots'),
        'tokenizer_path': os.path.join(HUGGINGFACE_CACHE_DIR, 'models--NeoQuasar--Kronos-Tokenizer-base', 'snapshots')
    },
    'NeoQuasar/Kronos-base': {
        'model_path': os.path.join(HUGGINGFACE_CACHE_DIR, 'models--NeoQuasar--Kronos-base', 'snapshots'),
        'tokenizer_path': os.path.join(HUGGINGFACE_CACHE_DIR, 'models--NeoQuasar--Kronos-Tokenizer-base', 'snapshots')
    }
}

def get_local_model_path(model_id):
    """
    获取本地模型路径
    """
    if model_id in C_DRIVE_MODEL_PATHS:
        # 替换用户名
        model_path = C_DRIVE_MODEL_PATHS[model_id]['model_path']
        tokenizer_path = C_DRIVE_MODEL_PATHS[model_id]['tokenizer_path']
        
        # 展开环境变量
        model_path = os.path.expandvars(model_path)
        tokenizer_path = os.path.expandvars(tokenizer_path)
        
        # 查找最新的snapshot目录
        model_snapshot = find_latest_snapshot(model_path)
        tokenizer_snapshot = find_latest_snapshot(tokenizer_path)
        
        if model_snapshot and tokenizer_snapshot:
            return {
                'model_path': model_snapshot,
                'tokenizer_path': tokenizer_snapshot,
                'found': True
            }
    
    return {'found': False}

def find_latest_snapshot(snapshot_dir):
    """
    查找最新的snapshot目录
    """
    if not os.path.exists(snapshot_dir):
        return None
    
    try:
        # 获取所有子目录
        subdirs = [d for d in os.listdir(snapshot_dir) if os.path.isdir(os.path.join(snapshot_dir, d))]
        if subdirs:
            # 返回最新的目录（通常按字母排序即可）
            latest = sorted(subdirs)[-1]
            return os.path.join(snapshot_dir, latest)
    except Exception as e:
        print(f"查找snapshot目录时出错: {e}")
    
    return None

def check_model_exists_locally(model_id):
    """
    检查模型是否在本地存在
    """
    result = get_local_model_path(model_id)
    return result['found']

# 自动检测并配置本地模型路径
LOCAL_MODEL_CACHE = {}
for model_id in C_DRIVE_MODEL_PATHS.keys():
    result = get_local_model_path(model_id)
    if result['found']:
        LOCAL_MODEL_CACHE[model_id] = result
        print(f"✅ 找到本地模型: {model_id}")
        print(f"   模型路径: {result['model_path']}")
        print(f"   分词器路径: {result['tokenizer_path']}")

print(f"\n📊 共检测到 {len(LOCAL_MODEL_CACHE)} 个本地模型")