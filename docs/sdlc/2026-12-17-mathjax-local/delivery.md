# 交付记录：本地托管 MathJax 3.2.2，修复预览的公式渲染

- 日期：2026-12-17
- 级别：L1
- 状态：已实施并自测通过；本地提交，未 push。

## 结果

公式变回原始 TeX 不是侧栏改动造成的。预览环境当时连不上 `cdn.jsdelivr.net`（CDN，网页运行时从别的网站下载公共脚本的服务），浏览器访问该地址显示网络错误；同一时段 GitHub 头像也没加载出来。页面 `.arithmatex` 标记和本地 `mathjax.js` 均正常，所以只是 MathJax 脚本没加载，公式没有排版。

现在 MathJax 改由站点自己提供：

- `docs/javascripts/mathjax/tex-svg-full.js`：从本机 `mathjax-full@3.2.2` 原样复制的浏览器 bundle（2,275,113 字节），TeX 输入 + SVG 输出，含全部内置 TeX 扩展。
- `docs/javascripts/mathjax/LICENSE`：源包 Apache-2.0 许可证原件；`SOURCE.txt` 记录版本、上游、版权、大小与 SHA-256。
- `mkdocs.yml`：`extra_javascript` 的 CDN 地址换成 `javascripts/mathjax/tex-svg-full.js`；`docs/javascripts/mathjax.js` 未改。
- `README.md`：目录树补 `javascripts/mathjax/`，新增「公式渲染」小节；旧的「CDN 加载、无网络时公式不显示」已删。

没有改任何文章正文或公式写法。`docs/blog/posts/2026-09-11-数仓建模笔记.md` 仍是未提交草稿；`.preview-sidebar/` 是上一轮看预览留下的临时文件，未进提交。

## 自查证据

### 严格构建

沿用上次的沙箱绕行：Material 博客插件用 `mkdtemp()` 向系统申请的临时目录在本会话没有写权限，所以先用 PowerShell 建好 `.tmp-mkdocs\blogplugin`，设置 `$env:BLOG_TMP`，只把插件的 `mkdtemp` 指过去，再走 MkDocs 的 `build --strict` 入口（完整命令见 `plan.md` 步骤 3）。退出码 0：

```text
INFO    -  Cleaning site directory
INFO    -  Building documentation to directory: C:\Program Files\programme\Blog\site
INFO    -  Documentation built in 0.97 seconds
```

MkDocs 的 `WARNING -` / `ERROR -` 诊断 0 条。stderr 里仍有 Material 9.7.7 自带的 MkDocs 2.0 公告横幅，那是上游提示，不是构建警告。

### 资源和引用

```text
SHA OK A4354FF94FD868AEA0CC6EAAA79A57FDA0588646FC46EE3700A349EE0A11CBE6 docs/javascripts/mathjax/tex-svg-full.js
SHA OK CFC7749B96F63BD31C3C42B5C471BF756814053E847C10F3EB003417BC523D30 docs/javascripts/mathjax/LICENSE
同上两哈希在 site/javascripts/mathjax/ 下也一致；与源包 es5/tex-svg-full.js、LICENSE 相同。
BUNDLE SIZE 2275113
HTML COUNT 14
PAGES WITH arithmatex 13 NODES 1209
HTML WITH cdn.jsdelivr.net 0
HTML MISSING LOCAL MATHJAX SCRIPTS 0
README mentions local MathJax True
README mentions javascripts/mathjax/ True
README still says CDN 加载 False
```

生成的 `site/blog/index.html` 里两条脚本是 `../javascripts/mathjax.js` 与 `../javascripts/mathjax/tex-svg-full.js`，不再有 jsDelivr 链接。`hello-world` 页面里「公式演示」的行内公式是 `span.arithmatex`、块级是 `div.arithmatex`，各 1 个。

### 断网等效渲染（jsdom，全程未操作浏览器）

用 jsdom 27.1.0（在 Node.js 里模拟网页的测试工具）逐页构造 `site/` 的 13 个含公式页面：`runScripts: "outside-only"`、非 opaque URL、`pretendToBeVisual: true`、`document$` 空桩，把 `fetch`/XHR 换成记录调用的桩；依次 `eval` 配置脚本与本地 bundle，等待 `MathJax.startup.promise`，再 `await MathJax.typesetPromise()`。结果：

```text
pages=13  totalBefore=1209  totalContainers=1209  totalBad=0
totalRequests=0  totalErrors=0
每页 before == containers，bad=0、requests=0、consoleErrors=0、jsdomErrors=0、unhandled=0
hello-world: before=2 after=2 inlineJax=SVG displayJax=SVG
```

每个 `.arithmatex` 内恰有一个 `mjx-container`，都带 `jax="SVG"`；它们的 `textContent` 不再含原始 `\(` 或 `\[` 定界符。13 页的公式数（渲染前后相同）：9、13、170、52、152、2、3、396、5、2、3、401、1。现有 CSS 的 `mjx-container[display="true"]` 块级选择器和 `span.arithmatex` / `div.arithmatex` 包裹仍能命中。

### 边界

- 按用户要求没有操作浏览器；上面的 jsdom 结果证明 DOM 替换和渲染路径，不等于浏览器里的像素级外观验证。CHTML 换成 SVG 可能有细微字体度量差异，现有 CSS 选择器已验证兼容。
- bundle 为 2.27MB，随页面加载；用体积换离线可用。
- 断网可用仅对公式；giscus 评论和 GitHub 头像等其他外链资源仍需联网。
- `tex-svg-full.js` 是 TeX 输入 + SVG 输出并含全部内置 TeX 扩展；以后若要 MathML 输入或额外未内置扩展，需要另配。

## 评审

首轮内容评审 ACCEPT（建议扩大验证范围），可读性评审 REVISE；修订后第二轮 ACCEPT，链尾终检 ACCEPT（独立复验同得 13 页 / 1209 节点、外部请求 0、错误 0）。独立复核未发现阻断问题。
