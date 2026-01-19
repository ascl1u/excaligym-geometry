"""
BrowserController - Playwright wrapper for Excalidraw control.

Provides keyboard shortcuts, mouse events, and API access to Excalidraw.
"""

from playwright.async_api import async_playwright
from pathlib import Path
import base64
import asyncio
import threading
import http.server
import socketserver


class BrowserController:
    """Playwright wrapper for controlling Excalidraw canvas."""

    # Excalidraw keyboard shortcuts for tool selection
    KEYBOARD_SHORTCUTS = {
        "selection": "v",
        "rectangle": "r",
        "ellipse": "o",
        "diamond": "d",
        "arrow": "a",
        "line": "l",
        "freedraw": "p",
        "text": "t",
        "eraser": "e",
    }

    def __init__(self):
        self.playwright = None
        self.browser = None
        self.page = None
        self._server = None
        self._server_thread = None
        self._server_port = None

    def _start_http_server(self, directory: Path, port: int = 0) -> int:
        """Start a simple HTTP server in a background thread.
        
        Args:
            directory: Directory to serve files from.
            port: Port number (0 = auto-assign).
            
        Returns:
            The port number the server is running on.
        """
        # Create a handler class that serves from the specified directory
        # without changing the global working directory
        serve_directory = str(directory)
        
        class DirectoryHandler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory=serve_directory, **kwargs)
            
            def log_message(self, format, *args):
                # Suppress log messages
                pass
        
        self._server = socketserver.TCPServer(("127.0.0.1", port), DirectoryHandler)
        self._server_port = self._server.server_address[1]
        
        self._server_thread = threading.Thread(target=self._server.serve_forever)
        self._server_thread.daemon = True
        self._server_thread.start()
        
        return self._server_port

    async def launch(self, html_path: str = None, headless: bool = True):
        """
        Launch browser and open Excalidraw.

        Args:
            html_path: Path to excalidraw.html. Defaults to same directory.
            headless: Run in headless mode. Default True.
        """
        if html_path is None:
            html_path = Path(__file__).parent / "excalidraw.html"
        else:
            html_path = Path(html_path)
        
        # Start local HTTP server to serve the HTML (needed for ES modules)
        html_dir = html_path.parent
        port = self._start_http_server(html_dir)
        url = f"http://127.0.0.1:{port}/{html_path.name}"

        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=headless)
        self.page = await self.browser.new_page(
            viewport={"width": 1920, "height": 1080}
        )

        # Open via HTTP (not file://)
        await self.page.goto(url)

        # Wait for Excalidraw API to be exposed
        await self.page.wait_for_function(
            "window.excalidrawAPI !== undefined", timeout=60000
        )
        
        # Click canvas to focus it (needed for keyboard shortcuts to work)
        await asyncio.sleep(0.5)
        await self.page.mouse.click(960, 540)  # Center of 1920x1080
        await asyncio.sleep(0.2)

    def _check_page(self):
        """Check if page is still valid."""
        if self.page is None or self.page.is_closed():
            raise RuntimeError("Browser page is closed or not initialized")

    async def select_tool(self, name: str) -> bool:
        """
        Select a drawing tool via keyboard shortcut.

        Args:
            name: Tool name (rectangle, ellipse, diamond, arrow, line, freedraw, text)

        Returns:
            True if tool was selected, False if unknown tool.
        """
        self._check_page()
        key = self.KEYBOARD_SHORTCUTS.get(name.lower())
        if key:
            await self.page.keyboard.press(key)
            return True
        return False

    async def drag(self, x1: int, y1: int, x2: int, y2: int, steps: int = 10):
        """
        Draw by dragging from (x1, y1) to (x2, y2).

        Args:
            x1, y1: Start coordinates
            x2, y2: End coordinates
            steps: Number of intermediate steps for smooth movement
        """
        self._check_page()
        await self.page.mouse.move(x1, y1)
        await self.page.mouse.down()
        await self.page.mouse.move(x2, y2, steps=steps)
        await self.page.mouse.up()

    async def click(self, x: int, y: int):
        """Click at coordinates."""
        self._check_page()
        await self.page.mouse.click(x, y)

    async def deselect(self):
        """Deselect current selection using Excalidraw API."""
        self._check_page()
        await asyncio.wait_for(
            self.page.evaluate(
                "window.excalidrawAPI.updateScene({ appState: { selectedElementIds: {} } })"
            ),
            timeout=5.0
        )

    async def screenshot(self) -> str:
        """
        Capture screenshot as base64-encoded PNG.

        Returns:
            Base64 string of the screenshot.
        """
        self._check_page()
        data = await asyncio.wait_for(self.page.screenshot(), timeout=30.0)
        return base64.b64encode(data).decode()

    async def screenshot_bytes(self) -> bytes:
        """
        Capture screenshot as raw bytes.

        Returns:
            PNG image bytes.
        """
        self._check_page()
        return await asyncio.wait_for(self.page.screenshot(), timeout=30.0)

    async def get_scene_elements(self) -> list:
        """
        Get all scene elements via Excalidraw API.

        Returns:
            List of element dictionaries with type, width, height, etc.
        """
        self._check_page()
        return await asyncio.wait_for(
            self.page.evaluate("window.excalidrawAPI.getSceneElements()"),
            timeout=10.0
        )

    async def reset(self):
        """Clear the canvas - remove all elements."""
        self._check_page()
        await asyncio.wait_for(
            self.page.evaluate("window.excalidrawAPI.updateScene({ elements: [] })"),
            timeout=10.0
        )

    async def get_app_state(self) -> dict:
        """Get current app state (selected tool, colors, etc.)."""
        self._check_page()
        return await asyncio.wait_for(
            self.page.evaluate("window.excalidrawAPI.getAppState()"),
            timeout=10.0
        )

    async def close(self):
        """Close browser and cleanup resources."""
        # Close browser first
        if self.browser:
            try:
                await asyncio.wait_for(self.browser.close(), timeout=5.0)
            except asyncio.TimeoutError:
                pass  # Browser close timed out, continue cleanup
            except Exception:
                pass  # Ignore browser close errors
            self.browser = None
        
        # Stop playwright
        if self.playwright:
            try:
                await asyncio.wait_for(self.playwright.stop(), timeout=5.0)
            except asyncio.TimeoutError:
                pass  # Playwright stop timed out
            except Exception:
                pass  # Ignore errors
            self.playwright = None
        
        # Shutdown HTTP server (runs in background thread)
        if self._server:
            try:
                # shutdown() is blocking, run in executor to avoid blocking event loop
                loop = asyncio.get_event_loop()
                await asyncio.wait_for(
                    loop.run_in_executor(None, self._server.shutdown),
                    timeout=2.0
                )
            except asyncio.TimeoutError:
                pass  # Server shutdown timed out
            except Exception:
                pass  # Ignore errors
            self._server = None
        
        self.page = None


# Quick test function
async def _test():
    """Test the browser controller."""
    bc = BrowserController()
    try:
        print("Launching browser...")
        await bc.launch(headless=False)

        print("Selecting rectangle tool...")
        await bc.select_tool("rectangle")

        print("Drawing a rectangle...")
        await bc.drag(400, 300, 600, 500)

        print("Getting scene elements...")
        elements = await bc.get_scene_elements()
        print(f"Elements: {elements}")

        print("Taking screenshot...")
        screenshot = await bc.screenshot()
        print(f"Screenshot length: {len(screenshot)} chars")

        input("Press Enter to close...")

    finally:
        await bc.close()
        print("Done!")


if __name__ == "__main__":
    import asyncio

    asyncio.run(_test())
