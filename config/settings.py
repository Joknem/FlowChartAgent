"""
Flow Chart Agent Settings
配置管理
"""

import os
from dataclasses import dataclass
from typing import Dict, Any, Optional

@dataclass
class ServerSettings:
    """服务器配置"""
    host: str = 'localhost'
    port: int = 8000
    transport: str = 'sse'  # 'stdio', 'sse', 'streamable-http'
    mount_path: str = '/sse'
    
    def get_server_url(self) -> str:
        """获取服务器URL"""
        return f"http://{self.host}:{self.port}"
    
    def get_sse_url(self) -> str:
        """获取SSE端点URL"""
        return f"{self.get_server_url()}/events"
    
    def get_api_url(self) -> str:
        """获取API端点URL"""
        return f"{self.get_server_url()}/api"

@dataclass 
class GraphvizSettings:
    """Graphviz渲染配置"""
    default_format: str = 'png'
    output_dir: str = './output'
    
    # 默认图形属性
    graph_attrs: Dict[str, str] = None
    node_attrs: Dict[str, str] = None
    edge_attrs: Dict[str, str] = None
    
    def __post_init__(self):
        if self.graph_attrs is None:
            self.graph_attrs = {
                'rankdir': 'TB',
                'size': '8,10'
            }
        if self.node_attrs is None:
            self.node_attrs = {
                'fontname': 'Arial',
                'fontsize': '10'
            }
        if self.edge_attrs is None:
            self.edge_attrs = {
                'fontname': 'Arial',
                'fontsize': '9'
            }

@dataclass
class EventSettings:
    """事件系统配置"""
    heartbeat_interval: int = 30  # 心跳间隔（秒）
    max_event_queue_size: int = 1000  # 最大事件队列长度
    enable_client_tracking: bool = True  # 是否启用客户端跟踪

@dataclass
class FlowchartSettings:
    """流程图配置"""
    default_node_shape: str = 'box'
    default_node_style: str = 'filled'
    default_node_color: str = 'lightblue'
    max_flowcharts: int = 100  # 最大流程图数量
    
    # 自动节点形状识别
    auto_shape_keywords: Dict[str, str] = None
    
    def __post_init__(self):
        if self.auto_shape_keywords is None:
            self.auto_shape_keywords = {
                'start': 'ellipse',
                'end': 'ellipse',
                'begin': 'ellipse',
                'finish': 'ellipse',
                'decision': 'diamond',
                'choice': 'diamond',
                '?': 'diamond',
                'database': 'cylinder',
                'db': 'cylinder',
                'storage': 'cylinder',
                'input': 'parallelogram',
                'output': 'parallelogram'
            }

@dataclass
class Settings:
    """全局配置"""
    server: ServerSettings
    graphviz: GraphvizSettings
    events: EventSettings
    flowchart: FlowchartSettings
    
    # 调试和日志
    debug: bool = False
    log_level: str = 'INFO'  # 'DEBUG', 'INFO', 'WARNING', 'ERROR'
    
    @classmethod
    def load_from_env(cls) -> 'Settings':
        """从环境变量加载配置"""
        return cls(
            server=ServerSettings(
                host=os.getenv('MCP_SSE_HOST', 'localhost'),
                port=int(os.getenv('MCP_SSE_PORT', '8000')),
                transport=os.getenv('MCP_TRANSPORT', 'sse'),
                mount_path=os.getenv('MCP_MOUNT_PATH', '/sse')
            ),
            graphviz=GraphvizSettings(
                default_format=os.getenv('GRAPHVIZ_FORMAT', 'png'),
                output_dir=os.getenv('GRAPHVIZ_OUTPUT_DIR', './output')
            ),
            events=EventSettings(
                heartbeat_interval=int(os.getenv('HEARTBEAT_INTERVAL', '30')),
                max_event_queue_size=int(os.getenv('MAX_EVENT_QUEUE_SIZE', '1000')),
                enable_client_tracking=os.getenv('ENABLE_CLIENT_TRACKING', 'true').lower() == 'true'
            ),
            flowchart=FlowchartSettings(
                default_node_shape=os.getenv('DEFAULT_NODE_SHAPE', 'box'),
                default_node_style=os.getenv('DEFAULT_NODE_STYLE', 'filled'),
                default_node_color=os.getenv('DEFAULT_NODE_COLOR', 'lightblue'),
                max_flowcharts=int(os.getenv('MAX_FLOWCHARTS', '100'))
            ),
            debug=os.getenv('DEBUG', 'false').lower() == 'true',
            log_level=os.getenv('LOG_LEVEL', 'INFO').upper()
        )
    
    @classmethod
    def create_default(cls) -> 'Settings':
        """创建默认配置"""
        return cls(
            server=ServerSettings(),
            graphviz=GraphvizSettings(),
            events=EventSettings(),
            flowchart=FlowchartSettings(),
            debug=False,
            log_level='INFO'
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'server': {
                'host': self.server.host,
                'port': self.server.port,
                'transport': self.server.transport,
                'mount_path': self.server.mount_path,
                'server_url': self.server.get_server_url(),
                'sse_url': self.server.get_sse_url(),
                'api_url': self.server.get_api_url()
            },
            'graphviz': {
                'default_format': self.graphviz.default_format,
                'output_dir': self.graphviz.output_dir,
                'graph_attrs': self.graphviz.graph_attrs,
                'node_attrs': self.graphviz.node_attrs,
                'edge_attrs': self.graphviz.edge_attrs
            },
            'events': {
                'heartbeat_interval': self.events.heartbeat_interval,
                'max_event_queue_size': self.events.max_event_queue_size,
                'enable_client_tracking': self.events.enable_client_tracking
            },
            'flowchart': {
                'default_node_shape': self.flowchart.default_node_shape,
                'default_node_style': self.flowchart.default_node_style,
                'default_node_color': self.flowchart.default_node_color,
                'max_flowcharts': self.flowchart.max_flowcharts,
                'auto_shape_keywords': self.flowchart.auto_shape_keywords
            },
            'debug': self.debug,
            'log_level': self.log_level
        }

# 全局配置实例
_global_settings: Optional[Settings] = None

def get_settings() -> Settings:
    """获取全局配置单例"""
    global _global_settings
    if _global_settings is None:
        _global_settings = Settings.load_from_env()
    return _global_settings

def set_settings(settings: Settings) -> None:
    """设置全局配置"""
    global _global_settings
    _global_settings = settings

def reset_settings() -> None:
    """重置配置为默认值"""
    global _global_settings
    _global_settings = Settings.create_default()

def update_settings(**kwargs) -> None:
    """更新配置参数"""
    settings = get_settings()
    
    # 更新服务器配置
    if 'host' in kwargs:
        settings.server.host = kwargs['host']
    if 'port' in kwargs:
        settings.server.port = kwargs['port']
    if 'transport' in kwargs:
        settings.server.transport = kwargs['transport']
    
    # 更新其他配置...
    if 'debug' in kwargs:
        settings.debug = kwargs['debug']
    if 'log_level' in kwargs:
        settings.log_level = kwargs['log_level']