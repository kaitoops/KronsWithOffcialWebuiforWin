#!/usr/bin/env python3
"""
Kronos WebUI 诊断工具
用于诊断和解决"Model library not available"等常见问题
"""

import os
import json
import datetime
import psutil
import platform
from pathlib import Path

def check_model_availability():
    """检查模型库可用性"""
    print("🔍 检查模型库可用性...")
    
    # 检查Kronos库是否可导入
    try:
        import kronos
        print("✅ Kronos库已正确安装")
        
        # 检查是否有可用的模型
        try:
            from kronos import Kronos, KronosTokenizer
            print("✅ Kronos模型类可导入")
        except ImportError as e:
            print(f"❌ Kronos模型类导入失败: {e}")
            return False
            
    except ImportError as e:
        print(f"❌ Kronos库导入失败: {e}")
        print("💡 建议: pip install kronos")
        return False
    
    return True

def check_local_models():
    """检查本地模型文件"""
    print("\n🔍 检查本地模型文件...")
    
    models_dir = Path("models")
    if models_dir.exists():
        print(f"✅ 模型目录存在: {models_dir.absolute()}")
        
        # 检查目录内容
        model_files = list(models_dir.rglob("*.bin")) + list(models_dir.rglob("*.safetensors"))
        if model_files:
            print(f"✅ 找到 {len(model_files)} 个模型文件")
            for file in model_files[:5]:  # 显示前5个文件
                print(f"   - {file.name}")
            if len(model_files) > 5:
                print(f"   ... 还有 {len(model_files) - 5} 个文件")
        else:
            print("⚠️  模型目录为空，没有找到模型文件")
            print("💡 建议: 下载模型文件到 models/ 目录")
    else:
        print("⚠️  模型目录不存在: models/")
        print("💡 建议: 创建 models/ 目录并下载模型文件")
    
    return models_dir.exists() and len(model_files) > 0

def check_system_resources():
    """检查系统资源"""
    print("\n🔍 检查系统资源...")
    
    # 内存检查
    memory = psutil.virtual_memory()
    memory_available_gb = memory.available / (1024**3)
    
    print(f"💾 可用内存: {memory_available_gb:.1f}GB")
    if memory_available_gb < 2:
        print("⚠️  可用内存较低，可能影响模型加载")
    else:
        print("✅ 内存充足")
    
    # 磁盘空间检查
    disk = psutil.disk_usage('/')
    disk_free_gb = disk.free / (1024**3)
    
    print(f"💽 可用磁盘空间: {disk_free_gb:.1f}GB")
    if disk_free_gb < 10:
        print("⚠️  磁盘空间不足，可能影响模型下载")
    else:
        print("✅ 磁盘空间充足")
    
    # CPU检查
    cpu_count = psutil.cpu_count()
    print(f"⚡ CPU核心数: {cpu_count}")
    
    return memory_available_gb >= 2 and disk_free_gb >= 10

def check_webui_config():
    """检查WebUI配置"""
    print("\n🔍 检查WebUI配置...")
    
    # 检查配置文件
    config_files = [
        "webui/app.py",
        "webui/app_with_tracker.py", 
        "webui/app_simple.py"
    ]
    
    for config_file in config_files:
        if Path(config_file).exists():
            print(f"✅ 配置文件存在: {config_file}")
        else:
            print(f"⚠️  配置文件不存在: {config_file}")
    
    # 检查追踪器配置
    tracker_file = "model_loading_tracker.py"
    if Path(tracker_file).exists():
        print(f"✅ 模型加载追踪器存在: {tracker_file}")
        
        # 检查追踪器是否可导入
        try:
            from model_loading_tracker import ModelLoadingTracker
            print("✅ 模型加载追踪器可导入")
        except ImportError as e:
            print(f"❌ 模型加载追踪器导入失败: {e}")
    else:
        print(f"⚠️  模型加载追踪器不存在: {tracker_file}")
    
    return True

