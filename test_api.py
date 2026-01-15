"""
简单的API测试脚本
用于验证Flask应用是否正常工作
"""
import requests
import json

BASE_URL = "http://localhost:5000"

def test_health():
    """测试健康检查"""
    print("=" * 50)
    print("测试健康检查...")
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_single_chat():
    """测试单次API调用"""
    print("\n" + "=" * 50)
    print("测试单次API调用...")
    try:
        data = {
            "prompt": "你好，请简单介绍一下你自己",
            "temperature": 0.7,
            "max_tokens": 100
        }
        response = requests.post(f"{BASE_URL}/api/chat/single", json=data)
        print(f"状态码: {response.status_code}")
        result = response.json()
        if result.get("status") == "success":
            print(f"✅ 成功！回答: {result.get('answer', '')[:100]}...")
            return True
        else:
            print(f"❌ 失败: {result.get('error', '未知错误')}")
            return False
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_context_chat():
    """测试上下文对话"""
    print("\n" + "=" * 50)
    print("测试上下文对话...")
    try:
        # 第一轮对话
        data1 = {
            "message": "我的名字是张三",
            "temperature": 0.7
        }
        response1 = requests.post(f"{BASE_URL}/api/chat/context", json=data1)
        result1 = response1.json()
        
        if result1.get("status") != "success":
            print(f"❌ 第一轮对话失败: {result1.get('error', '未知错误')}")
            return False
        
        session_id = result1.get("session_id")
        print(f"✅ 第一轮对话成功，会话ID: {session_id}")
        
        # 第二轮对话（测试上下文）
        data2 = {
            "session_id": session_id,
            "message": "我刚才说我叫什么名字？",
            "temperature": 0.7
        }
        response2 = requests.post(f"{BASE_URL}/api/chat/context", json=data2)
        result2 = response2.json()
        
        if result2.get("status") == "success":
            print(f"✅ 第二轮对话成功！回答: {result2.get('answer', '')[:100]}...")
            return True
        else:
            print(f"❌ 第二轮对话失败: {result2.get('error', '未知错误')}")
            return False
            
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_batch_chat():
    """测试批量调用"""
    print("\n" + "=" * 50)
    print("测试批量API调用...")
    try:
        data = {
            "prompts": [
                "什么是人工智能？",
                "什么是机器学习？"
            ],
            "temperature": 0.7,
            "max_tokens": 50
        }
        response = requests.post(f"{BASE_URL}/api/chat/batch", json=data)
        result = response.json()
        
        if result.get("status") == "success":
            print(f"✅ 批量调用成功！")
            print(f"   总数: {result.get('total')}, 成功: {result.get('success')}, 失败: {result.get('failed')}")
            return True
        else:
            print(f"❌ 批量调用失败: {result.get('error', '未知错误')}")
            return False
    except Exception as e:
        print(f"错误: {e}")
        return False

if __name__ == "__main__":
    print("🚀 开始测试Flask API...")
    print("⚠️  请确保Flask应用已启动 (python run.py)")
    print()
    
    results = []
    results.append(("健康检查", test_health()))
    results.append(("单次调用", test_single_chat()))
    results.append(("上下文对话", test_context_chat()))
    results.append(("批量调用", test_batch_chat()))
    
    print("\n" + "=" * 50)
    print("📊 测试结果汇总:")
    print("=" * 50)
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name}: {status}")
    
    all_passed = all(result for _, result in results)
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 所有测试通过！")
    else:
        print("⚠️  部分测试失败，请检查Flask应用和API配置")
