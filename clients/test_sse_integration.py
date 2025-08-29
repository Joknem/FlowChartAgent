#!/usr/bin/env python3
"""
SSE集成测试脚本
测试Flow Chart Agent的SSE功能和实时数据传输
"""

import asyncio
import aiohttp
import json
import time
import sys
from pathlib import Path

# 添加项目根目录到路径以导入模块
sys.path.insert(0, str(Path(__file__).parent.parent))

class SSEIntegrationTest:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = None
        self.received_events = []
        
    async def setup(self):
        """初始化测试环境"""
        self.session = aiohttp.ClientSession()
        print("🔧 测试环境初始化完成")
        
    async def cleanup(self):
        """清理测试环境"""
        if self.session:
            await self.session.close()
        print("🧹 测试环境清理完成")
        
    async def wait_for_server(self, timeout: int = 30):
        """等待服务器启动"""
        print("⏳ 等待服务器启动...")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                async with self.session.get(f"{self.base_url}/api/flowcharts") as response:
                    if response.status == 200:
                        print("✅ 服务器已启动")
                        return True
            except:
                pass
            await asyncio.sleep(1)
        
        print("❌ 服务器启动超时")
        return False
        
    async def test_sse_connection(self):
        """测试SSE连接"""
        print("\n📡 测试SSE连接...")
        
        try:
            url = f"{self.base_url}/events"
            timeout = aiohttp.ClientTimeout(total=5)
            
            async with self.session.get(url, timeout=timeout) as response:
                if response.status != 200:
                    print(f"❌ SSE连接失败: HTTP {response.status}")
                    return False
                
                print("✅ SSE连接成功")
                
                # 读取几个初始事件
                event_count = 0
                async for line in response.content:
                    line = line.decode('utf-8').strip()
                    
                    if line.startswith('data: '):
                        try:
                            data = json.loads(line[6:])
                            self.received_events.append(data)
                            event_count += 1
                            print(f"   📨 接收事件: {data.get('type', 'unknown')}")
                            
                            if event_count >= 2:  # 接收连接事件和心跳事件
                                break
                        except json.JSONDecodeError:
                            pass
                
                return True
                
        except asyncio.TimeoutError:
            print("❌ SSE连接超时")
            return False
        except Exception as e:
            print(f"❌ SSE连接错误: {e}")
            return False
            
    async def test_api_endpoints(self):
        """测试REST API端点"""
        print("\n🔌 测试API端点...")
        
        # 测试获取流程图列表
        try:
            async with self.session.get(f"{self.base_url}/api/flowcharts") as response:
                if response.status == 200:
                    data = await response.json()
                    flowcharts = data.get('flowcharts', {})
                    print(f"   ✅ 获取流程图列表: {len(flowcharts)} 个流程图")
                else:
                    print(f"   ❌ 获取流程图列表失败: HTTP {response.status}")
                    return False
        except Exception as e:
            print(f"   ❌ API请求错误: {e}")
            return False
            
        return True
        
    async def test_event_broadcasting(self):
        """测试事件广播功能"""
        print("\n📢 测试事件广播...")
        
        # 导入模块来直接操作流程图
        try:
            from core.flowchart import get_flowchart_manager
            flowchart_manager = get_flowchart_manager()
            
            # 清空现有事件
            self.received_events.clear()
            
            # 启动SSE监听器
            sse_task = asyncio.create_task(self.listen_sse_events(duration=10))
            
            # 等待一点时间确保SSE连接建立
            await asyncio.sleep(2)
            
            # 执行一系列操作来触发事件
            print("   🔨 创建测试流程图...")
            flowchart_manager.create_flowchart("test_sse", template="basic_process")
            
            await asyncio.sleep(1)
            
            print("   ➕ 添加节点...")
            flowchart_manager.add_node("test_sse", "new_node", "New Node", "diamond", "filled", "yellow")
            
            await asyncio.sleep(1)
            
            print("   🔗 添加连接...")
            flowchart_manager.add_edge("test_sse", "process", "new_node", "test connection")
            
            await asyncio.sleep(1)
            
            print("   ❌ 删除节点...")
            flowchart_manager.remove_node("test_sse", "new_node")
            
            # 等待SSE事件
            await sse_task
            
            # 检查收到的事件
            event_types = [event.get('type') for event in self.received_events]
            expected_events = ['flowchart_created', 'node_added', 'edge_added', 'node_removed']
            
            print(f"   📨 收到事件类型: {event_types}")
            
            success = all(event_type in event_types for event_type in expected_events)
            if success:
                print("   ✅ 事件广播测试通过")
            else:
                print("   ❌ 事件广播测试失败")
                print(f"   期望事件: {expected_events}")
                print(f"   实际事件: {event_types}")
                
            return success
            
        except Exception as e:
            print(f"   ❌ 事件广播测试错误: {e}")
            return False
            
    async def listen_sse_events(self, duration: int = 10):
        """监听SSE事件一段时间"""
        try:
            url = f"{self.base_url}/events"
            timeout = aiohttp.ClientTimeout(total=duration + 5)
            
            start_time = time.time()
            async with self.session.get(url, timeout=timeout) as response:
                async for line in response.content:
                    if time.time() - start_time > duration:
                        break
                        
                    line = line.decode('utf-8').strip()
                    
                    if line.startswith('data: '):
                        try:
                            data = json.loads(line[6:])
                            if data.get('type') != 'heartbeat':  # 忽略心跳事件
                                self.received_events.append(data)
                        except json.JSONDecodeError:
                            pass
                            
        except asyncio.TimeoutError:
            pass  # 预期的超时
        except Exception as e:
            print(f"   ⚠️  SSE监听错误: {e}")
            
    async def run_all_tests(self):
        """运行所有测试"""
        print("🧪 Flow Chart Agent SSE集成测试")
        print("=" * 50)
        
        await self.setup()
        
        try:
            # 等待服务器启动
            if not await self.wait_for_server():
                print("❌ 服务器未响应，请确保运行了 'python main.py'")
                return False
            
            # 运行测试
            tests = [
                ("SSE连接测试", self.test_sse_connection),
                ("API端点测试", self.test_api_endpoints), 
                ("事件广播测试", self.test_event_broadcasting),
            ]
            
            results = []
            for test_name, test_func in tests:
                try:
                    result = await test_func()
                    results.append((test_name, result))
                except Exception as e:
                    print(f"❌ {test_name}异常: {e}")
                    results.append((test_name, False))
            
            # 输出测试结果
            print("\n" + "=" * 50)
            print("📊 测试结果汇总:")
            
            passed = 0
            for test_name, result in results:
                status = "✅ 通过" if result else "❌ 失败"
                print(f"   {test_name}: {status}")
                if result:
                    passed += 1
            
            total = len(results)
            print(f"\n🎯 总体结果: {passed}/{total} 测试通过")
            
            if passed == total:
                print("🎉 所有测试都通过了！")
                return True
            else:
                print("⚠️  部分测试失败，请检查服务器配置")
                return False
                
        finally:
            await self.cleanup()

async def main():
    """主函数"""
    test_runner = SSEIntegrationTest()
    success = await test_runner.run_all_tests()
    
    if success:
        print("\n💡 提示: 你可以打开 web_client.html 来查看实时Web界面")
        print("💡 或运行 'python sse_client_demo.py' 来查看命令行客户端")
    
    return 0 if success else 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())