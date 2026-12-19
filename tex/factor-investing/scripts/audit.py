"""Check the bilingual PDFs and refresh the page concordance."""
from pathlib import Path
import sys
import re
import fitz

root = Path(__file__).resolve().parents[1]
assets = root.parents[1] / "assets" / "factors"
stem = "the-mathematics-of-factor-investing"
args = [s for s in sys.argv[1:] if s != "--site"]
original = fitz.open(args[0]) if args else None
def load(lang):
    compiled = root / f"main-{lang}.pdf"
    return fitz.open(compiled if compiled.exists() else assets / (stem + ("" if lang=="en" else "-zh") + ".pdf"))
en, zh = load("en"), load("zh")
def sections(d):
    return [(title, page) for level, title, page in d.get_toc()
            if level == 2 and re.match(r"^\d+ ",title)]
def urls(d):
    return {link["uri"] for p in d for link in p.get_links() if "uri" in link}
def captions(d):
    return [(int(m.group(1)), p.number+1) for p in d for b in p.get_text("blocks")
            if (m:=re.match(r"^(?:Figure|图)\s?(\d+)\.", b[4]))]
def equations(d):
    found=[]
    for p in d:
        for x,y,_,_,txt,*_ in p.get_text("words"):
            if x>460 and re.fullmatch(r"\(\d+\.\d+\)",txt):
                found.append(txt)
    return found

# Compare the two arguments of each bilingual block, including multiline
# paragraphs, headings and table cells. Word order may change. Multiplicity
# matters, so keep repeated expressions and ignore literal escaped braces.
def bilingual_pairs(src):
    raw = src.read_text(encoding="utf-8")
    for match in re.finditer(r"\\bi\{", raw):
        start = match.end()
        location = (src, raw.count("\n", 0, match.start()) + 1)
        pieces = []
        for arg in range(2):
            depth = 1
            for j in range(start, len(raw)):
                ch = raw[j]
                if ch in "{}" and raw[j-1] != "\\":
                    depth += 1 if ch == "{" else -1
                    if depth == 0:
                        break
            assert depth == 0, location
            pieces.append(raw[start:j])
            if arg == 0:
                opening = re.match(r"\s*\{", raw[j+1:])
                assert opening, location
                start = j + 1 + opening.end()
        yield location, pieces


def inline_math(prose):
    return sorted(re.findall(r"\$[^$]+\$|\\\(.*?\\\)", prose, re.S))


pair_count = 0
for src in [*root.glob("*.tex"), *(root/"sections").glob("*.tex")]:
    for location, (left, right) in bilingual_pairs(src):
        assert inline_math(left) == inline_math(right), location
        pair_count += 1
print(pair_count, "bilingual blocks checked for matching inline math")
if original:
    assert len(original)==78 and len(urls(original))==19
    assert len(sections(original))==40
