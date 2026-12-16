# lishi3_review_ppt169_20261127 - Design Spec

> 人類可讀的設計敘事；機器可讀的執行契約見 `spec_lock.md`。兩者衝突時以 `spec_lock.md` 為準。

## I. Project Information

| Item | Value |
| ---- | ----- |
| **Project Name** | lishi3_review_ppt169_20261127 |
| **Canvas Format** | PPT 16:9 (1280x720) |
| **Page Count** | 99 |
| **Design Style** | A）通用視覺型 + 教學 × 新中式（宣紙留白、墨線、朱紅點題） |
| **Target Audience** | 國中八年級學生（考前複習、課後自學） |
| **Use Case** | 課堂逐題講解／學生自主訂正 |
| **Created Date** | 2026-11-27 |

---

## II. Canvas Specification

| Property | Value |
| -------- | ----- |
| **Format** | PPT 16:9 |
| **Dimensions** | 1280x720 |
| **viewBox** | `0 0 1280 720` |
| **Margins** | 左右 60px，上下 46px |
| **Content Area** | 1160 × 628 |

---

## III. Visual Theme

### Theme Style

- **Style**：教學 × 新中式（宣紙底、墨色字、朱紅重點）
- **Theme**：Light theme
- **Tone**：沉穩、清楚、有歷史感但不老氣

### Color Scheme

| Role | HEX | Purpose |
| ---- | --- | ------- |
| **Background** | `#F5F0E6` | 宣紙米白頁面底色 |
| **Secondary bg** | `#FBF7EF` | 題卡、詳解框底色 |
| **Primary** | `#A63A2E` | 朱紅：標題裝飾、答案徽章、重點 |
| **Accent** | `#4A6B5D` | 青瓷綠：考點標籤、正解提示 |
| **Secondary accent** | `#B08A4F` | 金褐：分隔線、序號、次要裝飾 |
| **Body text** | `#1F1B16` | 墨黑正文 |
| **Secondary text** | `#5A5348` | 說明、註解 |
| **Tertiary text** | `#8A8175` | 頁碼、頁尾 |
| **Border/divider** | `#D8CDB8` | 卡片邊框、分隔線 |
| **Success** | `#4A6B5D` | 正解、正確概念 |
| **Warning** | `#A63A2E` | 易錯題標記、錯誤選項 |

### Gradient Scheme

```xml
<linearGradient id="titleGradient" x1="0%" y1="0%" x2="100%" y2="100%">
  <stop offset="0%" stop-color="#A63A2E"/>
  <stop offset="100%" stop-color="#B08A4F"/>
</linearGradient>
```

---

## IV. Typography System

### Font Plan

**Typography direction**：中文楷體標題 × 黑體內文的「楷 × 黑」對比，帶出教材的書卷氣與易讀性（全部 PPT 安全字型）。

| Role | Chinese | English | Fallback tail |
| ---- | ------- | ------- | ------------- |
| **Title** | `KaiTi` | `Georgia` | `serif` |
| **Body** | `"Microsoft YaHei", "PingFang SC"` | `Arial` | `sans-serif` |
| **Emphasis** | `KaiTi` | `Georgia` | `serif` |
| **Code** | — | `Consolas, "Courier New"` | `monospace` |

**Per-role font stacks**：

- Title: `KaiTi, Georgia, serif`
- Body: `"Microsoft YaHei", "PingFang SC", Arial, sans-serif`
- Emphasis: `Georgia, KaiTi, serif`
- Code: `Consolas, "Courier New", monospace`

### Font Size Hierarchy

**Baseline**：Body = 20px（題幹與選項偏長，採 20px 兼顧密度與可讀性）

| Purpose | Ratio | px |
| ------- | ----- | -- |
| Cover title | 3.2x | 64 |
| Section opener | 2.2x | 44 |
| Page title（題號標題） | 1.7x | 34 |
| Subtitle（回次副標） | 1.2x | 24 |
| **Body（題幹／選項）** | **1x** | **20** |
| Annotation（詳解、考點） | 0.75x | 15 |
| Page number / footnote | 0.6x | 12 |

---

## V. Layout Principles

### Page Structure

- **Header area**：高 78px，左側回次／題型標籤，右側答案徽章
- **Content area**：高 500px，題幹＋選項（2×2）＋詳解
- **Footer area**：高 50px，左側「八年級歷史(三)・第3~4章」、右側頁碼與品牌字

### Layout Pattern Library

| Pattern | Suitable Scenarios |
| ------- | ----------------- |
| Single column centered | 封面、章節頁、總結 |
| Top-bottom split | 逐題頁：題幹在上、選項在中、詳解在下 |
| Three/four column cards | 選項 2×2 卡、關鍵概念並列 |
| Asymmetric split (3:7) | 詳解框（左）＋考點／補充（右） |
| Negative-space-driven | 章節頁、總結頁留白 |

