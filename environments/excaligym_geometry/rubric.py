"""
Deterministic rubric for ExcaliGym-Geometry.

Verifies shapes using Excalidraw's scene graph - no VLM needed.
"""

import math
import verifiers as vf


# =============================================================================
# Helper Functions for Geometry Verification
# =============================================================================

def get_element_bounds(el: dict) -> tuple[float, float, float, float]:
    """
    Get normalized bounding box for an element.
    
    Handles negative width/height that Excalidraw allows.
    
    Returns:
        Tuple of (left, top, right, bottom)
    """
    x, y = el.get("x", 0), el.get("y", 0)
    w, h = el.get("width", 0), el.get("height", 0)
    
    left = min(x, x + w)
    right = max(x, x + w)
    top = min(y, y + h)
    bottom = max(y, y + h)
    
    return (left, top, right, bottom)


def count_elements(scene: list, element_type: str) -> int:
    """
    Count elements of a specific type in the scene.
    
    Args:
        scene: List of Excalidraw elements
        element_type: Type to count (rectangle, ellipse, etc.)
    
    Returns:
        Number of elements matching the type
    """
    return sum(1 for el in scene if el.get("type") == element_type)


def has_equal_dimensions(el: dict, tolerance: float = 0.1) -> bool:
    """
    Check if element has approximately equal width and height.
    
    Used for detecting squares (rectangles) and circles (ellipses).
    
    Args:
        el: Excalidraw element
        tolerance: How close ratio must be to 1.0 (default 0.1 = 90%)
    
    Returns:
        True if width ≈ height within tolerance
    """
    w = abs(el.get("width", 0))
    h = abs(el.get("height", 0))
    
    if w <= 0 or h <= 0:
        return False
    
    ratio = min(w, h) / max(w, h)
    return ratio >= (1 - tolerance)


def is_inside(inner: dict, outer: dict) -> bool:
    """
    Check if inner element's bounding box is within outer element.
    
    Args:
        inner: Element that should be inside
        outer: Element that should contain inner
    
    Returns:
        True if inner is completely within outer
    """
    i_left, i_top, i_right, i_bottom = get_element_bounds(inner)
    o_left, o_top, o_right, o_bottom = get_element_bounds(outer)
    
    return (i_left > o_left and i_right < o_right and
            i_top > o_top and i_bottom < o_bottom)


def get_line_angle(el: dict) -> float | None:
    """
    Get angle of a line/arrow element in degrees (0-90 range).
    
    Args:
        el: Line or arrow element
    
    Returns:
        Angle in degrees where 0° = horizontal, 90° = vertical.
        Returns None for zero-dimension lines (invalid).
    """
    w = el.get("width", 0)
    h = el.get("height", 0)
    
    if w == 0 and h == 0:
        return None  # Invalid/zero-dimension line
    
    # Use absolute values for angle calculation
    angle = math.degrees(math.atan2(abs(h), abs(w)))
    return angle  # 0° = horizontal, 90° = vertical


def is_horizontal(el: dict, tolerance: float = 15.0) -> bool:
    """
    Check if a line/arrow is approximately horizontal.
    
    Args:
        el: Line or arrow element
        tolerance: Angle tolerance in degrees (default 15°)
    
    Returns:
        True if angle is within tolerance of 0°, False for invalid lines
    """
    angle = get_line_angle(el)
    if angle is None:
        return False  # Zero-dimension line is not valid
    return angle <= tolerance


def is_vertical(el: dict, tolerance: float = 15.0) -> bool:
    """
    Check if a line/arrow is approximately vertical.
    
    Args:
        el: Line or arrow element
        tolerance: Angle tolerance in degrees (default 15°)
    
    Returns:
        True if angle is within tolerance of 90°, False for invalid lines
    """
    angle = get_line_angle(el)
    if angle is None:
        return False  # Zero-dimension line is not valid
    return abs(angle - 90) <= tolerance


def are_parallel(el1: dict, el2: dict, tolerance: float = 15.0) -> bool:
    """
    Check if two lines/arrows are approximately parallel.
    
    Args:
        el1: First line/arrow element
        el2: Second line/arrow element
        tolerance: Angle difference tolerance in degrees
    
    Returns:
        True if angles are within tolerance of each other, False for invalid lines
    """
    angle1 = get_line_angle(el1)
    angle2 = get_line_angle(el2)
    if angle1 is None or angle2 is None:
        return False  # Invalid line(s)
    angle_diff = abs(angle1 - angle2)
    return angle_diff <= tolerance


