# The Mathematics of Factor Investing · 因子投资的数学原理

Yumin Wu · December 2026

[English PDF](../../assets/factors/the-mathematics-of-factor-investing.pdf) · [中文版 PDF](../../assets/factors/the-mathematics-of-factor-investing-zh.pdf) · [Chapter and figure pages / 章节与图表页码](COVERAGE.md)

English and Chinese share a source file for each section. Each numbered display is written once. Chapter introductions, worked exercises, headings, tables and captions choose a language with `\bi{English}{中文}`. The notes use synthetic data throughout. Parts XIX–XXVI examine data quality, nonlinear signals, panel inference, economic risk, benchmarks, trading restrictions, commodity signals and high-frequency labels. Run scripts/check_implementation.py for their numerical checks.

Parts XXVII–XXVIII cover selection, identification and live decisions. Run `python scripts/check_frontiers.py` to reproduce the Sharpe cutoffs and check the examples in Sections 153–165. The fixed-horizon calculations assume independent Gaussian returns.

第 27、28 部分讨论筛选、识别和实盘决策。运行上述脚本可复核第 153 至 165 节的算例及固定检查时点的夏普临界值。该检验假定收益独立且服从正态分布。

Parts XXIX–XXXIII examine signal identification, exposure uncertainty, path-dependent limits, liquidity and capital allocation. Run `python scripts/check_mandates.py` with NumPy and SciPy to verify the numerical examples in Sections 166–195 and the worked problems.

第 29 至 33 部分讨论信号识别、暴露误差、路径约束、流动性和资金分配。脚本 check_mandates.py 复核第 166 至 195 节与配套练习的数值。

## Build both PDFs

Run the following commands in this directory with a recent TeX Live distribution and GNU Make. The build was tested with TeX Live 2026, XeLaTeX and latexmk. The tree includes all charts and cover assets. Both targets use TeX Gyre, Source Sans Pro and Fandol fonts from TeX Live.

```sh
make all
# Individual targets
make en
make zh
```

The outputs are `main-en.pdf` and `main-zh.pdf`. On a smaller installation include xetex, latexmk, xecjk, fandol, tex-gyre, sourcesanspro, fontspec, geometry, amsmath, amsfonts, mathtools, booktabs, graphics, tools, enumitem, fancyhdr, titlesec, needspace, pgf, xcolor, hyperref and bookmark. Use `make clean` to clear auxiliary files.

## Source guide / 维护指南

- `main-en.tex` and `main-zh.tex` choose the language. `book.tex` defines typography, numbering and navigation.
- `cover.tex` typesets both covers over the shared vector illustration. The book body is editable TeX.
- `front.tex`, `parts.tex` and `back.tex` contain the introduction, chapter sequence, indexes, reproduction guide and references.
- `sections/01.tex` through `sections/195.tex` contain the mathematical development. `lab1.tex` through `lab33.tex` contain two solved problems per part.
- `decision-index.tex` and `decision-reading.tex` extend the formula index and further reading for Parts X–XVIII. Run `python scripts/check_decisions.py` for independent numeric checks of the new derivations.
- `figures/` contains vector charts. Figure 6 is a four-panel heatmap typeset directly in `sections/17.tex`. Figures 19 and 20 use TikZ in Section 45 and Practice IX. Figures 21–65 use shared mathematical labels and localized captions. Rebuild them with `python scripts/decisions.py`. A language-specific chart uses the suffix `-zh.pdf`.

在本目录执行 `make all` 编译两种语言。章节正文放在同一源文件，修改推导时应同时更新前后的两种文字、数值表和相关练习。图表用不同语言标注时，中文文件以 `-zh.pdf` 结尾。封面沿用原插图，中英文封面文字均在 `cover.tex` 中排版。

The worked ledger in `trade-guide.tex` connects the opening IC to realized cash. `math-guide.tex` supplies three linked primers on portfolio arithmetic, gradients and conditional averages.

## Numerical and layout checks

Python with NumPy and SciPy runs the synthetic examples. Matplotlib and TeX Live's `kpsewhich` are needed to redraw charts. The optional PDF audit uses PyMuPDF 1.24.14 or later.

```sh
make verify
make figures
make all
python3 scripts/audit.py
```

The audit compares inline math in bilingual blocks across the book, renders all pages, checks internal destinations, reference links, section order, figure captions and equation numbers, and refreshes `COVERAGE.md`. It uses locally compiled PDFs when present, otherwise the published PDFs. Review the charts and the example values before replacing the published files.

```sh
cp main-en.pdf ../../assets/factors/the-mathematics-of-factor-investing.pdf
cp main-zh.pdf ../../assets/factors/the-mathematics-of-factor-investing-zh.pdf
```

检查脚本会逐段比对中英文行内公式，允许语序不同。复制 PDF 并更新网页后，运行 python scripts/audit.py --site 核对发布文件、页数与每部分的起始页。发布前核对两种语言的物理页码。更新 `writing/index.html` 和 `writing/factor-investing.html` 中的页数、开篇对账、推导阅读指南、三十三部分链接、千只股票案例、决策图及估计误差例子的跳转位置。第 28、38 至 40 节的交互程序位于 `assets/factors/`。数值变化时还要复核网页表格和交互示例。
## Reading aids / 阅读辅助

Each part heading uses the difficulty and prerequisite in `routes.tex`. Its decision link opens the corresponding note in `decision-guide.tex`. The notes pair two sections per part and end with a formula table for Sections 105–195. The audit checks the destinations in both directions.

每部分页首给出难度、建议先读的小节和决策速查入口。调整章节顺序时，须同步检查前置阅读、速查中的配对链接及末页公式表。全书的相关、方差与协方差在公式中用正体运算符表示。更换收益单位时，同时核对协方差、成本与风险厌恶系数。
