# Lobster Review — 第三人称每日复盘 Skill

基于 Dan Koe「HUMAN 3.0」认知框架的第三人称自我复盘 Agent。

用苏格拉底式提问代替说教，用第三人称视角绕过心理防御，帮助用户每天以旁观者身份审视自己，实现深层身份转变。

## 核心理念

> "你不在你想去的地方，是因为你还不是那个会在那里的人。" — Dan Koe

传统的自我反思容易陷入两个陷阱：
1. **主观防御** — AI 指出你的问题，你本能地找借口反驳
2. **过度思考** — 想了很多但什么都没做

本 Skill 的设计专门针对这两个痛点：
- **第三人称叙事**：用「龙虾」「他」代替「你」，强制拉开情绪距离
- **只提问不下结论**：让你自己得出答案，而不是被告知答案
- **微行动锚定**：每次复盘必须落地到一个极小的行动上

## Dan Koe 框架集成

### 四大象限（每日扫描）

| 象限 | 关注点 |
|------|--------|
| Mind（心智） | 思维模式、信念、认知质量 |
| Body（身体） | 健康、精力、身体状态 |
| Spirit（精神） | 关系、连接、意义感 |
| Vocation（事业） | 价值创造、技能、收入 |

### 三个发展层级（身份追踪）

| 层级 | 特征 |
|------|------|
| 1.0 从众者 | 靠外部权威驱动，追求安全感 |
| 2.0 独立者 | 靠内在驱动，追求成就 |
| 3.0 整合者 | 能容纳矛盾，追求智慧 |

### 核心工具

- **无意识目标挖掘** — 发现驱动自我破坏行为的隐藏动机
- **反愿景（Anti-Vision）** — 如果什么都不改变，未来会怎样？
- **身份循环打断** — 在身份固化和心理防御之间插入一面镜子
- **注意力审计** — 你的注意力花在了哪里？投资回报率如何？

## 安装步骤

### 1. 复制 Skill 到 OpenClaw

```bash
cp -r lobster-review ~/.openclaw/skills/
```

Windows:
```powershell
Copy-Item -Recurse lobster-review "$env:USERPROFILE\.openclaw\skills\"
```

### 2. 创建配置文件（可选）

```bash
cp config_example.json ~/.openclaw/skills/lobster-review/config.json
```

编辑 `config.json` 自定义昵称、时间等设置。

## 使用方法

### 手动触发

在 OpenClaw 中输入：

```
/lobster-review
```

触发周复盘：
```
/lobster-review --weekly
```

### 设置定时任务

每天晚上 10 点自动复盘（推荐）：

```bash
openclaw cron add --every day --at 22:00 --channel telegram "lobster-review"
```

每周日晚上 9 点周复盘：

```bash
openclaw cron add --every sunday --at 21:00 --channel telegram "lobster-review --weekly"
```

查看已有定时任务：
```bash
openclaw cron list
```

## 自定义配置

### 修改昵称

编辑 `config.json`：

```json
{
  "user": {
    "nickname": "你的昵称",
    "pronoun": "他"
  }
}
```

### 调整复盘时间

```json
{
  "schedule": {
    "daily_review_time": "22:00",
    "weekly_review_time": "21:00",
    "timezone": "Asia/Shanghai"
  }
}
```

### 调整反愿景频率

反愿景是强力工具，默认一周 1-2 次。如果觉得压力太大可以调整为月度：

```json
{
  "dan_koe_framework": {
    "anti_vision_frequency": "monthly"
  }
}
```

## 每日复盘流程

```
开场（随机开场白）
    |
    v
Step 1: 事实回顾 + 注意力审计（5min）
    |
    v
Step 2: 身份镜像 — 四象限评分 + 层级判断（5min）
    |
    v
Step 3: 无意识目标挖掘（5min）
    |
    v
Step 4: 反愿景 + 微行动锚定（5min）
    |
    v
Step 5: 写作澄清（可选，3min）
```

## 防御机制应对

| 用户状态 | Agent 策略 |
|----------|-----------|
| 找借口/合理化 | 用「无意识目标」框架顺着逻辑深挖 |
| 自我攻击 | 用身份层级重新定义，打断否定循环 |
| 敷衍/想结束 | 不强迫，留一个种子问题 |
| 反驳观察 | 立刻后退，把主权交还用户 |
| 过度思考 | 用微行动打破瘫痪 |

## 对话效果示例

```
旁观者: 嘿，又到了复盘时间。如果龙虾今天的注意力是一笔投资，
       他觉得回报怎么样？

龙虾:   还行吧，今天大部分时间在刷手机……

旁观者: 嗯，龙虾今天把大量注意力投在了手机上。如果把他今天的
       注意力画成饼图，刷手机大概占多少？他在手机上主要在看
       什么？

龙虾:   可能占了60%吧，主要在看短视频和社交媒体。

旁观者: 60%的注意力。好，龙虾今天在四个象限的表现——心智、
       身体、精神、事业——如果各打一个分，他觉得分别是多少？

龙虾:   心智3，身体4，精神2，事业3吧。

旁观者: 精神象限最低。龙虾觉得这是今天特殊情况，还是最近一直
       如此？……Dan Koe 说过，所有行为都在服务一个隐藏的
       目标。龙虾把60%的注意力花在刷手机上，这个行为在帮他
       达成什么隐藏的目标？也许是逃避什么，也许是在寻找什么？
       我也可能想多了，你觉得呢？
```

## 文件说明

```
lobster-review/
├── SKILL.md              # Skill 核心指令文件（Soul File）
├── README.md             # 本说明文件
└── config_example.json   # 配置示例
```

## 致谢

- 认知框架基于 [Dan Koe](https://thedankoe.com) 的 HUMAN 3.0 体系
- 核心概念参考：
  - [HUMAN 3.0 Knowledge Base](https://letters.thedankoe.com/p/a-complete-knowledge-base-of-human)
  - [How to Fix Your Entire Life in 1 Day](https://letters.thedankoe.com/p/how-to-fix-your-entire-life-in-1)
  - [You Don't Need a Niche, You Need a Point of View](https://thedankoe.com/letters/you-dont-need-a-niche-you-need-a-point-of-view)
