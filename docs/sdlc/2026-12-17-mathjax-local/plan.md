# 实施计划：本地托管 MathJax 3.2.2，修复预览的公式渲染

评审记录：首轮内容评审 ACCEPT、可读性评审 REVISE；修订后第二轮 ACCEPT、链尾终检 ACCEPT。主要修订：改用 `tex-svg-full.js`（含全部内置 TeX 扩展）；验证范围扩到全部 13 个含公式页面、1209 个 `.arithmatex`；补全 jsdom 运行条件、构建绕行命令、白名单和 README 验收。

## 原因与修法

本地预览看到的原始 TeX（写公式的标记语法，如 `\(e^{i\pi}+1=0\)`）不是侧栏改动引起的：页面里包公式的 `<span class="arithmatex">` 和站内 `docs/javascripts/mathjax.js` 都还在，本地服务请求它们都是 200。真正缺的是 `mkdocs.yml` 里指向 `cdn.jsdelivr.net` 的 MathJax 脚本——CDN（网页运行时从别的网站下载公共脚本的服务）这次连不上，同一时间 GitHub 头像也没加载出来，所以公式没有被替换成排版结果。

修法：把本机已有的一份 MathJax 3.2.2（来自 VS Code 的 Marp 扩展所带 `mathjax-full` 包，Apache-2.0）浏览器脚本包（bundle：浏览器可直接加载的一整份脚本）复制进仓库，由站点自己提供；把 `mkdocs.yml` 的 `extra_javascript` 里那条 CDN 地址换成本地路径。选 `es5/tex-svg-full.js`：这是 TeX 输入 + SVG 输出且包含全部内置 TeX 扩展的 bundle，SVG 输出不需要单独下载字体文件。现有 CSS 用的 `mjx-container` 选择器对 SVG 输出仍能命中；能保证的是选择器兼容，不承诺像素级外观完全不变。代价是这个文件约 2.27 MB（2,275,113 字节），随每次页面访问加载。全程不操作浏览器。

## 改动对象

| 位置 | 动作 |
|---|---|
| `docs/javascripts/mathjax/tex-svg-full.js` | 新增：从本机 `mathjax-full@3.2.2` 的 `es5/tex-svg-full.js` 原样复制 |
| `docs/javascripts/mathjax/LICENSE` | 新增：源包自带的 Apache-2.0 许可证原件 |
| `docs/javascripts/mathjax/SOURCE.txt` | 新增：记录版本、上游项目、许可证、来源文件与两份副本的 SHA-256 |
| `mkdocs.yml` | `extra_javascript` 第二条从 CDN 改为本地路径，并改注释 |
| `README.md` | 目录树补 `javascripts/mathjax/`；把「已知局限」里的公式句换成「公式渲染」小节，说明本地托管 |
| `docs/sdlc/2026-12-17-mathjax-local/` | 存放 intent、plan 和交付记录 |

## 步骤

- [x] 1. 源目录是 `C:\Users\Lenovo\.vscode\extensions\marp-team.marp-vscode-3.5.2\node_modules\mathjax-full`（内装 `mathjax-full@3.2.2`）。把它的 `es5/tex-svg-full.js` 和包根目录的 `LICENSE` 复制到 `docs/javascripts/mathjax/`；写 `SOURCE.txt`，写清 MathJax Consortium 版权、上游项目 `https://github.com/mathjax/MathJax`、版本 3.2.2、许可证 Apache-2.0、上游相对路径 `es5/tex-svg-full.js` 和大小。用 `Get-FileHash -Algorithm SHA256` 核对：只有复制出来的 `tex-svg-full.js` 与 `LICENSE` 分别和源包同名文件同哈希；`SOURCE.txt` 是新写的，不参与同源比对，但记录这两份文件的哈希。已做：两文件在源、docs、site 三处各自哈希一致。
- [x] 2. 改 `mkdocs.yml`：`extra_javascript` 的 `- https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js` 改成 `- javascripts/mathjax/tex-svg-full.js`，旁边注明版本和许可证位置。`docs/javascripts/mathjax.js`（MathJax 配置）不动。改 `README.md`：在「目录结构」里给 `javascripts/` 加 `mathjax/` 子目录（含 bundle、LICENSE、SOURCE.txt）；在「已知局限」前加一节，写明「公式由随站点发布的 MathJax 3.2.2（Apache-2.0）本地渲染，不依赖外部 CDN，断网时也能显示；评论 giscus 和作者头像等其他外链资源仍需联网。」删掉原来「CDN 加载、无网络时公式不显示」那一句。已做。
- [x] 3. 严格构建（把警告当错误的构建）。先试 `uv run mkdocs build --strict`；如果复现上次同样的 `PermissionError`（Material 博客插件用 `mkdtemp()` 向系统申请的临时目录没有写权限），就预先建一个可写目录，把插件的 `mkdtemp()` 指到它，再走同一个 MkDocs 构建入口：
  ```powershell
  $tmp = Join-Path (Get-Location) '.tmp-mkdocs\blogplugin'
  New-Item -ItemType Directory -Force $tmp | Out-Null
  $env:BLOG_TMP = $tmp
  $env:PYTHONIOENCODING = 'utf-8'
  .venv\Scripts\python.exe -c "import os,sys; from material.plugins.blog import plugin as bp; bp.mkdtemp=lambda: os.environ['BLOG_TMP']; sys.argv=['mkdocs','build','--strict','-d',sys.argv[1]]; from mkdocs.__main__ import cli; cli()" (Join-Path (Get-Location) 'site')
  ```
  已执行：exit 0，INFO 三行，`WARNING -`/`ERROR -` 0 条；Material 自带的 MkDocs 2.0 公告横幅不是构建诊断。
