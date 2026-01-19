"""
Integration test for ExcaliGym-Geometry.

Tests:
1. HTML loads Excalidraw and exposes API
2. Playwright can control the canvas
3. getSceneElements() returns scene graph
4. Rubric correctly verifies shapes
5. Line orientation detection
6. Containment verification
7. Parallel/perpendicular line detection
8. Element counting
"""

import asyncio
import sys
from pathlib import Path

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from environments.excaligym_geometry.browser_controller import BrowserController
from environments.excaligym_geometry.rubric import (
    verify_shape,
    is_horizontal,
    is_vertical,
    is_inside,
    are_parallel,
    are_perpendicular,
    count_elements,
    has_equal_dimensions,
    check_nested_elements,
    get_line_angle,
)


async def test_browser_controller():
    """Test browser controller functionality."""
    print("\n" + "=" * 60)
    print("TEST: Browser Controller")
    print("=" * 60)

    bc = BrowserController()

    try:
        # Test 1: Launch
        print("\n[1] Launching browser...")
        await bc.launch(headless=True)
        print("    OK - Browser launched")

        # Test 2: Select tool
        print("\n[2] Selecting rectangle tool...")
        success = await bc.select_tool("rectangle")
        assert success, "Failed to select tool"
        print("    OK - Tool selected")

        # Test 3: Draw shape
        print("\n[3] Drawing a rectangle...")
        await bc.drag(400, 300, 600, 500)
        print("    OK - Shape drawn")

        # Test 4: Get scene elements
        print("\n[4] Getting scene elements...")
        elements = await bc.get_scene_elements()
        print(f"    Elements: {len(elements)} found")
        
        if elements:
            el = elements[0]
            print(f"    Type: {el.get('type')}")
            print(f"    Width: {el.get('width')}")
            print(f"    Height: {el.get('height')}")
        
        assert len(elements) > 0, "No elements found"
        assert elements[0].get("type") == "rectangle", "Wrong element type"
        print("    OK - Scene elements retrieved")

        # Test 5: Screenshot
        print("\n[5] Taking screenshot...")
        screenshot = await bc.screenshot()
        assert len(screenshot) > 1000, "Screenshot too small"
        print(f"    OK - Screenshot captured ({len(screenshot)} chars)")

        # Test 6: Reset
        print("\n[6] Resetting canvas...")
        await bc.reset()
        elements = await bc.get_scene_elements()
        assert len(elements) == 0, "Canvas not cleared"
        print("    OK - Canvas reset")

        print("\n" + "-" * 60)
        print("BROWSER CONTROLLER: ALL TESTS PASSED")
        print("-" * 60)
        return True

    except Exception as e:
        print(f"\n    FAILED: {e}")
        return False

    finally:
        await bc.close()


async def test_draw_square():
    """Test drawing a square and verifying dimensions."""
    print("\n" + "=" * 60)
    print("TEST: Draw Square (width = height)")
    print("=" * 60)

    bc = BrowserController()

    try:
        await bc.launch(headless=True)

        # Draw a square (200x200)
        print("\n[1] Drawing a 200x200 square...")
        await bc.select_tool("rectangle")
        await bc.drag(400, 300, 600, 500)

        elements = await bc.get_scene_elements()
        el = elements[0]
        
        w = abs(el.get("width", 0))
        h = abs(el.get("height", 0))
        ratio = min(w, h) / max(w, h) if max(w, h) > 0 else 0
        
        print(f"    Width: {w}")
        print(f"    Height: {h}")
        print(f"    Ratio: {ratio:.3f}")

        # Verify it's a square
        is_square = verify_shape(elements, "rectangle", requires_equal_dims=True)
        print(f"    Is square: {is_square}")
        
        assert is_square, "Should be detected as square"
        print("\n    OK - Square verified")

        print("\n" + "-" * 60)
        print("DRAW SQUARE: PASSED")
        print("-" * 60)
        return True

    except Exception as e:
        print(f"\n    FAILED: {e}")
        return False

    finally:
        await bc.close()


