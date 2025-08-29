"""
Flow Chart Agent Data Models
数据模型和模板定义
"""

import time
from dataclasses import dataclass
from typing import Dict, List, Union, Any

@dataclass
class SSEEvent:
    """SSE事件数据类"""
    event_type: str
    data: dict
    timestamp: float = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()

# 流程图模板定义
FLOWCHART_TEMPLATES = {
    "basic_process": {
        "type": "digraph",
        "name": "Basic Process Flow",
        "nodes": [
            {"id": "start", "label": "Start", "shape": "ellipse", "style": "filled", "fillcolor": "lightgreen"},
            {"id": "process", "label": "Process", "shape": "box", "style": "filled", "fillcolor": "lightblue"},
            {"id": "end", "label": "End", "shape": "ellipse", "style": "filled", "fillcolor": "lightcoral"}
        ],
        "edges": [
            {"from": "start", "to": "process", "label": ""},
            {"from": "process", "to": "end", "label": ""}
        ]
    },
    "decision_flow": {
        "type": "digraph",
        "name": "Decision Flow",
        "nodes": [
            {"id": "start", "label": "Start", "shape": "ellipse", "style": "filled", "fillcolor": "lightgreen"},
            {"id": "decision", "label": "Decision?", "shape": "diamond", "style": "filled", "fillcolor": "yellow"},
            {"id": "yes", "label": "Yes Path", "shape": "box", "style": "filled", "fillcolor": "lightblue"},
            {"id": "no", "label": "No Path", "shape": "box", "style": "filled", "fillcolor": "lightblue"},
            {"id": "end", "label": "End", "shape": "ellipse", "style": "filled", "fillcolor": "lightcoral"}
        ],
        "edges": [
            {"from": "start", "to": "decision", "label": ""},
            {"from": "decision", "to": "yes", "label": "Yes"},
            {"from": "decision", "to": "no", "label": "No"},
            {"from": "yes", "to": "end", "label": ""},
            {"from": "no", "to": "end", "label": ""}
        ]
    },
    "record_example": {
        "type": "digraph",
        "name": "Record Node Example",
        "nodes": [
            {"id": "start", "label": "Start", "shape": "ellipse", "style": "filled", "fillcolor": "lightgreen"},
            {
                "id": "record1", 
                "shape": "record", 
                "style": "filled", 
                "fillcolor": "lightblue",
                "fields": [
                    {"port": "header", "text": "Header"},
                    "Field 1",
                    "Field 2", 
                    {"port": "footer", "text": "Footer"}
                ]
            },
            {
                "id": "record2",
                "shape": "record",
                "style": "filled", 
                "fillcolor": "lightyellow",
                "fields": [
                    {"port": "input", "text": "Input"},
                    "Process",
                    {"port": "output", "text": "Output"}
                ]
            },
            {"id": "end", "label": "End", "shape": "ellipse", "style": "filled", "fillcolor": "lightcoral"}
        ],
        "edges": [
            {"from": "start", "to": "record1", "to_port": "header"},
            {"from": "record1", "from_port": "footer", "to": "record2", "to_port": "input"},
            {"from": "record2", "from_port": "output", "to": "end"}
        ]
    }
}

# 支持的事件类型
EVENT_TYPES = {
    'connection': '客户端连接确认',
    'heartbeat': '心跳检测',
    'flowchart_created': '流程图创建',
    'node_added': '节点添加',
    'edge_added': '连接添加',
    'node_removed': '节点删除',
    'flowchart_rendered': '流程图渲染',
}

# 节点形状类型
NODE_SHAPES = {
    'ellipse': '椭圆形（开始/结束）',
    'box': '矩形（处理步骤）',
    'diamond': '菱形（决策判断）',
    'cylinder': '圆柱形（数据存储）',
    'parallelogram': '平行四边形（输入输出）',
    'record': '记录型（多字段）',
}

# 节点样式
NODE_STYLES = {
    'filled': '填充',
    'solid': '实线',
    'dashed': '虚线',
    'dotted': '点线',
}

# 颜色定义
COLORS = {
    'lightgreen': '浅绿色',
    'lightblue': '浅蓝色', 
    'lightcoral': '浅珊瑚色',
    'yellow': '黄色',
    'lightyellow': '浅黄色',
    'white': '白色',
}