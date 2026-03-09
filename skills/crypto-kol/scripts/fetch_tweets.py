#!/usr/bin/env python3
"""
Crypto KOL Monitor — 推文抓取脚本
通过 RSSHub / Nitter RSS 抓取 Web3/Crypto KOL 的推文，
用关键词过滤后输出 JSON 格式。
"""

import json
import hashlib
import os
import sys
import time
import re
from datetime import datetime, timezone
from pathlib import Path
from html import unescape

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

CACHE_FILE = Path.home() / ".openclaw" / "crypto-kol-cache.json"
REQUEST_TIMEOUT = 15  # 秒
CACHE_TTL = 48 * 3600  # 48 小时缓存
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)
HEADERS = {"User-Agent": USER_AGENT}

# RSSHub 实例列表（按优先级排序）
RSSHUB_INSTANCES = [
    "https://rsshub.app",
    "https://rsshub.rssforever.com",
    "https://rsshub.moeyy.cn",
]

# Nitter 实例列表（备用方案）
NITTER_INSTANCES = [
    "https://nitter.net",
    "https://nitter.privacydev.net",
    "https://nitter.poast.org",
]

# 默认监控 KOL 列表
DEFAULT_KOLS = [
    # --- 顶级影响力人物 ---
    {"handle": "elonmusk", "name": "Elon Musk", "domain": "Crypto/Doge"},
    {"handle": "realDonaldTrump", "name": "Donald Trump", "domain": "政策/监管"},
    # --- Ethereum ---
    {"handle": "VitalikButerin", "name": "Vitalik Buterin", "domain": "Ethereum"},
    # --- Solana 生态 ---
    {"handle": "aabordeaux", "name": "Anatoly Yakovenko", "domain": "Solana 创始人"},
    {"handle": "rajgokal", "name": "Raj Gokal", "domain": "Solana 联创"},
    {"handle": "0xMert_", "name": "Mert Mumtaz", "domain": "Solana/Helius"},
    {"handle": "blknoiz06", "name": "Ansem", "domain": "Solana/Memecoin"},
    # --- Base 生态 ---
    {"handle": "jessepollak", "name": "Jesse Pollak", "domain": "Base 创始人"},
    {"handle": "brian_armstrong", "name": "Brian Armstrong", "domain": "Coinbase/Base"},
    # --- 交易所 ---
    {"handle": "cz_binance", "name": "CZ (赵长鹏)", "domain": "Binance"},
    {"handle": "justinsuntron", "name": "孙宇晨", "domain": "Tron"},
    # --- Bitcoin / 宏观 ---
    {"handle": "saylor", "name": "Michael Saylor", "domain": "Bitcoin"},
    {"handle": "CryptoHayes", "name": "Arthur Hayes", "domain": "BitMEX/宏观"},
    {"handle": "RaoulGMI", "name": "Raoul Pal", "domain": "宏观/Crypto"},
    # --- 研究 / 分析 ---
    {"handle": "balajis", "name": "Balaji Srinivasan", "domain": "Web3/预测"},
    {"handle": "HsakaTrades", "name": "Hsaka", "domain": "交易分析"},
    {"handle": "cobie", "name": "Cobie", "domain": "Crypto 分析"},
    {"handle": "zachxbt", "name": "ZachXBT", "domain": "链上侦探"},
    {"handle": "haabordeaux", "name": "Hasu", "domain": "Crypto 研究"},
    {"handle": "Rewkang", "name": "Andrew Kang", "domain": "Crypto VC"},
    {"handle": "100trillionUSD", "name": "PlanB", "domain": "Bitcoin S2F"},
]

# Web3/Crypto 关键词（英文 + 中文）
CRYPTO_KEYWORDS_EN = [
    "bitcoin", "btc", "ethereum", "eth", "crypto", "blockchain", "web3",
    "defi", "nft", "token", "airdrop", "mining", "halving", "staking",
    "solana", "sol", "doge", "dogecoin", "binance", "coinbase", "sec",
    "regulation", "bull", "bear", "altcoin", "memecoin", "layer2", "l2",
    "rollup", "zk", "ordinals", "inscription", "base",
]

CRYPTO_KEYWORDS_ZH = [
    "比特币", "以太坊", "加密", "区块链", "代币", "空投",
    "挖矿", "质押", "牛市", "熊市", "监管", "合规",
]

# 合并所有关键词
ALL_KEYWORDS = CRYPTO_KEYWORDS_EN + CRYPTO_KEYWORDS_ZH