async def test_draw_circle():
    """Test drawing a circle and verifying dimensions."""
    print("\n" + "=" * 60)
    print("TEST: Draw Circle (ellipse with width = height)")
    print("=" * 60)

    bc = BrowserController()

    try:
        await bc.launch(headless=True)

        # Draw a circle (200x200)
        print("\n[1] Drawing a 200x200 circle...")
        await bc.select_tool("ellipse")
        await bc.drag(400, 300, 600, 500)

        elements = await bc.get_scene_elements()
        el = elements[0]
        
        print(f"    Type: {el.get('type')}")
        print(f"    Width: {abs(el.get('width', 0))}")
        print(f"    Height: {abs(el.get('height', 0))}")

        # Verify it's a circle
        is_circle = verify_shape(elements, "ellipse", requires_equal_dims=True)
        print(f"    Is circle: {is_circle}")
        
        assert is_circle, "Should be detected as circle"
        print("\n    OK - Circle verified")

        print("\n" + "-" * 60)
        print("DRAW CIRCLE: PASSED")
        print("-" * 60)
        return True

    except Exception as e:
        print(f"\n    FAILED: {e}")
        return False

    finally:
        await bc.close()


async def test_all_shapes():
    """Test drawing all shape types."""
    print("\n" + "=" * 60)
    print("TEST: All Shape Types")
    print("=" * 60)

    bc = BrowserController()
    results = []

    try:
        await bc.launch(headless=True)

        shapes = [
            ("rectangle", "rectangle"),
            ("ellipse", "ellipse"),
            ("diamond", "diamond"),
            ("arrow", "arrow"),
            ("line", "line"),
        ]

        for tool_name, expected_type in shapes:
            await bc.reset()
            
            print(f"\n[{tool_name}] Drawing...")
            await bc.select_tool(tool_name)
            await bc.drag(400, 300, 600, 500)

            elements = await bc.get_scene_elements()
            
            if elements and elements[0].get("type") == expected_type:
                print(f"    OK - {expected_type} created")
                results.append(True)
            else:
                actual = elements[0].get("type") if elements else "none"
                print(f"    FAIL - Expected {expected_type}, got {actual}")
                results.append(False)

        print("\n" + "-" * 60)
        if all(results):
            print("ALL SHAPES: PASSED")
        else:
            print("ALL SHAPES: SOME FAILED")
        print("-" * 60)
        return all(results)

    except Exception as e:
        print(f"\n    FAILED: {e}")
        return False

    finally:
        await bc.close()


async def test_line_orientations():
    """Test line orientation detection (horizontal, vertical)."""
    print("\n" + "=" * 60)
    print("TEST: Line Orientations")
    print("=" * 60)

    bc = BrowserController()
    results = []

    try:
        await bc.launch(headless=True)

        # Test horizontal line
        print("\n[1] Testing horizontal line...")
        await bc.reset()
        await bc.select_tool("line")
        await bc.drag(300, 400, 700, 400)  # Horizontal: same y
        
        elements = await bc.get_scene_elements()
        el = elements[0]
        angle = get_line_angle(el)
        h_result = is_horizontal(el)
        print(f"    Angle: {angle:.1f}°")
        print(f"    Is horizontal: {h_result}")
        results.append(h_result)

        # Test vertical line
        print("\n[2] Testing vertical line...")
        await bc.reset()
        await bc.select_tool("line")
        await bc.drag(500, 200, 500, 600)  # Vertical: same x
        
        elements = await bc.get_scene_elements()
        el = elements[0]
        angle = get_line_angle(el)
        v_result = is_vertical(el)
        print(f"    Angle: {angle:.1f}°")
        print(f"    Is vertical: {v_result}")
        results.append(v_result)

        print("\n" + "-" * 60)
        if all(results):
            print("LINE ORIENTATIONS: ALL PASSED")
        else:
            print("LINE ORIENTATIONS: SOME FAILED")
        print("-" * 60)
        return all(results)

    except Exception as e:
        print(f"\n    FAILED: {e}")
        return False

    finally:
        await bc.close()


