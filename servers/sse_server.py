"""
Flow Chart Agent SSE Server
SSE (Server-Sent Events) 服务器实现
"""

import time
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Optional

from core.events import get_event_broadcaster, broadcast_connection, broadcast_heartbeat
from core.flowchart import get_flowchart_manager

class SSEHandler(BaseHTTPRequestHandler):
    """SSE请求处理器"""
    
    def do_GET(self):
        """处理GET请求"""
        if self.path == '/events':
            self.handle_sse()
        else:
            self.send_error(404)
    
    def handle_sse(self):
        """处理SSE连接"""
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream')
        self.send_header('Cache-Control', 'no-cache')
        self.send_header('Connection', 'keep-alive')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        # 获取流程图管理器和事件广播器
        flowchart_manager = get_flowchart_manager()
        broadcaster = get_event_broadcaster()
        
        # 发送连接确认事件
        available_flowcharts = list(flowchart_manager.get_all_flowcharts().keys())
        broadcast_connection(available_flowcharts)
        
        # 立即发送连接事件
        self.send_sse_event({
            "type": "connection",
            "data": {
                "message": "Connected to Flow Chart Agent",
                "timestamp": time.time(),
                "available_flowcharts": available_flowcharts
            }
        })
        
        # 持续发送事件循环
        last_heartbeat = time.time()
        try:
            while True:
                # 检查新事件
                if broadcaster.has_events():
                    event = broadcaster.get_next_event()
                    if event:
                        self.send_sse_event({
                            "type": event.event_type,
                            "data": event.data,
                            "timestamp": event.timestamp
                        })
                
                # 心跳检测
                current_time = time.time()
                if current_time - last_heartbeat > 30:
                    broadcast_heartbeat()
                    self.send_sse_event({
                        "type": "heartbeat",
                        "data": {"timestamp": current_time}
                    })
                    last_heartbeat = current_time
                
                time.sleep(1)
        except (ConnectionAbortedError, BrokenPipeError):
            # 客户端断开连接
            pass
        except Exception as e:
            print(f"SSE connection error: {e}")
    
    def send_sse_event(self, event_data: dict) -> None:
        """发送SSE事件"""
        try:
            data = json.dumps(event_data, ensure_ascii=False)
            self.wfile.write(f"data: {data}\n\n".encode('utf-8'))
            self.wfile.flush()
        except (ConnectionAbortedError, BrokenPipeError):
            # 客户端已断开连接
            pass
        except Exception:
            # 忽略其他发送错误
            pass
    
    def log_message(self, format_string, *args):
        """禁用日志输出"""
        return

class SSEServer:
    """SSE服务器"""
    
    def __init__(self, host: str = 'localhost', port: int = 8000):
        self.host = host
        self.port = port
        self.server: Optional[HTTPServer] = None
    
    def create_server(self) -> HTTPServer:
        """创建HTTP服务器实例"""
        return HTTPServer((self.host, self.port), SSEHandler)
    
    def start(self) -> None:
        """启动SSE服务器"""
        self.server = self.create_server()
        print(f"SSE Server running on http://{self.host}:{self.port}/events")
        print("Press Ctrl+C to stop the server")
        
        try:
            self.server.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down SSE server...")
            self.stop()
    
    def stop(self) -> None:
        """停止SSE服务器"""
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
    
    def is_running(self) -> bool:
        """检查服务器是否运行中"""
        return self.server is not None

def create_sse_server(host: str = 'localhost', port: int = 8000) -> SSEServer:
    """创建SSE服务器实例"""
    return SSEServer(host, port)