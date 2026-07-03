# 结构化数据(Schema)部署指南 — Shopify

## 为什么这一步是 GEO 与 SEO 的本质区别

SEO 看关键词和外链;GEO 看内容的**机器可读性**。JSON-LD 结构化数据等于直接告诉 AI:"这段内容结构清晰、字段明确,可以直接提取使用。" AI 引擎(尤其 Google AI Overviews 和 Gemini)在选择引用源时,显著偏好带完整 Product/FAQPage 标记的页面。

## 每个页面部署什么

| 页面类型 | Schema 类型 | 说明 |
|---|---|---|
| 产品页 | `Product`(含 `Offer`、`AggregateRating`)+ `FAQPage` + `BreadcrumbList` | 核心。Shopify 主题自带的 Product schema 通常缺 FAQ 和详细属性,需增补 |
| 首页 | `Organization`(含 `sameAs` 指向 Amazon 店铺、社媒) | 建立品牌实体,让 AI 把官网、Amazon、Walmart 上的同名品牌关联为同一实体 |
| 集合页 | `CollectionPage` + `ItemList` | 次优先级 |
| 病症指南博客 | `Article` + `FAQPage` | 指南页的 FAQ 是最容易被 AI 抽取的块 |

**⚠️ 医疗类 Schema 红线**:不要用 `Drug` 或 `MedicalWebPage` 标记,除非产品确有对应 FDA 药品注册且法务确认——错误的医疗标记会触发 YMYL 审查,反而降权。OTC 外用产品用 `Product` 即可,病症信息放 `description` 和 FAQ 文本里。

## Shopify 部署步骤(两站相同)

1. **Shopify Admin → Online Store → Themes → Edit code**
2. 新建 snippet:`snippets/geo-product-schema.liquid`,粘贴对应站点的 JSON-LD(见同目录 `.json` 文件,改成 liquid 动态变量或按产品硬编码)
3. 在 `sections/main-product.liquid`(或主题的产品模板)中加入:
   `{% render 'geo-product-schema' %}`
4. 若主题已输出 Product schema,**避免重复**:两份冲突的 Product 标记会让解析器放弃。做法:在主题设置中关闭原生 schema,或只增补主题缺失的 `FAQPage`(FAQPage 与已有 Product 并存无冲突)
5. Organization schema 加到 `layout/theme.liquid` 的 `<head>`,用 `{% if template == 'index' %}` 限定首页输出

## 验证与提交(每次改动后)

1. **Schema Markup Validator**(validator.schema.org)— 粘贴页面 URL 或代码,确认 0 errors
2. **Google Rich Results Test**(search.google.com/test/rich-results)— 确认 Product 可被识别
   - 注:Google 已限制 FAQ 富摘要在搜索结果的**展示**,但 FAQPage 标记对 AI 抽取仍然有效,照加
3. **Google Search Console → URL 检查 → 请求编入索引**,对每个改过的产品页手动提交
4. 提交更新的 `sitemap.xml`(Shopify 自动生成,路径 `/sitemap.xml`)

## 数据一致性(GEO 信任信号)

AI 会交叉验证官网、Amazon、Walmart 上的同一产品信息。价格、规格、成分表在三个渠道**必须一致**——不一致会直接降低 AI 对该品牌数据的信任度。部署前逐字段核对一遍。

## 文件清单

- [`hermonhealth-folliculitis-cream-schema.json`](hermonhealth-folliculitis-cream-schema.json) — Hermon 旗舰产品页(Product + FAQPage + Breadcrumb)+ 首页 Organization
- [`roycederm-seb-derm-cream-schema.json`](roycederm-seb-derm-cream-schema.json) — Roycederm 同上

> 两个文件里标 `VERIFY-` 前缀的值(评分数、评论数、成分浓度、SKU)必须替换为真实数据。**AggregateRating 若无真实评论系统数据支撑,整块删除**——伪造评分是 Google 手动处罚的高发项。
