#!/usr/bin/env python3
"""
SSE客户端演示程序
演示如何连接到Flow Chart Agent的SSE服务器并接收实时更新
"""

import asyncio
import aiohttp
import json
import time
from typing import Optional

class FlowChartSSEClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session: Optional[aiohttp.ClientSession] = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def connect_sse(self, event_handler=None):
        """连接到SSE服务器并处理事件"""
        if not self.session:
            raise RuntimeError("Client session not initialized")
            
        url = f"{self.base_url}/events"
        
        async with self.session.get(url) as response:
            if response.status != 200:
                raise RuntimeError(f"Failed to connect to SSE server: {response.status}")
            
            print(f"🔗 Connected to SSE server at {url}")
            
            async for line in response.content:
                line = line.decode('utf-8').strip()
                
                if not line:
                    continue
                    
                if line.startswith('data: '):
                    try:
                        data = json.loads(line[6:])  # Remove 'data: ' prefix
                        if event_handler:
                            await event_handler(data)
                        else:
                            await self.default_event_handler(data)
                    except json.JSONDecodeError:
                        print(f"⚠️  Invalid JSON data: {line}")
    
    async def default_event_handler(self, event_data):
        """默认事件处理器"""
        event_type = event_data.get('type', 'unknown')
        data = event_data.get('data', {})
        timestamp = event_data.get('timestamp', time.time())
        
        # 格式化时间戳
        time_str = time.strftime('%H:%M:%S', time.localtime(timestamp))
        
        print(f"[{time_str}] 📡 {event_type.upper()}")
        
        if event_type == "connection":
            print(f"   ✅ {data.get('message', 'Connected')}")
            flowcharts = data.get('available_flowcharts', [])
            if flowcharts:
                print(f"   📊 可用流程图: {', '.join(flowcharts)}")
            else:
                print("   📊 暂无流程图")
                
        elif event_type == "heartbeat":
            print("   💓 心跳")
            
        elif event_type == "flowchart_created":
            fc_id = data.get('flowchart_id', 'unknown')
            nodes = data.get('nodes', 0)
            edges = data.get('edges', 0)
            template = data.get('template')
            print(f"   ➕ 创建流程图: {fc_id}")
            print(f"      节点: {nodes}, 边: {edges}")
            if template:
                print(f"      模板: {template}")
                
        elif event_type == "node_added":
            fc_id = data.get('flowchart_id', 'unknown')
            node = data.get('node', {})
            node_id = node.get('id', 'unknown')
            label = node.get('label', '')
            shape = node.get('shape', 'box')
            print(f"   🔘 添加节点到 {fc_id}: {node_id}")
            print(f"      标签: {label}, 形状: {shape}")
            
        elif event_type == "edge_added":
            fc_id = data.get('flowchart_id', 'unknown')
            edge = data.get('edge', {})
            from_node = edge.get('from', 'unknown')
            to_node = edge.get('to', 'unknown')
            label = edge.get('label', '')
            print(f"   ➡️  添加连接到 {fc_id}: {from_node} -> {to_node}")
            if label:
                print(f"      标签: {label}")
                
        elif event_type == "node_removed":
            fc_id = data.get('flowchart_id', 'unknown')
            node_id = data.get('node_id', 'unknown')
            removed_edges = data.get('removed_edges', 0)
            print(f"   ❌ 从 {fc_id} 删除节点: {node_id}")
            if removed_edges > 0:
                print(f"      同时删除了 {removed_edges} 个连接")
                
        elif event_type == "flowchart_rendered":
            fc_id = data.get('flowchart_id', 'unknown')
            format_type = data.get('format', 'unknown')
            size = data.get('size', 0)
            print(f"   🖼️  渲染流程图: {fc_id}")
            print(f"      格式: {format_type.upper()}, 大小: {size} 字节")
            
        else:
            print(f"   📄 数据: {json.dumps(data, ensure_ascii=False)}")
    
    async def get_flowcharts(self):
        """获取所有流程图"""
        if not self.session:
            raise RuntimeError("Client session not initialized")
            
        url = f"{self.base_url}/api/flowcharts"
        async with self.session.get(url) as response:
            if response.status == 200:
                return await response.json()
            else:
                raise RuntimeError(f"Failed to get flowcharts: {response.status}")
    
    async def get_flowchart(self, flowchart_id: str):
        """获取特定流程图"""
        if not self.session:
            raise RuntimeError("Client session not initialized")
            
        url = f"{self.base_url}/api/flowcharts/{flowchart_id}"
        async with self.session.get(url) as response:
            if response.status == 200:
                return await response.json()
            else:
                raise RuntimeError(f"Failed to get flowchart {flowchart_id}: {response.status}")

async def demo_sse_client():
    """SSE客户端演示"""
    print("🚀 Flow Chart Agent SSE客户端演示")
    print("=" * 50)
    
    async with FlowChartSSEClient() as client:
        # 首先获取现有流程图
        try:
            flowcharts_data = await client.get_flowcharts()
            flowcharts = flowcharts_data.get('flowcharts', {})
            print(f"📊 当前流程图数量: {len(flowcharts)}")
            for fc_id, fc_info in flowcharts.items():
                print(f"   - {fc_id}: {fc_info['nodes']}节点, {fc_info['edges']}边")
        except Exception as e:
            print(f"⚠️  无法获取流程图列表: {e}")
        
        print("\n🔗 连接SSE服务器...")
        print("💡 打开另一个终端运行操作来查看实时更新")
        print("   例如: python -c \"import main; main.create_flowchart('test', template='basic_process')\"")
        print("\n按 Ctrl+C 退出\n")
        
        try:
            await client.connect_sse()
        except KeyboardInterrupt:
            print("\n👋 断开SSE连接")
        except Exception as e:
            print(f"\n❌ SSE连接错误: {e}")

if __name__ == "__main__":
    # 运行演示
    asyncio.run(demo_sse_client())