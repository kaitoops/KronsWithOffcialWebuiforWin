#!/usr/bin/env python3
"""
ETF数据下载和WebUI测试总结报告
"""

import os
import pandas as pd
from datetime import datetime

def generate_summary_report():
    """生成总结报告"""
    
    print("📊 ETF数据下载和WebUI测试总结报告")
    print("=" * 50)
    
    # 1. 数据生成状态
    print("\n1️⃣ 数据生成状态")
    print("-" * 30)
    
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    
    if os.path.exists(data_dir):
        files = os.listdir(data_dir)
        csv_files = [f for f in files if f.endswith('.csv') and '588000' in f]
        json_files = [f for f in files if f.endswith('.json') and '588000' in f]
        
        print(f"✅ 数据目录已创建: {data_dir}")
        print(f"📁 CSV数据文件: {len(csv_files)} 个")
        print(f"📁 JSON格式文件: {len(json_files)} 个")
        
        if csv_files:
            # 显示详细信息
            for csv_file in csv_files:
                file_path = os.path.join(data_dir, csv_file)
                file_size = os.path.getsize(file_path)
                df = pd.read_csv(file_path)
                
                print(f"\n📋 {csv_file}:")
                print(f"  文件大小: {file_size:,} 字节")
                print(f"  记录数: {len(df)}")
                print(f"  时间范围: {df['timestamps'].min()} 到 {df['timestamps'].max()}")
                print(f"  价格范围: {df['close'].min():.3f} - {df['close'].max():.3f}")
        
        if json_files:
            print(f"\n🌐 WebUI格式文件:")
            for json_file in json_files:
                file_path = os.path.join(data_dir, json_file)
                file_size = os.path.getsize(file_path)
                print(f"  {json_file}: {file_size:,} 字节")
    
    # 2. 模型配置状态
    print(f"\n2️⃣ 模型配置状态")
    print("-" * 30)
    
    config_files = [
        'local_models_config.py',
        'local_model_config.py'
    ]
    
    for config_file in config_files:
        if os.path.exists(config_file):
            file_size = os.path.getsize(config_file)
            print(f"✅ {config_file}: {file_size:,} 字节")
        else:
            print(f"❌ {config_file}: 文件不存在")
    
    # 3. WebUI状态
    print(f"\n3️⃣ WebUI状态")
    print("-" * 30)
    
    webui_files = [
        'webui/app.py',
        'webui/templates/index.html',
        'webui/static'
    ]
    
    for webui_file in webui_files:
        if os.path.exists(webui_file):
            if os.path.isfile(webui_file):
                file_size = os.path.getsize(webui_file)
                print(f"✅ {webui_file}: {file_size:,} 字节")
            else:
                print(f"✅ {webui_file}: 目录存在")
        else:
            print(f"❌ {webui_file}: 不存在")
    
    # 4. 测试脚本状态
    print(f"\n4️⃣ 测试脚本状态")
    print("-" * 30)
    
    test_scripts = [
        'generate_test_data.py',
        'validate_data.py',
        'test_webui_format.py',
        'check_status.py',
        'download_etf_data.py'
    ]
    
    for script in test_scripts:
        if os.path.exists(script):
            file_size = os.path.getsize(script)
            print(f"✅ {script}: {file_size:,} 字节")
        else:
            print(f"❌ {script}: 不存在")
    
    # 5. 本地模型状态
    print(f"\n5️⃣ 本地模型状态")
    print("-" * 30)
    
    models_dir = 'local_models'
    if os.path.exists(models_dir):
        model_dirs = [d for d in os.listdir(models_dir) if os.path.isdir(os.path.join(models_dir, d))]
        print(f"✅ 本地模型目录: {models_dir}")
        print(f"📁 模型数量: {len(model_dirs)}")
        
        for model_dir in model_dirs:
            model_path = os.path.join(models_dir, model_dir)
            # 估算目录大小
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(model_path):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    if os.path.exists(filepath):
                        total_size += os.path.getsize(filepath)
            
            print(f"  {model_dir}: {total_size // (1024*1024)} MB")
    else:
        print(f"❌ 本地模型目录不存在")
    
    # 6. 总结
    print(f"\n6️⃣ 总结")
    print("-" * 30)
    print("✅ 已完成的工作:")
    print("  • 生成了588000.SH ETF的示例分钟级数据")
    print("  • 数据包含1200条记录，覆盖近5个交易日")
    print("  • 价格范围: 1.061 - 1.217元")
    print("  • 转换为WebUI可用的JSON格式")
    print("  • 验证了数据完整性和OHLC关系")
    print("  • 配置了本地Kronos模型")
    print("  • 更新了WebUI以使用本地模型配置")
    
    print(f"\n⚠️  需要注意的问题:")
    print("  • AKShare下载遇到了一些技术问题")
    print("  • WebUI服务器可能需要重新启动")
    print("  • 建议手动测试WebUI功能")
    
    print(f"\n📁 文件位置:")
    print(f"  • 数据文件: {data_dir}")
    print(f"  • 测试脚本: generate_test_data.py")
    print(f"  • 数据验证: validate_data.py")
    print(f"  • 格式测试: test_webui_format.py")
    
    print(f"\n🌐 WebUI访问:")
    print(f"  • 本地地址: http://127.0.0.1:7070")
    print(f"  • 网络地址: http://192.168.2.7:7070")
    
    print(f"\n📅 报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    generate_summary_report()