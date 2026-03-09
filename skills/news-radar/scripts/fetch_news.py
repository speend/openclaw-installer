#!/usr/bin/env python3
"""
News Radar — 新闻热点抓取脚本
从国内外多个新闻源抓取热点新闻，输出 JSON 格式。
"""

import json
import hashlib
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

try:
    import feedparser
except ImportError:
    print("Error: feedparser not installed. Run: pip install feedparser", file=sys.stderr)
    sys.exit(1)

try:
    import requests
except ImportError:
    print("Error: requests not installed. Run: pip install requests", file=sys.stderr)
    sys.exit(1)

# ---------------------------------------------------------------------------
# 配置
# ---------------------------------------------------------------------------

CACHE_FILE = Path.home() / ".openclaw" / "news-radar-cache.json"
REQUEST_TIMEOUT = 15  # 秒
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)
HEADERS = {"User-Agent": USER_AGENT}

# ---------------------------------------------------------------------------
# 缓存 / 去重
# ---------------------------------------------------------------------------


def _title_hash(title: str) -> str:
    """基于标题生成哈希，用于去重。"""
    return hashlib.md5(title.strip().lower().encode("utf-8")).hexdigest()


def load_cache() -> dict:
    """加载已推送新闻的缓存。"""
    if CACHE_FILE.exists():
        try:
            data = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
            # 只保留最近 48 小时的缓存条目
            cutoff = time.time() - 48 * 3600
            return {k: v for k, v in data.items() if v > cutoff}
        except (json.JSONDecodeError, KeyError):
            return {}
    return {}


def save_cache(cache: dict) -> None:
    """保存缓存到文件。"""
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    CACHE_FILE.write_text(json.dumps(cache), encoding="utf-8")


def is_duplicate(title: str, cache: dict) -> bool:
    """检查新闻是否已经推送过。"""
    return _title_hash(title) in cache


def mark_seen(title: str, cache: dict) -> None:
    """标记新闻为已推送。"""
    cache[_title_hash(title)] = time.time()


# ---------------------------------------------------------------------------
# 新闻源抓取函数
# ---------------------------------------------------------------------------


def fetch_rss(url: str, source_name: str, limit: int = 20) -> list[dict]:
    """通用 RSS 抓取。"""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        feed = feedparser.parse(resp.content)
        results = []
        for entry in feed.entries[:limit]:
            title = entry.get("title", "").strip()
            if not title:
                continue
            results.append({
                "title": title,
                "source": source_name,
                "link": entry.get("link", ""),
                "published": entry.get("published", ""),
                "summary": (entry.get("summary") or "")[:200].strip(),
            })
        return results
    except Exception as e:
        print(f"[WARN] RSS fetch failed for {source_name}: {e}", file=sys.stderr)
        return []


# ---- 国内源 ----

def fetch_weibo_hot() -> list[dict]:
    """微博热搜。"""
    url = "https://weibo.com/ajax/side/hotSearch"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        results = []
        for item in data.get("data", {}).get("realtime", [])[:20]:
            word = item.get("word", "")
            if not word:
                continue
            results.append({
                "title": word,
                "source": "微博热搜",
                "link": f"https://s.weibo.com/weibo?q=%23{word}%23",
                "published": datetime.now(timezone.utc).isoformat(),
                "summary": item.get("label_name", ""),
            })
        return results
    except Exception as e:
        print(f"[WARN] Weibo fetch failed: {e}", file=sys.stderr)
        return []


def fetch_zhihu_hot() -> list[dict]:
    """知乎热榜。"""
    url = "https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total?limit=20"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        results = []
        for item in data.get("data", [])[:20]:
            target = item.get("target", {})
            title = target.get("title", "").strip()
            if not title:
                continue
            results.append({
                "title": title,
                "source": "知乎热榜",
                "link": f"https://www.zhihu.com/question/{target.get('id', '')}",
                "published": datetime.now(timezone.utc).isoformat(),
                "summary": (target.get("excerpt") or "")[:200],
            })
        return results
    except Exception as e:
        print(f"[WARN] Zhihu fetch failed: {e}", file=sys.stderr)
        return []


def fetch_36kr() -> list[dict]:
    """36氪 RSS。"""
    return fetch_rss("https://36kr.com/feed", "36氪")


def fetch_thepaper() -> list[dict]:
    """澎湃新闻 RSS。"""
    return fetch_rss("https://feedx.net/rss/thepaper.xml", "澎湃新闻")