def are_perpendicular(el1: dict, el2: dict, tolerance: float = 15.0) -> bool:
    """
    Check if two lines/arrows are approximately perpendicular.
    
    Args:
        el1: First line/arrow element
        el2: Second line/arrow element
        tolerance: Angle difference tolerance from 90° in degrees
    
    Returns:
        True if angle difference is within tolerance of 90°, False for invalid lines
    """
    angle1 = get_line_angle(el1)
    angle2 = get_line_angle(el2)
    if angle1 is None or angle2 is None:
        return False  # Invalid line(s)
    angle_diff = abs(angle1 - angle2)
    return abs(angle_diff - 90) <= tolerance


def filter_elements_by_type(scene: list, element_type: str) -> list:
    """
    Filter scene elements by type.
    
    Args:
        scene: List of Excalidraw elements
        element_type: Type to filter for
    
    Returns:
        List of elements matching the type
    """
    return [el for el in scene if el.get("type") == element_type]


def check_element_matches(el: dict, spec: dict, tolerance: float = 0.1) -> bool:
    """
    Check if an element matches a specification.
    
    Args:
        el: Excalidraw element to check
        spec: Specification dict with type, is_square, is_circle, orientation
        tolerance: Tolerance for dimension checks
    
    Returns:
        True if element matches all specified criteria
    """
    # Check type
    if "type" in spec and el.get("type") != spec["type"]:
        return False
    
    # Check equal dimensions (square/circle)
    if spec.get("is_square") or spec.get("is_circle"):
        if not has_equal_dimensions(el, tolerance):
            return False
    
    # Check orientation for lines/arrows
    if "orientation" in spec:
        orientation = spec["orientation"]
        if orientation == "horizontal" and not is_horizontal(el):
            return False
        if orientation == "vertical" and not is_vertical(el):
            return False
    
    return True


def find_matching_elements(scene: list, spec: dict, tolerance: float = 0.1) -> list:
    """
    Find all elements in scene matching a specification.
    
    Args:
        scene: List of Excalidraw elements
        spec: Specification to match against
        tolerance: Tolerance for dimension checks
    
    Returns:
        List of matching elements
    """
    return [el for el in scene if check_element_matches(el, spec, tolerance)]


def check_nested_elements(elements: list) -> bool:
    """
    Check if elements are nested (each inside the next larger one).
    
    Args:
        elements: List of elements to check
    
    Returns:
        True if elements form a nested chain
    """
    if len(elements) < 2:
        return True
    
    # Sort by area (largest first)
    def get_area(el):
        w = abs(el.get("width", 0))
        h = abs(el.get("height", 0))
        return w * h
    
    sorted_els = sorted(elements, key=get_area, reverse=True)
    
    # Check each element is inside the previous (larger) one
    for i in range(1, len(sorted_els)):
        if not is_inside(sorted_els[i], sorted_els[i - 1]):
            return False
    
    return True


# =============================================================================
# Main Rubric Class
# =============================================================================