### Spacing Specification

**Universal**

| Element | Range | Current |
| ------- | ----- | ------- |
| Safe margin | 40-60px | 60 / 46 |
| Content block gap | 24-40px | 28 |
| Icon-text gap | 8-16px | 10 |

**Card-based layouts**

| Element | Range | Current |
| ------- | ----- | ------- |
| Card gap | 20-32px | 24 |
| Card padding | 20-32px | 22 |
| Card border radius | 8-16px | 12 |
| 選項卡高度 | 96-120px | 104 |

---

## VI. Icon Usage Specification

### Source

- **Built-in icon library**：`templates/icons/` — 選用 `tabler-outline`（線性輕量，投影清楚）
- **Usage method**：`<use data-icon="tabler-outline/<name>" .../>`，`stroke-width: 2`

### Recommended Icon List

| Purpose | Icon Path | Page |
| ------- | --------- | ---- |
| 回次／章節 | `tabler-outline/book` | P03, P35, P67 |
| 目錄導覽 | `tabler-outline/list-check` | P02 |
| 正解 | `tabler-outline/circle-check` | 全部逐題頁 |
| 錯誤選項 | `tabler-outline/x` | 全部逐題頁 |
| 易錯題 | `tabler-outline/alert-triangle` | 標★題 |
| 民族／政權 | `tabler-outline/crown` / `tabler-outline/building-fortress` | 第3章相關頁 |
| 戰爭 | `tabler-outline/swords` | 戰爭相關題 |
| 貿易／航海 | `tabler-outline/ship` / `tabler-outline/compass` | 貿易、鄭和、新航路 |
| 地圖 | `tabler-outline/map-2` | 疆域、形勢圖題 |
| 考點 | `tabler-outline/target` | 考點標籤 |
| 經濟 | `tabler-outline/coin` | 經濟相關題 |
| 文化／思想 | `tabler-outline/bulb` | 理學、文化交流 |

---

## VII. Visualization Reference List

Catalog read: 71 templates

| Page | Template | Path | Summary-quote (verbatim from `charts_index.json`) | Usage |
| ---- | -------- | ---- | ------------------------------------------------- | ----- |
| P02 | agenda_list | `templates/charts/agenda_list.svg` | "Pick for table of contents, meeting agendas, or presentation roadmap — numbered items + brief description + duration / owner per row. Skip for substantive content lists (use vertical_list) or single-page section dividers (use a cover layout)." | 三回與題型導覽 |

**Runners-up considered**：

- `vertical_list` | rejected for P02: 導覽需要「回次＋題數＋重點」的編號列，agenda_list 的 roadmap 語意更貼切；vertical_list 偏向同一主題的條列重點。
- `comparison_table` | rejected for P02: 各回並非同一組欄位比較，用表格反而硬塞。
- `timeline` | rejected for P02: 三回不是時間軸上的先後事件，而是並列的單元。

> 其餘 92 頁為逐題解析卡片版型（題幹＋選項＋詳解），無資料圖表，屬 `no-template-match`，採「題幹＋2×2 選項卡＋詳解框」自訂版面。

---

## VIII. Image Resource List

本簡報不使用任何圖片（純文字、色塊與圖示）。少數題目原文提及「圖(一)～圖(七)」者，以文字描述替代，不嵌入圖檔。

---

## IX. Content Outline

### Part 0：開場

| Slide | 標題 | 核心訊息 | rhythm |
| ----- | ---- | -------- | ------ |
| 01 | 八年級歷史(三) 第3～4章 逐題解析 | 用 93 題把宋元明清的重點一次補齊 | anchor |
| 02 | 如何使用這份簡報 | 三回 93 題，每頁一題：題幹→選項→答案→詳解→考點 | anchor |

### Part 1：第 4 回　第三篇 第3章　宋元多民族並立的時期

