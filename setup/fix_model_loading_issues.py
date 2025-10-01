#!/usr/bin/env python3
"""
Kronos WebUI 模型加载问题修复脚本
自动修复track_model_loading参数错误和其他常见问题
"""

import os
import re
import sys
from pathlib import Path

def fix_track_model_loading_calls():
    """修复track_model_loading函数的参数调用错误"""
    print("🔧 修复track_model_loading参数调用错误...")
    
    app_file = Path("webui/app_with_tracker.py")
    if not app_file.exists():
        print(f"❌ 文件不存在: {app_file}")
        return False
    
    # 读取文件内容
    with open(app_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找并修复错误的调用模式
    # 原来的错误模式: track_model_loading("type", model_key, message=...)
    # 正确模式: track_model_loading("type", model_key=model_key, message=...)
    
    # 使用正则表达式查找并修复
    pattern = r'track_model_loading\(\s*"(\w+)"\s*,\s*(\w+)\s*,\s*message='
    replacement = r'track_model_loading("\1", model_key=\2, message='
    
    fixed_content = re.sub(pattern, replacement, content)
    
    # 检查是否有变化
    if fixed_content != content:
        # 备份原文件
        backup_file = app_file.with_suffix('.py.backup')
        with open(backup_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # 写入修复后的内容
        with open(app_file, 'w', encoding='utf-8') as f:
            f.write(fixed_content)
        
        print(f"✅ 已修复 {fixed_content.count('model_key=') - content.count('model_key=')} 处参数调用错误")
        print(f"📁 原文件已备份到: {backup_file}")
        return True
    else:
        print("✅ 未发现需要修复的参数调用错误")
        return True

def create_models_directory():
    """创建models目录结构"""
    print("\n📁 创建模型目录结构...")
    
    models_dir = Path("models")
    if not models_dir.exists():
        models_dir.mkdir(parents=True, exist_ok=True)
        print(f"✅ 已创建模型目录: {models_dir.absolute()}")
    else:
        print(f"✅ 模型目录已存在: {models_dir.absolute()}")
    
    # 创建示例配置文件
    config_file = models_dir / "README.md"
    if not config_file.exists():
        config_content = """# Kronos 模型目录

此目录用于存放本地Kronos模型文件。

## 支持的模型格式
- PyTorch模型文件 (.bin, .pth)
- SafeTensors文件 (.safetensors)
- HuggingFace模型目录

## 目录结构建议
```
models/
├── kronos-base/          # Kronos基础模型
│   ├── model.safetensors
│   └── tokenizer.json
├── kronos-large/         # Kronos大模型
│   ├── model.safetensors
│   └── tokenizer.json
└── custom-model/         # 自定义模型
    ├── model.bin
    └── tokenizer.json
```

## 使用说明
1. 将模型文件放入对应子目录
2. 在WebUI中选择"使用本地模型"选项
3. 系统会自动检测并加载本地模型
"""
        
        with open(config_file, 'w', encoding='utf-8') as f:
            f.write(config_content)
        print(f"✅ 已创建说明文件: {config_file}")
    
    return True

def verify_fixes():
    """验证修复结果"""
    print("\n🔍 验证修复结果...")
    
    # 检查修复后的文件
    app_file = Path("webui/app_with_tracker.py")
    if app_file.exists():
        with open(app_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否还有错误的调用模式
        wrong_patterns = [
            r'track_model_loading\(\s*"\w+"\s*,\s*\w+\s*,\s*message=',  # 三个位置参数
            r'track_model_loading\(\s*\w+\s*,\s*\w+\s*,\s*message='     # 没有引号的类型
        ]
        
        errors_found = False
        for pattern in wrong_patterns:
            matches = re.findall(pattern, content)
            if matches:
                print(f"❌ 发现未修复的错误调用模式: {matches[:3]}...")
                errors_found = True
        
        if not errors_found:
            print("✅ track_model_loading调用已正确修复")
        
        # 检查正确的调用模式数量
        correct_calls = content.count('model_key=')
        print(f"✅ 正确的参数调用数量: {correct_calls}")
    
    # 检查模型目录
    models_dir = Path("models")
    if models_dir.exists():
        print(f"✅ 模型目录存在: {models_dir.absolute()}")
    else:
        print("❌ 模型目录不存在")
    
    return True

def create_test_script():
    """创建测试脚本验证修复效果"""
    print("\n🧪 创建测试脚本...")
    
    test_script = '''#!/usr/bin/env python3
"""测试修复后的模型加载追踪功能"""

import sys
import os

# 添加webui目录到路径
sys.path.insert(0, 'webui')

def test_tracker_import():
    """测试追踪器导入"""
    try:
        from model_loading_tracker import track_model_loading, ModelLoadingTracker
        print("✅ 追踪器导入成功")
        
        # 测试函数调用
        try:
            track_model_loading("info", model_key="test-model", message="测试消息")
            print("✅ track_model_loading调用成功")
        except Exception as e:
            print(f"❌ track_model_loading调用失败: {e}")
            return False
            
        return True
        
    except ImportError as e:
        print(f"❌ 追踪器导入失败: {e}")
        return False

def test_app_import():
    """测试应用导入"""
    try:
        # 检查修复后的app_with_tracker是否可以导入
        import app_with_tracker
        print("✅ app_with_tracker导入成功")
        return True
        
    except Exception as e:
        print(f"❌ app_with_tracker导入失败: {e}")
        return False

if __name__ == "__main__":
    print("🧪 运行修复验证测试...")
    
    success = True
    success &= test_tracker_import()
    success &= test_app_import()
    
    if success:
        print("\\n🎉 所有测试通过！修复成功。")
    else:
        print("\\n⚠️  部分测试失败，请检查修复。")
'''
    
    test_file = Path("test_fixes.py")
    with open(test_file, 'w', encoding='utf-8') as f:
        f.write(test_script)
    
    print(f"✅ 测试脚本已创建: {test_file}")
    print("💡 运行命令: python test_fixes.py")
    
    return True

def main():
    """主函数"""
    print("="*60)
    print("🔧 KRONOS WEBUI 模型加载问题修复工具")
    print("="*60)
    
    # 检查当前目录
    current_dir = Path.cwd()
    print(f"工作目录: {current_dir}")
    
    if not Path("webui").exists():
        print("❌ 错误: 请在KronosWithOfficalWebui项目根目录运行此脚本")
        return False
    
    # 执行修复步骤
    fixes = [
        ("修复参数调用错误", fix_track_model_loading_calls),
        ("创建模型目录", create_models_directory),
        ("验证修复结果", verify_fixes),
        ("创建测试脚本", create_test_script)
    ]
    
    success = True
    for step_name, step_func in fixes:
        print(f"\n📋 执行: {step_name}")
        try:
            success &= step_func()
        except Exception as e:
            print(f"❌ {step_name}失败: {e}")
            success = False
    
    # 总结
    print("\n" + "="*60)
    if success:
        print("🎉 修复完成！")
        print("\n💡 下一步操作:")
        print("1. 运行测试脚本: python test_fixes.py")
        print("2. 启动WebUI: python webui/app_with_tracker.py")
        print("3. 检查模型加载追踪功能是否正常工作")
    else:
        print("⚠️  修复过程中遇到问题，请检查错误信息")
    
    return success

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n修复已取消")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 修复过程中发生错误: {e}")
        sys.exit(1)