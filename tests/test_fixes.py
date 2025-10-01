#!/usr/bin/env python3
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
        print("\n🎉 所有测试通过！修复成功。")
    else:
        print("\n⚠️  部分测试失败，请检查修复。")
