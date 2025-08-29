#!/usr/bin/env python3
"""
SSE服务器启动脚本
简化的启动脚本，专门用于SSE服务器模式
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

def start_sse_server(host: str = "localhost", port: int = 8000):
    """启动SSE服务器"""
    print("🚀 启动 Flow Chart Agent SSE 服务器")
    print("=" * 50)
    print(f"🌐 地址: http://{host}:{port}")
    print(f"📡 SSE端点: http://{host}:{port}/events")
    print(f"🔌 API端点: http://{host}:{port}/api/")
    print(f"🖥️  Web界面: 在浏览器中打开 web_client.html")
    print("=" * 50)
    print("💡 使用提示:")
    print("   - 打开 web_client.html 查看实时Web界面")
    print("   - 运行 'python sse_client_demo.py' 查看命令行客户端")
    print("   - 运行 'python test_sse_integration.py' 进行集成测试")
    print("   - 按 Ctrl+C 停止服务器")
    print()
    
    try:
        import main
        
        # 设置环境变量
        os.environ['MCP_SSE_HOST'] = host
        os.environ['MCP_SSE_PORT'] = str(port)
        
        # 创建一些示例流程图
        print("📊 创建示例流程图...")
        main.create_flowchart("demo_basic", template="basic_process")
        main.create_flowchart("demo_decision", template="decision_flow")
        print("✅ 示例流程图创建完成")
        print()
        
        # 启动SSE服务器
        import threading
        
        HTTPServer, SSEHandler = main.create_sse_server()
        server = HTTPServer((host, port), SSEHandler)
        
        # 在后台线程中运行MCP服务器
        def run_mcp():
            main.mcp.run(transport='stdio')
        
        mcp_thread = threading.Thread(target=run_mcp, daemon=True)
        mcp_thread.start()
        
        # 启动HTTP服务器
        server.serve_forever()
        
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")
    except ImportError as e:
        print(f"❌ 导入错误: {e}")
        print("请确保安装了所有依赖: uv sync")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 服务器启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="启动 Flow Chart Agent SSE 服务器")
    parser.add_argument("--host", default="localhost", help="服务器主机 (默认: localhost)")
    parser.add_argument("--port", type=int, default=8000, help="服务器端口 (默认: 8000)")
    
    args = parser.parse_args()
    start_sse_server(args.host, args.port)