# 构建关键词正则（大小写不敏感，匹配单词边界）
_en_pattern = r'\b(' + '|'.join(re.escape(kw) for kw in CRYPTO_KEYWORDS_EN) + r')\b'
_zh_pattern = '(' + '|'.join(re.escape(kw) for kw in CRYPTO_KEYWORDS_ZH) + ')'
KEYWORD_REGEX = re.compile(f'{_en_pattern}|{_zh_pattern}', re.IGNORECASE)


# ---------------------------------------------------------------------------
# 缓存 / 去重
# ---------------------------------------------------------------------------


def _tweet_hash(text: str) -> str:
    """基于推文内容生成哈希，用于去重。"""
    return hashlib.md5(text.strip().encode("utf-8")).hexdigest()


def load_cache() -> dict:
    """加载已推送推文的缓存。"""
    if CACHE_FILE.exists():
        try:
            data = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
            cutoff = time.time() - CACHE_TTL
            return {k: v for k, v in data.items() if v > cutoff}
        except (json.JSONDecodeError, KeyError):
            return {}
    return {}


def save_cache(cache: dict) -> None:
    """保存缓存到文件。"""
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    CACHE_FILE.write_text(json.dumps(cache), encoding="utf-8")


def is_duplicate(text: str, cache: dict) -> bool:
    """检查推文是否已经推送过。"""
    return _tweet_hash(text) in cache


def mark_seen(text: str, cache: dict) -> None:
    """标记推文为已推送。"""
    cache[_tweet_hash(text)] = time.time()


# ---------------------------------------------------------------------------
# 关键词过滤
# ---------------------------------------------------------------------------


def match_keywords(text: str) -> list[str]:
    """匹配推文中的 crypto 关键词，返回匹配到的关键词列表。"""
    matches = KEYWORD_REGEX.findall(text)
    # findall 返回元组列表（因为有多个捕获组），需要扁平化
    found = set()
    for groups in matches:
        for g in groups:
            if g:
                found.add(g.lower() if g.isascii() else g)
    return sorted(found)


def strip_html(text: str) -> str:
    """移除 HTML 标签并解码实体。"""
    text = re.sub(r'<[^>]+>', '', text)
    return unescape(text).strip()


# ---------------------------------------------------------------------------
# RSS 抓取
# ---------------------------------------------------------------------------


def fetch_via_rsshub(handle: str) -> list[dict] | None:
    """通过 RSSHub 获取推文，尝试多个实例。"""
    for instance in _get_rsshub_instances():
        url = f"{instance}/twitter/user/{handle}"
        try:
            print(f"  [INFO] Trying RSSHub: {url}", file=sys.stderr)
            resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
            if resp.status_code == 200:
                feed = feedparser.parse(resp.content)
                if feed.entries:
                    return _parse_feed_entries(feed.entries, handle)
            print(f"  [WARN] RSSHub {instance} returned {resp.status_code}", file=sys.stderr)
        except requests.RequestException as e:
            print(f"  [WARN] RSSHub {instance} failed: {e}", file=sys.stderr)
    return None


def fetch_via_nitter(handle: str) -> list[dict] | None:
    """通过 Nitter RSS 获取推文，尝试多个实例。"""
    for instance in _get_nitter_instances():
        url = f"{instance}/{handle}/rss"
        try:
            print(f"  [INFO] Trying Nitter: {url}", file=sys.stderr)
            resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
            if resp.status_code == 200:
                feed = feedparser.parse(resp.content)
                if feed.entries:
                    return _parse_feed_entries(feed.entries, handle)
            print(f"  [WARN] Nitter {instance} returned {resp.status_code}", file=sys.stderr)
        except requests.RequestException as e:
            print(f"  [WARN] Nitter {instance} failed: {e}", file=sys.stderr)
    return None


def _parse_feed_entries(entries: list, handle: str) -> list[dict]:
    """解析 RSS feed 条目为统一格式。"""
    results = []
    for entry in entries[:20]:  # 最多取最近 20 条
        text = strip_html(entry.get("title", "") or entry.get("summary", "") or "")
        if not text:
            continue
        link = entry.get("link", "")
        published = entry.get("published", "")
        # 尝试从 entry id 提取推文 ID
        tweet_id = ""
        entry_id = entry.get("id", "")
        if entry_id:
            parts = entry_id.rstrip("/").split("/")
            if parts:
                tweet_id = parts[-1]
        results.append({
            "handle": handle,
            "text": text,
            "link": link,
            "published": published,
            "tweet_id": tweet_id,
        })
    return results


def fetch_tweets_for_handle(handle: str) -> list[dict]:
    """获取某个用户的推文，优先 RSSHub，失败则用 Nitter。"""
    # 先尝试 RSSHub
    tweets = fetch_via_rsshub(handle)
    if tweets is not None:
        return tweets

    # 备用：Nitter
    tweets = fetch_via_nitter(handle)
    if tweets is not None:
        return tweets

    print(f"  [ERROR] All sources failed for @{handle}", file=sys.stderr)
    return []