async def test_containment():
    """Test shape containment (circle inside rectangle)."""
    print("\n" + "=" * 60)
    print("TEST: Containment (Circle inside Rectangle)")
    print("=" * 60)

    bc = BrowserController()

    try:
        await bc.launch(headless=True)

        # Draw outer rectangle (large) - use coordinates away from toolbar
        print("\n[1] Drawing outer rectangle...")
        await bc.select_tool("rectangle")
        await bc.drag(300, 200, 900, 600)  # Shifted right to avoid toolbar
        await bc.deselect()  # Clear selection via API
        
        # Draw inner circle (smaller, inside)
        print("\n[2] Drawing inner circle...")
        await bc.select_tool("ellipse")
        await bc.drag(500, 300, 700, 500)  # Adjusted to be inside new rectangle

        elements = await bc.get_scene_elements()
        print(f"    Total elements: {len(elements)}")
        
        # Find rectangle and ellipse
        rect = None
        ellipse = None
        for el in elements:
            if el.get("type") == "rectangle":
                rect = el
                print(f"    Rectangle: x={el['x']}, y={el['y']}, w={el['width']}, h={el['height']}")
            elif el.get("type") == "ellipse":
                ellipse = el
                print(f"    Ellipse: x={el['x']}, y={el['y']}, w={el['width']}, h={el['height']}")
        
        assert rect is not None, "Rectangle not found"
        assert ellipse is not None, "Ellipse not found"
        
        # Verify containment
        contained = is_inside(ellipse, rect)
        print(f"\n    Circle inside rectangle: {contained}")
        
        assert contained, "Circle should be inside rectangle"

        print("\n" + "-" * 60)
        print("CONTAINMENT: PASSED")
        print("-" * 60)
        return True

    except Exception as e:
        print(f"\n    FAILED: {e}")
        return False

    finally:
        await bc.close()


async def test_parallel_lines():
    """Test parallel line detection."""
    print("\n" + "=" * 60)
    print("TEST: Parallel Lines")
    print("=" * 60)

    bc = BrowserController()

    try:
        await bc.launch(headless=True)

        # Draw two horizontal parallel lines
        print("\n[1] Drawing two horizontal lines...")
        await bc.select_tool("line")
        await bc.drag(300, 300, 700, 300)  # First horizontal
        await bc.deselect()
        
        await bc.select_tool("line")
        await bc.drag(300, 500, 700, 500)  # Second horizontal
        
        elements = await bc.get_scene_elements()
        lines = [el for el in elements if el.get("type") == "line"]
        
        print(f"    Lines found: {len(lines)}")
        for i, line in enumerate(lines):
            angle = get_line_angle(line)
            print(f"    Line {i+1} angle: {angle:.1f}°")
        
        assert len(lines) == 2, "Should have 2 lines"
        
        # Check if parallel
        parallel = are_parallel(lines[0], lines[1])
        print(f"\n    Are parallel: {parallel}")
        
        assert parallel, "Lines should be parallel"

        print("\n" + "-" * 60)
        print("PARALLEL LINES: PASSED")
        print("-" * 60)
        return True

    except Exception as e:
        print(f"\n    FAILED: {e}")
        return False

    finally:
        await bc.close()


async def test_perpendicular_lines():
    """Test perpendicular line detection."""
    print("\n" + "=" * 60)
    print("TEST: Perpendicular Lines")
    print("=" * 60)

    bc = BrowserController()

    try:
        await bc.launch(headless=True)

        # Draw one horizontal and one vertical line
        print("\n[1] Drawing horizontal line...")
        await bc.select_tool("line")
        await bc.drag(300, 400, 700, 400)  # Horizontal
        await bc.deselect()
        
        print("\n[2] Drawing vertical line...")
        await bc.select_tool("line")
        await bc.drag(500, 200, 500, 600)  # Vertical
        
        elements = await bc.get_scene_elements()
        lines = [el for el in elements if el.get("type") == "line"]
        
        print(f"    Lines found: {len(lines)}")
        for i, line in enumerate(lines):
            angle = get_line_angle(line)
            print(f"    Line {i+1} angle: {angle:.1f}°")
        
        assert len(lines) == 2, "Should have 2 lines"
        
        # Check if perpendicular
        perp = are_perpendicular(lines[0], lines[1])
        print(f"\n    Are perpendicular: {perp}")
        
        assert perp, "Lines should be perpendicular"

        print("\n" + "-" * 60)
        print("PERPENDICULAR LINES: PASSED")
        print("-" * 60)
        return True

    except Exception as e:
        print(f"\n    FAILED: {e}")
        return False

    finally:
        await bc.close()


