from mcp.server.fastmcp import FastMCP
import graphviz
import os
import re
from typing import Dict, List, Optional, Union
import json
from pathlib import Path
import time
from queue import Queue
from dataclasses import dataclass

mcp = FastMCP("Flow Chart Agent")

# Global storage for flowcharts
flowcharts: Dict[str, Dict] = {}

# SSE event queue for real-time updates
sse_event_queue = Queue()

@dataclass
class SSEEvent:
    event_type: str
    data: dict
    timestamp: float = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()

# Flowchart templates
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

def format_record_label(fields: List[Union[str, Dict]]) -> str:
    """Format fields for a record-type node label."""
    if not fields:
        return ""
    
    formatted_fields = []
    for field in fields:
        if isinstance(field, dict):
            # Field with port identifier
            port_id = field.get('port', '')
            text = field.get('text', '')
            if port_id:
                formatted_fields.append(f"<{port_id}>{text}")
            else:
                formatted_fields.append(text)
        else:
            # Simple text field
            formatted_fields.append(str(field))
    
    return '|'.join(formatted_fields)

def broadcast_sse_event(event_type: str, data: dict):
    """Broadcast an event to all SSE clients."""
    event = SSEEvent(event_type=event_type, data=data)
    sse_event_queue.put(event)

# 简化版本：移除SSE相关的FastMCP装饰器，使用基础HTTP服务器
def create_sse_server():
    """创建基础的SSE HTTP服务器"""
    from http.server import HTTPServer, BaseHTTPRequestHandler
    import json
    
    class SSEHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == '/events':
                self.handle_sse()
            elif self.path == '/api/flowcharts':
                self.handle_api_flowcharts()
            elif self.path.startswith('/api/flowcharts/'):
                self.handle_api_flowchart_detail()
            else:
                self.send_error(404)
        
        def do_POST(self):
            if self.path.startswith('/api/flowcharts/') and self.path.endswith('/render'):
                self.handle_api_render()
            else:
                self.send_error(404)
        
        def handle_sse(self):
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'keep-alive')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            # 发送连接确认
            self.send_sse_event({
                "type": "connection",
                "data": {
                    "message": "Connected to Flow Chart Agent",
                    "timestamp": time.time(),
                    "available_flowcharts": list(flowcharts.keys())
                }
            })
            
            # 持续发送事件
            last_heartbeat = time.time()
            try:
                while True:
                    # 检查新事件
                    if not sse_event_queue.empty():
                        try:
                            event = sse_event_queue.get_nowait()
                            self.send_sse_event({
                                "type": event.event_type,
                                "data": event.data,
                                "timestamp": event.timestamp
                            })
                        except:
                            pass
                    
                    # 心跳检测
                    current_time = time.time()
                    if current_time - last_heartbeat > 30:
                        self.send_sse_event({
                            "type": "heartbeat",
                            "data": {"timestamp": current_time}
                        })
                        last_heartbeat = current_time
                    
                    time.sleep(1)
            except:
                pass
        
        def send_sse_event(self, event_data):
            try:
                data = json.dumps(event_data, ensure_ascii=False)
                self.wfile.write(f"data: {data}\n\n".encode('utf-8'))
                self.wfile.flush()
            except:
                pass
        
        def handle_api_flowcharts(self):
            response_data = {
                "flowcharts": {
                    fc_id: {
                        "name": fc_data.get("name", fc_id),
                        "nodes": len(fc_data.get("nodes", [])),
                        "edges": len(fc_data.get("edges", [])),
                        "type": fc_data.get("type", "digraph")
                    }
                    for fc_id, fc_data in flowcharts.items()
                }
            }
            self.send_json_response(response_data)
        
        def handle_api_flowchart_detail(self):
            flowchart_id = self.path.split('/')[-1]
            if flowchart_id not in flowcharts:
                self.send_json_response({"error": f"Flowchart '{flowchart_id}' not found"}, 404)
                return
            self.send_json_response({"flowchart": flowcharts[flowchart_id]})
        
        def handle_api_render(self):
            flowchart_id = self.path.split('/')[-2]
            if flowchart_id not in flowcharts:
                self.send_json_response({"error": f"Flowchart '{flowchart_id}' not found"}, 404)
                return
            
            try:
                dot = create_graphviz_from_data(flowcharts[flowchart_id])
                dot.format = "png"
                output_data = dot.pipe()
                
                broadcast_sse_event("flowchart_rendered", {
                    "flowchart_id": flowchart_id,
                    "format": "png",
                    "size": len(output_data)
                })
                
                self.send_json_response({
                    "success": True,
                    "format": "png",
                    "size": len(output_data)
                })
            except Exception as e:
                self.send_json_response({"error": str(e)}, 500)
        
        def send_json_response(self, data, status=200):
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            response = json.dumps(data, ensure_ascii=False).encode('utf-8')
            self.wfile.write(response)
        
        def log_message(self, format_string, *args):
            # 禁用日志输出
            return
    
    return HTTPServer, SSEHandler

