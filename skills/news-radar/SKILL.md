---
name: news-radar
description: 全球新闻热点监控 — 自动抓取国内外新闻热点，AI 分析筛选，通过 Telegram 实时推送简洁摘要
version: 1.0.0
author: OpenClaw Community
triggers:
  - /news-radar
  - auto (cron)
channels:
  - telegram
dependencies:
  runtime:
    - python3
    - curl
  python_packages:
    - feedparser
    - requests
env:
  required:
    - TELEGRAM_BOT_TOKEN
    - TELEGRAM_CHAT_ID
  optional:
    - NEWS_RADAR_LANG (default: zh)
    - NEWS_RADAR_TOP_N (default: 10)
---

# News Radar — 新闻热点监控

## 工作流程

当用户输入 `/news-radar` 或 Cron 定时触发时，按以下步骤执行：

### Step 1: 抓取新闻

运行新闻抓取脚本，从国内外多个源获取最新热点：

```bash
python3 "$(dirname "$0")/scripts/fetch_news.py"
```

脚本会输出 JSON 格式的新闻列表到 stdout。如果脚本执行失败，向用户报告错误并停止。

### Step 2: AI 分析与筛选

拿到新闻列表 JSON 后，作为 AI Agent 你需要：

1. **解析** JSON 中的所有新闻条目
2. **评估重要性**，按以下维度对每条新闻打分（1-10）：
   - **热度**：是否正在被广泛讨论
   - **影响力**：对社会/行业/个人的影响程度
   - **时效性**：是否是刚发生的突发新闻
   - **独特性**：是否是独家或罕见事件
3. **筛选 Top 10**：选出综合得分最高的 10 条新闻
4. **分类打标**：为每条新闻添加分类标签
   - 可用标签：`科技` `财经` `社会` `国际` `娱乐` `体育` `政治` `健康` `教育` `其他`
5. **生成摘要**：为每条新闻生成一句话中文摘要（不超过 50 字）

### Step 3: 格式化推送消息

将筛选后的新闻格式化为 Telegram Markdown 消息：

```
📡 *新闻雷达 | News Radar*
🕐 {当前时间 YYYY-MM-DD HH:MM}

———————————————

1️⃣ 【{分类}】*{新闻标题}*
📝 {一句话摘要}
🔗 [阅读原文]({链接})

2️⃣ 【{分类}】*{新闻标题}*
📝 {一句话摘要}
🔗 [阅读原文]({链接})

... (共 10 条)

———————————————
📊 来源：{涉及的新闻源数量} 个源 | 共分析 {总新闻数} 条
🤖 由 OpenClaw News Radar 自动生成
```

### Step 4: 发送 Telegram 消息

使用 curl 调用 Telegram Bot API 发送消息：

```bash
curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
  -H "Content-Type: application/json" \
  -d '{
    "chat_id": "'"${TELEGRAM_CHAT_ID}"'",
    "text": "'"$(echo "$MESSAGE" | sed 's/"/\\"/g')"'",
    "parse_mode": "Markdown",
    "disable_web_page_preview": true
  }'
```

如果消息过长（超过 4096 字符），将消息拆分为多条发送。

### Step 5: 确认与日志

发送成功后：
- 告知用户已成功推送 N 条新闻到 Telegram
- 如果有发送失败的，报告错误详情

## 手动触发

用户可以通过以下方式手动触发：
- 在 OpenClaw 中输入 `/news-radar`
- 附加参数：`/news-radar --category 科技` 仅抓取特定分类
- 附加参数：`/news-radar --source hackernews` 仅抓取特定源

## 定时任务配置

推荐每 30 分钟运行一次：

```bash
openclaw cron add --every 30m --channel telegram "news-radar"
```

## 注意事项

- 遇到网络超时时，跳过该源并继续处理其他源
- 去重：脚本内置基于标题哈希的去重机制，不会重复推送相同新闻
- 缓存文件位于 `~/.openclaw/news-radar-cache.json`
- 如果所有源都失败，发送一条错误通知到 Telegram
