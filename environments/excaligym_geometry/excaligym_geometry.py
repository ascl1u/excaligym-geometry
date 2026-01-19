"""
ExcaliGym-Geometry: Use Excalidraw to draw shapes + Deterministic judge.

A visual RL environment for training agents on canvas-based UI interaction.
"""

import verifiers as vf
from datasets import Dataset

from browser_controller import BrowserController
from rubric import GeometryRubric
from tasks import TASKS


class ExcalidrawEnv(vf.StatefulToolEnv):
    """
    Environment for drawing shapes in Excalidraw.

    Agent uses tools to:
    1. select_tool() - Choose a drawing tool
    2. draw_shape() - Drag to create a shape
    3. submit() - Submit for evaluation

    Reward is deterministic based on scene graph inspection.
    """

    def __init__(self, tolerance: float = 0.1, headless: bool = True, **kwargs):
        """
        Args:
            tolerance: How close width/height must be for squares/circles.
            headless: Run browser in headless mode.
        """
        super().__init__(**kwargs)
        self.tolerance = tolerance
        self.headless = headless

        # Register tools with hidden 'state' argument
        self.add_tool(self.select_tool, args_to_skip=["state"])
        self.add_tool(self.draw_shape, args_to_skip=["state"])
        self.add_tool(self.submit, args_to_skip=["state"])

    async def setup_state(self, state, **kwargs):
        """Initialize browser for each rollout."""
        state["browser"] = BrowserController()
        await state["browser"].launch(headless=self.headless)
        state["initial_screenshot"] = await state["browser"].screenshot()
        state["scene_elements"] = []
        state["task_done"] = False
        return await super().setup_state(state, **kwargs)

    def update_tool_args(self, tool_name, tool_args, messages, state, **kwargs):
        """Inject state into tool calls."""
        tool_args["state"] = state
        return tool_args

    async def select_tool(self, name: str, state) -> dict:
        """
        Select a drawing tool from the toolbar.

        Args:
            name: Tool name - one of: rectangle, ellipse, diamond, arrow, line, freedraw

        Returns:
            Status and current screenshot.
        """
        browser = state["browser"]
        success = await browser.select_tool(name)

        if not success:
            return {
                "status": "error",
                "message": f"Unknown tool: {name}. Use: rectangle, ellipse, diamond, arrow, line, freedraw",
            }

        screenshot = await browser.screenshot()
        return {
            "status": "success",
            "tool": name,
            "screenshot": screenshot,
        }

    async def draw_shape(
        self, x1: int, y1: int, x2: int, y2: int, state
    ) -> dict:
        """
        Draw a shape by dragging from (x1, y1) to (x2, y2).

        Args:
            x1: Start X coordinate (0-1920)
            y1: Start Y coordinate (0-1080)
            x2: End X coordinate (0-1920)
            y2: End Y coordinate (0-1080)

        Returns:
            Status and current screenshot.
        """
        browser = state["browser"]
        await browser.drag(x1, y1, x2, y2)
        await browser.deselect()  # Deselect to allow drawing inside existing shapes
        screenshot = await browser.screenshot()

        return {
            "status": "success",
            "coordinates": {"x1": x1, "y1": y1, "x2": x2, "y2": y2},
            "screenshot": screenshot,
        }

    async def submit(self, state) -> dict:
        """
        Submit the drawing for evaluation.

        Call this when you have finished drawing.

        Returns:
            Submission status and element count.
        """
        browser = state["browser"]
        scene = await browser.get_scene_elements()
        state["scene_elements"] = scene
        state["task_done"] = True

        return {
            "status": "submitted",
            "element_count": len(scene),
            "message": "Drawing submitted for evaluation.",
        }

    @vf.stop
    async def task_completed(self, state) -> bool:
        """Stop condition: agent called submit()."""
        return state.get("task_done", False)

    @vf.cleanup
    async def close_browser(self, state):
        """Cleanup: close browser after rollout."""
        if "browser" in state and state["browser"]:
            try:
                await state["browser"].close()
            except Exception:
                # Ignore cleanup errors - browser may already be closed
                pass


def load_environment(
    tolerance: float = 0.1,
    max_turns: int = 10,
    headless: bool = True,
    **kwargs,
) -> vf.Environment:
    """
    Load the ExcaliGym-Geometry environment.

    Args:
        tolerance: Dimension tolerance for squares/circles (default 0.1).
        max_turns: Maximum tool calls allowed (default 10).
        headless: Run browser headlessly (default True).

    Returns:
        Configured ExcalidrawEnv ready for evaluation.
    """
    # Build dataset from task definitions
    # Use 'info' for structured verification criteria (not 'answer' which is for simple strings)
    import json
    dataset_rows = []
    for task in TASKS:
        dataset_rows.append({
            "prompt": [{"role": "user", "content": task["prompt"]}],
            "info": json.dumps(task["answer"]),  # JSON string for varying schemas
        })

    dataset = Dataset.from_list(dataset_rows)

    # Create rubric
    rubric = GeometryRubric(tolerance=tolerance)

    # System prompt
    system_prompt = """You are an AI agent controlling an Excalidraw canvas.
Your task is to draw the requested shape(s).

## Available Tools

1. **select_tool(name)** - Select a drawing tool
   - Options: rectangle, ellipse, diamond, arrow, line, freedraw
   - Example: select_tool("rectangle")

2. **draw_shape(x1, y1, x2, y2)** - Draw by dragging from start to end
   - Canvas size: 1920 x 1080 pixels
   - Coordinates: x1,y1 = start point, x2,y2 = end point
   - Example: draw_shape(400, 300, 600, 500)

3. **submit()** - Submit your drawing for evaluation
   - Call this after you finish drawing
"""

    return ExcalidrawEnv(
        dataset=dataset,
        rubric=rubric,
        system_prompt=system_prompt,
        tolerance=tolerance,
        max_turns=max_turns,
        headless=headless,
        **kwargs,
    )