# ---------------------------------------------------------------------------
# 配置加载
# ---------------------------------------------------------------------------


def load_config() -> dict | None:
    """尝试加载配置文件。"""
    # 检查环境变量指定的路径
    env_path = os.environ.get("CRYPTO_KOL_CONFIG")
    if env_path:
        p = Path(env_path)
        if p.exists():
            try:
                return json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                print(f"[WARN] Config file parse error: {p}", file=sys.stderr)

    # 默认路径
    config_paths = [
        Path.home() / ".openclaw" / "skills" / "crypto-kol" / "config.json",
        Path(__file__).resolve().parent.parent / "config.json",
    ]
    for p in config_paths:
        if p.exists():
            try:
                return json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                pass
    return None


def _get_kol_list(config: dict | None) -> list[dict]:
    """获取 KOL 监控列表。"""
    if config and "kols" in config:
        return config["kols"]
    return DEFAULT_KOLS


def _get_extra_keywords(config: dict | None) -> list[str]:
    """获取用户自定义的额外关键词。"""
    if config and "extra_keywords" in config:
        return config["extra_keywords"]
    return []


def _get_rsshub_instances(config: dict | None = None) -> list[str]:
    """获取 RSSHub 实例列表。"""
    if config and "rsshub_instances" in config:
        return config["rsshub_instances"]
    return RSSHUB_INSTANCES


def _get_nitter_instances(config: dict | None = None) -> list[str]:
    """获取 Nitter 实例列表。"""
    if config and "nitter_instances" in config:
        return config["nitter_instances"]
    return NITTER_INSTANCES


# ---------------------------------------------------------------------------
# 主逻辑
# ---------------------------------------------------------------------------


def main() -> None:
    config = load_config()
    kol_list = _get_kol_list(config)

    # 加载额外关键词并更新正则
    global KEYWORD_REGEX
    extra_kw = _get_extra_keywords(config)
    if extra_kw:
        all_kw_en = CRYPTO_KEYWORDS_EN + [kw for kw in extra_kw if kw.isascii()]
        all_kw_zh = CRYPTO_KEYWORDS_ZH + [kw for kw in extra_kw if not kw.isascii()]
        en_pat = r'\b(' + '|'.join(re.escape(kw) for kw in all_kw_en) + r')\b'
        zh_pat = '(' + '|'.join(re.escape(kw) for kw in all_kw_zh) + ')'
        KEYWORD_REGEX = re.compile(f'{en_pat}|{zh_pat}', re.IGNORECASE)

    # 命令行参数覆盖：--handle elonmusk
    if "--handle" in sys.argv:
        idx = sys.argv.index("--handle")
        if idx + 1 < len(sys.argv):
            target_handle = sys.argv[idx + 1]
            kol_list = [k for k in kol_list if k["handle"] == target_handle]
            if not kol_list:
                # 如果列表中没有，创建临时条目
                kol_list = [{"handle": target_handle, "name": target_handle, "domain": ""}]

    # 命令行参数覆盖：--keyword bitcoin
    filter_keyword = None
    if "--keyword" in sys.argv:
        idx = sys.argv.index("--keyword")
        if idx + 1 < len(sys.argv):
            filter_keyword = sys.argv[idx + 1].lower()

    cache = load_cache()
    all_tweets: list[dict] = []
    monitored_count = len(kol_list)
    kol_name_map = {k["handle"]: k for k in kol_list}

    for kol in kol_list:
        handle = kol["handle"]
        name = kol["name"]
        print(f"[INFO] Fetching tweets for {name} (@{handle})...", file=sys.stderr)

        tweets = fetch_tweets_for_handle(handle)
        print(f"  [INFO] Got {len(tweets)} tweets for @{handle}", file=sys.stderr)

        for tweet in tweets:
            text = tweet["text"]

            # 去重检查
            if is_duplicate(text, cache):
                continue

            # 关键词过滤
            matched = match_keywords(text)
            if not matched:
                continue

            # 额外关键词过滤（命令行指定）
            if filter_keyword and filter_keyword not in [m.lower() for m in matched]:
                continue

            mark_seen(text, cache)
            all_tweets.append({
                "handle": handle,
                "name": name,
                "domain": kol.get("domain", ""),
                "text": text,
                "link": tweet["link"],
                "published": tweet["published"],
                "tweet_id": tweet.get("tweet_id", ""),
                "matched_keywords": matched,
            })

    save_cache(cache)

    output = {
        "fetch_time": datetime.now(timezone.utc).isoformat(),
        "monitored_count": monitored_count,
        "matched_count": len(all_tweets),
        "tweets": all_tweets,
    }

    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
