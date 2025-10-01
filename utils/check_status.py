#!/usr/bin/env python3
"""
简单的WebUI状态检查
"""

import requests
import json

def check_webui_status():
    """检查WebUI状态"""
    base_url = "http://127.0.0.1:7070"
    
    print("🔍 检查WebUI状态...")
    
    try:
        # 检查主页
        response = requests.get(base_url, timeout=10)
        if response.status_code == 200:
            print("✅ WebUI主页可访问")
        else:
            print(f"❌ WebUI主页访问失败: {response.status_code}")
            return False
            
        # 检查模型状态
        response = requests.get(f"{base_url}/api/model-status", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 模型可用性: {data['available']}")
            print(f"✅ 模型已加载: {data['loaded']}")
            print(f"✅ 本地模型可用: {data['local_models_available']}")
            
            if data['loaded'] and 'current_model' in data:
                print(f"✅ 当前模型: {data['current_model']['name']}")
                print(f"✅ 设备: {data['current_model']['device']}")
            
            if 'local_models_info' in data:
                print(f"📊 本地模型信息: {data['local_models_info']}")
                
            return True
        else:
            print(f"❌ 模型状态检查失败: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到WebUI服务器，请确保服务器正在运行")
        return False
    except Exception as e:
        print(f"❌ 检查过程中出错: {e}")
        return False

if __name__ == "__main__":
    success = check_webui_status()
    if success:
        print("\n🎉 WebUI运行正常！可以访问 http://127.0.0.1:7070 使用系统")
    else:
        print("\n⚠️ WebUI可能存在问题，请检查日志")