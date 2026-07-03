# GEO 优化方案:hermonhealth.com & roycederm.com

> GEO(Generative Engine Optimization,生成式引擎优化):让 AI 搜索(Google AI Overviews、Perplexity、ChatGPT Search、Gemini)在回答用户问题时**主动引用你的内容**,而不只是让用户在传统搜索结果里找到你。

## 一、目标网站画像

| | hermonhealth.com (Hermon) | roycederm.com (Roycederm) |
|---|---|---|
| 平台 | Shopify 独立站 | Shopify 独立站 |
| 品类 | 皮肤问题治疗类 OTC(真菌感染、毛囊炎、静脉曲张、龟头炎等) | 皮肤问题治疗类 OTC(脂溢性皮炎、银屑病、湿疹、玫瑰痤疮、麦粒肿等) |
| 旗舰产品 | Folliculitis Treatment Cream($27.99)、Varicose Veins Cream(Diosmin 配方)、Jock Itch Antifungal Cream & Spray、Antifungal Soap(柿子提取物+茶树油) | Seborrheic Dermatitis & Psoriasis Cream(水杨酸+苦参等草本,FDA 注册 OTC)、Eczema Relief Cream、Rosacea Treatment Cream、硫磺皂 |
| 渠道 | 官网 + Amazon | 官网 + Amazon + Walmart |
| 市场 | 美国为主,欧亚有售 | 美国为主 |

**为什么这两个站特别适合 GEO**:用户的购买路径起点几乎全是"病症问题"——*"What's the best OTC cream for folliculitis?"*、*"How do I treat seborrheic dermatitis on my face?"*。这类问题正在大规模从 Google 传统搜索迁移到 AI 问答,而 AI 回答天然是"病症 → 成分 → 产品推荐"的结构,恰好是这两个站的产品逻辑。

## 二、当前 AI 答案格局(2026-07 验证)

用代表性问题实测了当前 AI/搜索引用格局:

| 问题 | 当前被 AI 引用的品牌/来源 | 判定 |
|---|---|---|
| best OTC cream for seborrheic dermatitis (face) | **Dermoscribe**(硫磺+水杨酸+氢化可的松,量化成分)、DermaChange、Mayo Clinic、Cleveland Clinic、miiskin.com | 🔴 阵地被竞品占据 → 需要攻。注意:Dermoscribe 被引用的核心原因是**成分浓度量化**(3% Sulfur / 1% Hydrocortisone / 3% Salicylic Acid)——这正是 GEO 内容公式要求的"每个观点带量化参数" |
| best folliculitis treatment cream OTC | 只有 Neosporin/Lotrimin/Cortizone-10 等通用药,加一个低质量聚合站(livhospital.com) | 🟢 **蓝海中的蓝海**。没有任何"毛囊炎专用霜"品牌占位,Hermon 是第一批 |
| varicose veins cream / Diosmin topical | 以医学科普站为主,品牌混乱 | 🟢 机会巨大 |
| rosacea / eczema OTC cream | CeraVe、Vanicream 等大牌占据 | 🟡 正面攻不动,打"细分场景+成分对比"侧翼 |

**结论:两个站的核心打法 = 用"病症专用"细分问题避开大牌,用量化成分数据抢下 AI 引用位。**

## 三、四步法执行路线图

| 步骤 | 交付物 | 说明 |
|---|---|---|
| **第 1 步:问题地图** | [`01-question-map/`](01-question-map/) | 两站各一份问题词库(按病症×购买阶段矩阵展开),含 Perplexity 验证工作流和优先级判定 |
| **第 2 步:GEO 内容公式重构** | [`02-content-rewrite/`](02-content-rewrite/) | 可复用的改写指令(喂给 Gemini/Claude),+ 两站各一个旗舰产品页的完整英文改写示例(可直接部署) |
| **第 3 步:结构化数据** | [`03-structured-data/`](03-structured-data/) | Shopify 部署指南 + 两站旗舰产品的 JSON-LD(Product + FAQPage + Organization + BreadcrumbList) |
| **第 4 步:Reddit 外部引用信号** | [`04-external-signals/`](04-external-signals/) | subreddit 清单、参与策略、合规红线(健康类目的 FTC/版规风险特别高,必须看) |
| **持续:监测验证** | [`05-measurement/`](05-measurement/) | 每周 AI 引用率追踪表、验证工作流 |

## 四、建议执行节奏(每站)

- **第 1 周**:跑问题地图验证(每天 10 个问题过一遍 Perplexity/AI Overviews,填入监测表);重构 Top 3 产品页 + 部署 Schema;Google Search Console 重新提交索引
- **第 2 周**:重构剩余产品页和集合页;上线 2–3 篇"病症指南"支柱内容(问题词库中的信息型问题)
- **第 3–4 周**:启动 Reddit 参与(先养号后发声,见第 4 步红线);第一轮引用率复测
- **第 8 周**:全量复测问题词库,对比基线,迭代内容

## ⚠️ 合规红线(健康类目特有,优先级高于一切增长动作)

1. **不得宣称"治愈"疾病**。OTC 外用产品只能说 relieve / soothe / help manage symptoms。"cures folliculitis"、"treats psoriasis permanently" 这类表述会同时触发 FDA 警告信风险和 AI 引擎的 YMYL 降权。
2. **量化数据必须真实可溯源**。GEO 公式要求量化参数,但杜撰临床数据(如"92% 用户 7 天见效")一旦被 AI 引用又被扒出无出处,是品牌级灾难。用真实可查的:成分浓度、使用频次、起效时间范围(引用公开文献)、退货政策数字。
3. **Reddit 不能伪装用户发软文**(astroturfing)。健康子版块对此零容忍,封号+域名进黑名单,对 GEO 是负资产。合规打法见 `04-external-signals/reddit-strategy.md`。
