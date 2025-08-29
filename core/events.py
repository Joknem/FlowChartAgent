"""
Flow Chart Agent Event System
事件系统管理
"""

import time
from queue import Queue
from typing import Dict, Any, Optional

from .models import SSEEvent

class EventBroadcaster:
    """事件广播器"""
    
    def __init__(self):
        self._event_queue = Queue()
        self._clients = set()
    
    def broadcast_event(self, event_type: str, data: Dict[str, Any]) -> None:
        """广播事件到所有客户端"""
        event = SSEEvent(event_type=event_type, data=data)
        self._event_queue.put(event)
    
    def get_event_queue(self) -> Queue:
        """获取事件队列"""
        return self._event_queue
    
    def has_events(self) -> bool:
        """检查是否有未处理的事件"""
        return not self._event_queue.empty()
    
    def get_next_event(self) -> Optional[SSEEvent]:
        """获取下一个事件（非阻塞）"""
        if self.has_events():
            try:
                return self._event_queue.get_nowait()
            except:
                return None
        return None
    
    def clear_events(self) -> int:
        """清空事件队列，返回清空的事件数量"""
        count = 0
        while self.has_events():
            try:
                self._event_queue.get_nowait()
                count += 1
            except:
                break
        return count
    
    def register_client(self, client_id: str) -> None:
        """注册客户端"""
        self._clients.add(client_id)
        self.broadcast_event("client_registered", {
            "client_id": client_id,
            "total_clients": len(self._clients)
        })
    
    def unregister_client(self, client_id: str) -> None:
        """注销客户端"""
        if client_id in self._clients:
            self._clients.remove(client_id)
            self.broadcast_event("client_unregistered", {
                "client_id": client_id,
                "total_clients": len(self._clients)
            })
    
    def get_client_count(self) -> int:
        """获取当前客户端数量"""
        return len(self._clients)

# 全局事件广播器实例
_global_broadcaster: Optional[EventBroadcaster] = None

def get_event_broadcaster() -> EventBroadcaster:
    """获取全局事件广播器单例"""
    global _global_broadcaster
    if _global_broadcaster is None:
        _global_broadcaster = EventBroadcaster()
    return _global_broadcaster

def broadcast_event(event_type: str, data: Dict[str, Any]) -> None:
    """便捷函数：广播事件"""
    broadcaster = get_event_broadcaster()
    broadcaster.broadcast_event(event_type, data)

# 常用事件广播函数
def broadcast_flowchart_created(flowchart_id: str, name: str, nodes: int, edges: int, template: str = None) -> None:
    """广播流程图创建事件"""
    broadcast_event("flowchart_created", {
        "flowchart_id": flowchart_id,
        "name": name,
        "nodes": nodes,
        "edges": edges,
        "template": template
    })

def broadcast_node_added(flowchart_id: str, node: Dict[str, Any]) -> None:
    """广播节点添加事件"""
    broadcast_event("node_added", {
        "flowchart_id": flowchart_id,
        "node": node
    })

def broadcast_edge_added(flowchart_id: str, edge: Dict[str, Any]) -> None:
    """广播连接添加事件"""
    broadcast_event("edge_added", {
        "flowchart_id": flowchart_id,
        "edge": edge
    })

def broadcast_node_removed(flowchart_id: str, node_id: str, removed_edges: int = 0) -> None:
    """广播节点删除事件"""
    broadcast_event("node_removed", {
        "flowchart_id": flowchart_id,
        "node_id": node_id,
        "removed_edges": removed_edges
    })

def broadcast_flowchart_rendered(flowchart_id: str, format_type: str, size: int) -> None:
    """广播流程图渲染事件"""
    broadcast_event("flowchart_rendered", {
        "flowchart_id": flowchart_id,
        "format": format_type,
        "size": size
    })

def broadcast_heartbeat() -> None:
    """广播心跳事件"""
    broadcast_event("heartbeat", {
        "timestamp": time.time()
    })

def broadcast_connection(available_flowcharts: list, message: str = "Connected to Flow Chart Agent") -> None:
    """广播连接确认事件"""
    broadcast_event("connection", {
        "message": message,
        "timestamp": time.time(),
        "available_flowcharts": available_flowcharts
    })