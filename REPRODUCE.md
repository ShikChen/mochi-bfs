# 如何重現結果

[研究首頁](README.md) · [全部文章](INDEX.md)

每一篇的程式和輸入都在 `studies/目錄名/`。原文提到的驗證包已展開到該目錄，原先的下載連結已改為倉庫內的檔案。請先進入該篇目錄再執行文中指令。若要保留乾淨的工作目錄，可以用下方的打包指令，直接在副本執行。

建議使用 Linux、Bash、Python 3.10 以上及支援 GNU C++17 的 g++。快速檢查只需 Python 標準函式庫。完整驗證需要保留斷言，請勿使用 Python 的 `-O` 或 C++ 的 `-DNDEBUG`。有些研究程式會編譯執行檔或輸出中間表，磁碟或記憶體有限時請逐項執行。

## 快速核對

在倉庫根目錄執行

```bash
python3 tools/check.py
```

這會在範例和 [895 × 1151 的盤面](studies/density/board.txt)上重跑 BFS，比對目前上下界的整數報告、研究資料的 SHA-256、索引和本機檔案連結。檔案指紋只能確認資料是否一致。要重建數學證明中的枚舉，請分別執行下列指令。

## 重跑主要結果

下列每一行都從根目錄開始，括號使執行完畢後回到根目錄。

| 目標 | 指令 | 成功時要看到什麼 |
|---|---|---|
| [原賽大盤](studies/flex/README.md) | `(cd studies/flex && bash run.sh)` | 兩張盤面都超過 20%，佇列與位元模擬一致。 |
| [漸近下界](studies/summit/README.md) | `(cd studies/summit && python3 -B verify.py)` | 兩種第 96 層構造得到相同分數，最後顯示 `All independent checks passed.` |
| [全域上界](studies/stone/README.md) | `(cd studies/stone && python3 -B verify.py)` | 重新解壓、編譯並枚舉，結果為 `919958153/4000000000`。 |
| [固定斜框](studies/plume/README.md) | `(cd studies/plume && bash replay.sh)` | `all 2 271357114` 和 `Only optimal first probe [(29, -1)]`。 |
| [歷史上界的變化](studies/overnight/README.md) | `(cd studies/overnight && python3 -B interval.py)` | 讀入 14 份整數報告。這張歷史表使用當時的 pivot 下界。 |

### 下界怎麼驗？

[verify.py](studies/summit/verify.py) 逐一檢查小盤面與模組的合併，利用重複結構驗算大盤的總數。第 96 層的下界是

$$
\frac{1875540489953098994293643422263}{9248718647319666452716314411088}.
$$

[原始紀錄](studies/summit/checks.txt)也包含假設找到新盤面後可能得到的數值，標為 CONDITIONAL。這些假設值不計入已知下界。

### 上界怎麼驗？

[verify.py](studies/stone/verify.py) 會從兩個 .xz 檔還原整數表。這是耗時最長的核心檢查，包含 1,847,613,186 種距離標記。只想核對最後換算時，可讀[完整報告](studies/stone/upper-report.txt)末段。取三個整數上限的最大值 1,839,916,306，直接除以 8,000,000,000 即得 22.998953825%。原報告最後一行另採先進位的舊格式，較精確的數值見[換算結果](studies/stone/exact-report.txt)。

### 兩億多種末層怎麼驗？

[末層分類](studies/plume/README.md)先以 BFS 驗證 2,961 張半盤與 8,944 張整盤，核對半盤接合及可刪去的末層格，再以兩種方法計數。重建時只需儲存集合族的決策圖。沒有逐一產生兩億張完整盤面。

## 只打包一篇

若已用 Git 複製整個倉庫，可在根目錄執行下列指令。把 `summit` 換成[索引](INDEX.md)中的目錄名即可。這會使用當前提交的版本。單篇 ZIP 內的程式和資料可獨立使用，跨篇閱讀連結需要完整倉庫。

```bash
mkdir -p dist
git archive --format=zip --prefix=summit/ -o dist/summit.zip HEAD:studies/summit
```

若只想看互動圖，下載完整倉庫後用瀏覽器開啟 [index.html](index.html)。請保留原始目錄結構。部分互動圖需支援 DecompressionStream 的瀏覽器。
