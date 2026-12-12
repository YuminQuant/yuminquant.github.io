# 个人网站维护指南

网站使用静态 HTML、CSS 和 JavaScript。双击根目录的 `index.html` 即可本地预览。修改后刷新浏览器即可，无需安装依赖。

## 从网页找到源码

1. 正文中带虚线边框的 **+ TO ADD** 是待填区，所有访问者都能看到。它们只用于提示，不会保存输入。
2. 展开页脚的 **To add on this page**，点击要补的条目。复制地址中 `#` 后面的文字，例如 `add-uw-cfrm`。
3. 在相应 HTML 文件里搜索这个 ID。保留 ID，替换内容，删去带 `placeholder-label` 的提示段落，并从外层移除 `content-placeholder` 类。页脚清单会自动更新。新内容要保留合适的标题层级。
4. 新增待填区时使用页内唯一的 ID，包含一个 h2 或 h3 标题。例子如下。

```html
<article id="add-award" class="content-placeholder">
  <p class="placeholder-label">To add</p>
  <h3>Award</h3>
  <p>Name, issuer, date and public announcement.</p>
</article>
```

## 内容地图

| 页面 | 源文件 | 可补材料 |
| --- | --- | --- |
| 首页 | `index.html` | 中英文简历、当前工作、精选项目和最新文章 |
| 研究 | `research.html` | 实证研究、演讲、论文 |
| 经历 | `experience.html` | 现任岗位、过往经历与技术栈，正文和页面摘要均不披露现任公司名称 |
| 教育 | `education.html` | 课程、学位与日期、CQF 论文，待补 UW 和 SUIBE 作品 |
| 项目 | `projects/index.html` | 开源项目、CQF 对冲研究、交互定价器和待补项目 |
| YuminQuant | `projects/yuminquant.html` | 因子结果图、样本与分组、设计取舍、性能和复现步骤 |
| 定价引擎 | `projects/monte-carlo.html` | 收敛性、离散误差、障碍监控、方差缩减、并行性能和交互演示 |
| 量化随想 A Quant’s Musings | `writing/index.html` | 研究、数学、论文阅读、工程、观点和个人随笔 |
| 因子投资数学 | `writing/factor-investing.html` | 更新 `assets/factors/` 下的 PDF、封面、复算脚本和第 28 节交互示例时，同步核对页码与分部链接 |
| 研究提纲 | `writing/signal-evaluation.html` | 摘要、数据、公式与代码、图表、局限、引用 |
| 工程短文 | `writing/worker-scaling.html` | 根据定价项目的计时数据写成。更新实验时同步修改文章、首页和项目页 |

## Monte Carlo 实验维护

定价案例的样式在 `assets/mc-study.css`，浏览器定价器独立使用 `assets/mc-demo.css` 和 `assets/mc-demo.js`。初始示例是预计算结果，只有访客提交表单才重新模拟。更改默认参数或算法后需重新生成示例并验证重置功能。

实验代码、原始数据和复现步骤保存在 [C++ 仓库的 study 目录](https://github.com/YuminQuant/Advanced-CPP-and-Modern-Designs/tree/main/study)，下载包位于同一仓库的 `docs/study.zip`。网站仓库仅保留图表和交互演示。更新时先在服务器的独立副本运行 `repeat.sh`，保留旧数据。仅重绘图表时运行 `python3 figures.py`，将生成的 `cover.svg` 用于 `assets/monte-carlo-worker-scaling.svg`，其余放入 `assets/mc/`。先发布 C++ 仓库，再将网页的 CSV、说明、ZIP 链接固定到对应的实验提交，保留实际使用的引擎版本号。同步更新正文、表格、图表说明、工程短文和首页。

## 简历

各页面导航中的 CV 都指向首页 `index.html#cv`。替换 `assets/Yumin-Wu-CV-EN.pdf` 和 `assets/Yumin-Wu-CV-ZH.pdf` 后，同步修改首页的 `time` 日期。两份公开版均使用 `yuminquant.github.io` 代替手机号。更新后检查 PDF 文本和链接，避免把含手机号的原稿提交到公开仓库。

## 新增文章或项目

- 复制同目录下的文章或项目页，使用短英文文件名。修改 title、description、h1、当前导航、内部锚点和正文。子目录引用公共资源时保留 `../assets/`。
- 研究文章可复制 Beyond IC 提纲。公开草稿保留 Draft 和 noindex。正式发布时去掉这两个标记，添加实际发布日期和摘要，在 Musings 目录中列为正式文章，并更新首页的 Recent musings。noindex 无法阻止访问，请只放公开材料。
- 项目案例可参考 YuminQuant 的系统架构或 Monte Carlo 的实验设计。记录问题、个人贡献、对照基准、配置、单位和复现入口。在项目目录添加链接。
- 公共样式和交互位于 `assets/site.css`、`assets/site.js`。导航与页脚直接写在各页，修改链接时需同步更新。上线前检查手机菜单、页脚清单、图片与站内链接。
