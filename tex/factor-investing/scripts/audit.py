"""Check the bilingual PDFs and refresh the page concordance."""
from pathlib import Path
import sys
import re
import fitz

root = Path(__file__).resolve().parents[1]
assets = root.parents[1] / "assets" / "factors"
stem = "the-mathematics-of-factor-investing"
original = fitz.open(sys.argv[1]) if len(sys.argv)>1 else None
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

# Check inline math on either side of each bilingual prose pair, allowing
# different grammatical order. Tables share cells outside the two branches.
for src in [*(root/"sections"/f"{n}.tex" for n in range(51,105)),
            *(root/f"lab{n}.tex" for n in range(10,19))]:
    for line_no,line in enumerate(src.read_text(encoding="utf-8").splitlines(),1):
        if not line.startswith((r"\bi{", r"\plotfig{")) or r"}&" in line:
            continue
        pair = line.split(r"\bi{",1)[1].rsplit("}", 1)[0]
        depth = 1
        for k,ch in enumerate(pair):
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
            if depth == 0:
                break
        assert pair[k:k+2] == "}{", (src,line_no)
        get_math = lambda s: sorted(re.findall(r"\$[^$]+\$", s))
        assert get_math(pair[:k]) == get_math(pair[k+2:]), (src, line_no)
if original:
    assert len(original)==78 and len(urls(original))==19
    assert len(sections(original))==40
for lang,d in (("en",en),("zh",zh)):
    assert [int(t.split()[0]) for t,p in sections(d)] == list(range(1,105))
    assert [n for n,p in captions(d)]==list(range(1,39))
    assert len([t for _,t,_ in d.get_toc() if t.startswith(("Practice","练习"))])==18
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
for i in range(1,105):
    source=(root / "sections" / f"{i:02}.tex").read_text(encoding="utf-8")
    for j in range(1,source.count(r"\begin{equation}")+1):
        expected.append(f"({i}.{j})")
for d in (en,zh):
    numbers=equations(d)
    assert numbers==expected, (len(numbers),set(expected)-set(numbers),set(numbers)-set(expected))
print(len(expected),"numbered displays in both editions")
lines=["# Edition concordance / 版本对照","",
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
        f"- Contents / 目录 (EN 4–{sections(en)[0][1]-1}, 中文 4–{sections(zh)[0][1]-1})"]
for index,((_,a,p),(_,b,q)) in enumerate(zip(en.get_toc()[-4:],zh.get_toc()[-4:])):
    if index==1:
        lines.append(f"- Decision formulas / 投资决策公式 (EN {p-1}, 中文 {q-1})")
    lines.append(f"- {a} (EN {p}) / {b} (中文 {q})")
lines.append(f"- Decisions, trading and tail risk / 决策、交易与尾部风险 (EN {len(en)}, 中文 {len(zh)})")
(root/"COVERAGE.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
