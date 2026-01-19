# ExcaliGym-Geometry

## Overview

- **Environment ID**: `excaligym-geometry`
- **Short description**: Visual RL environment for training agents to draw geometric shapes on an Excalidraw canvas with deterministic verification
- **Tags**: browser, multimodal, canvas, tool-use, verifiable-reward

## Datasets

- **Primary dataset**: Built-in tasks across 7 categories (basic shapes, line orientations, multiple shapes, containment, line configurations, complex compositions)
- **Source**: Generated programmatically from `tasks.py`
- **Split sizes**: 35 tasks (configurable via `num_examples`)

## Task

- **Type**: multi-turn, tool use, visual
- **Parser**: Standard tool parser with Excalidraw API
- **Rubric overview**: 100% deterministic verification via `excalidrawAPI.getSceneElements()` - checks element types, dimensions, counts, orientations, and spatial relationships

## Quickstart

Install Playwright browser:

```bash
playwright install chromium
```

Install environment:

```bash
prime env install excaligym-geometry
```

Run an evaluation:

```bash
prime eval run excaligym-geometry -m gpt-4o -n 35
```

Configure with environment arguments:

```bash
prime eval run excaligym-geometry -m gpt-4o -a '{"tolerance": 0.15, "max_turns": 15}'
```

## Environment Arguments

| Arg | Type | Default | Description |
|-----|------|---------|-------------|
| tolerance | float | 0.1 | How close width/height ratio must be for squares/circles (0.1 = 90%) |
| max_turns | int | 10 | Maximum tool calls allowed per task |
| headless | bool | True | Run browser in headless mode |

## Metrics

| Metric | Meaning |
|--------|---------|
| reward | Binary reward (1.0 if task completed correctly, 0.0 otherwise) |
| shape_correctness | Same as reward - verifies element types, counts, dimensions, relationships |
| num_turns | Number of conversation turns used |
| total_tool_calls | Total tools called during episode |
| select_tool_calls | Number of tool selection calls |
| draw_shape_calls | Number of drawing operations |
| submit_calls | Number of submission attempts |

## How It Works

1. **Environment Loader** (`excaligym_geometry.py`):
   - Loads 35 tasks from `tasks.py` with prompts and verification schemas
   - Creates Verifiers-compatible dataset
   - Spawns headless Chromium browser with Excalidraw

2. **Browser Controller** (`browser_controller.py`):
   - Playwright wrapper for keyboard shortcuts and mouse events
   - Serves `excalidraw.html` via local HTTP server
   - Exposes `select_tool()`, `drag()`, `screenshot()`, `get_scene_elements()`

3. **Deterministic Rubric** (`rubric.py`):
   - Verifies shapes via `excalidrawAPI.getSceneElements()` scene graph
   - Checks: element types, dimension ratios, counts, orientations, containment, nesting
   - No VLM required - 100% reproducible rewards

## Tools

| Tool | Description |
|------|-------------|
| `select_tool(name)` | Select drawing tool: rectangle, ellipse, diamond, arrow, line, freedraw |
| `draw_shape(x1, y1, x2, y2)` | Draw by dragging from start to end point (canvas: 1920x1080) |
| `submit()` | Submit drawing for evaluation |

## Task Categories

| Category | Count | Difficulty | Examples |
|----------|-------|------------|----------|
| Basic Shapes | 7 | Easy | rectangle, square, circle, ellipse, diamond, arrow, line |
| Line Orientations | 4 | Easy | horizontal/vertical lines and arrows |
| Multiple Identical | 5 | Medium | 2 circles, 3 rectangles, 4 diamonds |
| Multiple Different | 5 | Medium | rectangle + circle, square + diamond |
| Containment | 5 | Hard | circle inside rectangle, nested squares |
| Lines & Angles | 4 | Hard | parallel lines, perpendicular lines, triangle |
| Complex Compositions | 5 | Hard | concentric circles, nested squares, multi-element |

## Local Testing

```bash
python environments/excaligym_geometry/test_integration.py
```

Expected: `ALL TESTS PASSED!`