async def test_element_counting():
    """Test element counting functionality."""
    print("\n" + "=" * 60)
    print("TEST: Element Counting")
    print("=" * 60)

    bc = BrowserController()

    try:
        await bc.launch(headless=True)

        # Draw 3 rectangles
        print("\n[1] Drawing 3 rectangles...")
        for i in range(3):
            await bc.select_tool("rectangle")
            x_offset = i * 200
            # Start at x=400 to avoid toolbar area
            await bc.drag(400 + x_offset, 300, 550 + x_offset, 450)
            await bc.deselect()  # Clear selection via API
        
        elements = await bc.get_scene_elements()
        rect_count = count_elements(elements, "rectangle")
        
        print(f"    Total elements: {len(elements)}")
        print(f"    Rectangles: {rect_count}")
        
        assert rect_count == 3, f"Should have 3 rectangles, got {rect_count}"

        # Add some circles
        print("\n[2] Adding 2 circles...")
        for i in range(2):
            await bc.select_tool("ellipse")
            x_offset = i * 300
            await bc.drag(300 + x_offset, 550, 450 + x_offset, 700)
            await bc.deselect()  # Deselect before drawing next shape
        
        elements = await bc.get_scene_elements()
        rect_count = count_elements(elements, "rectangle")
        ellipse_count = count_elements(elements, "ellipse")
        
        print(f"    Total elements: {len(elements)}")
        print(f"    Rectangles: {rect_count}")
        print(f"    Ellipses: {ellipse_count}")
        
        assert rect_count == 3, f"Should still have 3 rectangles"
        assert ellipse_count == 2, f"Should have 2 ellipses"

        print("\n" + "-" * 60)
        print("ELEMENT COUNTING: PASSED")
        print("-" * 60)
        return True

    except Exception as e:
        print(f"\n    FAILED: {e}")
        return False

    finally:
        await bc.close()


async def test_nested_elements():
    """Test nested element detection (concentric circles)."""
    print("\n" + "=" * 60)
    print("TEST: Nested Elements (Concentric Circles)")
    print("=" * 60)

    bc = BrowserController()

    try:
        await bc.launch(headless=True)

        # Draw 3 concentric circles (largest first)
        print("\n[1] Drawing 3 concentric circles...")
        
        # Large circle
        await bc.select_tool("ellipse")
        await bc.drag(300, 200, 700, 600)  # 400x400
        await bc.deselect()
        
        # Medium circle
        await bc.select_tool("ellipse")
        await bc.drag(400, 300, 600, 500)  # 200x200
        await bc.deselect()
        
        # Small circle
        await bc.select_tool("ellipse")
        await bc.drag(450, 350, 550, 450)  # 100x100
        
        elements = await bc.get_scene_elements()
        circles = [el for el in elements if el.get("type") == "ellipse"]
        
        print(f"    Circles found: {len(circles)}")
        for i, c in enumerate(circles):
            w = abs(c.get("width", 0))
            h = abs(c.get("height", 0))
            print(f"    Circle {i+1}: {w:.0f}x{h:.0f}")
        
        assert len(circles) == 3, "Should have 3 circles"
        
        # Verify they are nested
        nested = check_nested_elements(circles)
        print(f"\n    Are nested: {nested}")
        
        assert nested, "Circles should be nested"

        print("\n" + "-" * 60)
        print("NESTED ELEMENTS: PASSED")
        print("-" * 60)
        return True

    except Exception as e:
        print(f"\n    FAILED: {e}")
        return False

    finally:
        await bc.close()