def analyze_error_logs():
    """分析错误日志"""
    print("\n🔍 分析错误日志...")
    
    error_logs_dir = Path("error_logs")
    model_logs_dir = Path("model_loading_logs")
    
    if error_logs_dir.exists():
        error_files = list(error_logs_dir.glob("*.json")) + list(error_logs_dir.glob("*.txt"))
        print(f"📊 找到 {len(error_files)} 个错误日志文件")
        
        for file in error_files:
            print(f"   - {file.name}")
            
            # 读取并分析JSON错误报告
            if file.suffix == '.json':
                try:
                    with open(file, 'r', encoding='utf-8') as f:
                        error_data = json.load(f)
                    
                    if 'error_type' in error_data:
                        print(f"     错误类型: {error_data['error_type']}")
                    if 'error_message' in error_data:
                        print(f"     错误信息: {error_data['error_message'][:100]}...")
                        
                except Exception as e:
                    print(f"     无法读取错误文件: {e}")
    else:
        print("⚠️  错误日志目录不存在")
    
    if model_logs_dir.exists():
        model_logs = list(model_logs_dir.glob("*.jsonl")) + list(model_logs_dir.glob("error_report_*.json"))
        print(f"📊 找到 {len(model_logs)} 个模型加载日志文件")
        
        # 分析最近的错误报告
        error_reports = list(model_logs_dir.glob("error_report_*.json"))
        if error_reports:
            error_reports.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            latest_error = error_reports[0]
            
            print(f"\n📋 最新错误报告: {latest_error.name}")
            try:
                with open(latest_error, 'r', encoding='utf-8') as f:
                    error_data = json.load(f)
                
                if 'error_type' in error_data:
                    print(f"   错误类型: {error_data['error_type']}")
                if 'error_message' in error_data:
                    print(f"   错误信息: {error_data['error_message']}")
                if 'troubleshooting_suggestions' in error_data:
                    print("   建议解决方案:")
                    for suggestion in error_data['troubleshooting_suggestions'][:3]:
                        print(f"     - {suggestion}")
                        
            except Exception as e:
                print(f"   无法读取错误报告: {e}")
    else:
        print("⚠️  模型加载日志目录不存在")
    
    return True

def generate_diagnostic_report():
    """生成诊断报告"""
    print("\n" + "="*60)
    print("📋 KRONOS WEBUI 诊断报告")
    print("="*60)
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"诊断时间: {timestamp}")
    print(f"系统平台: {platform.platform()}")
    print(f"Python版本: {platform.python_version()}")
    
    # 执行各项检查
    checks = [
        ("模型库可用性", check_model_availability),
        ("本地模型文件", check_local_models), 
        ("系统资源", check_system_resources),
        ("WebUI配置", check_webui_config),
        ("错误日志分析", analyze_error_logs)
    ]
    
    results = {}
    for check_name, check_func in checks:
        try:
            results[check_name] = check_func()
        except Exception as e:
            print(f"❌ {check_name}检查失败: {e}")
            results[check_name] = False
    
    # 生成总结
    print("\n" + "="*60)
    print("📊 诊断总结")
    print("="*60)
    
    passed_checks = sum(results.values())
    total_checks = len(results)
    
    print(f"✅ 通过检查: {passed_checks}/{total_checks}")
    
    if passed_checks == total_checks:
        print("🎉 所有检查通过！系统状态良好。")
    else:
        print("⚠️  存在一些问题需要解决。")
        print("\n💡 建议操作:")
        
        if not results["模型库可用性"]:
            print("  1. 安装Kronos库: pip install kronos")
        
        if not results["本地模型文件"]:
            print("  2. 下载模型文件到 models/ 目录")
        
        if not results["系统资源"]:
            print("  3. 释放系统资源（内存/磁盘空间）")
    
    # 保存诊断报告
    report_file = f"diagnostic_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    
    print(f"\n📄 诊断报告已保存到: {report_file}")
    
    return results

if __name__ == "__main__":
    try:
        generate_diagnostic_report()
    except KeyboardInterrupt:
        print("\n\n诊断已取消")
    except Exception as e:
        print(f"\n❌ 诊断过程中发生错误: {e}")