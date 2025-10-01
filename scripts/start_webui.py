#!/usr/bin/env python3
"""
Kronos WebUI 启动脚本
自动检测本地模型并启动WEBUI服务
"""

import os
import sys
import subprocess
from pathlib import Path

def check_local_models():
    """检测本地模型"""
    print("🔍 正在检测本地模型...")
    
    # 导入本地模型配置
    try:
        from local_model_config import LOCAL_MODEL_CACHE
        if LOCAL_MODEL_CACHE:
            print(f"✅ 检测到 {len(LOCAL_MODEL_CACHE)} 个本地模型:")
            for model_id, info in LOCAL_MODEL_CACHE.items():
                model_name = model_id.split('/')[-1]
                print(f"   📦 {model_name}: {info['model_path']}")
            return True
        else:
            print("⚠️ 未检测到本地模型，将使用在线模型")
            return False
    except ImportError:
        print("⚠️ 本地模型配置文件未找到，将使用在线模型")
        return False

def install_requirements():
    """安装依赖"""
    print("📦 正在安装依赖...")
    
    # 安装主项目依赖
    main_req = Path(__file__).parent / "requirements.txt"
    if main_req.exists():
        print(f"安装主项目依赖: {main_req}")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(main_req)], check=True)
    
    # 安装webui依赖
    webui_req = Path(__file__).parent / "webui" / "requirements.txt"
    if webui_req.exists():
        print(f"安装WebUI依赖: {webui_req}")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(webui_req)], check=True)

def main():
    """主函数"""
    print("🚀 Kronos WebUI 启动器")
    print("=" * 50)
    
    # 检测本地模型
    has_local_models = check_local_models()
    
    # 安装依赖
    try:
        install_requirements()
    except subprocess.CalledProcessError as e:
        print(f"❌ 依赖安装失败: {e}")
        print("请手动安装依赖: pip install -r requirements.txt")
        print("和: pip install -r webui/requirements.txt")
    
    # 启动WEBUI
    print("\n🌐 正在启动WebUI服务...")
    webui_path = Path(__file__).parent / "webui" / "app.py"
    
    if webui_path.exists():
        print(f"启动WebUI: {webui_path}")
        print("服务将在 http://localhost:7070 启动")
        print("按 Ctrl+C 停止服务")
        
        try:
            # 设置环境变量
            env = os.environ.copy()
            if has_local_models:
                env['USE_LOCAL_MODELS'] = 'true'
            
            # 启动服务
            subprocess.run([sys.executable, str(webui_path)], env=env)
        except KeyboardInterrupt:
            print("\n👋 服务已停止")
        except Exception as e:
            print(f"❌ 启动失败: {e}")
    else:
        print(f"❌ WebUI文件未找到: {webui_path}")

if __name__ == "__main__":
    main()