class GeometryRubric(vf.Rubric):
    """
    Deterministic rubric that verifies shapes via scene graph.

    Supports:
    - Single shape type verification
    - Dimension constraints (square = width ≈ height, circle = width ≈ height)
    - Element counting
    - Line orientations (horizontal, vertical)
    - Containment relationships
    - Line configurations (parallel, perpendicular, triangle)
    - Multi-type tasks
    - Nested elements
    """

    def __init__(self, tolerance: float = 0.1, angle_tolerance: float = 15.0):
        """
        Args:
            tolerance: How close width/height ratio must be to 1.0 for squares/circles.
                       Default 0.1 means 90% ratio is acceptable.
            angle_tolerance: Angle tolerance in degrees for line orientation checks.
                             Default 15° means ±15° from target angle.
        """
        super().__init__()
        self.tolerance = tolerance
        self.angle_tolerance = angle_tolerance
        self.add_reward_func(self.shape_correctness, weight=1.0)

    async def shape_correctness(self, state, info) -> float:
        """
        Check if the canvas contains the correct shape(s).

        Args:
            state: Rollout state containing 'scene_elements'
            info: Dict with verification criteria (from dataset 'info' column)

        Returns:
            1.0 if correct shape(s) found, 0.0 otherwise.
        """
        import json
        import logging
        logger = logging.getLogger(__name__)
        
        # Parse info from JSON string if needed
        if isinstance(info, str):
            try:
                answer = json.loads(info)
            except json.JSONDecodeError:
                logger.warning(f"Failed to parse info as JSON: {info}")
                return 0.0
        elif isinstance(info, dict):
            answer = info
        else:
            logger.warning(f"info is neither string nor dict: {type(info)}")
            return 0.0
        
        scene = state.get("scene_elements", [])
        logger.debug(f"scene has {len(scene)} elements: {[el.get('type') for el in scene]}")

        if not scene:
            return 0.0  # No elements drawn

        tolerance = answer.get("tolerance", self.tolerance)
        
        # Handle containment tasks (outer/inner)
        if "outer" in answer and "inner" in answer:
            return self._verify_containment(scene, answer, tolerance)
        
        # Handle multi-type tasks
        if "types" in answer:
            return self._verify_multi_type(scene, answer, tolerance)
        
        # Handle minimum different types
        if "min_different_types" in answer:
            return self._verify_min_different_types(scene, answer)
        
        # Handle single type with optional constraints
        return self._verify_single_type(scene, answer, tolerance)

    def _verify_single_type(self, scene: list, answer: dict, tolerance: float) -> float:
        """Verify single element type with optional constraints."""
        target_type = answer.get("type")
        if not target_type:
            return 0.0

        # Find matching elements
        matching = find_matching_elements(scene, answer, tolerance)
        
        if not matching:
            return 0.0
        
        # Check count if specified
        required_count = answer.get("count")
        if required_count is not None:
            if len(matching) != required_count:
                return 0.0
        
        # Check min_count if specified
        min_count = answer.get("min_count")
        if min_count is not None:
            if len(matching) < min_count:
                return 0.0
        
        # Check line configuration if specified
        line_config = answer.get("line_config")
        if line_config:
            if not self._verify_line_config(matching, line_config):
                return 0.0
        
        # Check nested if specified
        if answer.get("nested"):
            if not check_nested_elements(matching):
                return 0.0
        
        return 1.0

    def _verify_containment(self, scene: list, answer: dict, tolerance: float) -> float:
        """Verify one shape is inside another."""
        outer_spec = answer["outer"]
        inner_spec = answer["inner"]
        
        # Find outer elements
        outer_matches = find_matching_elements(scene, outer_spec, tolerance)
        if not outer_matches:
            return 0.0
        
        # Find inner elements
        inner_matches = find_matching_elements(scene, inner_spec, tolerance)
        if not inner_matches:
            return 0.0
        
        # Check if any inner is inside any outer
        for outer in outer_matches:
            for inner in inner_matches:
                if is_inside(inner, outer):
                    # Check additional elements if specified
                    if "additional" in answer:
                        for add_spec in answer["additional"]:
                            add_matches = find_matching_elements(scene, add_spec, tolerance)
                            if not add_matches:
                                return 0.0
                    return 1.0
        
        return 0.0

    def _verify_multi_type(self, scene: list, answer: dict, tolerance: float) -> float:
        """Verify multiple different element types are present."""
        required_types = answer["types"]
        requires_square = answer.get("requires_square", False)
        
        for req_type in required_types:
            spec = {"type": req_type}
            
            # Special case: if requires_square and type is rectangle
            if requires_square and req_type == "rectangle":
                spec["is_square"] = True
            
            matches = find_matching_elements(scene, spec, tolerance)
            if not matches:
                return 0.0
        
        return 1.0

    def _verify_min_different_types(self, scene: list, answer: dict) -> float:
        """Verify minimum number of different element types."""
        min_types = answer["min_different_types"]
        
        types_present = set(el.get("type") for el in scene)
        
        if len(types_present) >= min_types:
            return 1.0
        return 0.0

    def _verify_line_config(self, lines: list, config: str) -> bool:
        """Verify line configuration (parallel, perpendicular, triangle)."""
        if len(lines) < 2:
            return False
        
        if config == "parallel":
            # All lines should be parallel to each other
            for i in range(1, len(lines)):
                if not are_parallel(lines[0], lines[i], self.angle_tolerance):
                    return False
            return True
        
        elif config == "perpendicular":
            # At least two lines should be perpendicular
            if len(lines) < 2:
                return False
            return are_perpendicular(lines[0], lines[1], self.angle_tolerance)
        
        elif config == "triangle":
            # Three lines - we just verify there are 3 lines
            # (checking actual triangle formation would require intersection logic)
            return len(lines) == 3
        
        return False


# =============================================================================
# Standalone Verification Functions (for testing)
# =============================================================================

def verify_shape(elements: list, target_type: str, tolerance: float = 0.1,
                 requires_equal_dims: bool = False) -> bool:
    """
    Standalone verification function for testing.

    Args:
        elements: List of Excalidraw elements from getSceneElements()
        target_type: Expected element type (rectangle, ellipse, diamond, etc.)
        tolerance: Ratio tolerance for equal dimension check
        requires_equal_dims: Whether width must equal height (for squares/circles)

    Returns:
        True if valid shape found, False otherwise.
    """
    spec = {"type": target_type}
    if requires_equal_dims:
        if target_type == "rectangle":
            spec["is_square"] = True
        elif target_type == "ellipse":
            spec["is_circle"] = True
    
    matches = find_matching_elements(elements, spec, tolerance)
    return len(matches) > 0
