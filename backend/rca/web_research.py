"""Optional, privacy-conscious public-web research for RCA recommendations."""
from __future__ import annotations
import html
import logging
import os
import re
from urllib.parse import quote_plus
from urllib.request import Request, urlopen

logger = logging.getLogger(__name__)


def _strip_html(value: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html.unescape(value))).strip()


def search_public_guidance(query: str, limit: int = 3) -> list[dict[str, str]]:
    """Search DuckDuckGo's public HTML endpoint without introducing a paid API dependency."""
    if os.getenv("RCA_ENABLE_WEB_RESEARCH", "true").lower() not in ("1", "true", "yes"):
        return []
    try:
        url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
        request = Request(url, headers={"User-Agent": "InsightAI-RCA/1.0 (+https://insightai.app)"})
        with urlopen(request, timeout=float(os.getenv("RCA_WEB_SEARCH_TIMEOUT", "4"))) as response:
            page = response.read().decode("utf-8", errors="replace")
        matches = re.findall(r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>', page, flags=re.S)
        results = []
        for href, title in matches:
            title = _strip_html(title)
            if title and href.startswith("http"):
                results.append({"title": title, "url": html.unescape(href)})
            if len(results) == limit:
                break
        return results
    except Exception as exc:
        logger.info("RCA public-web research unavailable: %s", exc)
        return []


def build_recommendations(question: str, analysis: dict) -> list[dict[str, object]]:
    """Map data-supported possible drivers to actions and enrich them with public sources.

    The search query intentionally excludes row-level values and business figures.
    """
    metric = analysis["performance_change"].get("metric", "business performance").replace("_", " ")
    driver_text = " ".join(str(cause.get("possible_cause") or "") for cause in analysis.get("root_causes", [])) .lower()
    if "inventory" in driver_text or "stock" in driver_text:
        action, topic = "Review stock availability, replenishment lead times, and reorder thresholds for the affected contributor.", "retail inventory stockout prevention replenishment best practices"
    elif "price" in driver_text or "discount" in driver_text:
        action, topic = "Review the affected pricing and discount changes against demand and comparable offers before making an adjustment.", "retail pricing promotion effectiveness best practices"
    elif "quantity" in driver_text or "units" in driver_text or "orders" in driver_text:
        action, topic = "Review demand, conversion, and order-flow changes for the affected contributor before choosing an intervention.", "retail demand sales conversion improvement best practices"
    else:
        action, topic = "Validate the leading contributor with the operational owner, then investigate the relevant product, location, and customer-segment changes.", f"retail {metric} performance improvement root cause analysis best practices"
    sources = search_public_guidance(topic)
    recommendation = {"action": action, "basis": "Derived from the RCA evidence; external sources provide general implementation guidance, not proof of cause.", "sources": sources}
    if not sources:
        recommendation["research_status"] = "Public-web research was unavailable; this action is based only on the dataset evidence."
    return [recommendation]
