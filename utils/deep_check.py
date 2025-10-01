import os
import glob

cache_dir = os.path.expanduser('~/.cache/huggingface/hub')

def check_model_structure(model_name):
    model_path = os.path.join(cache_dir, f'models--NeoQuasar--{model_name}')
    print(f"\n{model_name} 结构:")
    print(f"  路径: {model_path}")
    
    if os.path.exists(model_path):
        # 检查所有子目录和文件
        for root, dirs, files in os.walk(model_path):
            level = root.replace(model_path, '').count(os.sep)
            indent = ' ' * 2 * level
            print(f"{indent}{os.path.basename(root)}/")
            subindent = ' ' * 2 * (level + 1)
            for file in files[:5]:  # 只显示前5个文件
                print(f"{subindent}{file}")
            if len(files) > 5:
                print(f"{subindent}... 还有 {len(files)-5} 个文件")
            if level > 3:  # 限制深度
                break
    else:
        print("  目录不存在")

# 检查所有模型
models = ['Kronos-mini', 'Kronos-small', 'Kronos-base', 'Kronos-Tokenizer-base']
for model in models:
    check_model_structure(model)