# ZYRON/automation/browser_automation.py
from typing import Optional, Dict, Any
from playwright.sync_api import sync_playwright
from ai.tool_registry import ToolRegistry

registry = ToolRegistry()

class BrowserAutomation:
    """
    Manages Playwright browser automation contexts.
    Uses visible headful browsers for actions visible to users,
    and headless models for background scraping.
    Ensures browser cleanup in finally blocks to prevent orphan processes.
    """
    def __init__(self):
        self.playwright = None
        self.browser = None

    def _init_browser(self, headless: bool):
        if self.playwright is None:
            self.playwright = sync_playwright().start()
        if self.browser is None:
            self.browser = self.playwright.chromium.launch(headless=headless)

    @registry.register_tool(name="browse_url", risk_level="LOW")
    def browse_url(self, url: str, background_scrape: bool = True) -> str:
        """
        Navigates to URL and extracts page text content.
        Args:
            url: Target URL
            background_scrape: If True, uses headless browser. If False, runs visible browser.
        """
        self._init_browser(headless=background_scrape)
        context = self.browser.new_context()
        page = context.new_page()
        
        try:
            page.goto(url)
            text = page.locator("body").inner_text()
            return f"Successfully extracted text content:\n{text[:600]}"
        except Exception as e:
            return f"Browsing failed: {e}"
        finally:
            page.close()
            context.close()
            self.shutdown() # Terminate processes in finally block

    @registry.register_tool(name="browser_interact", risk_level="HIGH")
    def browser_interact(self, url: str, selector: str, action: str, text_to_fill: Optional[str] = None) -> str:
        """
        Performs interaction actions (click, fill) on web elements.
        WARNING: High-risk action. Runs in headful mode so users see the browser action.
        """
        # Always run headful (headless=False) for user visible tasks
        self._init_browser(headless=False)
        context = self.browser.new_context()
        page = context.new_page()
        
        try:
            page.goto(url)
            if action == "click":
                page.click(selector)
                msg = f"Clicked selector '{selector}' on page '{url}'."
            elif action == "fill" and text_to_fill:
                page.fill(selector, text_to_fill)
                msg = f"Filled selector '{selector}' with text '{text_to_fill}' on page '{url}'."
            else:
                msg = f"Unsupported action: '{action}'"
            return msg
        except Exception as e:
            return f"Interaction failed: {e}"
        finally:
            page.close()
            context.close()
            self.shutdown() # Terminate processes in finally block

    def shutdown(self):
        if self.browser:
            try:
                self.browser.close()
            except Exception:
                pass
            self.browser = None
        if self.playwright:
            try:
                self.playwright.stop()
            except Exception:
                pass
            self.playwright = None
