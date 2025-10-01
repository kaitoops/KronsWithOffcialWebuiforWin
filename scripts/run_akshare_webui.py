#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kronos Financial Prediction Web UI - AKShare R集成版启动脚本
"""

import os
import sys
import subprocess
import time

def check_environment():
    """检查运行环境"""
    print("🔍 检查运行环境...")
    
    # 检查Python环境
    python_path = r"C:\Program Files\Python310\python.exe"
    if not os.path.exists(python_path):
        print("❌ Python 3.10未找到，请确保已安装Python 3.10")
        return False
    
    # 检查R环境
    r_path = r"C:\Program Files\R\R-4.5.1\bin\Rscript.exe"
    if not os.path.exists(r_path):
        print("❌ R 4.5.1未找到，请确保已安装R 4.5.1")
        return False
    
    # 检查AKShare
    try:
        result = subprocess.run([python_path, "-c", "import akshare; print(f'AKShare版本: {akshare.__version__}')"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {result.stdout.strip()}")
        else:
            print("❌ AKShare未安装或导入失败")
            return False
    except Exception as e:
        print(f"❌ AKShare检查失败: {e}")
        return False
    
    # 检查reticulate包
    try:
        result = subprocess.run([r_path, "-e", "library(reticulate); print('reticulate包已安装')"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ reticulate包已安装")
        else:
            print("❌ reticulate包未安装")
            return False
    except Exception as e:
        print(f"❌ R包检查失败: {e}")
        return False
    
    print("✅ 环境检查完成")
    return True

def start_webui():
    """启动WebUI"""
    print("\n🚀 启动Kronos WebUI...")
    
    # 切换到webui目录
    webui_dir = os.path.join(os.path.dirname(__file__), 'webui')
    if not os.path.exists(webui_dir):
        print(f"❌ WebUI目录不存在: {webui_dir}")
        return False
    
    os.chdir(webui_dir)
    
    # 启动Flask应用
    try:
        # 设置环境变量
        env = os.environ.copy()
        env['PATH'] = f"C:\\Program Files\\R\\R-4.5.1\\bin;{env.get('PATH', '')}"
        
        # 启动应用
        process = subprocess.Popen([
            sys.executable, 'app_with_akshare_r.py'
        ], env=env)
        
        print("✅ WebUI启动成功")
        print("🌐 访问地址: http://localhost:5000")
        print("\n按Ctrl+C停止服务器")
        
        # 等待进程结束
        try:
            process.wait()
        except KeyboardInterrupt:
            print("\n🛑 停止服务器...")
            process.terminate()
            process.wait()
            print("✅ 服务器已停止")
        
        return True
        
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        return False

def main():
    """主函数"""
    print("=" * 70)
    print("📊 Kronos Financial Prediction Web UI - AKShare R集成版")
    print("=" * 70)
    
    # 检查环境
    if not check_environment():
        print("\n❌ 环境检查失败，请确保以下组件已正确安装:")
        print("   - Python 3.10.11")
        print("   - R 4.5.1")
        print("   - AKShare 1.17.57")
        print("   - reticulate R包")
        print("\n💡 安装提示:")
        print("   1. 安装Python: https://www.python.org/downloads/")
        print("   2. 安装R: https://cran.r-project.org/bin/windows/base/")
        print("   3. 安装AKShare: pip install akshare")
        print("   4. 安装reticulate: Rscript -e \"install.packages('reticulate')\"")
        return
    
    # 启动WebUI
    start_webui()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 用户中断程序")
    except Exception as e:
        print(f"\n💥 程序异常: {e}")
    
    print("\n✨ 感谢使用Kronos Financial Prediction Web UI!")