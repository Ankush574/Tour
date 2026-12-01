"""Recent, evidence-backed destination status alerts from Tavily Search."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import logging
import math
import os
import re
from threading import RLock
from urllib.parse import urlparse

import requests


logger = logging.getLogger(__name__)


class DestinationAlertService:
    API_URL = "https://api.tavily.com/search"
    CACHE_TTL = 30 * 60
    MAX_RESULT_AGE = timedelta(days=30)
    REQUEST_TIMEOUT = (4, 15)

    OFFICIAL_DOMAINS = (
        "gov.in", "nic.in", "gov", "gov.uk", "gov.au", "jktdc.co.in",
        "hptdc.in", "incredibleindia.gov.in",
    )
    TRUSTED_NEWS_DOMAINS = (
        "reuters.com", "apnews.com", "bbc.com", "bbc.co.uk", "thehindu.com",
        "indianexpress.com", "hindustantimes.com", "timesofindia.indiatimes.com",
        "ndtv.com", "newindianexpress.com", "deccanherald.com", "tribuneindia.com",
        "theprint.in", "scroll.in", "telegraphindia.com", "indiatoday.in",
        "news18.com", "outlookindia.com", "theguardian.com", "aljazeera.com",
    )

    GENERIC_DESTINATION_WORDS = {
        "the", "of", "and", "at", "in", "india", "national", "park", "beach",
        "lake", "temple", "fort", "valley", "hill", "hills", "falls", "waterfall",
        "cave", "caves", "island", "gardens", "garden", "reserve", "sanctuary",
        "monastery", "viewpoint", "dam", "palace", "village", "museum", "forest",
    }

    REOPENED = re.compile(
        r"\b(reopened|reopens|reopen(ed)? today|open again|closure lifted|access restored|"
        r"resumed (?:entry|access|operations|service)|restored access)\b",
        re.IGNORECASE,
    )
    REOPENING_ANNOUNCED = re.compile(
        r"\b(will reopen|set to reopen|scheduled to reopen|reopening on|to reopen)\b",
        re.IGNORECASE,
    )
    OPEN_CONFIRMATION = re.compile(
        r"\b(currently open|open to visitors|open for visitors|open to tourists|"
        r"open now|remains open|is open|operating normally|accessible to visitors|"
        r"access is available|open daily)\b",
        re.IGNORECASE,
    )
    NEGATED_STATUS = re.compile(
        r"\b(not (?:currently )?(?:closed|shut|restricted|reopened)|not yet reopened|"
        r"not open|restriction lifted|"
        r"ban lifted|roadblock lifted|road block lifted|roads? reopened|traffic resumed|"
        r"road reopened)\b",
        re.IGNORECASE,
    )
    ROAD_DISRUPTION = re.compile(
        r"\b(roadblocks?|road blocks?|road closure|roads? closed|route blocked|"
        r"highway closed|pass closed|traffic diversion|landslides?|avalanches?|"
        r"flood(?:ing)?|washed[- ]out road|bridge closed)\b",
        re.IGNORECASE,
    )
    RESTRICTION = re.compile(
        r"\b(entry restrictions?|restricted entry|access restrictions?|access restricted|entry banned|"
        r"entry prohibited|permit required|permit only|visitor cap|limited access|"
        r"access limited|entry suspended)\b",
        re.IGNORECASE,
    )
    CLOSURE = re.compile(
        r"\b(temporarily closed|closed to visitors|closed for visitors|remains closed|"
        r"has been closed|is closed|was closed|will remain closed|shut down|closure announced|"
        r"closure of|will remain shut|closed)\b|\bno entry\b",
        re.IGNORECASE,
    )
    WEATHER_DISRUPTION = re.compile(
        r"\b(heavy snowfall|snowstorm|severe weather|weather alert|red alert|orange alert|"
        r"cyclone|storm warning|cloudburst|extreme rainfall|heavy rain|weather disruption|"
        r"flights? cancelled|trains? cancelled|ferry services? suspended)\b",
        re.IGNORECASE,
    )

    def __init__(self):
        self._cache = {}
        self._destination_locks = {}
        self._lock = RLock()

    def get_alerts(self, destination):
        """Return cached alerts or search recent news for one destination."""
        destination_id = destination["id"]
        with self._lock:
            destination_lock = self._destination_locks.setdefault(destination_id, RLock())
        with destination_lock:
            return self._get_alerts_locked(destination)

    def _get_alerts_locked(self, destination):
        destination_id = destination["id"]
        now = datetime.now(timezone.utc)
        now_epoch = now.timestamp()

        with self._lock:
            cached = self._cache.get(destination_id)
            if cached and cached["expires_epoch"] > now_epoch:
                return deepcopy(cached["data"])

        api_key = os.getenv("TAVILY_API_KEY", "").strip()
        if not api_key:
            return self._empty_result(
                destination, "unknown", "Tavily is not configured on the server.", now
            )

        try:
            search_data = self._search(destination, api_key)
            result = self._analyze(destination, search_data, now)
        except (requests.RequestException, ValueError, TypeError, KeyError) as exc:
            logger.warning(
                "Destination alert search failed for destination %s (%s)",
                destination_id,
                type(exc).__name__,
            )
            if cached:
                stale_result = deepcopy(cached["data"])
                stale_result["stale"] = True
                stale_result["warning"] = "Search is temporarily unavailable; showing cached evidence."
                return stale_result
            return self._empty_result(
                destination,
                "unknown",
                "Live alert search is temporarily unavailable. No closure has been confirmed.",
                now,
            )

        with self._lock:
            self._cache[destination_id] = {
                "data": result,
                "expires_epoch": now_epoch + self.CACHE_TTL,
            }
        return deepcopy(result)

    def _search(self, destination, api_key):
        name = destination["name"]
        location = " ".join(
            part for part in (destination.get("state"), destination.get("country")) if part
        )
        query = (
            f'"{name}" {location} (open OR closure OR closed OR roadblock OR road closure OR '
            "entry restriction OR permit OR landslide OR avalanche OR flood OR weather disruption OR reopening)"
        )
        response = requests.post(
            self.API_URL,
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "query": query,
                "topic": "news",
                "time_range": "month",
                "search_depth": "basic",
                "max_results": 10,
                "include_published_date": True,
                "filter_by_published_date": True,
                "include_answer": False,
                "include_raw_content": False,
            },
            timeout=self.REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict) or not isinstance(data.get("results", []), list):
            raise ValueError("Unexpected Tavily response format")
        return data

    def _analyze(self, destination, search_data, now):
        evidence = []
        for result in search_data.get("results", []):
            if not isinstance(result, dict):
                continue
            title = str(result.get("title") or "").strip()
            content = str(result.get("content") or "").strip()
            url = str(result.get("url") or "").strip()
            score = self._safe_score(result.get("score"))
            published = self._parse_published_date(result.get("published_date"))

            if not title or not content or not self._valid_http_url(url):
                continue
            if score < 0.30 or not published or not self._is_recent(published, now):
                continue

            combined_text = f"{title}. {content}"
            if not self._mentions_destination(destination["name"], combined_text):
                continue

            category = self._classify(combined_text)
            if not category:
                continue

            domain = urlparse(url).hostname or ""
            source_type = self._source_type(domain)
            evidence.append({
                "category": category,
                "title": title[:240],
                "url": url,
                "published_date": published.date().isoformat(),
                "source": domain.lower(),
                "source_type": source_type,
                "credible": source_type in {"official", "trusted_news"},
                "relevance": round(score, 3),
                "summary": content[:420],
                "published_at": published,
            })

        evidence.sort(key=lambda item: item["published_at"], reverse=True)
        public_sources = [
            {key: value for key, value in item.items() if key != "published_at"}
            for item in evidence[:6]
        ]
        if not evidence:
            return self._empty_result(
                destination,
                "no_alert",
                "No recent, destination-specific closure or disruption reports were found.",
                now,
                sources=[],
            )

        credible_evidence = [item for item in evidence if item["credible"]]
        latest_evidence = credible_evidence[0] if credible_evidence else evidence[0]
        category = latest_evidence["category"]
        matching = [item for item in evidence if item["category"] == category]
        credible_matching = [item for item in matching if item["credible"]]

        if category == "closed":
            official_confirmation = any(item["source_type"] == "official" for item in credible_matching)
            independent_news = {
                item["source"]
                for item in credible_matching
                if item["source_type"] == "trusted_news"
            }
            if official_confirmation or len(independent_news) >= 2:
                status = "closed"
                confidence = 0.96 if official_confirmation else 0.88
                reason = "Recent official evidence or multiple trusted news sources report a temporary closure."
            else:
                status = "unconfirmed"
                confidence = 0.52 if credible_matching else 0.30
                reason = "A recent closure report was found, but it lacks official confirmation or independent corroboration."
        elif category == "open":
            official_confirmation = any(item["source_type"] == "official" for item in credible_matching)
            independent_news = {
                item["source"]
                for item in credible_matching
                if item["source_type"] == "trusted_news"
            }
            if official_confirmation or len(independent_news) >= 2:
                status = "open"
                confidence = 0.95 if official_confirmation else 0.86
                reason = "Recent official evidence or multiple trusted news sources confirm visitor access is open."
            else:
                status = "unconfirmed"
                confidence = 0.52 if credible_matching else 0.30
                reason = "A recent report says the destination is open, but it lacks official confirmation or independent corroboration."
        elif not credible_matching:
            status = "unconfirmed"
            confidence = 0.30
            reason = "A recent status report was found, but its source could not be verified as official or trusted."
        else:
            status_map = {
                "disrupted": "disrupted",
                "restricted": "restricted",
                "reopened": "reopened",
                "reopening_announced": "reopening_announced",
            }
            status = status_map.get(category, "unconfirmed")
            confidence = 0.91 if any(item["source_type"] == "official" for item in credible_matching) else 0.76
            reason_map = {
                "disrupted": "Recent credible reporting indicates a road or weather disruption affecting this destination.",
                "restricted": "A recent credible source reports an entry, permit, or access restriction.",
                "reopened": "A recent credible source reports that access has reopened.",
                "reopening_announced": "A recent credible source reports a planned reopening.",
            }
            reason = reason_map.get(category, "Recent credible status reporting was found.")

        return {
            "destination_id": destination["id"],
            "destination_name": destination["name"],
            "status": status,
            "reason": reason,
            "confidence": confidence,
            "sources": public_sources,
            "checked_at": now.isoformat(),
            "expires_at": (now + timedelta(seconds=self.CACHE_TTL)).isoformat(),
            "stale": False,
        }

    def _empty_result(self, destination, status, reason, now, sources=None):
        return {
            "destination_id": destination["id"],
            "destination_name": destination["name"],
            "status": status,
            "reason": reason,
            "confidence": 0.0,
            "sources": sources or [],
            "checked_at": now.isoformat(),
            "expires_at": (now + timedelta(seconds=self.CACHE_TTL)).isoformat(),
            "stale": False,
        }

    @classmethod
    def _classify(cls, text):
        normalized = re.sub(r"\s+", " ", text.lower())
        if cls.NEGATED_STATUS.search(normalized):
            return None
        if cls.REOPENING_ANNOUNCED.search(normalized):
            return "reopening_announced"
        if cls.REOPENED.search(normalized):
            return "reopened"
        if cls.OPEN_CONFIRMATION.search(normalized):
            return "open"
        if cls.ROAD_DISRUPTION.search(normalized):
            return "disrupted"
        if cls.RESTRICTION.search(normalized):
            return "restricted"
        if cls.CLOSURE.search(normalized):
            return "closed"
        if cls.WEATHER_DISRUPTION.search(normalized):
            return "disrupted"
        return None

    @classmethod
    def _mentions_destination(cls, destination_name, text):
        normalized_text = cls._normalize(text)
        normalized_name = cls._normalize(destination_name)
        if not normalized_name:
            return False
        if normalized_name in normalized_text:
            return True

        tokens = {
            token for token in normalized_name.split()
            if token not in cls.GENERIC_DESTINATION_WORDS
        }
        if not tokens:
            tokens = set(normalized_name.split())
        matched = tokens.intersection(normalized_text.split())
        required = max(1, math.ceil(len(tokens) * 0.6))
        return len(matched) >= required

    @staticmethod
    def _normalize(value):
        return re.sub(r"[^a-z0-9]+", " ", str(value).lower()).strip()

    @staticmethod
    def _safe_score(value):
        try:
            return max(0.0, min(1.0, float(value)))
        except (TypeError, ValueError):
            return 0.0

    @staticmethod
    def _valid_http_url(url):
        parsed = urlparse(url)
        return parsed.scheme in {"http", "https"} and bool(parsed.hostname)

    @classmethod
    def _source_type(cls, domain):
        domain = domain.lower()
        if domain.startswith("www."):
            domain = domain[4:]
        if any(domain == root or domain.endswith(f".{root}") for root in cls.OFFICIAL_DOMAINS):
            return "official"
        if any(domain == root or domain.endswith(f".{root}") for root in cls.TRUSTED_NEWS_DOMAINS):
            return "trusted_news"
        return "unverified"

    @classmethod
    def _parse_published_date(cls, value):
        if not value:
            return None
        text = str(value).strip()
        try:
            parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            try:
                parsed = parsedate_to_datetime(text)
            except (TypeError, ValueError, OverflowError):
                return None
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)

    @classmethod
    def _is_recent(cls, published, now):
        age = now - published
        return timedelta(0) <= age <= cls.MAX_RESULT_AGE


destination_alert_service = DestinationAlertService()
