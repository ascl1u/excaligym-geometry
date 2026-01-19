"""
Task definitions for ExcaliGym-Geometry.

This module contains all task definitions for the geometry drawing environment.
Each task has a prompt (instruction for the agent) and an answer schema used
for verification.

Answer Schema Fields:
    type: str - Primary element type (rectangle, ellipse, diamond, arrow, line)
    is_square: bool - Requires width ≈ height for rectangles
    is_circle: bool - Requires width ≈ height for ellipses
    count: int - Exact count of elements of this type
    min_count: int - Minimum count of elements
    orientation: str - Line orientation: "horizontal", "vertical"
    contains: dict - Outer shape must contain inner shape with this spec
    types: list[str] - For multi-type tasks, list of required types
    line_config: str - Line relationship: "parallel", "perpendicular", "triangle"
"""

# =============================================================================
# Category 0: Basic Shapes (7 tasks)
# Single shape with type verification only.
# =============================================================================

BASIC_SHAPES = [
    {
        "prompt": "Draw a rectangle on the canvas.",
        "answer": {"type": "rectangle"},
    },
    {
        "prompt": "Draw a square on the canvas.",
        "answer": {"type": "rectangle", "is_square": True},
    },
    {
        "prompt": "Draw a circle on the canvas.",
        "answer": {"type": "ellipse", "is_circle": True},
    },
    {
        "prompt": "Draw an ellipse on the canvas.",
        "answer": {"type": "ellipse"},
    },
    {
        "prompt": "Draw a diamond on the canvas.",
        "answer": {"type": "diamond"},
    },
    {
        "prompt": "Draw an arrow on the canvas.",
        "answer": {"type": "arrow"},
    },
    {
        "prompt": "Draw a line on the canvas.",
        "answer": {"type": "line"},
    },
]

# =============================================================================
# Category 1: Line Orientations (4 tasks)
# Tasks requiring lines/arrows at specific angles.
# =============================================================================

LINE_ORIENTATIONS = [
    {
        "prompt": "Draw a horizontal line on the canvas.",
        "answer": {"type": "line", "orientation": "horizontal"},
    },
    {
        "prompt": "Draw a vertical line on the canvas.",
        "answer": {"type": "line", "orientation": "vertical"},
    },
    {
        "prompt": "Draw a horizontal arrow on the canvas.",
        "answer": {"type": "arrow", "orientation": "horizontal"},
    },
    {
        "prompt": "Draw a vertical arrow on the canvas.",
        "answer": {"type": "arrow", "orientation": "vertical"},
    },
]

# =============================================================================
# Category 2: Multiple Identical Shapes (5 tasks)
# Tasks requiring counting of same-type elements.
# =============================================================================

MULTIPLE_IDENTICAL = [
    {
        "prompt": "Draw two circles on the canvas.",
        "answer": {"type": "ellipse", "is_circle": True, "count": 2},
    },
    {
        "prompt": "Draw three rectangles on the canvas.",
        "answer": {"type": "rectangle", "count": 3},
    },
    {
        "prompt": "Draw two horizontal lines on the canvas.",
        "answer": {"type": "line", "orientation": "horizontal", "count": 2},
    },
    {
        "prompt": "Draw two vertical lines on the canvas.",
        "answer": {"type": "line", "orientation": "vertical", "count": 2},
    },
    {
        "prompt": "Draw four diamonds on the canvas.",
        "answer": {"type": "diamond", "count": 4},
    },
]

# =============================================================================
# Category 3: Multiple Different Shapes (5 tasks)
# Tasks requiring different element types together.
# =============================================================================

