# cjk-pdf-survival

Give a PDF reader an older Japanese, Chinese or Korean invoice, and you may get back only this:

```
Total 12,800
```

The company name and the title are gone, and the reader reports success. If the text then goes to a search index or an AI model, nothing tells it that part of the page is missing.

It happens with PDFs that store text in an encoding such as `90ms-RKSJ-H` or `GBK-EUC-H`. The PDF only names the encoding. The reader needs its own table to decode it, and several popular readers do not have or do not load that table by default.

It is not rare: in [a sample of 651 public Japanese PDFs](https://github.com/neconeco0306/japanese-pdf-survey), 76 (11.7%) lost half or more of their Japanese in pdf.js with default settings.

This repository has 18 small PDFs and a script that checks which readers lose the text.

## Results

16 PDFs, one per encoding, each with one line of Japanese, Chinese or Korean and one line of ASCII. Default settings on a clean Ubuntu machine, unless noted.

| Reader | Language | Lost or wrong, no error | Warning printed |
|---|---|---|---|
| pdf-parse | JavaScript | 16 of 16 | **no** |
| pdf-reader | Ruby | 16 of 16, wrong characters | **no** |
| smalot/pdfparser | PHP | 16 of 16, wrong characters | **no** |
| ledongthuc/pdf | Go | 14 of 16, wrong characters | **no** |
| pdf.js (`pdfjs-dist`) | JavaScript | 16 of 16 | yes |
| unpdf | JavaScript | 16 of 16 | yes |
| Poppler `pdftotext` without `poppler-data` | C++ | 16 of 16 | yes |
| pypdf | Python | 5 of 16, wrong characters | yes |
| pdf2json | JavaScript | 4 of 16, wrong characters | yes |
| pypdfium2, no CJK font on the machine | Python | 1 of 16, the vertical one | **no** |
| pdf.js with `cMapUrl` | JavaScript | 0 | |
| unpdf with `pdfjs-dist` installed | JavaScript | 0 | |
| Poppler with `poppler-data` | C++ | 0 | |
| pypdfium2 with a CJK font on the machine | Python | 0 | |
| pdfminer.six, pdfplumber, PyMuPDF, MarkItDown, docling-parse | Python | 0 | |
| Apache PDFBox | Java | 0 | |
| PdfPig | .NET | 0 | |

Two Rust readers fail openly instead, so your program can notice. pdf-extract panics on all 16. lopdf returns an error on 10 and reads the other 6. Support for most of those 10 was [merged on 2026-12-12](https://github.com/J-F-Liu/lopdf/pull/696), after the release measured here (0.48.0).

Measured on 2026-12-28. [RESULTS.md](RESULTS.md) has every file and the versions, and GitHub Actions measures it again each month. If it differs from this table, trust RESULTS.md.

## AI apps that read PDFs this way

I ran each app's own PDF text code on the 17 PDFs that need a table. "Lost" means that no Japanese, Chinese or Korean was left, only `Total 12,800`.

| App | Lost | With the tables | Report |
|---|---|---|---|
| n8n 3.7.6, the real image | 17 of 17 | not run | [#48864](https://github.com/n8n-io/n8n/issues/48864) |
| AnythingLLM 1.21.0, the loader inside the real image | 17 of 17 | 0 of 17 | [#8039](https://github.com/Mintplex-Labs/anything-llm/issues/8039) |
| LobeHub, file loader | 17 of 17 | 0 of 17 | [#26247](https://github.com/lobehub/lobehub/issues/26247) |
| LobeHub, knowledge base loader | 17 of 17 | no setting for it | same |
| Cherry Studio, `extractPdfText` | 17 of 17 | 0 of 17 | [#31025](https://github.com/CherryHQ/cherry-studio/issues/31025) |
| LibreChat, `readPdfPages` | 17 of 17 | 0 of 17 | [#22017](https://github.com/LibreChat-AI/LibreChat/issues/22017) |
| Chatbox, `parsePdf` | 17 of 17 | 0 of 17 | [#4251](https://github.com/chatboxai/chatbox/issues/4251) |
| big-AGI, `pdfToText`, in Node.js instead of a browser | 17 of 17 | 0 of 17 | [#1344](https://github.com/enricoros/big-AGI/issues/1344) |

n8n was run on 2026-12-28 ([workflow](.github/workflows/n8n.yml)), the others on 2026-12-30 with the source of that day ([workflow](.github/workflows/apps.yml)). Except for n8n, I ran the reading code, not the whole app. Some apps send a PDF straight to models that accept it, and then this code is not used.

## Fix

**pdf.js and pdf-parse.** Say where the tables are. They come with `pdfjs-dist`:

```js
import path from "node:path";
import { createRequire } from "node:module";

const cMapUrl = path.join(path.dirname(createRequire(import.meta.url).resolve("pdfjs-dist/package.json")), "cmaps") + "/";
getDocument({ data, cMapUrl, cMapPacked: true });      // pdf-parse: new PDFParse({ data, cMapUrl, cMapPacked: true })
```

**unpdf.** Install `pdfjs-dist` next to it. In Node.js it then finds the tables by itself.

**Poppler.** Install `poppler-data`. On Debian and Ubuntu it is only a recommended package, so `apt-get install --no-install-recommends poppler-utils`, common in Docker images, leaves it out.

**pypdf.** Watch for `Advanced encoding ... not implemented yet` in the log. It is a hint, not a verdict: `UniKS-UTF16-H` logs it and is still read correctly.

**pdf-reader, smalot/pdfparser, ledongthuc/pdf.** I know of no setting that fixes these. They read the bytes as if they were another encoding, so the output is not empty, just wrong: `請求書` comes back from smalot/pdfparser as `¿‹‘` with a few invisible characters in between. Checking for empty text does not catch it. Use one of the readers with 0 above for these files, or repair the PDF first.

**Any reader: repair the PDF.** If you cannot change the reader or its settings, [cjk-pdf-repair](https://github.com/neconeco0306/cjk-pdf-repair), which I also wrote, makes a copy of the PDF that does not need these tables. After it, all the setups above read all 16, except that pypdfium2 without a CJK font and ledongthuc/pdf still miss the vertical one ([RESULTS-REPAIRED.md](RESULTS-REPAIRED.md)).

To find such files among your own PDFs, use [pdf-missing-cjk](https://github.com/neconeco0306/pdf-missing-cjk).

## Use the PDFs in your own tests

Copy `pdfs/`. `expected.json` has the correct text for each file. They contain no one else's font data and are MIT licensed. `control.pdf` needs no table and should work everywhere. `nonstandard-ja-Identity-H.pdf` breaks a rule of the PDF standard, so it is not counted, but files like it exist.

To add a reader, add a function to `read.py` or `read.mjs`, or a small program under `other/`, and its name to `score.py`. To run it:

```
pip install -r requirements.txt
python score.py --readers pypdf pdfminer
```

## Limits

- The PDFs are synthetic: one short line per encoding. The numbers say how many encodings fail, not how often it happens with real files.
- One real example: a [77-page guide from Japan's METI](https://web.archive.org/web/20130120233837/http://www.meti.go.jp/policy/alcohol/1seizo-tebiki.pdf) gives 476 characters in pdf.js without the tables and 45,868 with them.
- docling-parse is the part of Docling that reads the text in a PDF. Docling as a whole, with its models, is not tested.
- Only text extraction is tested, not how the page looks. Scans and layout are not covered.
- `ok` means the exact line came back, ignoring spaces. The right characters in another order count as wrong.
- pdf.js looks at the encoding, not at whether the font is embedded. The test files do not embed fonts, and I have not tested ones that do.

Written with an AI assistant (Claude). MIT license.

---

## 日本語

古い作りの日本語・中国語・韓国語のPDFを読ませると、**文字だけが消えて、エラーも出ない**道具があります。PDFには文字コードの名前だけが書いてあり、読む側が変換の表を持っていないと読めないためです。どの道具で起きるかを、小さなPDFで調べました。

pdf.js、unpdf、pdf-parse と、`poppler-data` のない Poppler は、16種類すべてで文字が消えました。pdf-parse は警告も出しません。どれも、上の「Fix」の設定か追加の部品で直せます。pypdf は5種類で違う字を返しました。

AIアプリの n8n、AnythingLLM、LobeHub、Cherry Studio、LibreChat、Chatbox、big-AGI も、PDFを読む部分を動かすと、試した17個すべてで文字が消えました。どれも開発元に報告しました。

Ruby の pdf-reader と PHP の smalot/pdfparser は16種類すべて、Go の ledongthuc/pdf は14種類で、**警告もなく違う字を返します**。空ではないので、「文字が取れたか」を見るだけでは気づけません。

読む道具を変えられない時は、[cjk-pdf-repair](https://github.com/neconeco0306/cjk-pdf-repair) でPDFの方を直せます。元のファイルは残ります。

PDFは自由に自分の試験に使えます。
