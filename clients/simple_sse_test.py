#!/usr/bin/env python3
"""
简单的SSE服务器测试
用于验证基础功能
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

def test_basic_functionality():
    """测试基础功能"""
    print("🧪 测试基础功能...")
    
    try:
        from core.flowchart import get_flowchart_manager
        from core.events import get_event_broadcaster
        
        flowchart_manager = get_flowchart_manager()
        broadcaster = get_event_broadcaster()
        
        # 测试创建流程图
        result = flowchart_manager.create_flowchart("test", template="basic_process")
        print(f"✅ 创建流程图: {result}")
        
        # 测试添加节点
        result = flowchart_manager.add_node("test", "new_node", "New Node")
        print(f"✅ 添加节点: {result}")
        
        # 测试SSE事件队列
        if broadcaster.has_events():
            events = []
            while broadcaster.has_events():
                event = broadcaster.get_next_event()
                if event:
                    events.append(event.event_type)
            print(f"✅ SSE事件队列工作正常，收到事件: {events}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_sse_server():
    """测试SSE服务器创建"""
    print("\n🔧 测试SSE服务器创建...")
    
    try:
        from servers.sse_server import create_sse_server
        
        sse_server = create_sse_server('localhost', 0)
        print("✅ SSE服务器实例创建成功")
        
        # 测试创建HTTP服务器
        http_server = sse_server.create_server()
        actual_port = http_server.server_port
        print(f"✅ HTTP服务器实例创建成功，分配端口: {actual_port}")
        
        http_server.server_close()
        print("✅ 服务器关闭成功")
        
        return True
        
    except Exception as e:
        print(f"❌ SSE服务器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main_test():
    """主测试函数"""
    print("🚀 Flow Chart Agent 简单测试")
    print("=" * 40)
    
    tests = [
        ("基础功能测试", test_basic_functionality),
        ("SSE服务器测试", test_sse_server),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} 异常: {e}")
            results.append((test_name, False))
    
    # 输出结果
    print("\n" + "=" * 40)
    print("📊 测试结果:")
    
    passed = 0
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"   {test_name}: {status}")
        if result:
            passed += 1
    
    total = len(results)
    print(f"\n🎯 总体结果: {passed}/{total} 测试通过")
    
    if passed == total:
        print("🎉 所有测试都通过了！可以尝试启动完整服务器")
        print("💡 运行: python start_sse_server.py")
    else:
        print("⚠️  部分测试失败，请检查代码")

if __name__ == "__main__":
    main_test()