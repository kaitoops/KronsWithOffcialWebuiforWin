import os
import glob

cache_dir = os.path.expanduser('~/.cache/huggingface/hub')
print(f"HuggingFace缓存目录: {cache_dir}")
print(f"目录是否存在: {os.path.exists(cache_dir)}")

# 检查Kronos模型
kronos_models = ['Kronos-mini', 'Kronos-small', 'Kronos-base']
tokenizers = ['Kronos-Tokenizer-2k', 'Kronos-Tokenizer-base']

print("\n=== Kronos模型检查 ===")
for model in kronos_models:
    model_path = os.path.join(cache_dir, f'models--NeoQuasar--{model}')
    print(f"\n{model}:")
    print(f"  路径: {model_path}")
    print(f"  存在: {os.path.exists(model_path)}")
    
    if os.path.exists(model_path):
        snapshots = os.path.join(model_path, 'snapshots')
        if os.path.exists(snapshots):
            snapshot_dirs = [d for d in os.listdir(snapshots) if os.path.isdir(os.path.join(snapshots, d))]
            print(f"  快照目录: {snapshot_dirs}")

print("\n=== Tokenizer检查 ===")
for tokenizer in tokenizers:
    tokenizer_path = os.path.join(cache_dir, f'models--NeoQuasar--{tokenizer}')
    print(f"\n{tokenizer}:")
    print(f"  路径: {tokenizer_path}")
    print(f"  存在: {os.path.exists(tokenizer_path)}")
    
    if os.path.exists(tokenizer_path):
        snapshots = os.path.join(tokenizer_path, 'snapshots')
        if os.path.exists(snapshots):
            snapshot_dirs = [d for d in os.listdir(snapshots) if os.path.isdir(os.path.join(snapshots, d))]
            print(f"  快照目录: {snapshot_dirs}")