"""
Flow Chart Agent MCP Server
MCP (Model Context Protocol) 工具服务器
"""

from mcp.server.fastmcp import FastMCP
from pathlib import Path

from core.flowchart import get_flowchart_manager
from core.models import FLOWCHART_TEMPLATES
from utils.graphviz_utils import get_graphviz_renderer

# 创建MCP服务器实例
mcp = FastMCP("Flow Chart Agent")

# 获取全局管理器实例
flowchart_manager = get_flowchart_manager()
renderer = get_graphviz_renderer()

@mcp.tool(
    name="create_flowchart",
    description="Create a new flowchart from text description or use a template",
)
def create_flowchart(flowchart_id: str, description: str = "", template: str = "") -> str:
    """创建新流程图"""
    return flowchart_manager.create_flowchart(flowchart_id, description, template)

@mcp.tool(
    name="render_flowchart", 
    description="Render a flowchart to various formats (png, svg, pdf)",
)
def render_flowchart(flowchart_id: str, output_format: str = "png", output_dir: str = "./output") -> str:
    """渲染流程图"""
    flowchart = flowchart_manager.get_flowchart(flowchart_id)
    if flowchart is None:
        return f"Error: Flowchart '{flowchart_id}' not found"
    
    return renderer.render_flowchart(flowchart, flowchart_id, output_format, output_dir)

@mcp.tool(
    name="add_node",
    description="Add a new node to an existing flowchart",
)
def add_node(flowchart_id: str, node_id: str, label: str = "", shape: str = "box", 
             style: str = "filled", fillcolor: str = "lightblue") -> str:
    """添加节点"""
    return flowchart_manager.add_node(flowchart_id, node_id, label, shape, style, fillcolor)

@mcp.tool(
    name="add_edge",
    description="Add a new edge between nodes in a flowchart",
)
def add_edge(flowchart_id: str, from_node: str, to_node: str, label: str = "", 
             from_port: str = "", to_port: str = "") -> str:
    """添加连接"""
    return flowchart_manager.add_edge(flowchart_id, from_node, to_node, label, from_port, to_port)

@mcp.tool(
    name="remove_node",
    description="Remove a node and its associated edges from a flowchart",
)
def remove_node(flowchart_id: str, node_id: str) -> str:
    """删除节点"""
    return flowchart_manager.remove_node(flowchart_id, node_id)

@mcp.tool(
    name="list_flowcharts",
    description="List all available flowcharts",
)
def list_flowcharts() -> str:
    """列出所有流程图"""
    return flowchart_manager.list_flowcharts()

@mcp.tool(
    name="get_flowchart_info",
    description="Get detailed information about a specific flowchart",
)
def get_flowchart_info(flowchart_id: str) -> str:
    """获取流程图详细信息"""
    return flowchart_manager.get_flowchart_info(flowchart_id)

@mcp.tool(
    name="list_templates",
    description="List all available flowchart templates",
)
def list_templates() -> str:
    """列出所有可用模板"""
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
    """导出流程图为JSON"""
    return flowchart_manager.export_flowchart(flowchart_id, output_dir)

@mcp.tool(
    name="import_flowchart",
    description="Import flowchart data from JSON file",
)
def import_flowchart(flowchart_id: str, json_file_path: str) -> str:
    """从JSON文件导入流程图"""
    return flowchart_manager.import_flowchart(flowchart_id, json_file_path)

@mcp.tool(
    name="add_record_node",
    description="Add a record-type node with multiple fields to a flowchart",
)
def add_record_node(flowchart_id: str, node_id: str, fields: str, 
                   style: str = "filled", fillcolor: str = "lightblue") -> str:
    """添加记录型节点
    
    Args:
        flowchart_id: 流程图ID
        node_id: 节点ID
        fields: 字段定义，格式: "field1|field2|<port>field3"
        style: 节点样式 (默认: filled)
        fillcolor: 填充颜色 (默认: lightblue)
    """
    return flowchart_manager.add_record_node(flowchart_id, node_id, fields, style, fillcolor)

@mcp.tool(
    name="update_record_node", 
    description="Update fields in an existing record node",
)
def update_record_node(flowchart_id: str, node_id: str, fields: str) -> str:
    """更新记录型节点
    
    Args:
        flowchart_id: 流程图ID
        node_id: 记录节点ID
        fields: 新字段定义，格式: "field1|field2|<port>field3"
    """
    return flowchart_manager.update_record_node(flowchart_id, node_id, fields)

@mcp.tool(
    name="get_graphviz_code",
    description="Get the Graphviz DOT code for a flowchart",
)
def get_graphviz_code(flowchart_id: str) -> str:
    """获取流程图的Graphviz DOT代码"""
    flowchart = flowchart_manager.get_flowchart(flowchart_id)
    if flowchart is None:
        return f"Error: Flowchart '{flowchart_id}' not found"
    
    try:
        dot_code = renderer.get_graphviz_code(flowchart)
        return f"Graphviz DOT code for '{flowchart_id}':\n\n{dot_code}"
    except Exception as e:
        return f"Error generating Graphviz code: {str(e)}"

def get_mcp_server() -> FastMCP:
    """获取MCP服务器实例"""
    return mcp