| Slide | 題號 | 答案 | 核心訊息 | rhythm |
| ----- | ---- | ---- | -------- | ------ |
| 03 | 章節頁 | — | 第3章：宋元多民族並立 | anchor |
| 04 | 4-01 | B | 元朝亡於四等人制的種族歧視 | dense |
| 05 | 4-02 | D | 岳飛抗金，金為女真 | dense |
| 06 | 4-03 | D | 澶淵之盟建立宋遼對等關係 | dense |
| 07 | 4-04 | A | 清明上河圖看汴京庶民生活 | dense |
| 08 | 4-05 | A | 宋代提倡理學 | dense |
| 09 | 4-06 | D | 占城稻來自越南 | dense |
| 10 | 4-07 | A | 理學東傳朝鮮、日本 | dense |
| 11 | 4-08 | B | 回回醫人屬色目人 | dense |
| 12 | 4-09 | A | 元代廣設驛站 | dense |
| 13 | 4-10 | B | 火藥經蒙古西傳 | dense |
| 14 | 4-11 | A | 指南針經阿拉伯人西傳 | dense |
| 15 | 4-12 | A | 燕雲十六州落入契丹 | dense |
| 16 | 4-13 | D | 泉州、廣州輸出宋錢 | dense |
| 17 | 4-14 | C | 突厥非宋代主要外患 | dense |
| 18 | 4-15 | B | 重文輕武導致積弱 | dense |
| 19 | 4-16 | C | 臨安讀書人屬南人 | dense |
| 20 | 4-17 | C | 靖康之禍使北宋滅亡 | dense |
| 21 | 4-18 | A | 成吉思汗統一蒙古後西征 | dense |
| 22 | 4-19 | D | 南宋亡於蒙古 | dense |
| 23 | 4-20 | D | 外族入侵非元亡主因 | dense |
| 24 | 4-21 | C | 紀念成吉思汗 | dense |
| 25 | 4-22 | B | 草原賽事在蒙古舉行 | dense |
| 26 | 4-23 | D | 泉州為世界大港 | dense |
| 27 | 4-24 | C | 中東族群信奉伊斯蘭教 | dense |
| 28 | 4-25 | D | 歷代外患僅南宋—蒙古正確 | dense |
| 29 | 4-26 | B | 忽必烈建元定都大都 | dense |
| 30 | 4-27 | D | 元南人讀《四書集注》考科舉 | dense |
| 31 | 4-28 | C | 宋代在泉州設市舶司 | dense |
| 32 | 4-29 | B | 宋代重文倡儒 | dense |
| 33 | 4-30 | C | 蒙古西征建四大汗國 | dense |
| 34 | 4-31 | B | 澶淵歲幣成財政支出 | dense |

### Part 2：第 5 回　第三篇 第4章　明清時期東亞世界的變動

| Slide | 題號 | 答案 | 核心訊息 | rhythm |
| ----- | ---- | ---- | -------- | ------ |
| 35 | 章節頁 | — | 第4章：明清東亞世界的變動 | anchor |
| 36 | 5-01 | B | 鎖國政策迫害日本基督徒 | dense |
| 37 | 5-02 | B | 朱棣即明成祖 | dense |
| 38 | 5-03 | C | 利瑪竇、徐光啟譯《幾何原本》 | dense |
| 39 | 5-04 | A | 孔子像代表儒家西傳 | dense |
| 40 | 5-05 | D | 西藏、新疆於清代入版圖 | dense |
| 41 | 5-06 | D | 巴達維亞總部＝荷蘭 VOC | dense |
| 42 | 5-07 | D | 清代文字獄最盛 | dense |
| 43 | 5-08 | C | 李自成亡明 | dense |
| 44 | 5-09 | D | 雍正禁教中斷中西交流 | dense |
| 45 | 5-10 | C | 薙髮留辮為高壓統治 | dense |
| 46 | 5-11 | C | 景德鎮產青花瓷 | dense |
| 47 | 5-12 | B | 明清均曾實施海禁 | dense |
| 48 | 5-13 | C | 非入貢不許互市＝朝貢貿易 | dense |
| 49 | 5-14 | D | 辮髮源自滿人習俗 | dense |
| 50 | 5-15 | D | 鄭和下西洋促各國來貿易 | dense |
| 51 | 5-16 | B | 北宋亡於金，非明亡原因 | dense |
| 52 | 5-17 | B | 清帝國由女真建立 | dense |
| 53 | 5-18 | B | 朱元璋驅逐韃虜建明 | dense |
| 54 | 5-19 | C | 女真改號大清 | dense |
| 55 | 5-20 | C | 利瑪竇傳天主教 | dense |
| 56 | 5-21 | D | 避暑山莊為清所建 | dense |
| 57 | 5-22 | A | 清帝國首都北京 | dense |
| 58 | 5-23 | B | 鄭和「西洋」指東南亞、印度洋 | dense |
| 59 | 5-24 | D | 奠定華人在東南亞發展 | dense |
| 60 | 5-25 | C | 指南針非西學東傳 | dense |
| 61 | 5-26 | D | 北魏、元、清皆外族政權 | dense |
| 62 | 5-27 | C | 經濟重心宋代完成南移 | dense |
| 63 | 5-28 | C | 明末番薯成平民糧食 | dense |
| 64 | 5-29 | D | 朝貢貿易明清最盛 | dense |
| 65 | 5-30 | C | 市舶司為官方機構 | dense |
| 66 | 5-31 | A | 清初官員見耶穌會士 | dense |

