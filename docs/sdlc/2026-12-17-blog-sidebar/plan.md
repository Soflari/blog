# 实施计划：把博客侧栏改成「首页 / 博客」两个入口

评审记录：首轮内容评审 ACCEPT、可读性评审 REVISE；修订后第二轮 REVISE（验证口径），再次修订后第三轮 ACCEPT；链尾终检 ACCEPT。用户在本会话回复「继续」，按本方案实施。主要修订：补白话解释、验证内容限定在主导航并统一按 URL 解码后比较、标明 7 篇基线、固定暂存白名单。

## 先看懂这次改什么
侧栏入口由 MkDocs 的导航配置决定，它写在 `mkdocs.yml` 的 `nav` 里，相当于「侧栏显示哪些入口、怎么分组」的清单。现在「博客」是一个可展开的导航分组（MkDocs 叫 Section），里面只放了 `blog/index.md`；Material（当前站点用的 MkDocs 主题）的博客插件负责生成博客列表、归档和分类页面，它还会往这个分组追加「归档」「分类」两项，于是截图里就多了一层嵌套。

本次把「博客」从分组改成直接指向 `blog/index.md` 的一条链接（下面把这种改法叫“拍平”）。博客页不再挂在分组下，博客插件就不会再把「归档」「分类」挂进侧栏；这两个页面仍会在构建时重新生成，只是不出现在侧栏。最终侧栏只有「首页」「博客」两个并列入口，点「博客」就能看到当前全部已发布文章。

不改用 Hugo：现有站点的公式排版、评论、搜索和发布流程都已可用，这次只解决侧栏导航问题。

## 改动对象
| 位置 | 动作 |
|---|---|
| `mkdocs.yml` | 改 `nav`：博客从分组改成直接链接，并更新注释 |
| `docs/blog/index.md` | 删去「也可通过『归档』『分类』浏览」这句过时引导 |
| `docs/sdlc/2026-12-17-blog-sidebar/` | 存档 intent、plan 和交付记录 |
| `C:\Users\Lenovo\.sdlc\log.md` | 追加一条全局任务日志 |

## 步骤
- [x] 1. 改 `mkdocs.yml` 的 `nav`：把 `- 博客:` 分组改成单条 `- 博客: blog/index.md`，并把上面的注释改成「导航只保留首页 / 博客两个入口；文章列表、归档、分类均由 blog 插件生成，不手工加入侧栏」。原因见上一节。
- [x] 2. 改 `docs/blog/index.md` 的引导文案为「欢迎阅读我的文章。列表按发布时间倒序排列。」，只删掉不再能从侧栏进入的归档、分类引导（文章卡片上的分类链接和归档、分类页面本身都不动）。
- [x] 3. 跑一次 `mkdocs build --strict` 并按下一节验证（exit 0；细节见 `delivery.md`）。MkDocs 的构建是指把 Markdown 文章生成为可浏览的 HTML 网页；正常执行时它会先清空 `site/`，所以里面是本次新生成的产物。
- [x] 4. 把验证结果写进 `docs/sdlc/2026-12-17-blog-sidebar/delivery.md`，向 `C:\Users\Lenovo\.sdlc\log.md` 追加任务记录。然后只把下面这些路径加入 Git 暂存区（准备提交的文件清单）：`mkdocs.yml`、`docs/blog/index.md`、`docs/sdlc/2026-12-17-blog-sidebar/`；用 `git diff --cached --name-status` 核对，不纳入本来就未提交的草稿 `docs/blog/posts/2026-09-11-数仓建模笔记.md`，也不纳入临时目录 `.tmp-*`。提交但不 push，上线需用户授权。

## 验证方式
- `mkdocs build --strict` 退出码为 0，输出中无 WARNING / ERROR。
- 导航：解析本次生成的 `site/index.html` 和 `site/blog/index.html`，只在主导航（`nav.md-nav--primary`）的最上层列表里检查：直接项目应恰好是「首页」「博客」两个；「博客」及其链接要把 `href` 按所在页面的位置解析成站内目标路径后再判断（首页上是 `blog/`，博客页上的当前页链接是 `./`，解析后是同一个目标），且链接之下没有「归档」「分类」子菜单，也不再有第二个「博客」子菜单。
- 文章：在 `site/blog/index.html` 中找到恰好 7 个文章卡片（`article.md-post.md-post--excerpt`），对应 `docs/blog/posts/` 里 7 篇 `draft` 不为 `true` 的 Markdown。基线是当前 8 篇里有 1 篇 `draft: true`；草稿《数仓建模笔记》不应出现。
- 页面链接的核对方法：文章卡片里的 `<a href>` 是相对 `site/blog/index.html` 的相对地址（例如 `2026/09/06/hello-world/`），中文被百分号编码。要先以博客首页的 URL 为基准解析相对链接（`urljoin`），去掉 `#` 片段，再 percent-decode，统一成 `blog/.../` 的站内路径后比较。用这个方法确认 7 张卡片对应 7 篇不同已发布文章，且不存在解码后为 `blog/2026/09/11/数仓建模笔记/` 的链接。
- `<link rel="canonical">` 和 `site/sitemap.xml` 的 `loc` 是绝对 URL：直接 percent-decode、去掉 `site_url` 前缀后比较，同样不应有草稿路径 `blog/2026/09/11/数仓建模笔记/`。
- 归档、分类页：本轮重新生成的 `site/blog/archive/2026/index.html`、`site/blog/archive/2025/index.html`、`site/blog/category/公告/index.html`、`site/blog/category/教程/index.html` 都存在且可打开，说明它们只是退出侧栏、没有被删除。

## 完成标记
四项已完成，证据记录在 `delivery.md`。
