# 实施计划：博客列表页改用 `<!-- more -->` 摘要

评审记录：首轮内容评审 ACCEPT、可读性评审 REVISE；修订后复审 ACCEPT；链尾终检 ACCEPT。主要修订：ESL 标记放在整段导语之后；`required` 的草稿/构建范围说明；补全构建和 jsdom 的可执行命令与动态统计；逐卡正反断言覆盖归档和分类页。

## 原因与做法

Material 博客插件用 `post_excerpt_separator`（默认 `<!-- more -->`）切分文章：标记之前的内容渲染成列表里的摘要，之后的内容只出现在文章详情页；只有后半段存在时，模板才显示「继续阅读」链接。现在文章里没有标记，插件就把整篇正文当摘要。

做法：给每篇文章在导语后插一行 `<!-- more -->`（HTML 注释，阅读时不显示）；没有导语的文章直接把标记放在一级标题后，让卡片只显示标题。再把博客插件的 `post_excerpt`（控制摘要是否必填的配置项）设为 `required`（没有分隔标记就中止构建）。这个检查只针对已发布文章：普通 `build` 在加载阶段就排除了 `draft: true` 的文章，所以草稿漏标记不会让 build 报错；本地 `serve` 会纳入草稿并检查，所以草稿也要补标记。最后在 README 的写作步骤里说明这个约定。

## 改动对象

| 位置 | 改动 |
|---|---|
| `mkdocs.yml` | `blog` 插件增加 `post_excerpt: required` 的配置与注释 |
| 7 篇已发布文章（`docs/blog/posts/` 下） | 各插入一个 `<!-- more -->`；位置见下表 |
| `docs/blog/posts/2026-09-11-数仓建模笔记.md`（草稿，不提交） | 在开头引用块后插入 `<!-- more -->`，避免本地 serve 或以后发布时出问题 |
| `README.md` | 在「怎么写新文章」中说明摘要标记：上下空行、精确写法、后面要还有正文 |
| `docs/sdlc/2026-12-17-blog-excerpts/verify_mathjax_jsdom.js` | 新增：本轮可复跑的断网公式校验脚本（从当前构建现场统计数量，不硬编码旧数字） |
| `docs/sdlc/2026-12-17-blog-excerpts/verify_excerpts.py` | 新增：本轮可复跑的摘要/卡片校验脚本 |
| `docs/sdlc/2026-12-17-blog-excerpts/` | intent、plan、delivery |

### 标记位置

| 文章 | 插在哪个锚点后 | 卡片应显示 |
|---|---|---|
| `hello-world` | 「这是本博客的第一篇示例文章…」一段后 | 标题 + 该导语 |
| `markdown-guide` | 「这篇文章演示本站支持的主要写作语法…」一句后 | 标题 + 该导语 |
| `2025-06-12-深度学习理论笔记` | 「梯度下降对于线性可分数据…」一句后 | 标题 + 该导语 |
| `2025-06-13-esl第五章基展开和正则化` | `# 引言` 的整段导语（原第 13–15 行）后、编号列表前 | 标题 + `引言` 标题 + 整段导语（含行内公式） |
| `2025-11-17-mlp的张量表示及梯度推导` | 「这是多层感知机（MLP）的一段示例代码」后 | 标题 + 「代码部分」小标题 + 该句 |
| `2025-11-17-卷积模块的张量表示及梯度推导` | 一级标题后、`## 一维卷积` 前 | 仅标题 |
| `2025-11-16-注意力模块的张量表示及梯度推导` | 一级标题后、`# 自注意力` 前 | 仅标题 |
| `2026-09-11-数仓建模笔记`（草稿） | 开头引用块后、`## 层级` 前 | （草稿；本地 serve 时显示该提示） |

ESL 的原文第 13–15 行是同一个 Markdown 段落，标记只放在整段结束后（第 15 行后、列表前），不能插在第 14 行后把段落劈开；这样文章详情页的段落结构不变。

## 步骤

- [x] 1. 给上表 8 个文件插入 `<!-- more -->` 标记，独占一行且上下留空行。只加注释，不改正文一个字；ESL 的标记在该段结束后。已做：8 个文件各 1 个标记，草稿未入提交。
- [x] 2. 在 `mkdocs.yml` 的 `blog` 插件下加 `post_excerpt: required`（缩进 6 个空格、与 `post_readtime` 同级），并注释说明 `<!-- more -->` 的约定。已做。
- [x] 3. 更新 `README.md`「怎么写新文章」：在 front matter 说明后新增一步，给出完整例子并写明：标记要上下空行、精确写成 `<!-- more -->`、后面必须还有正文；列表只显示它之前的内容并出现「继续阅读」链接；已发布文章漏写会让构建报错（草稿只在本地 serve 时被纳入检查）。已做。
- [x] 4. 严格构建。先说明环境：本会话里 Material 博客插件用 `mkdtemp()`（向系统申请临时目录）会碰到沙箱写权限问题，所以用下面的固定绕行（和上一轮 MathJax 修复相同）：预建 `.tmp-mkdocs\blogplugin`，把插件的 `mkdtemp` 指到那里，再用原来的 `mkdocs build --strict` 入口。命令：
  ```powershell
  $tmp = Join-Path (Get-Location) '.tmp-mkdocs\blogplugin'
  New-Item -ItemType Directory -Force $tmp | Out-Null
  $env:BLOG_TMP = $tmp
  $env:PYTHONIOENCODING = 'utf-8'
  .venv\Scripts\python.exe -c "import os,sys; from material.plugins.blog import plugin as bp; bp.mkdtemp=lambda: os.environ['BLOG_TMP']; sys.argv=['mkdocs','build','--strict','-d',sys.argv[1]]; from mkdocs.__main__ import cli; cli()" (Join-Path (Get-Location) 'site')
  ```
  检查退出码 0，MkDocs 日志没有 `WARNING -` / `ERROR -` 诊断（Material 自带的 MkDocs 2.0 公告不算）。已执行：exit 0，三行 INFO。
