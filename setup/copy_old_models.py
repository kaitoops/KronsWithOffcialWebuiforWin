import os
import shutil
import json

old_project = r'C:\Users\WIN10\Kronos-master'
new_project = r'G:\GitHubcodecollection\kronosWithOfficalWebui'
local_models_dir = os.path.join(new_project, 'local_models')

print("=== 复制旧项目模型到新项目 ===")

# 创建本地模型目录
os.makedirs(local_models_dir, exist_ok=True)
print(f"创建本地模型目录: {local_models_dir}")

# 模型配置
models_to_copy = {
    'Kronos-mini': {
        'source': os.path.join(old_project, 'models', 'Kronos-mini'),
        'target': os.path.join(local_models_dir, 'Kronos-mini'),
        'tokenizer': 'Kronos-Tokenizer-base'  # 使用同一个tokenizer
    },
    'Kronos-small': {
        'source': os.path.join(old_project, 'models', 'Kronos-small'),
        'target': os.path.join(local_models_dir, 'Kronos-small'),
        'tokenizer': 'Kronos-Tokenizer-base'
    },
    'Kronos-base': {
        'source': os.path.join(old_project, 'models', 'Kronos-base'),
        'target': os.path.join(local_models_dir, 'Kronos-base'),
        'tokenizer': 'Kronos-Tokenizer-base'
    }
}

def copy_model_files(model_name, model_info):
    """复制单个模型的文件"""
    source_dir = model_info['source']
    target_dir = model_info['target']
    
    print(f"\n--- 复制 {model_name} ---")
    print(f"源目录: {source_dir}")
    print(f"目标目录: {target_dir}")
    
    if not os.path.exists(source_dir):
        print(f"❌ 源目录不存在: {source_dir}")
        return False
    
    try:
        # 创建目标目录
        os.makedirs(target_dir, exist_ok=True)
        
        # 复制所有文件
        for item in os.listdir(source_dir):
            source_item = os.path.join(source_dir, item)
            target_item = os.path.join(target_dir, item)
            
            if os.path.isfile(source_item):
                shutil.copy2(source_item, target_item)
                print(f"  复制文件: {item}")
            elif os.path.isdir(source_item):
                shutil.copytree(source_item, target_item, dirs_exist_ok=True)
                print(f"  复制目录: {item}")
        
        print(f"✅ {model_name} 复制成功")
        return True
        
    except Exception as e:
        print(f"❌ 复制失败: {e}")
        return False

# 复制tokenizer
def copy_tokenizer():
    """复制tokenizer文件"""
    tokenizer_source = os.path.join(old_project, 'tokenizer_cache')
    tokenizer_target = os.path.join(local_models_dir, 'Kronos-Tokenizer-base')
    
    print(f"\n--- 复制 Tokenizer ---")
    print(f"源目录: {tokenizer_source}")
    print(f"目标目录: {tokenizer_target}")
    
    if not os.path.exists(tokenizer_source):
        print(f"❌ Tokenizer源目录不存在: {tokenizer_source}")
        return False
    
    try:
        os.makedirs(tokenizer_target, exist_ok=True)
        
        # 复制tokenizer文件
        for item in os.listdir(tokenizer_source):
            source_item = os.path.join(tokenizer_source, item)
            target_item = os.path.join(tokenizer_target, item)
            
            if os.path.isfile(source_item):
                shutil.copy2(source_item, target_item)
                print(f"  复制文件: {item}")
        
        print(f"✅ Tokenizer 复制成功")
        return True
        
    except Exception as e:
        print(f"❌ Tokenizer复制失败: {e}")
        return False

# 执行复制
print("开始复制模型文件...")

# 复制tokenizer
tokenizer_success = copy_tokenizer()

# 复制模型
success_models = []
for model_name, model_info in models_to_copy.items():
    if copy_model_files(model_name, model_info):
        success_models.append(model_name)

print(f"\n=== 复制结果 ===")
print(f"成功复制的模型: {success_models}")
print(f"Tokenizer复制: {'成功' if tokenizer_success else '失败'}")

# 生成新的本地模型配置
print(f"\n=== 生成新的本地模型配置 ===")
new_config_path = os.path.join(new_project, 'local_models_config.py')

config_content = f'''"""
本地模型配置文件 - 基于复制的模型文件
"""

import os

# 本地模型路径配置
LOCAL_MODELS_DIR = r"{local_models_dir}"

LOCAL_MODEL_CONFIG = {{
    'NeoQuasar/Kronos-mini': {{
        'model_path': os.path.join(LOCAL_MODELS_DIR, 'Kronos-mini'),
        'tokenizer_path': os.path.join(LOCAL_MODELS_DIR, 'Kronos-Tokenizer-base'),
        'available': {os.path.exists(os.path.join(LOCAL_MODELS_DIR, 'Kronos-mini'))},
        'tokenizer_available': {os.path.exists(os.path.join(LOCAL_MODELS_DIR, 'Kronos-Tokenizer-base'))}
    }},
    'NeoQuasar/Kronos-small': {{
        'model_path': os.path.join(LOCAL_MODELS_DIR, 'Kronos-small'),
        'tokenizer_path': os.path.join(LOCAL_MODELS_DIR, 'Kronos-Tokenizer-base'),
        'available': {os.path.exists(os.path.join(LOCAL_MODELS_DIR, 'Kronos-small'))},
        'tokenizer_available': {os.path.exists(os.path.join(LOCAL_MODELS_DIR, 'Kronos-Tokenizer-base'))}
    }},
    'NeoQuasar/Kronos-base': {{
        'model_path': os.path.join(LOCAL_MODELS_DIR, 'Kronos-base'),
        'tokenizer_path': os.path.join(LOCAL_MODELS_DIR, 'Kronos-Tokenizer-base'),
        'available': {os.path.exists(os.path.join(LOCAL_MODELS_DIR, 'Kronos-base'))},
        'tokenizer_available': {os.path.exists(os.path.join(LOCAL_MODELS_DIR, 'Kronos-Tokenizer-base'))}
    }}
}}

def get_local_model_config(model_id):
    """获取本地模型配置"""
    if model_id in LOCAL_MODEL_CONFIG:
        config = LOCAL_MODEL_CONFIG[model_id]
        if config['available'] and config['tokenizer_available']:
            return {{
                'model_path': config['model_path'],
                'tokenizer_path': config['tokenizer_path'],
                'found': True
            }}
    return {{'found': False}}

def check_model_available(model_id):
    """检查模型是否可用"""
    config = get_local_model_config(model_id)
    return config.get('found', False)

# 自动检测可用模型
AVAILABLE_MODELS = [model_id for model_id, config in LOCAL_MODEL_CONFIG.items() 
                     if config['available'] and config['tokenizer_available']]

print(f"本地模型配置已生成: {{new_config_path}}")
print(f"可用模型: {{AVAILABLE_MODELS}}")
'''

with open(new_config_path, 'w', encoding='utf-8') as f:
    f.write(config_content)

print(f"\n✅ 新的本地模型配置已保存到: {new_config_path}")
print(f"本地模型目录: {local_models_dir}")
print("现在可以更新webui/app.py来使用这些本地模型了！")