def fetch_toutiao_hot() -> list[dict]:
    """今日头条热榜。"""
    url = "https://www.toutiao.com/hot-event/hot-board/?origin=toutiao_pc"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        results = []
        for item in data.get("data", [])[:20]:
            title = item.get("Title", "").strip()
            if not title:
                continue
            results.append({
                "title": title,
                "source": "今日头条",
                "link": item.get("Url", ""),
                "published": datetime.now(timezone.utc).isoformat(),
                "summary": "",
            })
        return results
    except Exception as e:
        print(f"[WARN] Toutiao fetch failed: {e}", file=sys.stderr)
        return []


# ---- 国外源 ----

def fetch_hackernews() -> list[dict]:
    """Hacker News Top Stories。"""
    try:
        ids_url = "https://hacker-news.firebaseio.com/v0/topstories.json"
        resp = requests.get(ids_url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        story_ids = resp.json()[:20]

        results = []
        for sid in story_ids:
            item_url = f"https://hacker-news.firebaseio.com/v0/item/{sid}.json"
            item_resp = requests.get(item_url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
            if item_resp.status_code != 200:
                continue
            item = item_resp.json()
            title = (item.get("title") or "").strip()
            if not title:
                continue
            results.append({
                "title": title,
                "source": "Hacker News",
                "link": item.get("url") or f"https://news.ycombinator.com/item?id={sid}",
                "published": datetime.fromtimestamp(
                    item.get("time", 0), tz=timezone.utc
                ).isoformat(),
                "summary": "",
            })
        return results
    except Exception as e:
        print(f"[WARN] HackerNews fetch failed: {e}", file=sys.stderr)
        return []


def fetch_reuters() -> list[dict]:
    """Reuters RSS。"""
    return fetch_rss(
        "https://feeds.reuters.com/reuters/topNews", "Reuters"
    )


def fetch_bbc() -> list[dict]:
    """BBC News RSS。"""
    return fetch_rss(
        "http://feeds.bbci.co.uk/news/rss.xml", "BBC News"
    )


def fetch_techcrunch() -> list[dict]:
    """TechCrunch RSS。"""
    return fetch_rss(
        "https://techcrunch.com/feed/", "TechCrunch"
    )


# ---------------------------------------------------------------------------
# 主逻辑
# ---------------------------------------------------------------------------

# 所有新闻源，按名称映射到抓取函数
ALL_SOURCES = {
    "weibo": ("微博热搜", fetch_weibo_hot),
    "zhihu": ("知乎热榜", fetch_zhihu_hot),
    "36kr": ("36氪", fetch_36kr),
    "thepaper": ("澎湃新闻", fetch_thepaper),
    "toutiao": ("今日头条", fetch_toutiao_hot),
    "hackernews": ("Hacker News", fetch_hackernews),
    "reuters": ("Reuters", fetch_reuters),
    "bbc": ("BBC News", fetch_bbc),
    "techcrunch": ("TechCrunch", fetch_techcrunch),
}


def load_config() -> dict | None:
    """尝试加载配置文件。"""
    config_paths = [
        Path.home() / ".openclaw" / "skills" / "news-radar" / "config.json",
        Path(__file__).resolve().parent.parent / "config.json",
    ]
    for p in config_paths:
        if p.exists():
            try:
                return json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                pass
    return None


def get_enabled_sources(config: dict | None) -> list[str]:
    """根据配置获取启用的新闻源。"""
    if config and "sources" in config:
        return [
            name for name, enabled in config["sources"].items()
            if enabled and name in ALL_SOURCES
        ]
    return list(ALL_SOURCES.keys())


def main() -> None:
    config = load_config()
    enabled = get_enabled_sources(config)

    # 命令行参数覆盖：--source hackernews
    if "--source" in sys.argv:
        idx = sys.argv.index("--source")
        if idx + 1 < len(sys.argv):
            src = sys.argv[idx + 1]
            if src in ALL_SOURCES:
                enabled = [src]
            else:
                print(f"Unknown source: {src}. Available: {', '.join(ALL_SOURCES)}", file=sys.stderr)
                sys.exit(1)

    cache = load_cache()
    all_news: list[dict] = []
    source_count = 0

    for name in enabled:
        label, fetcher = ALL_SOURCES[name]
        print(f"[INFO] Fetching from {label}...", file=sys.stderr)
        items = fetcher()
        if items:
            source_count += 1
        for item in items:
            if not is_duplicate(item["title"], cache):
                all_news.append(item)
                mark_seen(item["title"], cache)

    save_cache(cache)

    output = {
        "fetch_time": datetime.now(timezone.utc).isoformat(),
        "source_count": source_count,
        "total": len(all_news),
        "news": all_news,
    }

    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
