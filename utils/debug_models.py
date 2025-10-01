import os

cache_dir = os.path.expanduser('~/.cache/huggingface/hub')
print(f"HuggingFace缓存目录: {cache_dir}")

# 检查模型快照
def check_model_snapshots(model_name):
    model_path = os.path.join(cache_dir, f'models--NeoQuasar--{model_name}', 'snapshots')
    print(f"\n{model_name}:")
    print(f"  路径: {model_path}")
    print(f"  存在: {os.path.exists(model_path)}")
    
    if os.path.exists(model_path):
        try:
            dirs = os.listdir(model_path)
            print(f"  内容: {dirs}")
            for d in dirs:
                full_path = os.path.join(model_path, d)
                print(f"    {d}: {'目录' if os.path.isdir(full_path) else '文件'}")
            return dirs
        except Exception as e:
            print(f"  错误: {e}")
    return []

# 检查所有模型
models = ['Kronos-mini', 'Kronos-small', 'Kronos-base']
tokenizers = ['Kronos-Tokenizer-base']

print("\n=== 模型检查 ===")
for model in models:
    snapshots = check_model_snapshots(model)

print("\n=== Tokenizer检查 ===")
for tokenizer in tokenizers:
    snapshots = check_model_snapshots(tokenizer)