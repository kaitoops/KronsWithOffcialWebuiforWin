#!/usr/bin/env python3
"""
测试模型加载功能
"""

import requests
import json
import time

def test_model_loading():
    """测试模型加载API"""
    base_url = "http://127.0.0.1:7070"
    
    print("🧪 开始测试模型加载功能...")
    
    # 1. 获取可用模型列表
    print("\n1. 获取可用模型列表...")
    try:
        response = requests.get(f"{base_url}/api/available-models")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 模型可用性: {data['model_available']}")
            print(f"可用模型: {list(data['models'].keys())}")
        else:
            print(f"❌ 获取模型列表失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        return False
    
    # 2. 获取模型状态
    print("\n2. 获取模型状态...")
    try:
        response = requests.get(f"{base_url}/api/model-status")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 模型可用性: {data['available']}")
            print(f"模型已加载: {data['loaded']}")
            print(f"本地模型可用性: {data['local_models_available']}")
            if 'local_models_info' in data:
                print(f"本地模型信息: {data['local_models_info']}")
        else:
            print(f"❌ 获取模型状态失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 获取模型状态失败: {e}")
        return False
    
    # 3. 测试加载不同的本地模型
    models_to_test = ['kronos-mini', 'kronos-small', 'kronos-base']
    
    for model_key in models_to_test:
        print(f"\n3. 测试加载 {model_key}...")
        try:
            payload = {
                'model_key': model_key,
                'device': 'cpu',
                'use_local': True
            }
            response = requests.post(
                f"{base_url}/api/load-model",
                json=payload,
                timeout=60  # 模型加载可能需要一些时间
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    print(f"✅ {model_key} 加载成功!")
                    print(f"   消息: {data['message']}")
                    print(f"   模型信息: {data['model_info']}")
                else:
                    print(f"❌ {model_key} 加载失败: {data}")
            else:
                print(f"❌ {model_key} 加载失败: {response.status_code} - {response.text}")
                
            # 等待一下再测试下一个模型
            time.sleep(2)
            
        except Exception as e:
            print(f"❌ 测试 {model_key} 时出错: {e}")
    
    print("\n✅ 模型加载测试完成!")
    return True

if __name__ == "__main__":
    test_model_loading()