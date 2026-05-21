from typing import Any


class BrowserController:
    def __init__(
        self, headless: bool = False, default_timeout_ms: int = 10000, stealth: bool = True
    ) -> None:
        self._headless = headless
        self._timeout = default_timeout_ms
        self._stealth = stealth
        self._browser: Any = None
        self._context: Any = None
        self._page: Any = None
        self._playwright: Any = None

    async def initialize(self) -> None:
        try:
            from playwright.async_api import async_playwright

            p = await async_playwright().start()
            self._playwright = p
            self._browser = await self._playwright.chromium.launch(
                headless=self._headless,
            )
            self._context = await self._browser.new_context(
                viewport={"width": 1280, "height": 720},
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
            )
            self._page = await self._context.new_page()
        except Exception as e:
            raise RuntimeError(f"Failed to initialize browser: {e}") from e

    async def navigate(self, url: str) -> bool:
        if not self._page:
            return False
        try:
            if not url.startswith("http"):
                url = "https://" + url
            await self._page.goto(url, timeout=self._timeout, wait_until="domcontentloaded")
            return True
        except Exception:
            return False

    async def search(self, query: str, engine: str = "google") -> bool:
        urls = {
            "google": f"https://www.google.com/search?q={query}",
            "bing": f"https://www.bing.com/search?q={query}",
            "duckduckgo": f"https://duckduckgo.com/?q={query}",
        }
        url = urls.get(engine, urls["google"])
        return await self.navigate(url)

    async def click(self, selector: str) -> bool:
        if not self._page:
            return False
        try:
            await self._page.click(selector, timeout=self._timeout)
            return True
        except Exception:
            return False

    async def type_text(self, selector: str, text: str) -> bool:
        if not self._page:
            return False
        try:
            await self._page.fill(selector, text)
            return True
        except Exception:
            return False

    async def get_text(self, selector: str) -> str:
        if not self._page:
            return ""
        try:
            element = await self._page.wait_for_selector(selector, timeout=self._timeout)
            if element:
                return await element.inner_text()  # type: ignore[no-any-return]
            return ""
        except Exception:
            return ""

    async def get_url(self) -> str:
        if not self._page:
            return ""
        return self._page.url  # type: ignore[no-any-return]

    async def screenshot(self, path: str = "browser_screenshot.png") -> str:
        if not self._page:
            return ""
        await self._page.screenshot(path=path, full_page=True)
        return path

    async def execute_js(self, script: str) -> Any:
        if not self._page:
            return None
        return await self._page.evaluate(script)

    async def close(self) -> None:
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    async def __aenter__(self) -> "BrowserController":
        await self.initialize()
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()
