#!/usr/bin/env python3
"""
Test script for the Flow Chart Agent
Tests all major functionality including creation, editing, rendering, and export
"""

import sys
import os
from pathlib import Path

# Add the current directory to Python path to import main module
sys.path.append(str(Path(__file__).parent))

from main import (
    create_flowchart, render_flowchart, add_node, add_edge, remove_node,
    list_flowcharts, get_flowchart_info, list_templates, export_flowchart,
    import_flowchart, get_graphviz_code, flowcharts, FLOWCHART_TEMPLATES
)

def test_basic_functionality():
    """Test basic flowchart operations"""
    print("=" * 60)
    print("TESTING BASIC FUNCTIONALITY")
    print("=" * 60)
    
    # Clear any existing flowcharts
    flowcharts.clear()
    
    print("1. Testing flowchart creation from template...")
    result = create_flowchart("test_basic", template="basic_process")
    print(f"   Result: {result}")
    assert "created successfully" in result.lower(), f"Creation failed: {result}"
    
    print("2. Testing flowchart listing...")
    result = list_flowcharts()
    print(f"   Result: {result}")
    assert "test_basic" in result, f"Flowchart not found in list: {result}"
    
    print("3. Testing flowchart info...")
    result = get_flowchart_info("test_basic")
    print(f"   Result: {result}")
    assert "test_basic" in result, f"Flowchart info failed: {result}"
    
    print("4. Testing Graphviz code generation...")
    result = get_graphviz_code("test_basic")
    print(f"   Result: {result[:200]}...")
    assert "digraph" in result.lower(), f"Graphviz code generation failed: {result}"
    
    print("✓ Basic functionality tests passed!")

def test_text_parsing():
    """Test flowchart creation from text description"""
    print("\n" + "=" * 60)
    print("TESTING TEXT PARSING")
    print("=" * 60)
    
    flowcharts.clear()
    
    print("1. Creating flowchart from text description...")
    text_description = """
    Start -> Check Input: validate
    Check Input -> Process Data: valid
    Check Input -> Error Handler: invalid
    Process Data -> Save Results
    Error Handler -> End
    Save Results -> End
    """
    
    result = create_flowchart("test_text", description=text_description)
    print(f"   Result: {result}")
    assert "created successfully" in result.lower(), f"Text parsing failed: {result}"
    
    print("2. Checking parsed structure...")
    result = get_flowchart_info("test_text")
    print(f"   Result: {result}")
    assert "Start" in result and "End" in result, f"Text parsing structure incorrect: {result}"
    
    print("✓ Text parsing tests passed!")

def test_editing_operations():
    """Test node and edge editing operations"""
    print("\n" + "=" * 60)
    print("TESTING EDITING OPERATIONS") 
    print("=" * 60)
    
    # Use existing flowchart from previous test
    if "test_basic" not in flowcharts:
        create_flowchart("test_basic", template="basic_process")
    
    print("1. Adding a new node...")
    result = add_node("test_basic", "new_node", "New Process", "box", "filled", "lightgreen")
    print(f"   Result: {result}")
    assert "added" in result.lower(), f"Node addition failed: {result}"
    
    print("2. Adding an edge to new node...")
    result = add_edge("test_basic", "process", "new_node", "to new")
    print(f"   Result: {result}")
    assert "added" in result.lower(), f"Edge addition failed: {result}"
    
    print("3. Verifying changes...")
    result = get_flowchart_info("test_basic")
    print(f"   Result: {result}")
    assert "new_node" in result, f"New node not found in flowchart: {result}"
    
    print("4. Removing the new node...")
    result = remove_node("test_basic", "new_node")
    print(f"   Result: {result}")
    assert "removed" in result.lower(), f"Node removal failed: {result}"
    
    print("✓ Editing operations tests passed!")

def test_templates():
    """Test template functionality"""
    print("\n" + "=" * 60)
    print("TESTING TEMPLATES")
    print("=" * 60)
    
    print("1. Listing available templates...")
    result = list_templates()
    print(f"   Result: {result}")
    assert "basic_process" in result and "decision_flow" in result, f"Templates not found: {result}"
    
    print("2. Creating flowchart from decision_flow template...")
    result = create_flowchart("test_decision", template="decision_flow")
    print(f"   Result: {result}")
    assert "created successfully" in result.lower(), f"Decision flow creation failed: {result}"
    
    print("3. Verifying decision flow structure...")
    result = get_flowchart_info("test_decision")
    print(f"   Result: {result}")
    assert "decision" in result.lower() and "diamond" in result, f"Decision flow structure incorrect: {result}"
    
    print("✓ Template tests passed!")

