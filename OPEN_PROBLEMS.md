# 可以接手的研究問題

[研究首頁](README.md) · [研究年表](studies/00-timeline/README.md) · [參與研究](CONTRIBUTING.md) · [現有討論](https://github.com/aacpschool/mochi-bfs/issues)

截至 2026-12-18，Q1 與原 Q4 已解，下面列出後續問題。討論時請附問題編號、盤面條件與能重現結果的檔案。反例或排除一個分支也很有用。

| 問題 | 適合的方向 | 可以先做的一步 |
|---|---|---|
| Q1a 拿到第九個新位置至少要讓幾格？ | 小盤搜尋 | 改一張有八個新位置的盤面，跑一次 BFS。 |
| Q2 這個斜框能拿 132 顆嗎？ | 前緣 DP、排除證明 | 先處理剛好使用 13 個新位置的兩種邊界。 |
| Q3 漸近下界能到 20.28% 嗎？ | 構造、同步與拼接 | 找同分卻能提早接回上一層的模組。 |
| Q4a 全域上界能低於 22.98% 嗎？ | 組合證明、整數驗證 | 改進缺角估計，或排除無法往外延伸的高分圖案。 |

## Q1a　拿到第九個新位置至少要讓幾格？

**固定斜框。** 請沿用 [086 plume](studies/plume/README.md)「研究範圍」的所有條件。第 38 回合是距離 37 的末層。把 [078 latch](studies/latch/README.md) 的 96 種末層取聯集，得到 143 個舊位置。末層落在聯集外的格數記為 $M$，總顆數記為 $F$。固定第 21 回合的加枝方式後，相對於能保留的最多舊位置，額外少了幾格就記為 $e$。

**原問題 Q1 與原 Q4 已解。** [087 sprout](studies/sprout/README.md)證明多讓三格換不到第七個新位置。再讓一格可直接拿到八個，因此第九個至少要讓五格。

| $e$ | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| $M$ 的最大值 | [4](studies/shoal/README.md) | [4](studies/kite/README.md) | [5](studies/plume/README.md) | [6](studies/sprout/six.txt) | [8](studies/sprout/eight.txt) |

```bash
python3 -B tools/frame.py studies/sprout/eight.txt
```

應得到 `F = 127`、`old = 119`、`M = 8`、`e = 4`。可以先在[互動圖](studies/sprout/sprout.html)試拼實盤，再修改下載的文字檔。若要證明做不到，記得把可能借道下段中線的盤面也算進去。

## Q2　這個斜框能拿 132 顆嗎？

**與 Q1 相同的斜框，放開 $e$，改看總數。** [084 shoal 第二節](studies/shoal/README.md)證明，達到 132 顆至少得用 13 個新位置。增加 $M$ 時可能同時失去舊位置，因此仍得另算 $F$。

先試 $F=132$、$M=13$ 的情形。此時只有一側往下加一格，底邊缺兩格。依該文定義，左右兩區的損失數只能是 $(13,7)$ 或 $(3,17)$。可以交一張符合條件的盤面，或給出能重跑的排除證明。即使兩種都排除，仍要處理 $M\ge14$。

## Q3　漸近下界能到 20.28% 嗎？

**任意大盤面。** [076 summit](studies/summit/README.md)證到 20.278922534816666% 以上，離目標還差約 0.00107747 個百分點。先跑[下界驗證器](studies/summit/verify.py)，比較同樣 79 顆的兩種抵達時間，再嘗試修改接線或模組的外框。

請給出可無限延伸的構造、起點、同步方式、接線面積和完整分母。比較時用精確分數 $507/2500$。一張高分有限圖可以作為搜尋線索。[038 flex](studies/flex/README.md)另處理原賽尺寸。

## Q4a　全域上界能低於 22.98% 嗎？

**所有單一起點的四鄰盤面。** 原 Q4 要求低於 [055 stone](studies/stone/README.md) 的 22.998953825%。[088 loft](studies/loft/README.md) 將高分窗重複拼接兩次，已得到 $588413/2560000$，即 22.9848828125%。

可以先讀[整數報告](studies/loft/upper-report.txt)的最後一層。缺角上限是 1,050,000，逐筆驗出的最大值只有 1,048,668。能否利用缺角兩旁的重疊資訊，把三扇保留窗的總分估得更準？要跨過 22.98%，在目前分母下最後的分子必須嚴格小於 29,414,400,000，可能需要從前幾層一起調整。

一個可試的方向是從 [056 switches](studies/switches/README.md) 和 [058 tricolor](studies/tricolor/README.md) 的三點衝突出發，找出能加入 [045 routes](studies/routes/README.md) 的必要條件。請證明條件對所有合法盤面都成立，並交付可重跑的整數檢查或完整推導。局部反例本身還不能推出全域改善。

## 有些舊文的問題已有後續

- [041 pivot](studies/pivot/README.md) 的第 54 顆與 [076 summit](studies/summit/README.md) 的兩個小挑戰，請先看 [077 north](studies/north/README.md) 排除的範圍。
- [066 still](studies/still/README.md) 與 [071 parity](studies/parity/README.md) 分別處理固定前段後重畫末十步、晚一回合的限制。若更動前段，請列出放寬了哪些條件。
- [057 overnight](studies/overnight/README.md) 的比較表保留當時的下界。最新兩界與差距見[研究首頁](README.md)。
