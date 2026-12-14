# The Mathematics of Factor Investing · 因子投资的数学原理

Yumin Wu · Second edition · December 2026

[English PDF](../../assets/factors/the-mathematics-of-factor-investing.pdf) · [中文版 PDF](../../assets/factors/the-mathematics-of-factor-investing-zh.pdf) · [Chapter and figure pages / 章节与图表页码](COVERAGE.md)

The two editions use one source for each section. Each numbered display is written once. Chapter introductions, worked exercises, headings, tables and captions choose a language with `\bi{English}{中文}`. The notes use synthetic data throughout.

## Build both editions

Run the following commands in this directory with a recent TeX Live distribution and GNU Make. The build was tested with TeX Live 2026, XeLaTeX and latexmk. The tree includes all charts and cover assets. Both targets use TeX Gyre and Fandol fonts from TeX Live.

```sh
make all
# Individual targets
make en
make zh
```

The outputs are `main-en.pdf` and `main-zh.pdf`. On a smaller installation include xetex, latexmk, xecjk, fandol, tex-gyre, fontspec, geometry, amsmath, amsfonts, mathtools, booktabs, graphics, tools, enumitem, fancyhdr, titlesec, needspace, pgf, xcolor, hyperref and bookmark. Use `make clean` to clear auxiliary files.

## Source guide / 维护指南

- `main-en.tex` and `main-zh.tex` choose the language. `book.tex` defines typography, numbering and navigation.
- `cover.tex` embeds the original English cover as one vector page. The Chinese cover typesets translated text over the same illustration. The book body is editable TeX.
- `front.tex`, `parts.tex` and `back.tex` contain the introduction, chapter sequence, indexes, reproduction guide and references.
- `sections/01.tex` through `sections/40.tex` contain the mathematical development. `lab1.tex` through `lab8.tex` contain two solved problems per part.
- `figures/` contains vector charts. Figure 6 is a four-panel heatmap typeset directly in `sections/17.tex`. A language-specific chart uses the suffix `-zh.pdf`.

在本目录执行 `make all` 编译两种语言。章节正文放在同一源文件，修改推导时应同时更新前后的两种文字、数值表和相关练习。图表用不同语言标注时，中文文件以 `-zh.pdf` 结尾。封面沿用原插图，英文封面按原页嵌入，中文文字在 `cover.tex` 中排版。

## Numerical and layout checks

Python with NumPy runs the synthetic examples. Matplotlib and TeX Live's `kpsewhich` are needed to redraw charts. The optional PDF audit uses PyMuPDF 1.24.14 or later.

```sh
make verify
make figures
make all
python3 scripts/audit.py
```

The audit renders all pages, checks internal destinations, reference links, section order, figure captions and equation numbers, and refreshes `COVERAGE.md`. It uses locally compiled PDFs when present, otherwise the published PDFs. Review the charts and the example values before replacing the published files.

```sh
cp main-en.pdf ../../assets/factors/the-mathematics-of-factor-investing.pdf
cp main-zh.pdf ../../assets/factors/the-mathematics-of-factor-investing-zh.pdf
```

发布前核对两种语言的物理页码。更新 `writing/index.html` 和 `writing/factor-investing.html` 中的页数、八部分链接、千只股票案例、决策图及估计误差例子的跳转位置。第 28、38 至 40 节的交互程序位于 `assets/factors/`。数值变化时还要复核网页表格和交互示例。