- [x] 4. 检查构建产物：`site/javascripts/mathjax/tex-svg-full.js` 与 `site/javascripts/mathjax/LICENSE` 存在，并分别与源包同名文件 SHA-256 一致。解析 `site/` 下全部生成的 HTML：每页的 MathJax 配置脚本和 bundle 的 `src` 按页面所在目录还原后都指向站内文件且文件存在；整份产物 HTML 中不含 `cdn.jsdelivr.net`。再核对至少 `site/blog/2026/09/06/hello-world/index.html` 中公式的位置（`docs/blog/posts/2026-09-06-hello-world.md` 的「公式演示」第 47、51–53 行）由 span/div `.arithmatex` 包着。已做：14 个 HTML、13 个含 `.arithmatex` 的页面、1209 个公式节点；0 个 html 命中 CDN；0 个页面缺本地 MathJax script。
- [x] 5. 断网等效的渲染验证。用本机 `C:\Program Files\programme\ai_tools\voyager\node_modules\jsdom`（jsdom 27.1.0，在 Node.js 里模拟网页的测试工具）加载每一张包含 `.arithmatex` 的构建页面（当前是 13 页、1209 个公式节点，以实际扫描为准），不运行页面其它脚本，也不加载任何外部资源：设置非 opaque 的 URL（如 `http://127.0.0.1:8765/blog/...`）和 `pretendToBeVisual: true`，给 `window.document$` 一个 `subscribe` 空桩；先 `eval` `docs/javascripts/mathjax.js`，再 `eval` 复制到 docs 的 `tex-svg-full.js`，`await MathJax.startup.promise`，再调用 `await MathJax.typesetPromise()`（开始排版并等它完成）。把 `fetch` 与 XHR 换成会记录调用的桩，断言外部请求为 0、脚本错误为 0。断言：每页渲染前 `.arithmatex` 数量 > 0，渲染后 `mjx-container` 数量等于它；每个 `.arithmatex` 内恰有一个 `mjx-container`；这些节点的 `textContent`（节点里的纯文字）不再含原始定界符 `\(`、`\[`。`MathJax` 的 Node API 最多作为补充证据，不能代替 jsdom 这一条，本次不把它算进通过条件。不碰浏览器。已做：13/13 页、1209/1209 个容器，全部 `jax="SVG"`、无原始定界符、0 外部请求、0 错误。
- [x] 6. 写 `docs/sdlc/2026-12-17-mathjax-local/delivery.md`（含验证输出和 2.27MB 体积记录），向 `C:\Users\Lenovo\.sdlc\log.md` 追加一行任务记录。只把这些路径加入 Git 暂存区：`mkdocs.yml`、`README.md`、`docs/javascripts/mathjax/tex-svg-full.js`、`docs/javascripts/mathjax/LICENSE`、`docs/javascripts/mathjax/SOURCE.txt`、`docs/sdlc/2026-12-17-mathjax-local/`；用 `git diff --cached --name-status` 核对，不纳入 `docs/blog/posts/2026-09-11-数仓建模笔记.md`、`.preview-sidebar/` 等其他未提交内容。提交但不 push。已做。

## 验证方式

- `mkdocs build --strict`（用步骤 3 的绕行）退出码 0，MkDocs 日志无 `WARNING -` / `ERROR -` 诊断。
- 全部产物 HTML 中不含 `cdn.jsdelivr.net`；每页的 MathJax 脚本 src 还原后是存在的站内文件；bundle 和 LICENSE 的 SHA-256 分别与源包同名文件一致；`SOURCE.txt` 写的版本是 3.2.2 且指向 Apache-2.0。
- jsdom 验证（步骤 5）覆盖所有含 `.arithmatex` 的页面：外部请求为 0、脚本错误为 0；每个 `.arithmatex` 都被恰好一个 SVG 的 `mjx-container` 替换；目标节点的可见文字不含原始 `\(`、`\[` 定界符。截图对应的 hello-world「公式演示」行内与块级表达式也必须各有一项；不把 Node API 当通过依据。
- `README.md` 不再说公式依靠 CDN 或断网不显示，并有本地托管的说明；目录树出现 `javascripts/mathjax/`。
- `git diff --cached --name-status` 只有上面六个白名单路径。

## 完成标记

（实施后逐项勾选并写结果。）
