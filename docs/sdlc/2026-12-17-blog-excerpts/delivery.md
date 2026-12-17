# 交付记录：博客列表页只显示摘要，不再铺开全文

- 日期：2026-12-17
- 级别：L1
- 状态：已实施并自测通过；本地提交，未 push。

## 结果

博客列表页（以及复用同一份摘要的归档、分类页）现在每篇文章是一张摘要卡片：日期/分类/标题、开头的导语（有的话）和「继续阅读」链接。点标题或「继续阅读」进入完整文章；详情页正文没有删减。

改动：

- `mkdocs.yml` 的 `blog` 插件加了 `post_excerpt: required`。`post_excerpt` 是控制摘要是否必填的配置项，`required` 表示已发布文章缺少 `<!-- more -->` 分隔标记时在构建阶段直接报错。默认分隔符本来就是 `<!-- more -->`，不需要另设。
- 8 篇 Markdown（7 篇已发布 + 1 篇未提交草稿）各插入一个 `<!-- more -->`，上下空行，只加注释，不改正文文字。
- `README.md`「怎么写新文章」新增第 4 步，附图例和注意事项：上下空行、精确写法、后面必须还有正文、漏写时构建报错（草稿只在本地 serve 时纳入检查）。
- 新增两份可复跑校验脚本：`verify_excerpts.py`、`verify_mathjax_jsdom.js`。

标记位置：

| 文章 | 标记之后不再出现在列表里的正文 |
|---|---|
| 你好，世界 | 「文章放在哪里」起 |
| 写作语法指南 | 「文字格式」起 |
| 深度学习理论笔记 | 「定理 9.3.1」起 |
| ESL第五章基展开和正则化 | 编号列表起（整段引言仍在摘要） |
| MLP的张量表示及梯度推导 | Python 代码块起；摘要保留「代码部分」与「这是多层感知机（MLP）的一段示例代码」 |
| 卷积模块的张量表示及梯度推导 | 只留标题（「一维卷积」起不显示） |
| 注意力模块的张量表示及梯度推导 | 只留标题（「自注意力」起不显示） |
| 数仓建模笔记（草稿） | 开头提示仍在；后续正文不显示 |

ESL 的整段原第 13–15 行是同一个 Markdown 段落，标记放在整段之后，没有劈开段落或改变详情页排版。

## 自测证据

### 严格构建

沿用上一轮相同的沙箱绕行（Material 博客插件 `mkdtemp()` 写法在 DSH 沙箱下没有目录写权限）：预建 `.tmp-mkdocs\blogplugin`，把插件 `mkdtemp` 指向它，走 MkDocs 的 `build --strict` 入口。退出码 0：

```text
INFO    -  Cleaning site directory
INFO    -  Building documentation to directory: C:\Program Files\programme\Blog\site
INFO    -  Documentation built in 0.94 seconds
```

MkDocs 的 `WARNING -` / `ERROR -` 诊断 0 条。Material 自带的 MkDocs 2.0 公告不是构建诊断。

### 摘要卡片与详情页（`verify_excerpts.py`）

运行 `.venv\Scripts\python.exe docs\sdlc\2026-12-17-blog-excerpts\verify_excerpts.py`，退出码 0：

```text
MARKER 每篇 1 个（8/8）
PAGE blog/index.html cards 7 bytes 22399
PAGE blog/archive/2025/index.html cards 5 bytes 19421
PAGE blog/archive/2026/index.html cards 2 bytes 15271
PAGE blog/category/公告/index.html cards 1 bytes 14091
PAGE blog/category/教程/index.html cards 1 bytes 14064
… 7 个详情页逐篇确认后文仍在
PASS: excerpt cards, continue links, archives/categories and full detail pages verified.
```

脚本对每个列表页的每张卡片断言：恰有一个 `nav.md-post__action a`，文字为「继续阅读」，href 与标题链接一致并指向存在的详情页；摘要保留该有的导语，且对应文章的后文标题（如「文章放在哪里」「文字格式」「定理 9.3.1」「约束方法」「神经网络的结构」「一维卷积」「自注意力」「前向过程」）没有漏进卡片。7 个详情页仍能搜到这些后文，且不出现摘要卡才有的 action 链接。

页面大小变化（同一套构建，摘要前 → 后）：`blog/index.html` 131,737 → 22,399 字节；`archive/2025` 118,902 → 19,421；`archive/2026` 25,456 → 15,271；`category/公告` 17,217 → 14,091；`category/教程` 21,270 → 14,064。体积只是辅助观察，是否通过以上面的逐卡断言为准。

### 本地 MathJax 仍正常（`verify_mathjax_jsdom.js`）

运行 `node docs\sdlc\2026-12-17-blog-excerpts\verify_mathjax_jsdom.js`，退出码 0。脚本从当前 `site/` 现场统计（不再硬编码上一轮的 13 页 / 1209 个节点），jsdom 断网加载每一张含 `.arithmatex` 的页面，依次执行 `docs/javascripts/mathjax.js` 与本地 `tex-svg-full.js`：

```text
SUMMARY {"pages":10,"totalBefore":408,"totalContainers":408,"totalBad":0,"totalRequests":0,"totalErrors":0,...}
```

10 页、408 个 `.arithmatex` 渲染成 408 个带 `jax="SVG"` 的 `mjx-container`；每页 before==containers，原始定界符 0、外部请求 0、console/jsdom 错误 0。页面数从上一轮的 13 降到 10、节点数从 1209 降到 408，是因为摘要截断让列表/归档/分类里的重复全文公式不再出现；纯详情页的公式数没有少（例如注意力页 170 个）。

## 边界与取舍

- 没有操作浏览器；验证基于构建产物、Python 解析和 jsdom，不包含截图或像素级外观检查。
- `post_excerpt: required` 只检查参与构建的文章：普通 `build` 排除 `draft: true`，所以草稿不会让 build 报错；本地 `serve` 会纳入草稿并检查，草稿也补了标记。它只检查是否出现分隔符这个字符串，不验证标记块的位置是否优雅，README 里已约定上下空行并保证后文非空。
- 3 篇没有导语的张量文章采用「仅标题」或「现有开头一句」作摘要，没有新写摘要文案；卷积、注意力只剩标题是预期效果。
- 未修改主题 CSS（Material 默认给摘要卡片 3.2rem 的底部间距），未改导航、URL、front matter、公式写法。
- 草稿 `docs/blog/posts/2026-09-11-数仓建模笔记.md` 按要求不纳入提交；`.preview-sidebar/` 临时文件也不提交。

## 评审

首轮内容评审 ACCEPT、可读性评审 REVISE；修订后复审 ACCEPT；链尾终检 ACCEPT。主要修订：ESL 标记放到整段导语之后；说明 `required` 对已发布文章/草稿在不同构建命令下的范围；补全可执行命令、逐卡正反断言和动态统计的 jsdom 脚本。
