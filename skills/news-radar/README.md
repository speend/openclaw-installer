# News Radar — 新闻热点监控 Skill

自动抓取国内外新闻热点，AI 分析筛选重要新闻，通过 Telegram 实时推送简洁摘要。

## 新闻来源

| 源 | 类型 | 地区 |
|---|------|------|
| 微博热搜 | API | 国内 |
| 知乎热榜 | API | 国内 |
| 36氪 | RSS | 国内 |
| 澎湃新闻 | RSS | 国内 |
| 今日头条 | API | 国内 |
| Hacker News | API | 国外 |
| Reuters | RSS | 国外 |
| BBC News | RSS | 国外 |
| TechCrunch | RSS | 国外 |

## 安装步骤

### 1. 安装 Python 依赖

```bash
pip install feedparser requests
```

### 2. 复制 Skill 到 OpenClaw

```bash
cp -r news-radar ~/.openclaw/skills/
```

Windows:
```powershell
Copy-Item -Recurse news-radar "$env:USERPROFILE\.openclaw\skills\"
```

### 3. 创建 Telegram Bot

1. 在 Telegram 中搜索 `@BotFather`
2. 发送 `/newbot`，按提示创建机器人
3. 记下 Bot Token（格式：`123456789:ABCdefGHIjklMNOpqrsTUVwxyz`）
4. 创建一个频道或群组，将 Bot 加入并设为管理员
5. 获取 Chat ID：
   - 将 Bot 加入群组后，发送一条消息
   - 访问 `https://api.telegram.org/bot<TOKEN>/getUpdates`
   - 在返回的 JSON 中找到 `chat.id`

### 4. 配置环境变量

将 Telegram 凭证配置为环境变量：

**Linux / macOS：**
```bash
export TELEGRAM_BOT_TOKEN="你的Bot Token"
export TELEGRAM_CHAT_ID="你的Chat ID"
```

写入 `~/.bashrc` 或 `~/.zshrc` 以持久化。

**Windows (PowerShell)：**
```powershell
$env:TELEGRAM_BOT_TOKEN = "你的Bot Token"
$env:TELEGRAM_CHAT_ID = "你的Chat ID"
```

或使用系统环境变量设置永久保存。

### 5. 创建配置文件（可选）

复制示例配置并修改：

```bash
cp config_example.json ~/.openclaw/skills/news-radar/config.json
```

编辑 `config.json`，可以关闭不需要的新闻源。

## 使用方法

### 手动触发

在 OpenClaw 中输入：

```
/news-radar
```

筛选特定分类：
```
/news-radar --category 科技
```

仅抓取特定源：
```
/news-radar --source hackernews
```

### 设置定时任务

每 30 分钟自动运行一次：

```bash
openclaw cron add --every 30m --channel telegram "news-radar"
```

每小时运行：
```bash
openclaw cron add --every 1h --channel telegram "news-radar"
```

查看已有定时任务：
```bash
openclaw cron list
```

删除定时任务：
```bash
openclaw cron remove news-radar
```

## 推送效果示例

```
📡 新闻雷达 | News Radar
🕐 2026-03-09 14:30

———————————————

1️⃣ 【科技】OpenAI 发布 GPT-5 模型
📝 新模型在推理和编程能力上大幅提升，支持百万token上下文
🔗 阅读原文

2️⃣ 【财经】美联储宣布维持利率不变
📝 鲍威尔表示将根据经济数据灵活调整货币政策
🔗 阅读原文

...

———————————————
📊 来源：7 个源 | 共分析 85 条
🤖 由 OpenClaw News Radar 自动生成
```

## 测试抓取脚本

可以单独运行抓取脚本测试：

```bash
python3 ~/.openclaw/skills/news-radar/scripts/fetch_news.py
```

输出 JSON 格式的新闻列表。如需查看特定源：

```bash
python3 ~/.openclaw/skills/news-radar/scripts/fetch_news.py --source hackernews
```

## 故障排除

| 问题 | 解决方案 |
|------|---------|
| `feedparser not installed` | 运行 `pip install feedparser` |
| `requests not installed` | 运行 `pip install requests` |
| Telegram 推送失败 | 检查 `TELEGRAM_BOT_TOKEN` 和 `TELEGRAM_CHAT_ID` 是否正确 |
| 某个源抓取失败 | 脚本会自动跳过失败的源，检查 stderr 日志 |
| 新闻重复推送 | 清除缓存：删除 `~/.openclaw/news-radar-cache.json` |
| 所有源都超时 | 检查网络连接，部分国内源可能需要代理 |

## 文件说明

```
news-radar/
├── SKILL.md           # Skill 核心指令文件
├── scripts/
│   └── fetch_news.py  # 新闻抓取脚本
├── README.md          # 本说明文件
├── config_example.json # 配置示例
└── config.json        # 你的配置（需自行创建）
```