def create_graphviz_from_data(flowchart_data: Dict) -> graphviz.Digraph | graphviz.Graph:
    """Create a graphviz object from flowchart data."""
    graph_type = flowchart_data.get('type', 'digraph')
    name = flowchart_data.get('name', 'flowchart')
    
    if graph_type == 'digraph':
        dot = graphviz.Digraph(name=name, comment=name)
    else:
        dot = graphviz.Graph(name=name, comment=name)
    
    # Set default attributes
    dot.attr(rankdir='TB', size='8,10')
    dot.attr('node', fontname='Arial', fontsize='10')
    dot.attr('edge', fontname='Arial', fontsize='9')
    
    # Add nodes
    for node in flowchart_data.get('nodes', []):
        node_id = node['id']
        shape = node.get('shape', 'box')
        style = node.get('style', '')
        fillcolor = node.get('fillcolor', '')
        
        # Handle record nodes with multiple fields
        if shape == 'record' and 'fields' in node:
            label = format_record_label(node['fields'])
        else:
            label = node.get('label', node_id)
        
        attrs = {'label': label, 'shape': shape}
        if style:
            attrs['style'] = style
        if fillcolor:
            attrs['fillcolor'] = fillcolor
            
        dot.node(node_id, **attrs)
    
    # Add edges
    for edge in flowchart_data.get('edges', []):
        from_node = edge['from']
        to_node = edge['to']
        label = edge.get('label', '')
        
        # Support for port-based connections in record nodes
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
    
    return dot

def parse_text_to_flowchart(text: str) -> Dict:
    """Parse natural language text to create a flowchart structure."""
    # Simple parser for basic flowchart syntax
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    nodes = []
    edges = []
    
    node_counter = 1
    node_map = {}
    
    for line in lines:
        if '->' in line:
            # Edge definition: "NodeA -> NodeB: label"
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
                
                # Add nodes if not exists
                for node_name in [from_node, to_node]:
                    if node_name not in node_map:
                        node_id = f"node_{node_counter}"
                        node_map[node_name] = node_id
                        
                        # Determine node shape based on content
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

@mcp.tool(
    name="create_flowchart",
    description="Create a new flowchart from text description or use a template",
)
def create_flowchart(flowchart_id: str, description: str = "", template: str = "") -> str:
    """Create a new flowchart either from description or template."""
    if template and template in FLOWCHART_TEMPLATES:
        flowchart_data = FLOWCHART_TEMPLATES[template].copy()
        flowchart_data['name'] = flowchart_id
    elif description:
        flowchart_data = parse_text_to_flowchart(description)
        flowchart_data['name'] = flowchart_id
    else:
        return f"Error: Either description or valid template ({', '.join(FLOWCHART_TEMPLATES.keys())}) must be provided"
    
    flowcharts[flowchart_id] = flowchart_data
    
    # Broadcast SSE event
    broadcast_sse_event("flowchart_created", {
        "flowchart_id": flowchart_id,
        "name": flowchart_data.get('name', flowchart_id),
        "nodes": len(flowchart_data['nodes']),
        "edges": len(flowchart_data['edges']),
        "template": template if template else None
    })
    
    return f"Flowchart '{flowchart_id}' created successfully with {len(flowchart_data['nodes'])} nodes and {len(flowchart_data['edges'])} edges"

