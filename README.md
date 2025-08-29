# 流程图代理 (Flow Chart Agent)

一个基于MCP（Model Context Protocol）协议和Graphviz的智能流程图生成代理，支持自然语言描述创建流程图并导出多种格式。

## 🌟 特性

### 核心功能
- **智能解析**: 支持自然语言文本描述自动生成流程图
- **模板支持**: 内置多种常用流程图模板
- **可视化**: 支持PNG、SVG、PDF等多种输出格式

### 节点类型
- **椭圆形**: 开始/结束节点
- **矩形**: 处理步骤节点
- **菱形**: 决策/判断节点
- **圆柱形**: 数据库/存储节点
- **平行四边形**: 输入/输出节点

### 输出格式
- **图片格式**: PNG, SVG, PDF, PS格式
- **数据格式**: JSON格式（用于数据交换）
- **代码格式**: Graphviz DOT源代码

### 可用的MCP工具
本代理提供以下11个MCP工具:

1. `create_flowchart` - 创建流程图
2. `render_flowchart` - 渲染流程图
3. `add_node` - 添加节点
4. `add_edge` - 添加连接
5. `remove_node` - 删除节点
6. `list_flowcharts` - 列出所有流程图
7. `get_flowchart_info` - 获取流程图详细信息
8. `list_templates` - 查看模板列表
9. `export_flowchart` - 导出为JSON
10. `import_flowchart` - 从JSON导入
11. `get_graphviz_code` - 获取Graphviz代码

## 🚀 安装依赖

项目依赖在 `pyproject.toml` 中定义：

```toml
dependencies = [
    "graphviz>=0.21",
    "mcp[cli]>=1.13.1",
]
```

安装方法：
```bash
# 使用uv安装（推荐）
uv sync

# 或使用pip安装
pip install graphviz mcp[cli]
```

## 📖 使用方法

### 基础用法

```python
# 创建基础流程图
create_flowchart("my_flow", template="basic_process")

# 使用文本描述创建
text_desc = """
Start -> Process Input: validate
Process Input -> Save Data: valid
Process Input -> Error Handler: invalid
Save Data -> End
Error Handler -> End
"""
create_flowchart("custom_flow", description=text_desc)

# 渲染为图片
render_flowchart("my_flow", "png", "./output")
```

### 高级操作

```python
# 添加节点
add_node("my_flow", "audit", "Audit Log", "cylinder", "filled", "yellow")

# 添加连接
add_edge("my_flow", "process", "audit", "log data")

# 获取详细信息
get_flowchart_info("my_flow")
```

## 📂 项目结构

- `main.py` - 主要MCP服务器和工具定义
- `test_flowchart.py` - 测试用例文件
- `demo.py` - 演示脚本
- `pyproject.toml` - 项目依赖配置

## 🧪 运行测试

```bash
# 运行测试用例
python test_flowchart.py

# 运行演示脚本
python demo.py
```

## 🔧 MCP服务器启动

```bash
# 启动MCP服务器
python main.py
```

## 📝 文本描述语法

支持简洁的箭头语法来描述流程：

```
开始节点 -> 目标节点: 连接标签
```

### 语法规则

- **节点识别**: 
  - 包含"Start"或"End"的节点自动识别为椭圆形
  - 包含"?"的节点自动识别为菱形决策节点
  - 其他节点默认为矩形处理节点

- **连接语法**: `节点A -> 节点B: 连接描述`

- **示例**:
```
Start -> Login Page: 用户访问
Login Page -> Validate?: 提交凭据
Validate? -> Dashboard: 验证成功
Validate? -> Error Page: 验证失败
Error Page -> Login Page: 重试
Dashboard -> End: 退出登录
```

## 🎨 可用模板

### basic_process
- **描述**: 基础的开始-处理-结束流程
- **节点数**: 3个节点，2个连接
- **适用**: 简单的线性流程

### decision_flow  
- **描述**: 包含决策判断的分支流程
- **节点数**: 5个节点，4个连接
- **适用**: 需要条件判断的业务流程

## 🎯 节点形状说明

- `ellipse` - 椭圆形（用于开始/结束）
- `box` - 矩形（用于处理步骤）
- `diamond` - 菱形（用于决策判断）
- `cylinder` - 圆柱形（用于数据存储）
- `parallelogram` - 平行四边形（用于输入输出）

## 📤 输出格式

- **图片格式**: PNG, SVG, PDF, PS
- **数据格式**: JSON（包含完整结构数据）
- **源码格式**: Graphviz DOT代码

## 🎉 示例演示

运行 `python demo.py` 查看完整的功能演示，包括：

1. 模板使用演示
2. 文本描述创建流程图
3. 节点和连接的动态添加
4. 多种格式导出
5. 高级工作流示例

演示将在 `./demo_output/` 目录生成示例文件。

## 📋 注意事项

- 确保系统已安装Graphviz软件包
- 输出目录会自动创建
- JSON导入时会验证数据格式完整性
- 节点ID在同一流程图中必须唯一

## 🌐 SSE实时通信功能

### 启动SSE服务器
```bash
# 使用专用启动脚本（推荐）
python start_sse_server.py

# 或使用主程序
python main.py --transport sse --port 8000 --host localhost
```

### SSE端点
- **事件流**: `http://localhost:8000/events` - SSE事件流
- **API接口**: `http://localhost:8000/api/flowcharts` - REST API

### 实时事件类型
- `connection` - 客户端连接确认
- `heartbeat` - 心跳检测
- `flowchart_created` - 流程图创建
- `node_added` - 节点添加
- `edge_added` - 连接添加
- `node_removed` - 节点删除
- `flowchart_rendered` - 流程图渲染

### 客户端示例

#### Web客户端
打开 `web_client.html` 查看实时Web界面，包含：
- 实时事件监控
- 连接状态显示
- 流程图列表展示
- 自动重连机制

#### Python客户端
```bash
python sse_client_demo.py
```

#### 集成测试
```bash
python test_sse_integration.py
```

### SSE客户端连接示例（JavaScript）
```javascript
const eventSource = new EventSource('http://localhost:8000/events');

eventSource.onmessage = function(event) {
    const data = JSON.parse(event.data);
    console.log('事件类型:', data.type);
    console.log('事件数据:', data.data);
};
```

### SSE客户端连接示例（Python）
```python
import asyncio
import aiohttp

async def listen_sse():
    async with aiohttp.ClientSession() as session:
        async with session.get('http://localhost:8000/events') as response:
            async for line in response.content:
                if line.startswith(b'data: '):
                    data = json.loads(line[6:].decode())
                    print(f"收到事件: {data}")
```

## 🛠️ 技术栈

- **Python 3.10+**: 主要编程语言
- **Graphviz**: 图形可视化引擎
- **MCP**: Model Context Protocol协议
- **FastMCP**: MCP服务器框架
- **SSE**: Server-Sent Events实时通信
- **aiohttp**: 异步HTTP客户端