def test_verification_helpers():
    """Test verification helper functions with mock data."""
    print("\n" + "=" * 60)
    print("TEST: Verification Helper Functions (Unit Tests)")
    print("=" * 60)
    
    results = []
    
    # Test has_equal_dimensions
    print("\n[1] Testing has_equal_dimensions...")
    square = {"width": 200, "height": 200}
    rect = {"width": 300, "height": 100}
    print(f"    Square (200x200): {has_equal_dimensions(square)}")
    print(f"    Rectangle (300x100): {has_equal_dimensions(rect)}")
    results.append(has_equal_dimensions(square) == True)
    results.append(has_equal_dimensions(rect) == False)
    
    # Test get_line_angle
    print("\n[2] Testing get_line_angle...")
    h_line = {"width": 100, "height": 0}
    v_line = {"width": 0, "height": 100}
    zero_line = {"width": 0, "height": 0}
    h_angle = get_line_angle(h_line)
    v_angle = get_line_angle(v_line)
    z_angle = get_line_angle(zero_line)
    print(f"    Horizontal (100, 0): {h_angle:.1f}°")
    print(f"    Vertical (0, 100): {v_angle:.1f}°")
    print(f"    Zero (0, 0): {z_angle}")
    results.append(h_angle is not None and h_angle < 5)  # Close to 0
    results.append(v_angle is not None and abs(v_angle - 90) < 5)  # Close to 90
    results.append(z_angle is None)  # Zero-dimension should return None
    
    # Test is_inside
    print("\n[3] Testing is_inside...")
    outer = {"x": 100, "y": 100, "width": 400, "height": 400}
    inner_yes = {"x": 200, "y": 200, "width": 100, "height": 100}
    inner_no = {"x": 50, "y": 200, "width": 100, "height": 100}
    print(f"    Inner (200,200,100,100) in outer: {is_inside(inner_yes, outer)}")
    print(f"    Inner (50,200,100,100) in outer: {is_inside(inner_no, outer)}")
    results.append(is_inside(inner_yes, outer) == True)
    results.append(is_inside(inner_no, outer) == False)
    
    # Test are_parallel
    print("\n[4] Testing are_parallel...")
    line1 = {"width": 100, "height": 0}
    line2 = {"width": 200, "height": 0}
    line3 = {"width": 0, "height": 100}
    print(f"    Two horizontal lines: {are_parallel(line1, line2)}")
    print(f"    Horizontal and vertical: {are_parallel(line1, line3)}")
    results.append(are_parallel(line1, line2) == True)
    results.append(are_parallel(line1, line3) == False)
    
    # Test are_perpendicular
    print("\n[5] Testing are_perpendicular...")
    print(f"    Horizontal and vertical: {are_perpendicular(line1, line3)}")
    print(f"    Two horizontal: {are_perpendicular(line1, line2)}")
    results.append(are_perpendicular(line1, line3) == True)
    results.append(are_perpendicular(line1, line2) == False)
    
    print("\n" + "-" * 60)
    if all(results):
        print("VERIFICATION HELPERS: ALL PASSED")
    else:
        print(f"VERIFICATION HELPERS: {sum(results)}/{len(results)} PASSED")
    print("-" * 60)
    return all(results)


async def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("EXCALIGYM-GEOMETRY INTEGRATION TESTS")
    print("=" * 60)

    results = []

    # Unit tests (no browser needed)
    results.append(test_verification_helpers())
    
    # Browser-based tests
    results.append(await test_browser_controller())
    results.append(await test_draw_square())
    results.append(await test_draw_circle())
    results.append(await test_all_shapes())
    results.append(await test_line_orientations())
    results.append(await test_containment())
    results.append(await test_parallel_lines())
    results.append(await test_perpendicular_lines())
    results.append(await test_element_counting())
    results.append(await test_nested_elements())

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    passed = sum(results)
    total = len(results)
    
    test_names = [
        "Verification Helpers",
        "Browser Controller",
        "Draw Square",
        "Draw Circle",
        "All Shapes",
        "Line Orientations",
        "Containment",
        "Parallel Lines",
        "Perpendicular Lines",
        "Element Counting",
        "Nested Elements",
    ]
    
    print("\nResults:")
    for name, result in zip(test_names, results):
        status = "PASS" if result else "FAIL"
        print(f"  {status}: {name}")
    
    print(f"\nTests passed: {passed}/{total}")
    
    if all(results):
        print("\nALL TESTS PASSED!")
        return 0
    else:
        print("\nSOME TESTS FAILED")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
