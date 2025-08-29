#!/usr/bin/env python3
"""
Flow Chart Agent Demo Script
Demonstrates the key functionality of the MCP-based flowchart automation agent
"""

import sys
from pathlib import Path

# Add the current directory to Python path
sys.path.append(str(Path(__file__).parent))

from main import (
    create_flowchart, render_flowchart, add_node, add_edge,
    get_flowchart_info, list_templates, get_graphviz_code, flowcharts,
    list_flowcharts, export_flowchart
)

def demo_basic_usage():
    """Demonstrate basic flowchart creation and rendering"""
    print("🚀 Flow Chart Agent Demo")
    print("=" * 50)
    
    # Clear any existing flowcharts
    flowcharts.clear()
    
    print("\n1. 📋 Available Templates:")
    print(list_templates())
    
    print("\n2. 🎨 Creating a Decision Flow from Template:")
    result = create_flowchart("demo_decision", template="decision_flow")
    print(f"   → {result}")
    
    print("\n3. 📝 Creating a Flowchart from Text Description:")
    text_desc = """
    Start -> Login: user input
    Login -> Validate Credentials: submit
    Validate Credentials -> Dashboard: success
    Validate Credentials -> Error Page: failure
    Error Page -> Login: retry
    Dashboard -> End
    """
    
    result = create_flowchart("demo_login", description=text_desc)
    print(f"   → {result}")
    
    print("\n4. 📊 Current Flowcharts:")
    print(list_flowcharts())
    
    print("\n5. 🔍 Detailed Info for Login Flow:")
    info = get_flowchart_info("demo_login")
    print(info)
    
    print("\n6. ➕ Adding a New Node and Edge:")
    add_result = add_node("demo_login", "audit_log", "Audit Log", "cylinder", "filled", "lightyellow")
    print(f"   → {add_result}")
    
    edge_result = add_edge("demo_login", "node_4", "audit_log", "log access")
    print(f"   → {edge_result}")
    
    print("\n7. 🔧 Updated Flowchart Structure:")
    updated_info = get_flowchart_info("demo_login")
    print(updated_info)
    
    print("\n8. 💾 Rendering Flowcharts:")
    Path("./demo_output").mkdir(exist_ok=True)
    
    render_result1 = render_flowchart("demo_decision", "png", "./demo_output")
    print(f"   → Decision flow: {render_result1}")
    
    render_result2 = render_flowchart("demo_login", "svg", "./demo_output")
    print(f"   → Login flow: {render_result2}")
    
    print("\n9. 🖥️ Generated Graphviz Code Sample:")
    dot_code = get_graphviz_code("demo_login")
    print(dot_code[:300] + "...\\n}")
    
    print("\\n" + "=" * 50)
    print("✅ Demo completed successfully!")
    print(f"📁 Output files saved to: {Path('./demo_output').absolute()}")
    print("=" * 50)

def demo_advanced_usage():
    """Demonstrate advanced features"""
    print("\\n🔬 Advanced Features Demo")
    print("=" * 50)
    
    print("\\n1. 🏗️ Complex Workflow Example:")
    complex_flow = """
    Start -> Input Validation: receive data
    Input Validation -> Data Processing: valid
    Input Validation -> Error Handling: invalid
    Data Processing -> Business Logic: process
    Business Logic -> Database Operations: execute
    Business Logic -> External API Call: api needed
    Database Operations -> Response Generation: success
    External API Call -> Response Generation: success
    Error Handling -> Response Generation: error handled
    Response Generation -> Logging: log results
    Logging -> End
    """
    
    result = create_flowchart("complex_workflow", description=complex_flow)
    print(f"   → {result}")
    
    print("\\n2. 📈 Workflow Structure:")
    complex_info = get_flowchart_info("complex_workflow")
    lines = complex_info.split('\\n')
    for line in lines[:10]:  # Show first 10 lines
        print(f"   {line}")
    print("   ...")
    
    print("\\n3. 🎯 Specialized Node Types:")
    # Add different node types to demonstrate variety
    add_node("complex_workflow", "decision_point", "Critical Decision?", "diamond", "filled", "yellow")
    add_node("complex_workflow", "parallel_process", "Parallel Task", "parallelogram", "filled", "lightcoral")
    add_node("complex_workflow", "database", "Database", "cylinder", "filled", "lightsteelblue")
    
    print("   → Added specialized nodes: decision (diamond), parallel process, database (cylinder)")
    
    print("\\n4. 💡 Export Capability:")
    export_result = export_flowchart("complex_workflow", "./demo_output")
    print(f"   → {export_result}")

if __name__ == "__main__":
    try:
        demo_basic_usage()
        demo_advanced_usage()
        
        print("\\n🎉 All demonstrations completed successfully!")
        print("\\n📚 Available MCP Tools:")
        tools = [
            "create_flowchart", "render_flowchart", "add_node", "add_edge", 
            "remove_node", "list_flowcharts", "get_flowchart_info",
            "list_templates", "export_flowchart", "import_flowchart", "get_graphviz_code"
        ]
        for i, tool in enumerate(tools, 1):
            print(f"   {i:2d}. {tool}")
            
    except Exception as e:
        print(f"\\n❌ Demo failed: {e}")
        sys.exit(1)