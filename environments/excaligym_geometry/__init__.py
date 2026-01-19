"""
ExcaliGym-Geometry: Visual RL environment for Excalidraw.

Use Excalidraw to draw shapes + Deterministic judge.
"""

from .excaligym_geometry import ExcalidrawEnv, load_environment
from .browser_controller import BrowserController
from .rubric import GeometryRubric, verify_shape
from .tasks import TASKS

__all__ = [
    "ExcalidrawEnv",
    "load_environment",
    "BrowserController",
    "GeometryRubric",
    "TASKS",
    "verify_shape",
]
