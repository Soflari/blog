# 交付记录：把博客侧栏改成「首页 / 博客」两个入口

- 日期：2026-12-17
- 级别：L1
- 状态：已实施并自测通过；本地提交，未 push（上线需用户授权）。

## 结果

侧边栏从「博客 → 博客 / 归档 → 2026·2025 / 分类 → 公告·教程」改成两个一级入口「首页」「博客」；点「博客」直接进入文章列表。

改了两处：

- `mkdocs.yml`：`nav` 的博客从分组改为 `- 博客: blog/index.md`，并更新注释。
- `docs/blog/index.md`：引导文案改为「欢迎阅读我的文章。列表按发布时间倒序排列。」

没有改文章正文、标题、URL、草稿状态、模板和依赖；归档、分类页面仍生成；原有草稿 `docs/blog/posts/2026-09-11-数仓建模笔记.md` 未纳入提交。

预期取舍：拍平后，博客插件不再把归档、分类接到导航及页脚的「上一页/下一页」链上。实测首页页脚为「下一页 博客」，博客页页脚只有「上一页 首页」；归档、分类页面仍可直链打开，文章卡片上的分类链接仍在。以后文章超过 10 篇时，博客列表会按插件默认设置为每页 10 篇分页，本次没有改这个行为。

## 自测证据

### 严格构建

本会话的 Windows 沙箱下，Material 博客插件用 `mkdtemp()` 新建的临时目录再写子目录被拒（`PermissionError: [WinError 5]`，DSH 沙箱限制，不是站点配置问题）。为完成验证，用下面这段等价入口执行 `mkdocs build --strict`：只把插件的 `mkdtemp` 指向预先建好的可写目录 `.tmp-mkdocs/blogplugin`，其余 MkDocs 构建入口与 `--strict` 参数不变。

```text
.venv\Scripts\python.exe -c "import os,sys; from material.plugins.blog import plugin as bp; bp.mkdtemp=lambda: os.environ['BLOG_TMP']; sys.argv=['mkdocs','build','--strict','-d',sys.argv[1]]; from mkdocs.__main__ import cli; cli()" C:\Program Files\programme\Blog\site
```

结果：**exit 0**；MkDocs 的 `WARNING -` / `ERROR -` 诊断 0 条。输出里另有 Material 9.7.7 自带的 “Warning from the Material for MkDocs team” 公告（讲 MkDocs 2.0），那是上游提示，不是本次构建警告。构建日志的 INFO 行为：

```text
INFO    -  Cleaning site directory
INFO    -  Building documentation to directory: C:\Program Files\programme\Blog\site
INFO    -  Documentation built in 0.95 seconds
```

### HTML 检查（本次新生成的 `site/`）

用 Python `HTMLParser` 解析 `site/index.html` 和 `site/blog/index.html` 的主导航（`nav.md-nav--primary`）最上层列表：

```text
site/index.html       一级：首页 (href=".") 、博客 (href="blog/")，均无子菜单
site/blog/index.html  一级：首页 (href="..")、博客 (href="./")，均无子菜单
```

不再有第二个「博客」子项，也没有「归档」「分类」子菜单。

文章列表（`site/blog/index.html`）：

- 文章卡片 `article.md-post.md-post--excerpt` 共 **7** 个。
- 基线：`docs/blog/posts/` 共 8 个 Markdown，其中《数仓建模笔记》`draft: true`，其余 7 篇为发布态。以 front matter 的 `date` 和 `slug` 推出的 7 个站内路径与页面卡片逐一比对：**7/7 一致，7 个路径互不重复**。
- 草稿《数仓建模笔记》没有出现在文章链接中；`site/blog/2026/09/11/` 不存在；所有 HTML 的 canonical 中没有草稿命中；`site/sitemap.xml` 的 13 条 `loc` 中也没有草稿路径（比较前已 percent-decode 并去掉 `site_url` 前缀）。
- 7 个卡片的站内目标在 `site/` 下都存在对应 `index.html`。
- 页面文案已更新为「欢迎阅读我的文章。列表按发布时间倒序排列。」

### 页面仍可访问

本地起了一次临时 HTTP 服务指向 `site/`，全部返回 200：

| 路径 | 状态 |
|---|---|
| `/` | 200 |
| `/blog/` | 200 |
| `/blog/2026/09/06/hello-world/` | 200 |
| `/blog/archive/2026/` | 200 |
| `/blog/archive/2025/` | 200 |
| `/blog/category/公告/`（URL 编码） | 200 |
| `/blog/category/教程/`（URL 编码） | 200 |

归档、分类页本轮重新生成在 `site/blog/archive/2025/index.html`、`site/blog/archive/2026/index.html`、`site/blog/category/公告/index.html`、`site/blog/category/教程/index.html`，只是退出侧栏，没有被删除。

## 独立实现复核

一个全新的只读子代理按 `plan.md` 的验证方式逐项复核：自己解析 `site/` 的 HTML，并在仓外临时目录重新跑了一次带 `--strict` 的构建（65/65 个文件与仓库内 `site/` 的 SHA-256 一致；解析脚本 36 项断言 PASS、0 FAIL）；另核对了提交改动清单只有白名单内的 5 个文件，工作区未跟踪的草稿没有被纳入。结论：**PASS，无阻断问题**。它只指出本文件的构建日志措辞要补上 Material 自带的公告，已按事实修正。