def test_export_import():
    """Test export and import functionality"""
    print("\n" + "=" * 60)
    print("TESTING EXPORT/IMPORT")
    print("=" * 60)
    
    # Create test output directory
    output_dir = "./test_output"
    Path(output_dir).mkdir(exist_ok=True)
    
    if "test_basic" not in flowcharts:
        create_flowchart("test_basic", template="basic_process")
    
    print("1. Exporting flowchart to JSON...")
    result = export_flowchart("test_basic", output_dir)
    print(f"   Result: {result}")
    assert "exported" in result.lower(), f"Export failed: {result}"
    
    # Verify file exists
    json_file = Path(output_dir) / "test_basic.json"
    assert json_file.exists(), f"Exported JSON file not found: {json_file}"
    
    print("2. Importing flowchart from JSON...")
    # Clear and reimport
    if "test_imported" in flowcharts:
        del flowcharts["test_imported"]
    
    result = import_flowchart("test_imported", str(json_file))
    print(f"   Result: {result}")
    assert "imported successfully" in result.lower(), f"Import failed: {result}"
    
    print("3. Verifying imported flowchart...")
    result = get_flowchart_info("test_imported")
    print(f"   Result: {result}")
    assert "test_imported" in result, f"Imported flowchart verification failed: {result}"
    
    # Cleanup
    if json_file.exists():
        json_file.unlink()
    Path(output_dir).rmdir()
    
    print("✓ Export/Import tests passed!")

def test_rendering():
    """Test rendering functionality (requires graphviz installation)"""
    print("\n" + "=" * 60)
    print("TESTING RENDERING")
    print("=" * 60)
    
    output_dir = "./test_output"
    Path(output_dir).mkdir(exist_ok=True)
    
    if "test_basic" not in flowcharts:
        create_flowchart("test_basic", template="basic_process")
    
    print("1. Testing PNG rendering...")
    result = render_flowchart("test_basic", "png", output_dir)
    print(f"   Result: {result}")
    
    if "Error" not in result:
        print("   ✓ PNG rendering successful")
        # Check if file exists
        png_file = Path(output_dir) / "test_basic.png"
        if png_file.exists():
            png_file.unlink()
    else:
        print(f"   ⚠ PNG rendering failed (may require graphviz installation): {result}")
    
    print("2. Testing SVG rendering...")
    result = render_flowchart("test_basic", "svg", output_dir)
    print(f"   Result: {result}")
    
    if "Error" not in result:
        print("   ✓ SVG rendering successful")
        svg_file = Path(output_dir) / "test_basic.svg"
        if svg_file.exists():
            svg_file.unlink()
    else:
        print(f"   ⚠ SVG rendering failed (may require graphviz installation): {result}")
    
    # Cleanup
    if Path(output_dir).exists():
        try:
            Path(output_dir).rmdir()
        except:
            pass  # Directory not empty, that's ok
    
    print("✓ Rendering tests completed!")

def test_error_handling():
    """Test error handling"""
    print("\n" + "=" * 60)
    print("TESTING ERROR HANDLING")
    print("=" * 60)
    
    print("1. Testing operations on non-existent flowchart...")
    result = get_flowchart_info("nonexistent")
    print(f"   Result: {result}")
    assert "not found" in result.lower(), f"Error handling failed: {result}"
    
    print("2. Testing invalid template...")
    result = create_flowchart("test_invalid", template="invalid_template")
    print(f"   Result: {result}")
    assert "error" in result.lower(), f"Invalid template error handling failed: {result}"
    
    print("3. Testing adding duplicate node...")
    if "test_basic" in flowcharts:
        existing_node_id = flowcharts["test_basic"]["nodes"][0]["id"]
        result = add_node("test_basic", existing_node_id, "Duplicate", "box")
        print(f"   Result: {result}")
        assert "already exists" in result.lower(), f"Duplicate node error handling failed: {result}"
    
    print("✓ Error handling tests passed!")

def main():
    """Run all tests"""
    print("FLOW CHART AGENT - COMPREHENSIVE TEST SUITE")
    print("=" * 60)
    
    try:
        test_basic_functionality()
        test_text_parsing()
        test_editing_operations()
        test_templates()
        test_export_import()
        test_rendering()
        test_error_handling()
        
        print("\n" + "=" * 60)
        print("🎉 ALL TESTS PASSED SUCCESSFULLY!")
        print("=" * 60)
        print(f"Total flowcharts created: {len(flowcharts)}")
        print("Available flowcharts:")
        for fc_id in flowcharts.keys():
            print(f"  - {fc_id}")
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 UNEXPECTED ERROR: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()