- [x] 5. 核对产物。`site/blog/index.html` 中 `article.md-post--excerpt` 仍为 7；每张卡片恰有一个 `nav.md-post__action a`，链接文字是「继续阅读」，href 指向对应文章详情页。逐卡断言：
  - `hello-world` 卡有「这是本博客的第一篇示例文章」，没有「文章放在哪里」。
  - `markdown-guide` 卡有「这篇文章演示本站支持的主要写作语法」，没有「文字格式」。
  - `深度学习理论笔记` 卡有「梯度下降对于线性可分数据」，没有「定理 9.3.1」。
  - `ESL第五章基展开和正则化` 卡有「超越线性模型」和「各式各样的基滥用」，没有「约束方法」「分段多项式与样条」。
  - MLP 卡有「代码部分」和「这是多层感知机（MLP）的一段示例代码」，没有「神经网络的结构」。
  - `卷积模块` 卡不应有「一维卷积」「现在定义参与运算的张量」等后文；`注意力模块` 卡不应有「自注意力」「前向过程」等后文。
  - 七篇详情页仍包含这些后文（例如 hello-world 页仍有「公式演示」，MLP 页仍有「神经网络的结构」，注意力页仍有「前向过程」）。列表卡里不再出现这些后文。
  - 归档、分类汇总页（`site/blog/archive/2025/index.html`、`site/blog/archive/2026/index.html`、`site/blog/category/公告/index.html`、`site/blog/category/教程/index.html`）也逐卡用同一套断言：卡片有「继续阅读」链接、没有对应文章的后文。不能只数 `md-post--excerpt` 类名或看页面体积（那些在全文当摘要时也存在）。已执行并通过：`verify_excerpts.py` 的 4 页为归档 5/2 张、分类 1/1 张，详情页全文都还在。
- [x] 6. 既然本轮改了文章和 `mkdocs.yml`，再跑一次上一轮的断网公式校验，确认本地 MathJax 仍正常。旧脚本在未跟踪的 `.preview-sidebar/verify_mathjax_jsdom.js`，硬编码了上一轮的 13 页 / 1209 个节点，不能照抄旧数字。本轮把可复跑版本存到 `docs/sdlc/2026-12-17-blog-excerpts/verify_mathjax_jsdom.js`：从当前 `site/` 现场统计含 `.arithmatex` 的页面和节点数，对每页用 jsdom（断网加载网页的测试工具）依次载入配置与本地 bundle，断言 `.arithmatex`（Material 给公式的包裹元素）与 `mjx-container`（MathJax 排版后的公式元素）数量相等、每个节点内恰有一个 SVG 容器、原始定界符 0、外部请求 0、脚本错误 0。运行：`node docs\sdlc\2026-12-17-blog-excerpts\verify_mathjax_jsdom.js`。摘要改动会让列表/归档/分类里的重复公式减少，所以页数、节点数按本轮实际输出记录，不要求它等于上一轮的 1209。已执行：10 页、408 个 `.arithmatex` 全部通过；脚本还有 `pages > 0` 与 `totalBefore > 0` 的防空通过断言。
- [x] 7. 写 `delivery.md`，记录改动清单、构建和验证输出、标记位置与取舍；向 `C:\Users\Lenovo\.sdlc\log.md` 追加一行。只暂存白名单：`mkdocs.yml`、`README.md`、7 篇已发布文章、`docs/sdlc/2026-12-17-blog-excerpts/`（含两个 `.js`/`.py` 校验脚本）；不暂存草稿 `docs/blog/posts/2026-09-11-数仓建模笔记.md` 和 `.preview-sidebar/`。提交但不 push。已做。

## 验证方式

- `mkdocs build --strict`（步骤 4 的绕行）退出码 0；无 `WARNING -` / `ERROR -` 诊断。
- `verify_excerpts.py` 通过（运行：`.venv\Scripts\python.exe docs\sdlc\2026-12-17-blog-excerpts\verify_excerpts.py`，退出码 0）：首页 blogs 7 张卡、每卡一个「继续阅读」链接且 href 指向对应文章；逐卡正反断言通过；4 个归档/分类汇总页（2 个归档、2 个分类）同样通过；7 篇详情页保留完整后文。
- `verify_mathjax_jsdom.js` 通过（运行：`node docs\sdlc\2026-12-17-blog-excerpts\verify_mathjax_jsdom.js`，退出码 0）：页面数、`.arithmatex` 数、`mjx-container` 数由脚本现场统计并打印，要求 `pages > 0`、`totalBefore > 0`，逐页数量相等，无原始定界符、`jax="SVG"`、0 外部请求、0 错误；实际为 10 页、408 个节点。
- 8 个 Markdown 都有 `<!-- more -->`，其中 7 篇已发布文章不在 marker 处丢失正文（详情页后文断言）；草稿不在 git 暂存名单里。
- `git diff --cached --name-status` 只有白名单路径。

## 完成标记

（实施后逐项勾选并写结果。）