@mcp.tool(
    name="render_flowchart",
    description="Render a flowchart to various formats (png, svg, pdf)",
)
def render_flowchart(flowchart_id: str, output_format: str = "png", output_dir: str = "./output") -> str:
    """Render a flowchart to the specified format."""
    if flowchart_id not in flowcharts:
        return f"Error: Flowchart '{flowchart_id}' not found"
    
    try:
        # Create output directory if it doesn't exist
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # Create graphviz object
        dot = create_graphviz_from_data(flowcharts[flowchart_id])
        
        # Set output format
        dot.format = output_format.lower()
        
        # Render the flowchart
        output_file = dot.render(filename=f"{flowchart_id}", directory=output_dir, cleanup=True)
        
        return f"Flowchart '{flowchart_id}' rendered successfully to {output_file}"
    except Exception as e:
        return f"Error rendering flowchart: {str(e)}"

@mcp.tool(
    name="add_node",
    description="Add a new node to an existing flowchart",
)
def add_node(flowchart_id: str, node_id: str, label: str = "", shape: str = "box", 
             style: str = "filled", fillcolor: str = "lightblue") -> str:
    """Add a new node to an existing flowchart."""
    if flowchart_id not in flowcharts:
        return f"Error: Flowchart '{flowchart_id}' not found"
    
    # Check if node already exists
    existing_nodes = [node['id'] for node in flowcharts[flowchart_id]['nodes']]
    if node_id in existing_nodes:
        return f"Error: Node '{node_id}' already exists in flowchart '{flowchart_id}'"
    
    new_node = {
        'id': node_id,
        'label': label or node_id,
        'shape': shape,
        'style': style,
        'fillcolor': fillcolor
    }
    
    flowcharts[flowchart_id]['nodes'].append(new_node)
    
    # Broadcast SSE event
    broadcast_sse_event("node_added", {
        "flowchart_id": flowchart_id,
        "node": new_node
    })
    
    return f"Node '{node_id}' added to flowchart '{flowchart_id}' successfully"

@mcp.tool(
    name="add_edge",
    description="Add a new edge between nodes in a flowchart",
)
def add_edge(flowchart_id: str, from_node: str, to_node: str, label: str = "", 
             from_port: str = "", to_port: str = "") -> str:
    """Add a new edge between two nodes in a flowchart."""
    if flowchart_id not in flowcharts:
        return f"Error: Flowchart '{flowchart_id}' not found"
    
    # Check if nodes exist
    existing_nodes = [node['id'] for node in flowcharts[flowchart_id]['nodes']]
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
    
    flowcharts[flowchart_id]['edges'].append(new_edge)
    
    # Broadcast SSE event
    broadcast_sse_event("edge_added", {
        "flowchart_id": flowchart_id,
        "edge": new_edge
    })
    
    return f"Edge from '{from_node}' to '{to_node}' added to flowchart '{flowchart_id}' successfully"

@mcp.tool(
    name="remove_node",
    description="Remove a node and its associated edges from a flowchart",
)
def remove_node(flowchart_id: str, node_id: str) -> str:
    """Remove a node and all its associated edges from a flowchart."""
    if flowchart_id not in flowcharts:
        return f"Error: Flowchart '{flowchart_id}' not found"
    
    # Remove the node
    original_node_count = len(flowcharts[flowchart_id]['nodes'])
    flowcharts[flowchart_id]['nodes'] = [node for node in flowcharts[flowchart_id]['nodes'] 
                                         if node['id'] != node_id]
    
    if len(flowcharts[flowchart_id]['nodes']) == original_node_count:
        return f"Error: Node '{node_id}' not found in flowchart '{flowchart_id}'"
    
    # Remove associated edges
    original_edge_count = len(flowcharts[flowchart_id]['edges'])
    flowcharts[flowchart_id]['edges'] = [edge for edge in flowcharts[flowchart_id]['edges']
                                         if edge['from'] != node_id and edge['to'] != node_id]
    
    removed_edges = original_edge_count - len(flowcharts[flowchart_id]['edges'])
    
    # Broadcast SSE event
    broadcast_sse_event("node_removed", {
        "flowchart_id": flowchart_id,
        "node_id": node_id,
        "removed_edges": removed_edges
    })
    
    return f"Node '{node_id}' and {removed_edges} associated edges removed from flowchart '{flowchart_id}' successfully"

@mcp.tool(
    name="list_flowcharts",
    description="List all available flowcharts",
)
def list_flowcharts() -> str:
    """List all available flowcharts with their basic information."""
    if not flowcharts:
        return "No flowcharts available"
    
    result = "Available flowcharts:\n"
    for fc_id, fc_data in flowcharts.items():
        node_count = len(fc_data.get('nodes', []))
        edge_count = len(fc_data.get('edges', []))
        result += f"- {fc_id}: {node_count} nodes, {edge_count} edges\n"
    
    return result.strip()

