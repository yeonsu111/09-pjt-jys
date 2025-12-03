import re
import html
import requests
from urllib.parse import quote

from django.conf import settings

NAVER_NEWS_URL = "https://openapi.naver.com/v1/search/news.json"

def _clean_html(text: str) -> str:
    if not text:
        return ""
    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", "", text)  # <b> 같은 태그 제거
    return text.strip()

def fetch_naver_news(query: str, display: int = 20):
    if not settings.NAVER_CLIENT_ID or not settings.NAVER_CLIENT_SECRET:
        raise RuntimeError("NAVER_CLIENT_ID / NAVER_CLIENT_SECRET 이 설정되지 않았습니다 (.env 확인).")

    headers = {
        "X-Naver-Client-Id": settings.NAVER_CLIENT_ID,
        "X-Naver-Client-Secret": settings.NAVER_CLIENT_SECRET,
    }

    params = {
        "query": query,
        "display": display,
        "sort": "date",
    }

    res = requests.get(NAVER_NEWS_URL, headers=headers, params=params, timeout=10)
    res.raise_for_status()
    data = res.json()

    items = []
    for it in data.get("items", []):
        items.append({
            "title": _clean_html(it.get("title")),
            "link": it.get("link", ""),
            "description": _clean_html(it.get("description")),
            "pub_date": it.get("pubDate", ""),
        })
    return items
