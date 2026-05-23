"""
AI Judge System — Web Crawler
Internet ma'lumotlarini yig'ish
"""
import asyncio, time
from dataclasses import dataclass, field
from typing import Dict, List, Optional

@dataclass
class CrawledPage:
    url: str
    title: str
    content: str
    timestamp: float = field(default_factory=time.time)
    links: List[str] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)

class WebCrawler:
    """Veb sahifalarni yuklab tahlil qilish"""
    def __init__(self, rate_limit: float = 1.0):
        self.rate_limit = rate_limit
        self._visited: set = set()
        self._last_request: float = 0.0

    async def fetch(self, url: str) -> Optional[CrawledPage]:
        # Real: aiohttp + BeautifulSoup
        await self._throttle()
        if url in self._visited:
            return None
        self._visited.add(url)
        return CrawledPage(url=url, title="[Demo sahifa]", content="[Kontent]", links=[])

    async def search_and_fetch(self, query: str, num_results: int = 5) -> List[CrawledPage]:
        # Real: Google Search API + fetch
        return []

    async def _throttle(self):
        elapsed = time.time() - self._last_request
        if elapsed < self.rate_limit:
            await asyncio.sleep(self.rate_limit - elapsed)
        self._last_request = time.time()
