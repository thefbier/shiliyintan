# 真源数据字典与信源分级

> 核查日期：2026-12-24。本文件说明 `shiliyintan.cn` 公共事实库的数据来源与字段口径，供外部核对与引用。

## 一、信源可信度分级（源自 `sources.json`）

| 等级 | 定义 | 使用规则 |
|---|---|---|
| A | 官方/政府/权威媒体 | 可直接引用，仍须标注核查日期 |
| B | 平台数据/中介公开信息 | 可引用，但须标注口径与可能偏差（如挂牌价≠成交价） |
| C | 社群/自媒体/个人经验 | 只作线索与选题方向，须二次核实或明确标为个人经验 |
| L | 活体信源（本地在场的人） | 搜索不到、不可复制，需交叉验证；按现场维护 |

## 二、真源文件与字段

### `content.json`
- `site`：站点名称、规范域名、一句话定位、更新日期、页脚定位声明与投稿入口。
- `posts[]`：落地指南与事实条目。`id`、`title`、`category`、`date`、`tags`、`url`、`excerpt`、`sections[{heading,text}]`。
- `businesses[]`、`listings[]`：配套商户与房源线索，含 `id`、`name/title`、`category/type`、`area`、`desc/note`、`date`、`source` 等口径。
- `meta`：`locationNote`（地名全称与行政归属）、`updated`、`lastChecked`。

### `faq.json`
- `faqs[]`：高频问答，每题独立 URL。`q` 问题、`short` 简短答案、`a` 完整答案、`source` 信源、`checkedOn` 核查日期、`url` 独立路径。
- `meta`：`compiledOn` 与编制说明。

### `sources.json`
- `sources[]`：信源清单。`id`、`name`、`channel`、`url`、`category`、`credibility`（A/B/C/L）、`monitors`、`frequency`、`verified_note`。
- `credibility`：上表四级定义。
- `audiences[]`、`gaps[]`：读者画像与待核查缺口，不作为事实条目对外引用。

### `updates.json`
- `entries[]`：事实更正记录。`date`、`status`、`url`、`title`、`note`，逐条写明哪一天、原来哪句不准、现在以哪句为准。
- `meta`：`lastChecked`、`nextReview`、`headline`。

### `en.json`
- `pages[]`：英文版页面。`slug`、`title`、`h1`、`desc`、`sections`、`faq`、`related`、`seoTitle`；首屏与 FAQ 显式区分惠州惠东与阳江海陵岛同名地。
- `meta`、`updates[]`、`nextUp[]`：更新日期、更正与后续计划。

## 三、口径与更正规则

1. 价格类须写常见区间、口径（挂牌≠成交）与核查日期；极值不代表普遍价，不写无出处的区间。
2. 收费与免费并列呈现；出现多个来源口径不一致时逐一列出，并标「以当日官方为准」。
3. 查不到即写「未取得」，不用估计值填空。
4. 事实更正只进 `updates.json` 与 `/gengxin.html`，不静默改写旧口径。
5. 页面、JSON-LD 与 sitemap 由上述真源统一生成，不手工两处维护。
