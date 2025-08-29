#!/usr/bin/env python3
"""
Flow Chart Agent Main Entry Point
流程图代理主入口文件（重构后）
"""

import argparse
import sys
import threading
import os
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import get_settings, update_settings
from servers.mcp_server import get_mcp_server
from servers.sse_server import create_sse_server
from servers.api_handlers import APIHandler
from core.flowchart import get_flowchart_manager
from http.server import HTTPServer

class CombinedHandler(APIHandler):
    """组合处理器：同时支持SSE和API"""
    
    def do_GET(self):
        """处理GET请求"""
        if self.path == '/events':
            # 导入SSE处理器并委托处理
            from servers.sse_server import SSEHandler
            sse_handler = SSEHandler(self.request, self.client_address, self.server)
            sse_handler.handle_sse()
        elif self.path.startswith('/api/'):
            # 使用API处理器
            super().do_GET()
        else:
            self.send_error(404)
    
    def do_POST(self):
        """处理POST请求"""
        if self.path.startswith('/api/'):
            super().do_POST()
        else:
            self.send_error(404)

def setup_demo_flowcharts():
    """设置演示流程图"""
    flowchart_manager = get_flowchart_manager()
    
    print("📊 创建示例流程图...")
    flowchart_manager.create_flowchart("demo_basic", template="basic_process")
    flowchart_manager.create_flowchart("demo_decision", template="decision_flow")
    print("✅ 示例流程图创建完成")

def start_sse_server(host: str, port: int):
    """启动SSE服务器"""
    print(f"🌐 SSE服务器启动: http://{host}:{port}/events")
    print(f"🔌 API端点可用: http://{host}:{port}/api/")
    print("按 Ctrl+C 停止服务器")
    print()
    
    # 创建组合服务器
    server = HTTPServer((host, port), CombinedHandler)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 正在关闭服务器...")
        server.shutdown()
        server.server_close()

def start_mcp_server(transport: str):
    """启动MCP服务器"""
    print(f"🔧 MCP服务器启动 (传输协议: {transport})")
    mcp_server = get_mcp_server()
    mcp_server.run(transport=transport)

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='Flow Chart Agent MCP Server (Refactored)')
    parser.add_argument('--transport', choices=['stdio', 'sse', 'streamable-http'], 
                       default='sse', help='传输协议 (默认: sse)')
    parser.add_argument('--port', type=int, default=8000, 
                       help='SSE服务器端口 (默认: 8000)')
    parser.add_argument('--host', default='localhost',
                       help='SSE服务器主机 (默认: localhost)')
    parser.add_argument('--mount-path', default='/sse',
                       help='SSE端点挂载路径 (默认: /sse)')
    parser.add_argument('--debug', action='store_true',
                       help='启用调试模式')
    
    # 如果没有参数且不在交互模式，默认为stdio
    if len(sys.argv) == 1 and not sys.stdin.isatty():
        args = parser.parse_args(['--transport', 'stdio'])
    else:
        args = parser.parse_args()
    
    # 更新配置
    update_settings(
        host=args.host,
        port=args.port,
        transport=args.transport,
        debug=args.debug
    )
    
    settings = get_settings()
    
    print("🚀 Flow Chart Agent 启动中...")
    print("=" * 50)
    print(f"传输协议: {args.transport}")
    print(f"调试模式: {'开启' if args.debug else '关闭'}")
    
    if args.transport == 'sse':
        # SSE模式：组合服务器 + MCP后台线程
        print(f"服务器地址: {settings.server.get_server_url()}")
        print(f"SSE端点: {settings.server.get_sse_url()}")
        print(f"API端点: {settings.server.get_api_url()}")
        print("=" * 50)
        
        # 设置环境变量（兼容性）
        os.environ['MCP_SSE_HOST'] = args.host
        os.environ['MCP_SSE_PORT'] = str(args.port)
        
        # 创建示例流程图
        setup_demo_flowcharts()
        
        # 在后台线程中运行MCP服务器
        def run_mcp_background():
            start_mcp_server('stdio')
        
        mcp_thread = threading.Thread(target=run_mcp_background, daemon=True)
        mcp_thread.start()
        
        # 启动主SSE服务器
        start_sse_server(args.host, args.port)
    else:
        # 其他模式：纯MCP服务器
        start_mcp_server(args.transport)

if __name__ == "__main__":
    main()