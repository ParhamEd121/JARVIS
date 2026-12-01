from typing import Any
from playwright.sync_api import sync_playwright


class BrowserTool:

    def __init__(self):
        self.playwright = None
        self.browser = None
        self.page = None

    def start(self):

        if self.browser:
            return

        self.playwright = sync_playwright().start()

        self.browser = self.playwright.chromium.launch(
            headless=False,
            channel="msedge",
        )

        self.page = self.browser.new_page()

    def open(self, url: str):

        self.start()

        self.page.goto(url)

        return {
            "success": True,
            "data": f"Opened {url}"
        }

    def title(self):

        self.start()

        return {
            "success": True,
            "data": self.page.title()
        }

    def current_url(self):

        self.start()

        return {
            "success": True,
            "data": self.page.url
        }

    def close(self):

        if self.browser:

            self.browser.close()

            self.playwright.stop()

            self.browser = None
            self.playwright = None
            self.page = None

        return {
            "success": True,
            "data": "Browser closed"
        }

    def run(
        self,
        action: str,
        **kwargs,
    ) -> Any:

        actions = {
            "open": self.open,
            "title": self.title,
            "current_url": self.current_url,
            "close": self.close,
        }

        if action not in actions:

            return {
                "success": False,
                "error": f"Unknown action: {action}"
            }

        try:

            return actions[action](**kwargs)

        except Exception as e:

            return {
                "success": False,
                "error": str(e)
            }