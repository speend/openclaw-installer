# Crypto KOL Monitor — Web3 推特 KOL 监控 Skill

自动监控推特上有影响力的 Web3/Crypto 人物，当他们发布与加密货币相关的推文时，AI 分析筛选并推送到 Telegram。

**无需 Twitter API Key**，使用免费的 RSSHub / Nitter 第三方服务抓取推文。

## 默认监控人物（21 人）

**顶级影响力：**

| 人物 | Twitter Handle | 领域 |
|------|---------------|------|
| Elon Musk | @elonmusk | Crypto/Doge |
| Donald Trump | @realDonaldTrump | 政策/监管 |

**Ethereum：**

| 人物 | Twitter Handle | 领域 |
|------|---------------|------|
| Vitalik Buterin | @VitalikButerin | Ethereum |

**Solana 生态：**

| 人物 | Twitter Handle | 领域 |
|------|---------------|------|
| Anatoly Yakovenko | @aeyakovenko | Solana 创始人 |
| Raj Gokal | @rajgokal | Solana 联创 |
| Mert Mumtaz | @0xMert_ | Solana/Helius |
| Ansem | @blknoiz06 | Solana/Memecoin |

**Base 生态：**

| 人物 | Twitter Handle | 领域 |
|------|---------------|------|
| Jesse Pollak | @jessepollak | Base 创始人 |
| Brian Armstrong | @brian_armstrong | Coinbase/Base |

**交易所：**

| 人物 | Twitter Handle | 领域 |
|------|---------------|------|
| CZ (赵长鹏) | @cz_binance | Binance |
| 孙宇晨 | @justinsuntron | Tron |

**Bitcoin / 宏观：**

| 人物 | Twitter Handle | 领域 |
|------|---------------|------|
| Michael Saylor | @saylor | Bitcoin |
| Arthur Hayes | @CryptoHayes | BitMEX/宏观 |
| Raoul Pal | @RaoulGMI | 宏观/Crypto |

**研究 / 分析：**

| 人物 | Twitter Handle | 领域 |
|------|---------------|------|
| Balaji Srinivasan | @balajis | Web3/预测 |
| Hsaka | @HsakaTrades | 交易分析 |
| Cobie | @cobie | Crypto 分析 |
| ZachXBT | @zachxbt | 链上侦探 |
| Hasu | @hasufl | Crypto 研究 |
| Andrew Kang | @Rewkang | Crypto VC |
| PlanB | @100trillionUSD | Bitcoin S2F |

## 数据源

脚本按优先级依次尝试以下数据源，自动选择可用实例：

**RSSHub（主要方案）：**
- `rsshub.app`（官方实例）
- `rsshub.rssforever.com`（备用）
- `rsshub.moeyy.cn`（备用）

**Nitter RSS（备用方案）：**
- `nitter.net`
- `nitter.privacydev.net`
- `nitter.poast.org`

## 安装步骤

### 1. 安装 Python 依赖

```bash
pip install feedparser requests
```

### 2. 复制 Skill 到 OpenClaw

```bash
cp -r crypto-kol ~/.openclaw/skills/
```

Windows:
```powershell
Copy-Item -Recurse crypto-kol "$env:USERPROFILE\.openclaw\skills\"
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
cp config_example.json ~/.openclaw/skills/crypto-kol/config.json
```

编辑 `config.json` 自定义监控人物和关键词。

## 使用方法

### 手动触发

在 OpenClaw 中输入：

```
/crypto-kol
```

仅监控特定人物：
```
/crypto-kol --handle elonmusk
```

仅匹配特定关键词：
```
/crypto-kol --keyword bitcoin
```

### 设置定时任务

每 15 分钟自动运行一次（推荐）：

```bash
openclaw cron add --every 15m --channel telegram "crypto-kol"
```

每 30 分钟运行：
```bash
openclaw cron add --every 30m --channel telegram "crypto-kol"
```

查看已有定时任务：
```bash
openclaw cron list
```

删除定时任务：
```bash
openclaw cron remove crypto-kol
```

## 自定义配置

### 添加/删除监控人物

编辑 `config.json` 的 `kols` 数组：

```json
{
  "kols": [
    {"handle": "elonmusk", "name": "Elon Musk", "domain": "Crypto/Doge"},
    {"handle": "your_new_kol", "name": "新增人物", "domain": "领域"}
  ]
}
```

### 添加自定义关键词

在 `config.json` 的 `extra_keywords` 中追加：

```json
{
  "extra_keywords": ["sui", "aptos", "你的关键词"]
}
```

脚本内置的关键词列表不会被覆盖，自定义关键词是追加的。

### 自定义 RSSHub 实例

如果你自建了 RSSHub 实例，可以在 `config.json` 中配置：

```json
{
  "rsshub_instances": [
    "https://your-rsshub.example.com",
    "https://rsshub.app"
  ]
}
```

## 推送效果示例

```
🐦 Crypto KOL Alert
🕐 2026-03-09 15:30

———————————————

🔵 Vitalik Buterin (@VitalikButerin)
💬 The future of L2 scaling is...
📝 [中文] Vitalik 讨论了 L2 扩容的未来方向，认为 ZK Rollup 将成为主流
🏷️ #ethereum #layer2 #zk
🔗 查看原推

🟡 Elon Musk (@elonmusk)
💬 Dogecoin to the moon 🚀
📝 [中文] 马斯克再次喊单狗狗币
🏷️ #dogecoin #memecoin
🔗 查看原推

———————————————
📊 监控 21 人 | 本轮发现 3 条相关推文
🤖 由 OpenClaw Crypto KOL Monitor 生成
```

## 测试抓取脚本

可以单独运行抓取脚本测试：

```bash
python3 ~/.openclaw/skills/crypto-kol/scripts/fetch_tweets.py
```

输出 JSON 格式的推文列表。如需测试特定人物：

```bash
python3 scripts/fetch_tweets.py --handle VitalikButerin
```

## 关键词列表

### 内置英文关键词
`bitcoin` `btc` `ethereum` `eth` `crypto` `blockchain` `web3` `defi` `nft` `token` `airdrop` `mining` `halving` `staking` `solana` `sol` `doge` `dogecoin` `binance` `coinbase` `sec` `regulation` `bull` `bear` `altcoin` `memecoin` `layer2` `l2` `rollup` `zk` `ordinals` `inscription`

### 内置中文关键词
`比特币` `以太坊` `加密` `区块链` `代币` `空投` `挖矿` `质押` `牛市` `熊市` `监管` `合规`

## 故障排除

| 问题 | 解决方案 |
|------|---------|
| `feedparser not installed` | 运行 `pip install feedparser` |
| `requests not installed` | 运行 `pip install requests` |
| Telegram 推送失败 | 检查 `TELEGRAM_BOT_TOKEN` 和 `TELEGRAM_CHAT_ID` 是否正确 |
| 所有 RSSHub 实例失败 | 可能被墙，尝试自建实例或添加代理 |
| 推文重复推送 | 清除缓存：删除 `~/.openclaw/crypto-kol-cache.json` |
| 没有抓到任何推文 | 1. 检查网络 2. RSSHub 实例可能限流 3. 该 KOL 近期无 crypto 相关推文 |
| 关键词匹配太少 | 在 config.json 的 `extra_keywords` 中添加更多关键词 |

## 文件说明

```
crypto-kol/
├── SKILL.md              # Skill 核心指令文件
├── scripts/
│   └── fetch_tweets.py   # 推文抓取脚本
├── README.md             # 本说明文件
├── config_example.json   # 配置示例
└── config.json           # 你的配置（需自行创建）
```
