import requests
import json

# 测试验证API
def test_validation():
    base_url = "http://localhost:5000"
    
    # 测试ETF代码
    test_cases = ["510300", "159915", "510300.SH", "159915.SZ"]
    
    for symbol in test_cases:
        print(f"\n测试代码: {symbol}")
        try:
            response = requests.post(f"{base_url}/api/akshare/validate-symbol", 
                                   json={"symbol": symbol})
            print(f"状态码: {response.status_code}")
            print(f"响应内容: {response.text}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"验证结果: {data}")
        except Exception as e:
            print(f"请求失败: {e}")

if __name__ == "__main__":
    test_validation()