### Part 3：第 6 回　第三篇 3～4 章　複習

| Slide | 題號 | 答案 | 核心訊息 | rhythm |
| ----- | ---- | ---- | -------- | ------ |
| 67 | 章節頁 | — | 第3～4章 綜合複習 | anchor |
| 68 | 6-01 | C | 利瑪竇奠定天主教基礎 | dense |
| 69 | 6-02 | D | 靖康之禍造成南宋 | dense |
| 70 | 6-03 | A | 清明上河圖看宋代城市 | dense |
| 71 | 6-04 | D | 成吉思汗西征 | dense |
| 72 | 6-05 | D | 鄭和最遠到非洲東岸 | dense |
| 73 | 6-06 | A | 三次分裂皆因外族入侵 | dense |
| 74 | 6-07 | D | 新航路由西、葡開闢 | dense |
| 75 | 6-08 | D | 元代南人科舉受歧視 | dense |
| 76 | 6-09 | D | 西藏於清代入版圖 | dense |
| 77 | 6-10 | A | 占城稻始於宋代 | dense |
| 78 | 6-11 | D | 明代海禁導致走私 | dense |
| 79 | 6-12 | C | 吳三桂引清兵入關 | dense |
| 80 | 6-13 | B | 遼軍南侵非明末外患 | dense |
| 81 | 6-14 | D | 明思宗亡於流寇 | dense |
| 82 | 6-15 | A | 宋真宗以歲幣換和平 | dense |
| 83 | 6-16 | B | 鎖國時荷蘭在長崎貿易 | dense |
| 84 | 6-17 | B | 燕雲十六州屬契丹 | dense |
| 85 | 6-18 | A | 鄭和出使西洋 | dense |
| 86 | 6-19 | A | 澶淵之盟簽於宋真宗 | dense |
| 87 | 6-20 | A | 北宋增兵防契丹 | dense |
| 88 | 6-21 | C | 泉州在圖中丙 | dense |
| 89 | 6-22 | B | 市舶司始於唐代 | dense |
| 90 | 6-23 | D | 元代蒙古政權重北輕南 | dense |
| 91 | 6-24 | B | 元亡於種族歧視 | dense |
| 92 | 6-25 | C | 蒙古西征未到非洲 | dense |
| 93 | 6-26 | D | 利瑪竇容許祭祖、祭孔 | dense |
| 94 | 6-27 | D | 清代專業市鎮興起 | dense |
| 95 | 6-28 | B | 清代文字獄 | dense |
| 96 | 6-29 | B | 宋代三大科技成就 | dense |
| 97 | 6-30 | A | 南宋臨安夜市 | dense |
| 98 | 6-31 | C | 《四書集注》為元代後定本 | dense |

### Part 4：收束

| Slide | 標題 | 核心訊息 | rhythm |
| ----- | ---- | -------- | ------ |
| 99 | 三條主線帶走宋元明清 | 政權更迭 × 民族關係 × 經濟文化，考前最後掃描 | breathing |

> 逐題頁的題幹、四個選項、詳解與考點，一律以 `sources/解題題庫.md` 對應題號為準。

---

## X. Speaker Notes Requirements

- 每頁一份講稿，存於 `notes/`，檔名對應 SVG（如 `04_4-01.svg` → `notes/04_4-01.md`）
- **總時長**：約 45～55 分鐘（每題 20～30 秒）
- **風格**：口語、像老師帶題（formal 中帶互動）
- **目的**：instruct（逐題講解、訂正迷思）
- 逐題講稿固定四段：①讀題抓關鍵 ②排錯選項 ③正解理由 ④一句考點記憶

---

## XI. Technical Constraints Reminder

### SVG Generation Must Follow

1. viewBox：`0 0 1280 720`
2. 背景使用 `<rect>` 元素
3. 文字換行使用 `<tspan>`（禁用 `<foreignObject>`）
4. 透明度使用 `fill-opacity` / `stroke-opacity`；禁用 `rgba()`
5. 禁用：`mask`、`<style>`、`class`、`foreignObject`
6. 禁用：`textPath`、`animate*`、`script`
7. 文字一律使用原始 Unicode；XML 保留字需轉義（`&amp;` `&lt;` `&gt;` `&quot;` `&apos;`）
8. `marker-start` / `marker-end` 僅限 `<defs>` 內三角／菱形／圓形箭頭
9. `clipPath` 僅可用於 `<image>`（本簡報無圖片，故不使用）
10. 禁用 `<g opacity>`（群組透明度），需逐子元素設定
