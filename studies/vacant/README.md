# 補充構造 · vacant

[研究首頁](../../README.md) · [全部文章](../../INDEX.md) · [重現方式](../../REPRODUCE.md)

<!-- study-nav -->
**021 · vacant**　[← 020 witness](../witness/README.md) · [研究年表](../00-timeline/README.md#s021) · [022 rate →](../rate/README.md)

建議先讀 [005 joints](../joints/README.md)、[020 witness](../witness/README.md)
<!-- /study-nav -->

這份早期構造只留有資料和驗證程式。下界來自八個 $1791\times2303$ 的模組、接縫修補與不同接縫在遞迴中的權重。相關原理見[接縫上的額外得分](../joints/README.md)。

在這個目錄執行

```bash
python3 check.py
```

輸出最後一行應為

```text
lower = 11928935/66060288 = 18.0576490977%
```

程式會讀取 joint.xz 並用 BFS 驗證。若要另看一張有限盤面，可以用下列指令核對 000 號圖。有限盤面的比例和上面的漸近保證不同。

```bash
g++ -O2 -std=c++17 verify.cpp -o verify
python3 check.py --build 0 0 | ./verify
```