@mcp.tool(
    name="get_flowchart_info",
    description="Get detailed information about a specific flowchart",
)
def get_flowchart_info(flowchart_id: str) -> str:
    """Get detailed information about a specific flowchart."""
    if flowchart_id not in flowcharts:
        return f"Error: Flowchart '{flowchart_id}' not found"
    
    fc_data = flowcharts[flowchart_id]
    result = f"Flowchart: {flowchart_id}\n"
    result += f"Type: {fc_data.get('type', 'unknown')}\n"
    result += f"Name: {fc_data.get('name', 'unknown')}\n"
    result += f"Nodes ({len(fc_data.get('nodes', []))}):\n"
    
    for node in fc_data.get('nodes', []):
        result += f"  - {node['id']}: {node['label']} ({node.get('shape', 'box')})\n"
    
    result += f"Edges ({len(fc_data.get('edges', []))}):\n"
    for edge in fc_data.get('edges', []):
        label = f" [{edge['label']}]" if edge.get('label') else ""
        result += f"  - {edge['from']} -> {edge['to']}{label}\n"
    
    return result.strip()

@mcp.tool(
    name="list_templates",
    description="List all available flowchart templates",
)
def list_templates() -> str:
    """List all available flowchart templates."""
    result = "Available templates:\n"
    for template_id, template_data in FLOWCHART_TEMPLATES.items():
        result += f"- {template_id}: {template_data['name']}\n"
        result += f"  Nodes: {len(template_data['nodes'])}, Edges: {len(template_data['edges'])}\n"
    
    return result.strip()

@mcp.tool(
    name="export_flowchart",
    description="Export flowchart data to JSON format",
)
def export_flowchart(flowchart_id: str, output_dir: str = "./output") -> str:
    """Export flowchart data to JSON format."""
    if flowchart_id not in flowcharts:
        return f"Error: Flowchart '{flowchart_id}' not found"
    
    try:
        # Create output directory if it doesn't exist
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        output_file = Path(output_dir) / f"{flowchart_id}.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(flowcharts[flowchart_id], f, indent=2, ensure_ascii=False)
        
        return f"Flowchart '{flowchart_id}' exported to {output_file}"
    except Exception as e:
        return f"Error exporting flowchart: {str(e)}"

@mcp.tool(
    name="import_flowchart",
    description="Import flowchart data from JSON file",
)
def import_flowchart(flowchart_id: str, json_file_path: str) -> str:
    """Import flowchart data from JSON file."""
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            flowchart_data = json.load(f)
        
        # Validate basic structure
        required_keys = ['type', 'name', 'nodes', 'edges']
        if not all(key in flowchart_data for key in required_keys):
            return f"Error: Invalid flowchart JSON format. Required keys: {required_keys}"
        
        flowcharts[flowchart_id] = flowchart_data
        return f"Flowchart '{flowchart_id}' imported successfully from {json_file_path}"
    except FileNotFoundError:
        return f"Error: File '{json_file_path}' not found"
    except json.JSONDecodeError as e:
        return f"Error: Invalid JSON format - {str(e)}"
    except Exception as e:
        return f"Error importing flowchart: {str(e)}"

@mcp.tool(
    name="add_record_node",
    description="Add a record-type node with multiple fields to a flowchart",
)
def add_record_node(flowchart_id: str, node_id: str, fields: str, 
                   style: str = "filled", fillcolor: str = "lightblue") -> str:
    """Add a record-type node with multiple fields to a flowchart.
    
    Args:
        flowchart_id: The ID of the flowchart
        node_id: The ID of the new node
        fields: Field definitions, format: "field1|field2|<port>field3"
        style: Node style (default: filled)
        fillcolor: Fill color (default: lightblue)
    """
    if flowchart_id not in flowcharts:
        return f"Error: Flowchart '{flowchart_id}' not found"
    
    # Check if node already exists
    existing_nodes = [node['id'] for node in flowcharts[flowchart_id]['nodes']]
    if node_id in existing_nodes:
        return f"Error: Node '{node_id}' already exists in flowchart '{flowchart_id}'"
    
    # Parse fields string into structured format
    field_parts = fields.split('|')
    structured_fields = []
    
    for field in field_parts:
        field = field.strip()
        if field.startswith('<') and '>' in field:
            # Field with port: "<port_name>field_text"
            port_end = field.find('>')
            port_id = field[1:port_end]
            text = field[port_end+1:]
            structured_fields.append({'port': port_id, 'text': text})
        else:
            # Simple text field
            structured_fields.append(field)
    
    new_node = {
        'id': node_id,
        'shape': 'record',
        'fields': structured_fields,
        'style': style,
        'fillcolor': fillcolor
    }
    
    flowcharts[flowchart_id]['nodes'].append(new_node)
    return f"Record node '{node_id}' with {len(structured_fields)} fields added to flowchart '{flowchart_id}' successfully"

