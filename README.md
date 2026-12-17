# 我的博客

基于 [MkDocs Material](https://squidfunk.github.io/mkdocs-material/) 的个人博客，托管在 GitHub Pages。

## 快速开始

```bash
uv sync                # 安装依赖（本机 Python 一律通过 uv 使用）
uv run mkdocs serve    # 本地预览，浏览器打开 http://127.0.0.1:8000
```

修改或新增文章后，serve 会自动刷新，无需重启。

## 怎么写新文章

1. 在 `docs/blog/posts/` 下新建 Markdown 文件，命名建议 `YYYY-MM-DD-标题缩写.md`
2. 文件开头写 front matter（YAML 元数据头）：

   ```yaml
   ---
   date: 2026-09-06        # 发布日期，首页按它倒序
   categories:             # 分类（可多个）
     - 教程
   tags:                   # 标签（可多个）
     - Markdown
   authors:                # 作者，对应 docs/blog/.authors.yml 中的条目
     - me
   ---
   ```

3. 正文用 Markdown 写，支持公式、代码高亮、提示框、选项卡等，完整写法参考示例文章《写作语法指南》
4. 正文开头写导语，后面单独一行写 `<!-- more -->`（上下各留一个空行）。博客列表只显示它之前的内容，并显示「继续阅读」链接；标记后面必须还有正文。已发布文章漏写这个标记会在构建时报错（草稿只在本地 serve 时被纳入检查）。没有导语的短文可以直接把标记放在一级标题后面，让列表只显示标题。例如：

   ```markdown
   # 文章标题

   这是文章开头的一两句话，会显示在博客列表里。

   <!-- more -->

   这里是文章正文的其余部分，只会在点进文章后看到。
   ```

5. 发布见下一节

## 发布流程

```bash
git add -A
git commit -m "新文章：xxx"
git push
```

推送到 `main` 分支后，GitHub Actions 会自动构建并把站点发布到 `gh-pages` 分支（见 `.github/workflows/ci.yml`），约一分钟后 Pages 生效。

## 常用命令

| 命令 | 作用 |
|---|---|
| `uv run mkdocs serve` | 本地实时预览 |
| `uv run mkdocs build --strict` | 严格构建（有警告即报错，发布前自检用） |
| `uv run mkdocs gh-deploy --force` | 手动构建并发布（一般不用，推送即自动发布） |

## 目录结构

```
docs/
├── index.md                  # 首页
├── assets/                    # 图片等素材（按需创建）
├── javascripts/
│   ├── mathjax.js            # 公式渲染配置
│   └── mathjax/              # MathJax 3.2.2 本地脚本包、LICENSE、SOURCE.txt
└── blog/
    ├── .authors.yml          # 作者信息
    └── posts/                # 所有文章
```

## 需要改的占位内容

- `mkdocs.yml`：`site_name`（站点名）、`site_url`（Pages 地址）、`site_description`
- `docs/blog/.authors.yml`：作者名与介绍（头像当前用 GitHub 头像 `https://github.com/Soflari.png`，可换自定义图片，放 `docs/blog/` 下用相对文件名引用，勿用 `../` 开头路径）
- `docs/index.md`：首页欢迎语

## 评论区

文章页底部带 giscus 评论区，评论数据存在 GitHub Discussions（`Soflari/blog` 仓库的 Announcements 分类），评论者需登录 GitHub 账号。

- 所有文章默认开启（`docs/blog/posts/.meta.yml` 里 `comments: true`）
- 单篇关闭：在该文章 front matter 加 `comments: false`
- 评论主题自动跟随站点亮暗色切换

## 公式渲染

公式由随站点发布的 MathJax 3.2.2（`docs/javascripts/mathjax/tex-svg-full.js`，Apache-2.0）在浏览器中本地渲染，不依赖外部 CDN，断网时也能显示。版本、来源和校验值见 `docs/javascripts/mathjax/SOURCE.txt`。

评论所需的 giscus 和作者头像仍是外链资源，需要联网。

## 已知局限

- 站内搜索基于 lunr，中文分词能力有限：整词命中可用，模糊/语义检索效果一般；后续如需更好的中文搜索可考虑接入第三方方案