MULTIPLE_DIFFERENT = [
    {
        "prompt": "Draw a rectangle and a circle on the canvas.",
        "answer": {"types": ["rectangle", "ellipse"]},
    },
    {
        "prompt": "Draw a square and a diamond on the canvas.",
        "answer": {"types": ["rectangle", "diamond"], "requires_square": True},
    },
    {
        "prompt": "Draw an arrow and a line on the canvas.",
        "answer": {"types": ["arrow", "line"]},
    },
    {
        "prompt": "Draw a rectangle, a circle, and a diamond on the canvas.",
        "answer": {"types": ["rectangle", "ellipse", "diamond"]},
    },
    {
        "prompt": "Draw two different shapes on the canvas.",
        "answer": {"min_different_types": 2},
    },
]

# =============================================================================
# Category 4: Spatial Relationships - Containment (5 tasks)
# Tasks where one shape must be inside another.
# =============================================================================

CONTAINMENT = [
    {
        "prompt": "Draw a circle inside a rectangle.",
        "answer": {
            "outer": {"type": "rectangle"},
            "inner": {"type": "ellipse", "is_circle": True},
        },
    },
    {
        "prompt": "Draw a square inside a square.",
        "answer": {
            "outer": {"type": "rectangle", "is_square": True},
            "inner": {"type": "rectangle", "is_square": True},
        },
    },
    {
        "prompt": "Draw a diamond inside a circle.",
        "answer": {
            "outer": {"type": "ellipse", "is_circle": True},
            "inner": {"type": "diamond"},
        },
    },
    {
        "prompt": "Draw a rectangle inside a diamond.",
        "answer": {
            "outer": {"type": "diamond"},
            "inner": {"type": "rectangle"},
        },
    },
    {
        "prompt": "Draw a circle inside a circle.",
        "answer": {
            "outer": {"type": "ellipse", "is_circle": True},
            "inner": {"type": "ellipse", "is_circle": True},
        },
    },
]

# =============================================================================
# Category 5: Lines and Angles (4 tasks)
# Tasks involving line geometry and angular relationships.
# =============================================================================

LINES_AND_ANGLES = [
    {
        "prompt": "Draw two perpendicular lines on the canvas.",
        "answer": {"type": "line", "count": 2, "line_config": "perpendicular"},
    },
    {
        "prompt": "Draw a triangle using three lines.",
        "answer": {"type": "line", "count": 3, "line_config": "triangle"},
    },
    {
        "prompt": "Draw a right angle using two lines.",
        "answer": {"type": "line", "count": 2, "line_config": "perpendicular"},
    },
    {
        "prompt": "Draw two parallel lines on the canvas.",
        "answer": {"type": "line", "count": 2, "line_config": "parallel"},
    },
]

# =============================================================================
# Category 6: Complex Compositions (5 tasks)
# Multi-step constructions requiring multiple correct elements.
# =============================================================================

COMPLEX_COMPOSITIONS = [
    {
        "prompt": "Draw three concentric circles (three circles, each inside the next).",
        "answer": {"type": "ellipse", "is_circle": True, "count": 3, "nested": True},
    },
    {
        "prompt": "Draw three nested squares (three squares, each inside the next).",
        "answer": {"type": "rectangle", "is_square": True, "count": 3, "nested": True},
    },
    {
        "prompt": "Draw four rectangles on the canvas.",
        "answer": {"type": "rectangle", "count": 4},
    },
    {
        "prompt": "Draw an arrow and a circle on the canvas.",
        "answer": {"types": ["arrow", "ellipse"]},
    },
    {
        "prompt": "Draw a diamond with a circle inside it and an arrow.",
        "answer": {
            "outer": {"type": "diamond"},
            "inner": {"type": "ellipse", "is_circle": True},
            "additional": [{"type": "arrow"}],
        },
    },
]

# =============================================================================
# Combined TASKS list for the environment
# =============================================================================

TASKS = (
    BASIC_SHAPES
    + LINE_ORIENTATIONS
    + MULTIPLE_IDENTICAL
    + MULTIPLE_DIFFERENT
    + CONTAINMENT
    + LINES_AND_ANGLES
    + COMPLEX_COMPOSITIONS
)
