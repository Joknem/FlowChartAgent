"""
Flow Chart Agent Core Logic
流程图核心业务逻辑
"""

import re
from typing import Dict, List, Optional, Union, Any
from pathlib import Path
import json

from .models import FLOWCHART_TEMPLATES
from .events import (
    broadcast_flowchart_created, 
    broadcast_node_added,
    broadcast_edge_added, 
    broadcast_node_removed
)

class FlowchartManager:
    """流程图管理器"""
    
    def __init__(self):
        self._flowcharts: Dict[str, Dict] = {}
    
    def get_all_flowcharts(self) -> Dict[str, Dict]:
        """获取所有流程图"""
        return self._flowcharts
    
    def get_flowchart(self, flowchart_id: str) -> Optional[Dict]:
        """获取特定流程图"""
        return self._flowcharts.get(flowchart_id)
    
    def flowchart_exists(self, flowchart_id: str) -> bool:
        """检查流程图是否存在"""
        return flowchart_id in self._flowcharts
    
    def create_flowchart(self, flowchart_id: str, description: str = "", template: str = "") -> str:
        """创建新流程图"""
        if template and template in FLOWCHART_TEMPLATES:
            flowchart_data = FLOWCHART_TEMPLATES[template].copy()
            flowchart_data['name'] = flowchart_id
        elif description:
            flowchart_data = self._parse_text_to_flowchart(description)
            flowchart_data['name'] = flowchart_id
        else:
            return f"Error: Either description or valid template ({', '.join(FLOWCHART_TEMPLATES.keys())}) must be provided"
        
        self._flowcharts[flowchart_id] = flowchart_data
        
        # 广播事件
        broadcast_flowchart_created(
            flowchart_id=flowchart_id,
            name=flowchart_data.get('name', flowchart_id),
            nodes=len(flowchart_data['nodes']),
            edges=len(flowchart_data['edges']),
            template=template if template else None
        )
        
        return f"Flowchart '{flowchart_id}' created successfully with {len(flowchart_data['nodes'])} nodes and {len(flowchart_data['edges'])} edges"
    
    def add_node(self, flowchart_id: str, node_id: str, label: str = "", 
                 shape: str = "box", style: str = "filled", fillcolor: str = "lightblue") -> str:
        """添加节点到流程图"""
        if not self.flowchart_exists(flowchart_id):
            return f"Error: Flowchart '{flowchart_id}' not found"
        
        # 检查节点是否已存在
        existing_nodes = [node['id'] for node in self._flowcharts[flowchart_id]['nodes']]
        if node_id in existing_nodes:
            return f"Error: Node '{node_id}' already exists in flowchart '{flowchart_id}'"
        
        new_node = {
            'id': node_id,
            'label': label or node_id,
            'shape': shape,
            'style': style,
            'fillcolor': fillcolor
        }
        
        self._flowcharts[flowchart_id]['nodes'].append(new_node)
        
        # 广播事件
        broadcast_node_added(flowchart_id, new_node)
        
        return f"Node '{node_id}' added to flowchart '{flowchart_id}' successfully"
    
    def add_edge(self, flowchart_id: str, from_node: str, to_node: str, 
                 label: str = "", from_port: str = "", to_port: str = "") -> str:
        """添加连接到流程图"""
        if not self.flowchart_exists(flowchart_id):
            return f"Error: Flowchart '{flowchart_id}' not found"
        
        # 检查节点是否存在
        existing_nodes = [node['id'] for node in self._flowcharts[flowchart_id]['nodes']]
        if from_node not in existing_nodes:
            return f"Error: From node '{from_node}' does not exist in flowchart '{flowchart_id}'"
        if to_node not in existing_nodes:
            return f"Error: To node '{to_node}' does not exist in flowchart '{flowchart_id}'"
        
        new_edge = {
            'from': from_node,
            'to': to_node,
            'label': label
        }
        
        if from_port:
            new_edge['from_port'] = from_port
        if to_port:
            new_edge['to_port'] = to_port
        
        self._flowcharts[flowchart_id]['edges'].append(new_edge)
        
        # 广播事件
        broadcast_edge_added(flowchart_id, new_edge)
        
        return f"Edge from '{from_node}' to '{to_node}' added to flowchart '{flowchart_id}' successfully"
    
    def remove_node(self, flowchart_id: str, node_id: str) -> str:
        """删除节点及其关联的连接"""
        if not self.flowchart_exists(flowchart_id):
            return f"Error: Flowchart '{flowchart_id}' not found"
        
        # 删除节点
        original_node_count = len(self._flowcharts[flowchart_id]['nodes'])
        self._flowcharts[flowchart_id]['nodes'] = [
            node for node in self._flowcharts[flowchart_id]['nodes'] 
            if node['id'] != node_id
        ]
        
        if len(self._flowcharts[flowchart_id]['nodes']) == original_node_count:
            return f"Error: Node '{node_id}' not found in flowchart '{flowchart_id}'"
        
        # 删除关联的连接
        original_edge_count = len(self._flowcharts[flowchart_id]['edges'])
        self._flowcharts[flowchart_id]['edges'] = [
            edge for edge in self._flowcharts[flowchart_id]['edges']
            if edge['from'] != node_id and edge['to'] != node_id
        ]
        
        removed_edges = original_edge_count - len(self._flowcharts[flowchart_id]['edges'])
        
        # 广播事件
        broadcast_node_removed(flowchart_id, node_id, removed_edges)
        
        return f"Node '{node_id}' and {removed_edges} associated edges removed from flowchart '{flowchart_id}' successfully"
    
    def add_record_node(self, flowchart_id: str, node_id: str, fields: str, 
                       style: str = "filled", fillcolor: str = "lightblue") -> str:
        """添加记录型节点"""
        if not self.flowchart_exists(flowchart_id):
            return f"Error: Flowchart '{flowchart_id}' not found"
        
        # 检查节点是否已存在
        existing_nodes = [node['id'] for node in self._flowcharts[flowchart_id]['nodes']]
        if node_id in existing_nodes:
            return f"Error: Node '{node_id}' already exists in flowchart '{flowchart_id}'"
        
        # 解析字段
        structured_fields = self._parse_record_fields(fields)
        
        new_node = {
            'id': node_id,
            'shape': 'record',
            'fields': structured_fields,
            'style': style,
            'fillcolor': fillcolor
        }
        
        self._flowcharts[flowchart_id]['nodes'].append(new_node)
        
        # 广播事件
        broadcast_node_added(flowchart_id, new_node)
        
        return f"Record node '{node_id}' with {len(structured_fields)} fields added to flowchart '{flowchart_id}' successfully"
    
    def update_record_node(self, flowchart_id: str, node_id: str, fields: str) -> str:
        """更新记录型节点"""
        if not self.flowchart_exists(flowchart_id):
            return f"Error: Flowchart '{flowchart_id}' not found"
        
        # 找到节点
        node_found = False
        for node in self._flowcharts[flowchart_id]['nodes']:
            if node['id'] == node_id:
                if node.get('shape') != 'record':
                    return f"Error: Node '{node_id}' is not a record node"
                
                # 解析新字段
                structured_fields = self._parse_record_fields(fields)
                node['fields'] = structured_fields
                node_found = True
                break
        
        if not node_found:
            return f"Error: Node '{node_id}' not found in flowchart '{flowchart_id}'"
        
        return f"Record node '{node_id}' updated with {len(structured_fields)} fields successfully"
    
    def export_flowchart(self, flowchart_id: str, output_dir: str = "./output") -> str:
        """导出流程图为JSON"""
        if not self.flowchart_exists(flowchart_id):
            return f"Error: Flowchart '{flowchart_id}' not found"
        
        try:
            # 创建输出目录
            Path(output_dir).mkdir(parents=True, exist_ok=True)
            
            output_file = Path(output_dir) / f"{flowchart_id}.json"
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(self._flowcharts[flowchart_id], f, indent=2, ensure_ascii=False)
            
            return f"Flowchart '{flowchart_id}' exported to {output_file}"
        except Exception as e:
            return f"Error exporting flowchart: {str(e)}"
    
    def import_flowchart(self, flowchart_id: str, json_file_path: str) -> str:
        """从JSON文件导入流程图"""
        try:
            with open(json_file_path, 'r', encoding='utf-8') as f:
                flowchart_data = json.load(f)
            
            # 验证基本结构
            required_keys = ['type', 'name', 'nodes', 'edges']
            if not all(key in flowchart_data for key in required_keys):
                return f"Error: Invalid flowchart JSON format. Required keys: {required_keys}"
            
            self._flowcharts[flowchart_id] = flowchart_data
            return f"Flowchart '{flowchart_id}' imported successfully from {json_file_path}"
        except FileNotFoundError:
            return f"Error: File '{json_file_path}' not found"
        except json.JSONDecodeError as e:
            return f"Error: Invalid JSON format - {str(e)}"
        except Exception as e:
            return f"Error importing flowchart: {str(e)}"
    
    def get_flowchart_info(self, flowchart_id: str) -> str:
        """获取流程图详细信息"""
        if not self.flowchart_exists(flowchart_id):
            return f"Error: Flowchart '{flowchart_id}' not found"
        
        fc_data = self._flowcharts[flowchart_id]
        result = f"Flowchart: {flowchart_id}\n"
        result += f"Type: {fc_data.get('type', 'unknown')}\n"
        result += f"Name: {fc_data.get('name', 'unknown')}\n"
        result += f"Nodes ({len(fc_data.get('nodes', []))}):\n"
        
        for node in fc_data.get('nodes', []):
            result += f"  - {node['id']}: {node.get('label', node['id'])} ({node.get('shape', 'box')})\n"
        
        result += f"Edges ({len(fc_data.get('edges', []))}):\n"
        for edge in fc_data.get('edges', []):
            label = f" [{edge['label']}]" if edge.get('label') else ""
            result += f"  - {edge['from']} -> {edge['to']}{label}\n"
        
        return result.strip()
    
    def list_flowcharts(self) -> str:
        """列出所有流程图"""
        if not self._flowcharts:
            return "No flowcharts available"
        
        result = "Available flowcharts:\n"
        for fc_id, fc_data in self._flowcharts.items():
            node_count = len(fc_data.get('nodes', []))
            edge_count = len(fc_data.get('edges', []))
            result += f"- {fc_id}: {node_count} nodes, {edge_count} edges\n"
        
        return result.strip()
    
    def _parse_text_to_flowchart(self, text: str) -> Dict:
        """解析文本生成流程图结构"""
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        nodes = []
        edges = []
        
        node_counter = 1
        node_map = {}
        
        for line in lines:
            if '->' in line:
                # 边定义: "NodeA -> NodeB: label"
                parts = line.split('->')
                if len(parts) == 2:
                    from_node = parts[0].strip()
                    to_part = parts[1].strip()
                    
                    if ':' in to_part:
                        to_node, label = to_part.split(':', 1)
                        to_node = to_node.strip()
                        label = label.strip()
                    else:
                        to_node = to_part
                        label = ""
                    
                    # 添加节点（如果不存在）
                    for node_name in [from_node, to_node]:
                        if node_name not in node_map:
                            node_id = f"node_{node_counter}"
                            node_map[node_name] = node_id
                            
                            # 根据内容确定节点形状
                            shape = 'ellipse' if node_name.lower() in ['start', 'end'] else 'box'
                            if '?' in node_name:
                                shape = 'diamond'
                            
                            nodes.append({
                                'id': node_id,
                                'label': node_name,
                                'shape': shape,
                                'style': 'filled',
                                'fillcolor': 'lightblue'
                            })
                            node_counter += 1
                    
                    edges.append({
                        'from': node_map[from_node],
                        'to': node_map[to_node],
                        'label': label
                    })
        
        return {
            'type': 'digraph',
            'name': 'Generated Flowchart',
            'nodes': nodes,
            'edges': edges
        }
    
    def _parse_record_fields(self, fields: str) -> List[Union[str, Dict]]:
        """解析记录型节点字段"""
        field_parts = fields.split('|')
        structured_fields = []
        
        for field in field_parts:
            field = field.strip()
            if field.startswith('<') and '>' in field:
                # 带端口的字段: "<port_name>field_text"
                port_end = field.find('>')
                port_id = field[1:port_end]
                text = field[port_end+1:]
                structured_fields.append({'port': port_id, 'text': text})
            else:
                # 简单文本字段
                structured_fields.append(field)
        
        return structured_fields

# 全局流程图管理器实例
_global_flowchart_manager: Optional[FlowchartManager] = None

def get_flowchart_manager() -> FlowchartManager:
    """获取全局流程图管理器单例"""
    global _global_flowchart_manager
    if _global_flowchart_manager is None:
        _global_flowchart_manager = FlowchartManager()
    return _global_flowchart_manager