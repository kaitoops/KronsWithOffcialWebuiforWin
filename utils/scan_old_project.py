import os
import glob
import shutil

old_project = r'C:\Users\WIN10\Kronos-master'
new_project = r'G:\GitHubcodecollection\kronosWithOfficalWebui'

print(f"旧项目路径: {old_project}")
print(f"新项目路径: {new_project}")

def find_model_files(directory):
    """查找可能的模型文件"""
    model_extensions = ['*.bin', '*.pt', '*.pth', '*.safetensors', '*.onnx', '*.pkl', '*.joblib']
    model_files = []
    
    for ext in model_extensions:
        files = glob.glob(os.path.join(directory, '**', ext), recursive=True)
        model_files.extend(files)
    
    return model_files

def find_model_directories(directory):
    """查找可能的模型目录"""
    model_dirs = []
    keywords = ['model', 'kronos', 'checkpoint', 'weights', 'pretrained']
    
    for root, dirs, files in os.walk(directory):
        for keyword in keywords:
            if keyword in root.lower():
                model_dirs.append(root)
                break
        # 限制搜索深度
        if root.count(os.sep) - directory.count(os.sep) > 3:
            dirs[:] = []
    
    return model_dirs

def check_huggingface_cache_in_old():
    """检查旧项目是否有HuggingFace缓存链接"""
    hf_cache = os.path.join(old_project, '.cache', 'huggingface', 'hub')
    if os.path.exists(hf_cache):
        return hf_cache
    
    # 检查是否有符号链接或配置文件
    config_files = glob.glob(os.path.join(old_project, '**', '*config*'), recursive=True)
    return config_files

# 1. 查找模型文件
print("\n=== 1. 查找模型文件 ===")
model_files = find_model_files(old_project)
if model_files:
    print(f"找到 {len(model_files)} 个模型文件:")
    for f in model_files[:10]:
        print(f"  {f}")
else:
    print("未找到常见的模型文件")

# 2. 查找模型目录
print("\n=== 2. 查找模型目录 ===")
model_dirs = find_model_directories(old_project)
if model_dirs:
    print(f"找到 {len(model_dirs)} 个可能的模型目录:")
    for d in model_dirs[:10]:
        print(f"  {d}")
        # 显示目录内容
        try:
            contents = os.listdir(d)
            print(f"    内容: {contents[:5]}{'...' if len(contents) > 5 else ''}")
        except:
            pass
else:
    print("未找到模型目录")

# 3. 检查HuggingFace缓存
print("\n=== 3. 检查HuggingFace缓存 ===")
hf_cache = check_huggingface_cache_in_old()
if hf_cache:
    if isinstance(hf_cache, str):
        print(f"找到HuggingFace缓存: {hf_cache}")
    else:
        print(f"找到配置文件: {len(hf_cache)} 个")
        for f in hf_cache[:5]:
            print(f"  {f}")

# 4. 检查Python缓存和临时文件
print("\n=== 4. 检查Python缓存和临时文件 ===")
python_cache = glob.glob(os.path.join(old_project, '**', '__pycache__'), recursive=True)
if python_cache:
    print(f"找到 {len(python_cache)} 个Python缓存目录")

# 5. 检查是否有requirements或配置文件
print("\n=== 5. 检查配置文件 ===")
config_files = glob.glob(os.path.join(old_project, '*.txt')) + \
               glob.glob(os.path.join(old_project, '*.yaml')) + \
               glob.glob(os.path.join(old_project, '*.yml')) + \
               glob.glob(os.path.join(old_project, '*.json'))

if config_files:
    print("找到配置文件:")
    for f in config_files[:10]:
        print(f"  {os.path.basename(f)}")

print("\n=== 总结 ===")
print("检查完成，请查看上述结果确定模型文件位置")