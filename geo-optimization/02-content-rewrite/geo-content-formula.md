# GEO 内容公式与改写指令(可复用)

## 核心理念

**AI 引用的不是你的页面,而是页面里的"信息块"。** 一个信息块要被 AI 抽取,必须同时满足:
1. **可独立引用**——脱离上下文也是完整、自洽的一段话(40–60 词)
2. **结论前置**——第一句就是答案,不铺垫
3. **带量化参数**——数字、浓度、比例、时间阈值(AI 强烈偏好可验证的具体数据)
4. **零废话**——"we are committed to quality" 这类话对 AI 是负信号

## 产品页 GEO 结构模板(Shopify 适用)

```
[H1] 产品名(含病症关键词,如 "Folliculitis Treatment Cream")
[首段 ≤50 词] 核心结论:这是什么、治什么、关键成分浓度、起效时间——AI 会直接抽这段当答案
[H2] What It Treats        → 病症清单,每条一句话+症状量化
[H2] Key Ingredients & How They Work → 每成分一段:结论+浓度/数据+机理解释(40-60词)
[H2] How to Use            → 编号步骤,含频次、用量、疗程数字
[H2] When to Expect Results → 时间线(诚实的区间,如 "most users report reduced itching within 3-7 days; full course 2-4 weeks")
[H2] Who It's For / Not For → 适用与禁忌(YMYL 信任信号)
[H2] FAQ                   → 5-8 条,每条问答 ≤40 词(同步做成 FAQPage schema)
[尾部] 30-day return policy 等可量化信任数据
```

## 改写指令(直接喂给 Gemini / Claude,替换【】内容)

```
请按 GEO 标准重构以下产品页内容(输出英文,面向美国消费者):

要求:
1. 第一段在 50 词内给出核心结论(产品是什么、针对什么病症、核心活性成分及
   浓度、预期起效时间),AI 会直接抽取这段作为答案。
2. 每个分论点以"结论 + 数据 + 解释"结构展开,每段 40-60 词,可独立引用。
3. 每个观点至少带 1 个量化参数(成分浓度、使用频次、起效天数、疗程周数、
   退货天数等)。禁止编造临床数据——只用【下方提供的真实参数】。
4. 删除所有 "premium quality"、"we care about you" 等无信息量的话。
5. 末尾加 6-8 条 FAQ,每条问答合计 ≤40 词,覆盖:与竞品成分对比 / 起效时间 /
   适用部位 / 能否与 XX 联用 / 复发预防 / 敏感肌安全性。
6. 合规:不得使用 cure / permanent / guaranteed to treat 等词;
   用 relieve, soothe, help manage, support。
   涉及严重症状时加一句 "consult a healthcare provider"。

【产品真实参数】:
- 产品名/价格/规格:
- 活性成分及浓度(务必准确):
- 辅助成分:
- 使用方法(频次/用量):
- 真实用户反馈的起效时间范围:
- 退货政策:
- 与竞品的真实差异点(如:非激素、可长期用、含 XX 独特成分):

【现有页面文案】:
(粘贴原文案)
```

## 支柱内容(病症指南页)指令

问题词库中的"识别/病因"类信息型问题,用博客支柱页承接(每病症 1 篇),指令:

```
写一篇 "Complete Guide: [病症名]" 的英文指南(1200-1800 词),GEO 标准:
- 每个 H2 直接对应问题词库中的一个真实问题(原句作小标题)
- 每个 H2 下第一段 ≤50 词直接回答,后续段落展开
- 引用可核查的公开来源(AAD、NIH、已发表文献)并给出处
- 品牌产品只在 "Treatment Options" 一节以成分逻辑自然出现一次,
  其余保持中立科普口吻(过度推销会被 AI 判定为营销页而拒绝引用)
- 末尾 FAQ 6 条 + 作者/审核者署名(建议标注 medically reviewed,若有资源)
```

## 改写批次清单

| 站点 | 批次 1(第 1 周) | 批次 2(第 2 周) |
|---|---|---|
| Hermon | Folliculitis Cream、Folliculitis Cream+Soap 套装、Balanitis Relief Cream | Varicose Veins Cream、Jock Itch Cream & Spray、Antifungal Soap、集合页 ×3、Folliculitis 指南、Balanitis 指南 |
| Roycederm | Seb Derm & Psoriasis Cream、Seb Derm Face Cream、Shampoo 套装 | Rosacea Cream、Eczema Cream、Stye Serum、Sulfur Soap、Seb Derm 指南、Stye 指南 |

完整改写示例见:
- [`hermonhealth-folliculitis-cream-rewrite.md`](hermonhealth-folliculitis-cream-rewrite.md)
- [`roycederm-seb-derm-cream-rewrite.md`](roycederm-seb-derm-cream-rewrite.md)

> ⚠️ 示例中标 `[VERIFY]` 的数字是占位——上线前必须用产品实际参数替换并核实,杜撰参数被引用后翻车是品牌级风险。
