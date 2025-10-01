#!/usr/bin/env python3
"""
整合版Kronos Web UI启动脚本
融合了原始WebUI的模型预测功能和AKShare集成版的R数据分析功能
"""

import os
import sys
import subprocess
import time

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_root)

def check_dependencies():
    """检查必要的依赖"""
    print("检查依赖环境...")
    
    # 检查Flask
    try:
        import flask
        print(f"✅ Flask已安装: {flask.__version__}")
    except ImportError:
        print("❌ Flask未安装，请运行: pip install flask")
        return False
    
    # 检查pandas
    try:
        import pandas
        print(f"✅ pandas已安装: {pandas.__version__}")
    except ImportError:
        print("❌ pandas未安装，请运行: pip install pandas")
        return False
    
    # 检查plotly
    try:
        import plotly
        print(f"✅ plotly已安装: {plotly.__version__}")
    except ImportError:
        print("❌ plotly未安装，请运行: pip install plotly")
        return False
    
    # 检查Kronos模型（可选）
    try:
        from model.kronos import Kronos
        from model.module import KronosPredictor, KronosTokenizer
        print("✅ Kronos模型库可用")
    except ImportError:
        print("⚠️ Kronos模型库不可用，将使用模拟数据进行演示")
    
    # 检查AKShare环境
    try:
        import subprocess
        result = subprocess.run([
            r"C:\Program Files\Python310\python.exe", 
            "-c", 
            "import akshare as ak; print(f'AKShare版本: {ak.__version__}')"
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print(f"✅ AKShare环境正常: {result.stdout.strip()}")
        else:
            print("⚠️ AKShare环境检查失败，数据获取功能可能受限")
    except Exception as e:
        print(f"⚠️ AKShare环境检查异常: {e}")
    
    # 检查R环境
    try:
        result = subprocess.run([
            r"C:\Program Files\R\R-4.5.1\bin\Rscript.exe", 
            "--version"
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("✅ R环境正常")
        else:
            print("⚠️ R环境检查失败，R分析功能可能受限")
    except Exception as e:
        print(f"⚠️ R环境检查异常: {e}")
    
    return True

def create_required_directories():
    """创建必要的目录结构"""
    print("创建必要的目录结构...")
    
    directories = [
        'data',
        'prediction_results',
        'static',
        'templates'
    ]
    
    for dir_name in directories:
        dir_path = os.path.join(project_root, dir_name)
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
            print(f"✅ 创建目录: {dir_name}")
        else:
            print(f"✅ 目录已存在: {dir_name}")

def copy_template_files():
    """复制模板文件到正确位置"""
    print("检查模板文件...")
    
    # 检查整合版模板文件是否存在
    template_path = os.path.join(project_root, 'webui', 'templates', 'index_integrated.html')
    if os.path.exists(template_path):
        print("✅ 整合版模板文件已存在")
    else:
        print("❌ 整合版模板文件不存在，请检查文件路径")
        return False
    
    return True

def start_webui():
    """启动WebUI应用"""
    print("\n启动整合版Kronos Web UI...")
    
    # 导入并启动应用
    try:
        from integrated_webui import app
        
        print("=" * 60)
        print("整合版Kronos Web UI启动成功!")
        print("功能特性:")
        print("  ✅ 模型预测功能 - Kronos模型加载和预测")
        print("  ✅ AKShare数据获取 - 实时股票和ETF数据")
        print("  ✅ R数据分析 - 高级统计分析和可视化")
        print("  ✅ 数据文件管理 - 本地数据文件管理")
        print("=" * 60)
        print("访问地址: http://localhost:5000")
        print("按 Ctrl+C 停止服务")
        print("=" * 60)
        
        # 启动Flask应用
        app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)
        
    except Exception as e:
        print(f"❌ 启动WebUI失败: {e}")
        print("请检查错误信息并确保所有依赖已正确安装")
        return False
    
    return True

def main():
    """主函数"""
    print("=" * 60)
    print("整合版Kronos Web UI启动器")
    print("融合模型预测 + AKShare数据 + R分析功能")
    print("=" * 60)
    
    # 检查依赖
    if not check_dependencies():
        print("\n❌ 依赖检查失败，请先安装必要的依赖包")
        print("建议运行: pip install -r requirements.txt")
        return
    
    # 创建目录结构
    create_required_directories()
    
    # 检查模板文件
    if not copy_template_files():
        print("\n❌ 模板文件检查失败")
        return
    
    # 启动WebUI
    print("\n" + "=" * 60)
    print("准备启动整合版WebUI...")
    time.sleep(2)
    
    start_webui()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n服务已停止")
    except Exception as e:
        print(f"\n❌ 启动过程中发生错误: {e}")
        print("请检查错误信息并确保环境配置正确")