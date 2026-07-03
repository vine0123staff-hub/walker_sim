# GEO 监测与验证清单

## 核心指标(区别于传统 SEO)

| 指标 | 定义 | 工具/方法 |
|---|---|---|
| **AI 引用率** | 问题词库中,AI 答案引用了本站(或提及品牌)的问题占比 | 手动/脚本轮询 Perplexity、Google AI Overviews、ChatGPT Search、Gemini |
| **引用位置质量** | 品牌是首推、并列推荐、还是仅列在来源里 | 同上,记录时分 3 档 |
| **AI 流量** | 来自 AI 引擎的 referral 会话 | GA4 建 exploration,过滤 referrer 含 perplexity.ai / chatgpt.com / gemini.google.com / copilot;另注意 AI 流量大量表现为 direct,用落地页(带 utm 的 FAQ 深链)辅助判断 |
| **收录健康度** | 改写页面被 Google 重新抓取索引 | Search Console 覆盖率 + URL 检查 |
| **Schema 有效性** | 0 错误,富结果可识别 | validator.schema.org + Rich Results Test,每次改主题后跑 |

## 每周追踪表(复制为 Google Sheet,每站一张)

| 问题(来自问题词库) | 优先级 | 引擎 | 基线(日期):推荐了谁 | 基线判定 🔴/🟡/🟢 | W4 复测 | W8 复测 | 我方引用位(无/来源/并列/首推) |
|---|---|---|---|---|---|---|---|
| What is the best OTC cream for folliculitis? | P0 | Perplexity | Neosporin/Lotrimin,无专用品牌(2026-07) | 🟢 | | | |
| Best OTC cream for seborrheic dermatitis on face? | P0 | Perplexity | Dermoscribe 首推(2026-07) | 🔴 | | | |
| …(把两份问题词库的 P0/P1 问题全部录入,每站 20–30 条) | | | | | | | |

**基线必须在改动上线前录完**——没有基线,8 周后无法证明 GEO 起效。

## 验证节奏

- **每周一次**(30 分钟):P0 问题 ×10 过一遍 Perplexity + Google AI Overview,更新表格
- **第 4 周**:全量 P0+P1 复测;检查 Search Console 抓取状态;GA4 看 AI referral 趋势
- **第 8 周**:全量复测出对比报告:引用率变化、拿下的问题、仍被竞品占据的问题 → 决定第二轮内容迭代重点
- **每次页面改版后**:立即跑 Schema 双验证 + Search Console 重新提交

## 成功标准(8 周)

| 站点 | 目标 |
|---|---|
| hermonhealth.com | Folliculitis + Balanitis 两簇 🟢 蓝海问题中,≥40% 的问题 AI 答案出现品牌(蓝海无人竞争,拿下应当快) |
| roycederm.com | Stye/scalp-psoriasis 蓝海簇 ≥40% 出现品牌;"seb derm 面部霜"红海簇 ≥2 个问题进入并列推荐(与 Dermoscribe 同屏) |
| 两站 | AI referral 会话环比 +50%(基数低,先看趋势);Schema 0 错误;改写页 100% 重新收录 |

## 排查手册(没起效时按序检查)

1. 页面被重新抓取了吗?→ Search Console URL 检查看"上次抓取时间"
2. Schema 真的输出了吗?→ 页面源码搜 `application/ld+json`,确认无重复冲突的 Product 标记
3. 首段是不是还在铺垫?→ 前 50 词必须直接可当答案抽取
4. 量化参数够吗?→ 对照被引用的竞品页(如 Dermoscribe)数一数双方的数字密度
5. 外部信号为零吗?→ AI 对纯官网自述的信任有限,Reddit/第三方测评至少要有 1–2 个提及
6. 问题本身没人问?→ 用 Perplexity 的相关追问、Reddit 版块真实帖子校准问题措辞,改 FAQ 的 question 原文
