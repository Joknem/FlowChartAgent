"""
Flow Chart Agent API Handlers
REST API请求处理器
"""

import json
from http.server import BaseHTTPRequestHandler
from typing import Dict, Any

from core.flowchart import get_flowchart_manager
from utils.graphviz_utils import get_graphviz_renderer
from core.events import broadcast_flowchart_rendered

class APIHandler(BaseHTTPRequestHandler):
    """API请求处理器"""
    
    def do_GET(self):
        """处理GET请求"""
        if self.path == '/api/flowcharts':
            self.handle_get_all_flowcharts()
        elif self.path.startswith('/api/flowcharts/'):
            flowchart_id = self.path.split('/')[-1]
            self.handle_get_flowchart(flowchart_id)
        else:
            self.send_error(404)
    
    def do_POST(self):
        """处理POST请求"""
        if self.path.startswith('/api/flowcharts/') and self.path.endswith('/render'):
            flowchart_id = self.path.split('/')[-2]
            self.handle_render_flowchart(flowchart_id)
        else:
            self.send_error(404)
    
    def handle_get_all_flowcharts(self) -> None:
        """处理获取所有流程图请求"""
        flowchart_manager = get_flowchart_manager()
        all_flowcharts = flowchart_manager.get_all_flowcharts()
        
        response_data = {
            "flowcharts": {
                fc_id: {
                    "name": fc_data.get("name", fc_id),
                    "nodes": len(fc_data.get("nodes", [])),
                    "edges": len(fc_data.get("edges", [])),
                    "type": fc_data.get("type", "digraph")
                }
                for fc_id, fc_data in all_flowcharts.items()
            }
        }
        self.send_json_response(response_data)
    
    def handle_get_flowchart(self, flowchart_id: str) -> None:
        """处理获取特定流程图请求"""
        flowchart_manager = get_flowchart_manager()
        flowchart = flowchart_manager.get_flowchart(flowchart_id)
        
        if flowchart is None:
            self.send_json_response(
                {"error": f"Flowchart '{flowchart_id}' not found"}, 
                status=404
            )
            return
        
        self.send_json_response({"flowchart": flowchart})
    
    def handle_render_flowchart(self, flowchart_id: str) -> None:
        """处理渲染流程图请求"""
        flowchart_manager = get_flowchart_manager()
        flowchart = flowchart_manager.get_flowchart(flowchart_id)
        
        if flowchart is None:
            self.send_json_response(
                {"error": f"Flowchart '{flowchart_id}' not found"}, 
                status=404
            )
            return
        
        try:
            renderer = get_graphviz_renderer()
            output_data = renderer.render_to_memory(flowchart, "png")
            
            # 广播渲染事件
            broadcast_flowchart_rendered(flowchart_id, "png", len(output_data))
            
            self.send_json_response({
                "success": True,
                "format": "png",
                "size": len(output_data)
            })
        except Exception as e:
            self.send_json_response({"error": str(e)}, status=500)
    
    def send_json_response(self, data: Dict[str, Any], status: int = 200) -> None:
        """发送JSON响应"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        response = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.wfile.write(response)
    
    def log_message(self, format_string, *args):
        """禁用日志输出"""
        return