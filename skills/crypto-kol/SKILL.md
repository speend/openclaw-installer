---
name: crypto-kol
description: Web3/Crypto KOL 推特监控 — 自动抓取推特上有影响力的 Web3/Crypto 人物推文，AI 分析筛选，通过 Telegram 推送
version: 1.0.0
author: OpenClaw Community
triggers:
  - /crypto-kol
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
    - CRYPTO_KOL_CONFIG (自定义配置文件路径)
---

# Crypto KOL Monitor — Web3 推特 KOL 监控

## 工作流程

当用户输入 `/crypto-kol` 或 Cron 定时触发时，按以下步骤执行：

### Step 1: 抓取推文

运行推文抓取脚本，通过 RSSHub / Nitter RSS 获取监控列表中 KOL 的最新推文：

```bash
python3 "$(dirname "$0")/scripts/fetch_tweets.py"
```

脚本会输出 JSON 格式的推文列表到 stdout。如果脚本执行失败，向用户报告错误并停止。

脚本已内置：
- 多 RSSHub / Nitter 实例自动轮询（某个实例不可用时自动切换下一个）
- Web3/Crypto 关键词过滤（只保留与加密货币相关的推文）
- 基于推文 ID 的哈希去重（48 小时缓存窗口）

### Step 2: AI 分析与评估

拿到推文列表 JSON 后，作为 AI Agent 你需要：

1. **解析** JSON 中的所有推文条目
2. **评估每条推文**，按以下维度打分（1-10）：
   - **市场影响力**：该推文是否可能引起市场波动（价格、情绪）
   - **信息价值**：是否包含新项目、新政策、技术突破等有价值信息
   - **紧急程度**：是否是突发消息，需要立即关注
3. **排序**：按综合得分从高到低排列
4. **翻译**：为每条推文生成一句话中文摘要（不超过 80 字），解释推文的核心含义和潜在市场影响
5. **打标签**：根据推文内容添加话题标签（从匹配到的关键词中提取）

### Step 3: 格式化推送消息

将分析后的推文格式化为 Telegram Markdown 消息：

```
🐦 *Crypto KOL Alert*
🕐 {当前时间 YYYY-MM-DD HH:MM}

———————————————

🔵 *{KOL 名称}* (@{handle})
💬 {推文原文（截取前 200 字）}
📝 [中文] {中文翻译/解读}
🏷️ #{标签1} #{标签2} #{标签3}
🔗 [查看原推]({推文链接})

🟡 *{KOL 名称}* (@{handle})
💬 {推文原文}
📝 [中文] {中文翻译/解读}
🏷️ #{标签1} #{标签2}
🔗 [查看原推]({推文链接})

... (所有符合条件的推文)

———————————————
📊 监控 21 人 | 本轮发现 {条数} 条相关推文
🤖 由 OpenClaw Crypto KOL Monitor 生成
```

KOL 名称前的颜色标记规则：
- 🔴 紧急程度 ≥ 8（重大消息）
- 🟡 紧急程度 5-7（值得关注）
- 🔵 紧急程度 < 5（常规信息）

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
- 告知用户已成功推送 N 条 KOL 推文到 Telegram
- 如果本轮没有发现新的 crypto 相关推文，告知用户"本轮无新动态"
- 如果有发送失败的，报告错误详情

## 手动触发

用户可以通过以下方式手动触发：
- 在 OpenClaw 中输入 `/crypto-kol`
- 附加参数：`/crypto-kol --handle elonmusk` 仅抓取特定人物
- 附加参数：`/crypto-kol --keyword bitcoin` 仅匹配特定关键词

## 定时任务配置

推荐每 15 分钟运行一次：

```bash
openclaw cron add --every 15m --channel telegram "crypto-kol"
```

## 注意事项

- RSSHub 公共实例可能被墙或限流，脚本会自动切换备用实例
- 去重：基于推文 ID 哈希，48 小时内不会重复推送
- 缓存文件位于 `~/.openclaw/crypto-kol-cache.json`
- 如果所有实例都失败，发送一条错误通知到 Telegram
- 关键词过滤为大小写不敏感匹配
- 用户可在 config.json 中自定义 KOL 列表和关键词
