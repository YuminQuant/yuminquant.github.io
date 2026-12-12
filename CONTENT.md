# 个人网站维护指南

网站使用静态 HTML、CSS 和 JavaScript。双击根目录的 `index.html` 即可本地预览。修改后刷新浏览器即可，无需安装依赖。

## 从网页找到源码

1. 正文中带虚线边框的 **+ TO ADD** 是待填区，所有访问者都能看到。它们只用于提示，不会保存输入。
2. 展开页脚的 **To add on this page**，点击要补的条目。复制地址中 `#` 后面的文字，例如 `add-current-appointment`。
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
| 首页 | `index.html` | 研究理念、英文简历，精选项目和最新文章手动更新 |
| 研究 | `research.html` | 实证研究、演讲、论文 |
| 经历 | `experience.html` | 任职日期、岗位、实习、研究贡献与工程改进 |
| 教育 | `education.html` | 课程、学位与日期、荣誉、三段学习经历的作品 |
| 项目 | `projects/index.html` | 新项目卡片、Notebook、交互演示 |
| YuminQuant | `projects/yuminquant.html` | 因子结果图、样本与分组、设计取舍、性能和复现步骤 |
| 定价引擎 | `projects/monte-carlo.html` | 收敛性、耗时分解 |
| 写作目录 | `writing/index.html` | 研究、数学、论文阅读、工程、观点和个人随笔 |
| 研究提纲 | `writing/signal-evaluation.html` | 摘要、数据、公式与代码、图表、局限、引用 |
| 工程短文 | `writing/worker-scaling.html` | 根据定价项目的计时数据写成。更新实验时同步修改文章、首页和项目页 |

## 简历

将公开版 PDF 放在 `assets/`。保留首页 `id="cv"`，把占位块替换为带版本日期的下载链接。例如文件名为 `Yumin-Wu-CV.pdf` 时可用以下结构。各页面导航中的 CV 都指向这个位置。

```html
<div id="cv">
  <h3>Curriculum vitae</h3>
  <a class="text-link" href="assets/Yumin-Wu-CV.pdf" download>Download CV (PDF)</a>
</div>
```

## 新增文章或项目

- 复制同目录下的文章或项目页，使用短英文文件名。修改 title、description、h1、当前导航、内部锚点和正文。子目录引用公共资源时保留 `../assets/`。
- 研究文章可复制 Beyond IC 提纲。公开草稿保留 Draft 和 noindex。正式发布时去掉这两个标记，添加实际发布日期和摘要，在写作目录中移入 Technical notes，并更新首页的 Recent writing。noindex 无法阻止访问，请只放公开材料。
- 项目案例可参考 YuminQuant 的系统架构或 Monte Carlo 的实验设计。记录问题、个人贡献、对照基准、配置、单位和复现入口。在项目目录添加链接。
- 公共样式和交互位于 `assets/site.css`、`assets/site.js`。导航与页脚直接写在各页，修改链接时需同步更新。上线前检查手机菜单、页脚清单、图片与站内链接。