@mcp.tool(
    name="update_record_node",
    description="Update fields in an existing record node",
)
def update_record_node(flowchart_id: str, node_id: str, fields: str) -> str:
    """Update the fields of an existing record node.
    
    Args:
        flowchart_id: The ID of the flowchart
        node_id: The ID of the record node to update
        fields: New field definitions, format: "field1|field2|<port>field3"
    """
    if flowchart_id not in flowcharts:
        return f"Error: Flowchart '{flowchart_id}' not found"
    
    # Find the node
    node_found = False
    for node in flowcharts[flowchart_id]['nodes']:
        if node['id'] == node_id:
            if node.get('shape') != 'record':
                return f"Error: Node '{node_id}' is not a record node"
            
            # Parse new fields
            field_parts = fields.split('|')
            structured_fields = []
            
            for field in field_parts:
                field = field.strip()
                if field.startswith('<') and '>' in field:
                    port_end = field.find('>')
                    port_id = field[1:port_end]
                    text = field[port_end+1:]
                    structured_fields.append({'port': port_id, 'text': text})
                else:
                    structured_fields.append(field)
            
            node['fields'] = structured_fields
            node_found = True
            break
    
    if not node_found:
        return f"Error: Node '{node_id}' not found in flowchart '{flowchart_id}'"
    
    return f"Record node '{node_id}' updated with {len(structured_fields)} fields successfully"

@mcp.tool(
    name="get_graphviz_code",
    description="Get the Graphviz DOT code for a flowchart",
)
def get_graphviz_code(flowchart_id: str) -> str:
    """Get the Graphviz DOT code for a flowchart."""
    if flowchart_id not in flowcharts:
        return f"Error: Flowchart '{flowchart_id}' not found"
    
    try:
        dot = create_graphviz_from_data(flowcharts[flowchart_id])
        return f"Graphviz DOT code for '{flowchart_id}':\n\n{dot.source}"
    except Exception as e:
        return f"Error generating Graphviz code: {str(e)}"

if __name__ == "__main__":
    import argparse
    import sys
    
    parser = argparse.ArgumentParser(description='Flow Chart Agent MCP Server')
    parser.add_argument('--transport', choices=['stdio', 'sse', 'streamable-http'], 
                       default='sse', help='Transport protocol (default: sse)')
    parser.add_argument('--port', type=int, default=8000, 
                       help='Port for SSE server (default: 8000)')
    parser.add_argument('--host', default='localhost',
                       help='Host for SSE server (default: localhost)')
    parser.add_argument('--mount-path', default='/sse',
                       help='Mount path for SSE endpoint (default: /sse)')
    
    # If no arguments provided and not running in interactive mode, default to SSE
    if len(sys.argv) == 1 and not sys.stdin.isatty():
        args = parser.parse_args(['--transport', 'stdio'])
    else:
        args = parser.parse_args()
    
    print(f"Starting Flow Chart Agent MCP Server...")
    print(f"Transport: {args.transport}")
    
    if args.transport == 'sse':
        print(f"SSE Server running on http://{args.host}:{args.port}/events")
        print(f"API endpoints available at http://{args.host}:{args.port}/api/")
        print("Press Ctrl+C to stop the server")
        
        # 启动独立的SSE服务器
        import threading
        
        HTTPServer, SSEHandler = create_sse_server()
        server = HTTPServer((args.host, args.port), SSEHandler)
        
        # 在后台线程中运行MCP服务器（用于工具调用）
        def run_mcp():
            mcp.run(transport='stdio')
        
        mcp_thread = threading.Thread(target=run_mcp, daemon=True)
        mcp_thread.start()
        
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server...")
            server.shutdown()
    else:
        mcp.run(transport=args.transport)