"""
Flow Chart Agent Graphviz Utilities
Graphviz渲染工具
"""

import graphviz
from typing import Dict, List, Union
from pathlib import Path

from core.events import broadcast_flowchart_rendered

class GraphvizRenderer:
    """Graphviz渲染器"""
    
    def __init__(self):
        self.default_node_attrs = {
            'fontname': 'Arial',
            'fontsize': '10'
        }
        self.default_edge_attrs = {
            'fontname': 'Arial', 
            'fontsize': '9'
        }
        self.default_graph_attrs = {
            'rankdir': 'TB',
            'size': '8,10'
        }
    
    def create_graphviz_from_data(self, flowchart_data: Dict) -> graphviz.Digraph | graphviz.Graph:
        """从流程图数据创建Graphviz对象"""
        graph_type = flowchart_data.get('type', 'digraph')
        name = flowchart_data.get('name', 'flowchart')
        
        if graph_type == 'digraph':
            dot = graphviz.Digraph(name=name, comment=name)
        else:
            dot = graphviz.Graph(name=name, comment=name)
        
        # 设置默认属性
        for key, value in self.default_graph_attrs.items():
            dot.attr(key, value)
        dot.attr('node', **self.default_node_attrs)
        dot.attr('edge', **self.default_edge_attrs)
        
        # 添加节点
        for node in flowchart_data.get('nodes', []):
            self._add_node_to_graph(dot, node)
        
        # 添加边
        for edge in flowchart_data.get('edges', []):
            self._add_edge_to_graph(dot, edge)
        
        return dot
    
    def render_flowchart(self, flowchart_data: Dict, flowchart_id: str, 
                        output_format: str = "png", output_dir: str = "./output") -> str:
        """渲染流程图到文件"""
        try:
            # 创建输出目录
            Path(output_dir).mkdir(parents=True, exist_ok=True)
            
            # 创建Graphviz对象
            dot = self.create_graphviz_from_data(flowchart_data)
            
            # 设置输出格式
            dot.format = output_format.lower()
            
            # 渲染流程图
            output_file = dot.render(filename=f"{flowchart_id}", directory=output_dir, cleanup=True)
            
            # 广播渲染事件
            file_size = Path(output_file).stat().st_size if Path(output_file).exists() else 0
            broadcast_flowchart_rendered(flowchart_id, output_format, file_size)
            
            return f"Flowchart '{flowchart_id}' rendered successfully to {output_file}"
        except Exception as e:
            return f"Error rendering flowchart: {str(e)}"
    
    def render_to_memory(self, flowchart_data: Dict, output_format: str = "png") -> bytes:
        """渲染流程图到内存"""
        dot = self.create_graphviz_from_data(flowchart_data)
        dot.format = output_format.lower()
        return dot.pipe()
    
    def get_graphviz_code(self, flowchart_data: Dict) -> str:
        """获取Graphviz DOT源代码"""
        try:
            dot = self.create_graphviz_from_data(flowchart_data)
            return dot.source
        except Exception as e:
            return f"Error generating Graphviz code: {str(e)}"
    
    def _add_node_to_graph(self, dot: graphviz.Digraph, node: Dict) -> None:
        """添加节点到图形"""
        node_id = node['id']
        shape = node.get('shape', 'box')
        style = node.get('style', '')
        fillcolor = node.get('fillcolor', '')
        
        # 处理记录型节点
        if shape == 'record' and 'fields' in node:
            label = self._format_record_label(node['fields'])
        else:
            label = node.get('label', node_id)
        
        attrs = {'label': label, 'shape': shape}
        if style:
            attrs['style'] = style
        if fillcolor:
            attrs['fillcolor'] = fillcolor
        
        dot.node(node_id, **attrs)
    
    def _add_edge_to_graph(self, dot: graphviz.Digraph, edge: Dict) -> None:
        """添加边到图形"""
        from_node = edge['from']
        to_node = edge['to']
        label = edge.get('label', '')
        
        # 支持端口连接
        from_port = edge.get('from_port', '')
        to_port = edge.get('to_port', '')
        
        if from_port:
            from_node = f"{from_node}:{from_port}"
        if to_port:
            to_node = f"{to_node}:{to_port}"
        
        if label:
            dot.edge(from_node, to_node, label=label)
        else:
            dot.edge(from_node, to_node)
    
    def _format_record_label(self, fields: List[Union[str, Dict]]) -> str:
        """格式化记录型节点标签"""
        if not fields:
            return ""
        
        formatted_fields = []
        for field in fields:
            if isinstance(field, dict):
                # 带端口标识符的字段
                port_id = field.get('port', '')
                text = field.get('text', '')
                if port_id:
                    formatted_fields.append(f"<{port_id}>{text}")
                else:
                    formatted_fields.append(text)
            else:
                # 简单文本字段
                formatted_fields.append(str(field))
        
        return '|'.join(formatted_fields)
    
    def set_default_attrs(self, node_attrs: Dict = None, edge_attrs: Dict = None, 
                         graph_attrs: Dict = None) -> None:
        """设置默认属性"""
        if node_attrs:
            self.default_node_attrs.update(node_attrs)
        if edge_attrs:
            self.default_edge_attrs.update(edge_attrs)
        if graph_attrs:
            self.default_graph_attrs.update(graph_attrs)

# 全局渲染器实例
_global_renderer = None

def get_graphviz_renderer() -> GraphvizRenderer:
    """获取全局Graphviz渲染器单例"""
    global _global_renderer
    if _global_renderer is None:
        _global_renderer = GraphvizRenderer()
    return _global_renderer