for lang,d in (("en",en),("zh",zh)):
    assert [int(t.split()[0]) for t,p in sections(d)] == list(range(1,196))
    assert [n for n,p in captions(d)]==list(range(1,66))
    assert len([t for _,t,_ in d.get_toc() if t.startswith(("Practice","练习"))])==33
    # Verify each part opens its own group of five decision notes.
    starts = [p for lvl, title, p in d.get_toc() if lvl == 1 and re.match(r"^[XVI]+ ", title)]
    guide = d.get_toc()[-8][2]
    assert len(starts) == 33
    for j, page in enumerate(starts):
        links = d[page-1].get_links()
        assert any(link.get("page") == guide-1+j//5 for link in links), (lang, j+1)
    destinations = {p-1 for _, p in sections(d)}
    for offset, count in enumerate([10]*6 + [6, 16]):
        links = d[guide-1+offset].get_links()
        assert len(links) == count and all(link.get("page") in destinations for link in links)
    assert len(urls(d))>=32
    if original:
        assert not (urls(original)-urls(d))
    dests = d.resolve_names()
    links = [link for page in d for link in page.get_links() if link.get("nameddest")]
    assert len(links)>=190
    for link in links:
        assert link["nameddest"] in dests and 0<=link["page"]<len(d)
    for page in d:
        t=page.get_text()
        assert len(t)>60 and "??" not in t and "\ufffd" not in t, page.number+1
        # Exercise every page's drawing commands, including embedded plots.
        page.get_pixmap(matrix=fitz.Matrix(.5,.5))
    print(lang, len(d),"pages,",len(links),"internal links,",len(urls(d)),"sources")
assert urls(en)==urls(zh)
expected=[]
for i in range(1,196):
    source=(root / "sections" / f"{i:02}.tex").read_text(encoding="utf-8")
    for j in range(1,source.count(r"\begin{equation}")+1):
        expected.append(f"({i}.{j})")
for d in (en,zh):
    numbers=equations(d)
    assert numbers==expected, (len(numbers),set(expected)-set(numbers),set(numbers)-set(expected))
print(len(expected),"numbered displays in both languages")

# A chapter may share a page with two sections. Verify chapter links by
# chapter bookmark rather than the last section formerly on the same page.
if "--site" in sys.argv:
    site = assets.parents[1] / "writing"
    article = (site / "factor-investing.html").read_text(encoding="utf-8")
    index = (site / "index.html").read_text(encoding="utf-8")
    # Keep public-facing titles free of release labels.
    label = re.compile(r"\bedition\b|第\s*[一二三四五六七八九十\d]+\s*版", re.I)
    for content in (index, article, *(doc[i].get_text() for doc in (en, zh) for i in range(3))):
        assert not label.search(content), "Remove the release label from the book introduction."
    contents = article.split('<ol class="reading-list">')[1].split('</ol>')[0]
    for lang, doc in (("en", en), ("zh", zh)):
        name = stem + ("-zh" if lang == "zh" else "") + ".pdf"
        assert Path(doc.name).read_bytes() == (assets / name).read_bytes(), name
        page_count = str(len(doc)) + (" 页" if lang == "zh" else " pages")
        assert page_count in article and page_count in index, page_count
        pattern = re.escape(name) + r"#page=(\d+)"
        links = list(map(int, re.findall(pattern, article)))
        assert links and all(1 <= number <= len(doc) for number in links)
        starts = [p for level, t, p in doc.get_toc()
                  if level == 1 and re.match(r"^[XVI]+ ", t)]
        assert len(starts) == 33 and list(map(int, re.findall(pattern, contents))) == starts
        print(lang, len(links), "page links checked, including all chapter destinations")

lines=["# Bilingual concordance / 中英文对照","",
       "Physical PDF pages, including the cover. The links open each section’s shared English and Chinese source.",
       "页码从封面起算。点击标题查看中英文共同源文件。","",
       "| Section | 节 | English | 中文 |","|---|---|---:|---:|"]
for i,((a,q),(b,r)) in enumerate(zip(*map(sections,(en,zh))),1):
    lines.append(f"| [{a}](sections/{i:02}.tex) | {b} | {q} | {r} |")
lines+=["","## Figures / 图表","","| Figure | English | 中文 |","|---|---:|---:|"]
for (i,p),(j,q) in zip(captions(en),captions(zh)):
    lines.append(f"|{i}|{p}|{q}|")
lines+=["","## Front and back matter / 前后附录","",
        "- Overview and reading guide / 导读与阅读指南 (2–3)",
        f"- Decision guide and formula table / 决策速查与公式表 (EN {en.get_toc()[-8][2]}–{en.get_toc()[-7][2]-1}, 中文 {zh.get_toc()[-8][2]}–{zh.get_toc()[-7][2]-1})",
        "- A trade in numbers / 从信号到对账 (4)",
        f"- Contents / 目录 (EN 5–{sections(en)[0][1]-1}, 中文 5–{sections(zh)[0][1]-1})",
        f"- Mathematical reading guide / 推导阅读指南 (EN {en.get_toc()[-7][2]}–{en.get_toc()[-5][2]}, 中文 {zh.get_toc()[-7][2]}–{zh.get_toc()[-5][2]})"]
for index,((_,a,p),(_,b,q)) in enumerate(zip(en.get_toc()[-4:],zh.get_toc()[-4:])):
    if index==1:
        lines.append(f"- Decision formulas / 投资决策公式 (EN {p-1}, 中文 {q-1})")
    lines.append(f"- {a} (EN {p}) / {b} (中文 {q})")
lines.append(f"- Decisions, trading and tail risk / 决策、交易与尾部风险 (EN {len(en)-3}, 中文 {len(zh)-3})")
lines.append(f"- Reading the evidence for a factor / 如何查证因子研究的结论 (EN {len(en)-2}, 中文 {len(zh)-2})")
lines.append(f"- Selection and monitoring / 筛选与监测 (EN {len(en)-1}, 中文 {len(zh)-1})")
lines.append(f"- From signal measurement to capital allocation / 从信号测量到资金配置 (EN {len(en)}, 中文 {len(zh)})")
(root/"COVERAGE.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
