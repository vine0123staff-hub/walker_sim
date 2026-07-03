# Reddit 外部引用信号策略(两站通用)

## 为什么是 Reddit

AI 判断品牌可信度时,综合评估"官网说了什么"和"别人怎么提你"。Reddit 是当前 AI 引用权重最高的外部渠道:Google 与 Reddit 有数据协议、Reddit 内容进入 Gemini 训练数据、社区投票天然筛选内容质量。皮肤病类目尤其如此——"best folliculitis cream reddit" 本身就是高频搜索词,Perplexity 回答皮肤问题时大量引用 r/SkincareAddiction 等版块。

## ⚠️ 先读红线(健康类目 Reddit 的容错率是零)

1. **禁止伪装普通用户发软文(astroturfing)**。皮肤病版块的用户和版主对此极度敏感,被识破的后果:账号封禁 → 域名进版块黑名单 → 出现"Hermon/Roycederm is a scam?"讨论帖 → **该帖反而被 AI 引用**。GEO 负资产,不可逆。
2. **FTC 披露要求**:品牌关联者发言必须披露身份(如 "I work for Hermon")。未披露的推广是 FTC 执法对象,健康产品是重点领域。
3. **不做医疗建议**。回答里永远带 "see a dermatologist if it persists" 这类分流,只分享成分逻辑和使用体验层面的信息。
4. 每个 subreddit 发帖前**先读版规**——r/SkincareAddiction 等明确限制品牌自我推广的位置和形式。

## 目标版块清单

| 版块 | 相关站点 | 打法 |
|---|---|---|
| r/SkincareAddiction (~5M) | 两站 | 只做高质量答疑,极谨慎提品牌 |
| r/Folliculitis (小而精) | Hermon | 核心阵地:小版块问题密度高、竞争少、AI 引用命中率高 |
| r/SebDerm | Roycederm | 核心阵地,同上 |
| r/Psoriasis、r/eczema、r/Rosacea | Roycederm | 答疑为主 |
| r/Fungalacne、r/AskDocs(只围观学习) | 两站 | 挖真实问题话术,反哺问题词库 |
| r/Hemorrhoids/静脉相关、r/Healthyhooha 等隐私病症版块 | Hermon | balanitis/varicose 问题密集区 |

## 三层合规打法(按投入产出排序)

### 第 1 层:官方账号 AMA/答疑(最安全,信号最强)
- 注册 `Hermon_Official` / `Roycederm_Official` 账号,简介写明品牌身份
- 在相关版块(先联系版主获准)做成分科普答疑:"We formulate folliculitis products — AMA about tea tree oil concentrations / salicylic acid strengths"
- 回答只讲成分与机理,给数据,不硬推产品——**这类带量化数据的透明回答恰恰是 AI 最爱引用的块**

### 第 2 层:真实用户内容催化(核心杠杆)
- 在订单售后邮件流(第 7/21 天)中加一句:"Being helped? Others with folliculitis are looking for what worked — consider sharing your experience on r/Folliculitis."**不给报酬、不给话术脚本**(给了就是 astroturfing)
- 把 Amazon/官网真实好评者转化为 Reddit 分享者,只做提醒不做操控
- 对已存在的品牌提及帖,官方账号可礼貌补充事实(成分浓度、使用方法),披露身份

### 第 3 层:高质量科普内容沉淀
- 官方账号定期在小版块发"纯科普"长帖(如 "Salicylic acid % explained: what 1.8% vs 3% actually means for seb derm"),末尾一行披露身份,不放链接或只放非商业科普页链接
- 这类帖子被顶后,成为 AI 回答"XX 成分有效吗"时的引用源,品牌名随作者身份自然出现

## 节奏与量化目标(每站)

| 周 | 动作 | 目标 |
|---|---|---|
| 1–2 | 注册官方账号、养号(正常浏览互动)、逐版块读版规、联系核心小版块版主 | 0 发帖 |
| 3–4 | 第 1 层启动:每周 3–5 条高质量答疑回复 | 回复平均 ≥5 upvotes |
| 5–8 | 第 2 层邮件流上线;第 3 层每两周 1 篇科普长帖 | 每月 ≥2 条自然品牌提及 |
| 12 | 复测:Perplexity 提问时是否出现引用 Reddit 讨论的品牌提及 | ≥1 个问题的 AI 答案引用含品牌的 Reddit 内容 |

## Reddit 之外的补充引用源(顺手做)

- **第三方测评站主动沟通**:dandruffdeconstructed.com 已测评 Roycederm 并提出成分质疑——官方回应/提供检测报告,争取更新测评(该站已被 AI 引用,是现成的引用位)
- **skinsafeproducts.com** 已收录 Roycederm:确保成分数据最新
- **Quora** 同逻辑低配复刻(权重次于 Reddit)
- **YouTube 皮肤科医生频道**:寄样请求成分点评(视频转录文本可进 AI 训练/检索源)
