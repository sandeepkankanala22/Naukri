"""Naukri job scraper using Playwright + API interception."""
from __future__ import annotations

import asyncio
import logging
from typing import Callable

from playwright.async_api import Browser, Page, async_playwright

from backend.config import JOBS_PER_PAGE, NAUKRI_BASE_URL, SCRAPER_HEADLESS
from scraper.models import JobRecord
from scraper.parser import dedupe_jobs, parse_api_job
from scraper.url_builder import build_api_params, build_search_url

logger = logging.getLogger(__name__)

ProgressCallback = Callable[[str, int, int], None]

BLOCKED_RESOURCE_TYPES = {"image", "font", "media", "stylesheet"}
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)


class NaukriScraper:
    """Collect job postings from Naukri for a keyword across multiple pages."""

    def __init__(self, headless: bool | None = None):
        self.headless = SCRAPER_HEADLESS if headless is None else headless

    async def scrape(
        self,
        keyword: str,
        pages: int,
        on_progress: ProgressCallback | None = None,
    ) -> list[JobRecord]:
        keyword = keyword.strip()
        if not keyword:
            raise ValueError("Keyword is required.")

        all_jobs: list[JobRecord] = []

        async with async_playwright() as playwright:
            browser = await self._launch_browser(playwright)
            try:
                context = await self._create_context(browser)
                page = await context.new_page()
                await self._setup_routing(page)

                session_ready = await self._warm_up_session(page)
                if not session_ready:
                    raise RuntimeError(
                        "Naukri blocked the browser session (Access Denied). "
                        "Try again in a few minutes or reduce pages."
                    )

                for page_no in range(1, pages + 1):
                    if on_progress:
                        on_progress("scraping", page_no, pages)

                    page_jobs = await self._scrape_page(context, page, keyword, page_no)
                    all_jobs.extend(page_jobs)
                    logger.info("Page %s/%s: collected %s jobs", page_no, pages, len(page_jobs))

                    if not page_jobs and page_no == 1:
                        raise RuntimeError(
                            "No jobs found. Naukri may require verification — "
                            "try with fewer pages or a different keyword."
                        )
            finally:
                await browser.close()

        return dedupe_jobs(all_jobs)

    async def _launch_browser(self, playwright) -> Browser:
        launch_args = {
            "headless": self.headless,
            "args": [
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
            ],
        }
        for channel in ("msedge", "chrome", None):
            try:
                if channel:
                    return await playwright.chromium.launch(channel=channel, **launch_args)
                return await playwright.chromium.launch(**launch_args)
            except Exception as exc:
                logger.debug("Browser launch failed (%s): %s", channel, exc)
        raise RuntimeError("Could not launch a browser. Run: playwright install chromium")

    async def _create_context(self, browser: Browser):
        context = await browser.new_context(
            viewport={"width": 1366, "height": 768},
            user_agent=USER_AGENT,
            locale="en-IN",
            timezone_id="Asia/Kolkata",
        )
        await context.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined});"
        )
        return context

    async def _setup_routing(self, page: Page) -> None:
        async def route_handler(route):
            if route.request.resource_type in BLOCKED_RESOURCE_TYPES:
                await route.abort()
            else:
                await route.continue_()

        await page.route("**/*", route_handler)

    async def _warm_up_session(self, page: Page) -> bool:
        """Visit Naukri homepage to obtain cookies before search."""
        try:
            await page.goto(NAUKRI_BASE_URL, wait_until="domcontentloaded", timeout=45000)
            await page.wait_for_timeout(2000)
            title = (await page.title()).lower()
            if "access denied" in title:
                # Retry via jobs-search which sometimes bypasses CDN block
                await page.goto(
                    f"{NAUKRI_BASE_URL}/jobs-search?k=python",
                    wait_until="domcontentloaded",
                    timeout=45000,
                )
                await page.wait_for_timeout(2000)
                title = (await page.title()).lower()
            return "access denied" not in title
        except Exception as exc:
            logger.warning("Warm-up failed: %s", exc)
            return False

    async def _scrape_page(self, context, page: Page, keyword: str, page_no: int) -> list[JobRecord]:
        url = build_search_url(keyword, page_no)
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=45000)
            await page.wait_for_timeout(1500)
        except Exception as exc:
            logger.warning("Navigation failed for %s: %s", url, exc)

        # Strategy 1: in-page fetch (uses browser cookies + page context)
        api_jobs = await self._fetch_via_page_evaluate(page, keyword, page_no)
        if api_jobs:
            return api_jobs

        # Strategy 2: Playwright request context
        api_jobs = await self._fetch_via_context_request(context, keyword, page_no)
        if api_jobs:
            return api_jobs

        # Strategy 3: re-navigate and intercept API response
        try:
            async with page.expect_response(
                lambda r: "jobapi/v3/search" in r.url and r.status == 200,
                timeout=10000,
            ) as response_info:
                await page.reload(wait_until="domcontentloaded", timeout=30000)
            response = await response_info.value
            payload = await response.json()
            jobs = payload.get("jobDetails") or []
            if jobs:
                return [parse_api_job(job) for job in jobs]
        except Exception as exc:
            logger.debug("Reload intercept failed: %s", exc)

        # Strategy 4: DOM fallback
        return await self._parse_dom_cards(page)

    async def _fetch_via_page_evaluate(
        self, page: Page, keyword: str, page_no: int
    ) -> list[JobRecord]:
        """Fetch jobapi from within the browser (best compatibility with Naukri)."""
        params = build_api_params(keyword, page_no, JOBS_PER_PAGE)
        try:
            result = await page.evaluate(
                """async (params) => {
                    const qs = new URLSearchParams(params);
                    const res = await fetch(
                        'https://www.naukri.com/jobapi/v3/search?' + qs.toString(),
                        {
                            headers: {
                                'Accept': 'application/json',
                                'appid': '109',
                                'systemid': '109',
                            },
                            credentials: 'include',
                        }
                    );
                    if (!res.ok) return { ok: false, status: res.status };
                    const data = await res.json();
                    return { ok: true, jobs: data.jobDetails || [] };
                }""",
                params,
            )
            if not result or not result.get("ok"):
                return []
            return [parse_api_job(job) for job in result.get("jobs", [])]
        except Exception as exc:
            logger.debug("Page evaluate fetch failed page %s: %s", page_no, exc)
            return []

    async def _fetch_via_context_request(
        self, context, keyword: str, page_no: int
    ) -> list[JobRecord]:
        """Use Playwright request context (shares cookies) for fast pagination."""
        params = build_api_params(keyword, page_no, JOBS_PER_PAGE)
        query = "&".join(f"{k}={self._encode(v)}" for k, v in params.items())
        api_url = f"{NAUKRI_BASE_URL}/jobapi/v3/search?{query}"

        try:
            response = await context.request.get(
                api_url,
                headers={
                    "Accept": "application/json",
                    "appid": "109",
                    "systemid": "109",
                    "Referer": build_search_url(keyword, page_no),
                },
            )
            if response.status != 200:
                return []
            payload = await response.json()
            jobs = payload.get("jobDetails") or []
            return [parse_api_job(job) for job in jobs]
        except Exception as exc:
            logger.debug("Context API fetch failed page %s: %s", page_no, exc)
            return []

    async def _parse_dom_cards(self, page: Page) -> list[JobRecord]:
        """Fallback parser when API interception is unavailable."""
        selectors = [".srp-jobtuple-wrapper", ".cust-job-tuple", ".jobTuple"]
        cards = None
        for selector in selectors:
            locator = page.locator(selector)
            if await locator.count() > 0:
                cards = locator
                break
        if cards is None:
            return []

        jobs: list[JobRecord] = []
        count = await cards.count()
        for i in range(count):
            card = cards.nth(i)
            title_el = card.locator("a.title, h2 a, .title")
            title = await title_el.first.inner_text() if await title_el.count() else ""
            href = await title_el.first.get_attribute("href") if await title_el.count() else ""
            company = await self._card_text(card, ".comp-name, .comp-dtls-wrap a")
            experience = await self._card_text(card, ".expwdth, .exp-wrap")
            location = await self._card_text(card, ".locWdth, .loc-wrap")
            skills = await self._card_text(card, ".tags-gtm, .srp-skills")
            posted = await self._card_text(card, ".job-post-day")
            jobs.append(
                JobRecord(
                    title=title.strip(),
                    company=company.strip(),
                    experience=experience.strip(),
                    location=location.strip(),
                    key_skills=skills.strip(),
                    posted_date=posted.strip(),
                    job_url=href or "",
                )
            )
        return jobs

    @staticmethod
    async def _card_text(card, selector: str) -> str:
        loc = card.locator(selector)
        if await loc.count():
            return (await loc.first.inner_text()).strip()
        return ""

    @staticmethod
    def _encode(value: str) -> str:
        from urllib.parse import quote

        return quote(value, safe="")


def scrape_jobs(
    keyword: str,
    pages: int,
    on_progress: ProgressCallback | None = None,
    headless: bool | None = None,
) -> list[JobRecord]:
    """Synchronous wrapper for FastAPI endpoints."""
    scraper = NaukriScraper(headless=headless)
    return asyncio.run(scraper.scrape(keyword, pages, on_progress))
