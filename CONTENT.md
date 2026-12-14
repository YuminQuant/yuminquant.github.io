# 个人网站维护指南

网站使用静态 HTML、CSS 和 JavaScript。双击根目录的 `index.html` 即可本地预览。修改后刷新浏览器即可，无需安装依赖。

新增内容时，先在下表找到相应页面，沿用同类条目的结构。尚未完成的材料保留在个人草稿中，公开页面只展示已有内容。

## 内容地图

| 页面 | 源文件 | 可补材料 |
| --- | --- | --- |
| 首页 | `index.html` | 中英文简历、个人背景和精选项目入口 |
| 经历 | `experience.html` | 现任岗位、过往经历与技术栈，正文和页面摘要均不披露现任公司名称 |
| 教育 | `education.html` | 学位、院校与项目排名、CQF 证书和课程概览 |
| 成就 | `achievements.html` | 竞赛、专业证书和 Baruch 课程。核对证书正文中的组别和时间，只将适合公开的图片放在 `assets/achievements/`。 |
| 项目 | `projects/index.html` | YuminQuant 和 Monte Carlo 定价项目的精选卡片，以及 `#courses` 下的 UW 课程项目。Education 页面也链接到课程项目 |
| UW 课程项目 | `projects/ml-alpha.html`、`multi-period-optimization.html`、`dynamic-allocation.html`、`pension-liability-matching.html`、`index-reconstitution.html`、`order-execution.html`、`intraday-momentum.html` | 图表、交互和样式在 `assets/courses/`。课程卡片标明个人或小组项目，新项目需同步检查筛选和详情页底部的下一项链接 |
| YuminQuant | `projects/yuminquant.html` | 平台架构、股票十分组、期货 IC 热力图、中证 1000 增强回测、成交与归因 |
| 定价引擎 | `projects/monte-carlo.html` | 收敛性、离散误差、障碍监控、方差缩减、并行性能和交互演示 |
| 量化随想 A Quant’s Musings | `writing/index.html` | 研究、数学、论文阅读、工程、观点和个人随笔 |
| 因子投资数学 | `writing/factor-investing.html` | 更新 `assets/factors/` 下的 PDF、封面、复算脚本和交互示例时，同步核对页码与分部链接。第 28 节用 `lookback.js`，第 38–40 节用 `blend.js`，第 36 节的表格在正文中 |
| 工程短文 | `writing/worker-scaling.html` | 根据定价项目的计时数据写成。更新实验时同步修改文章、首页和项目页 |

## UW 课程项目维护

- CFRM 521 的 `alpha.js` 采用小组报告表 9 和表 10，按 5 日和 20 日分别比较。年度指标沿用 Notebook 的日收益口径，区分个人贡献和团队结果。
- CFRM 590 的 `horizons.js` 使用两资产、20 天的合成场景，统一每日预测与费用。修改模型时同步更新卡片上的首日仓位。市场状态热力图从 HTML 表格读取报告图 15 的配对计数。
- CFRM 507 的 `allocation.js` 用 10,000 个市场情景求策略，再以 100,000 条新路径评估，随机种子分别为 42 和 202612。`pension.js` 用 11 个信用评分上限重新求解现金流匹配问题。
- CFRM 503 的 `transition.js` 采用 Notebook 中 65 只 REIT 的结果。预测跟踪误差按周计量，事后超额收益按周分组取日均值。
- CFRM 522 的 `execution.js` 使用 2023 年 1 月 4 日的实验记录，每 24 次决策汇总一次。原论文已撤回，展示的是课程实验。`intraday.js` 使用合成的价格路径。正文的绩效对照表只展示指数回测，底仓 ETF 版本需先校验复权和隔夜收益。
- 更新数值时同步核对静态正文、交互图和同名 SVG 封面。公开页使用汇总数据，课程原件、作业代码、个人联系方式和原始行情留在本地。

## Monte Carlo 实验维护

定价案例的样式在 `assets/mc-study.css`，浏览器定价器独立使用 `assets/mc-demo.css` 和 `assets/mc-demo.js`。初始示例是预计算结果，只有访客提交表单才重新模拟。更改默认参数或算法后需重新生成示例并验证重置功能。

实验代码、原始数据和复现步骤保存在 [C++ 仓库的 study 目录](https://github.com/YuminQuant/Advanced-CPP-and-Modern-Designs/tree/main/study)，下载包位于同一仓库的 `docs/study.zip`。网站仓库仅保留图表和交互演示。更新时先在服务器的独立副本运行 `repeat.sh`，保留旧数据。仅重绘图表时运行 `python3 figures.py`，将生成的 `cover.svg` 用于 `assets/monte-carlo-worker-scaling.svg`，其余放入 `assets/mc/`。先发布 C++ 仓库，再将网页的 CSV、说明、ZIP 链接固定到对应的实验提交，保留实际使用的引擎版本号。同步更新正文、表格、图表说明、工程短文和首页。

## 因子投资数学第二版

双语源文件位于 [tex/factor-investing](tex/factor-investing/README.md)。执行 `make all verify` 后，将两份 PDF 发布至 `assets/factors/`。英文沿用原文件名，中文加 `-zh`。用 `python3 scripts/audit.py` 核对编号、链接和图注。同步更新封面、文章列表、文章内页的页数和跳转页码。修改模型参数后还要核对两个交互演示。

## 简历

各页面导航中的 CV 都指向首页 `index.html#cv`。目前暂停提供下载，保留禁用按钮。中英文简历留在网站仓库之外。恢复前检查正文、链接和元数据，避免披露现任雇主及个人联系方式。

## 新增文章或项目

- 复制同目录下的文章或项目页，使用短英文文件名。修改 title、description、h1、当前导航、内部锚点和正文。子目录引用公共资源时保留 `../assets/`。
- 公开草稿保留 Draft 和 noindex。正式发布时去掉这两个标记，添加实际发布日期和摘要，在 Musings 目录中列为正式文章。noindex 无法阻止访问，请只放公开材料。
- 项目案例可参考 YuminQuant 的系统架构或 Monte Carlo 的实验设计。记录问题、个人贡献、对照基准、配置、单位和复现入口。在项目目录添加链接。
- 公共样式和交互位于 `assets/site.css`、`assets/site.js`。导航与页脚直接写在各页，修改链接时需同步更新。上线前检查手机菜单、页脚清单、图片与站内链接。
