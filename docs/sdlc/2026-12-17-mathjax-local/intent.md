# 需求意图：把 MathJax 改成本地加载，修复离线预览公式不渲染

- 日期：2026-12-17
- 分级：L1｜判定理由：改 `mkdocs.yml` 的资源引用并把第三方前端库放进 `docs/`，属于配置与资源变更；不动文章公式，不涉及外部发布。

## 问题背景

用户在本地预览的「公式演示」处看到原始 TeX（`\(e^{i\pi} + 1 = 0\)`、`\[ \hat{\theta} = ... \]`），反馈「公式出问题了」。此前刚完成侧栏拍平并打开了本地预览。

核查结果：页面 HTML 里的 `<span class="arithmatex">` 包裹和 `docs/javascripts/mathjax.js` 都正常，本地服务对它们的请求都是 200；`mkdocs.yml` 仍引用外部 CDN `https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js`。预览环境访问该 CDN 报网络错误（同一时段 GitHub 头像也没加载出来），所以 MathJax 没启动。导航改动没有碰公式配置，这不是导航改坏的。

## 目标

把 MathJax 3.2.2 的浏览器 bundle（`es5/tex-svg-full.js`，含全部内置 TeX 扩展的 SVG 输出版）放进仓库、由站点自身提供，使本地预览（无外网、CDN 不可达时）也能渲染公式。页面不再请求公式用的外部 CDN。

## 非目标

- 不改文章里的公式写法或正文。
- 不移到 KaTeX，不改公式样式（复用现有 `mjx-container` CSS）。
- 不修改其他外部资源（评论 giscus、作者头像等）。
- 不操作浏览器；本次只用文件、构建产物和本地脚本验证。
- 不 push，上线需用户另行授权。

## 成功标准

- 严格构建通过；生成的 HTML 里 MathJax 的 script 指向站内路径，不再出现 `cdn.jsdelivr.net` 的 MathJax 引用。
- 站内 bundle 存在且与本地 MathJax 3.2.2 源文件逐字节一致，附带 Apache-2.0 许可证。
- 用 jsdom 在断网等效环境验证全部含公式的构建页面：每个 `.arithmatex` 都被一个 SVG `mjx-container` 替换，节点文字不再残留原始 `\(...\)`/`\[...\]`；不把 MathJax 的 Node API 当通过依据。
- README 不再写「无网络时公式不显示」，改为说明本地托管；目录树与许可证/来源记录同步更新。

## 约束

- Windows；Python 环境为 `.venv` 的 MkDocs 1.6.1 + Material 9.7.7。
- 可用 MathJax 来源：`C:\Users\Lenovo\.vscode\extensions\marp-team.marp-vscode-3.5.2\node_modules\mathjax-full`（npm `mathjax-full@3.2.2`，Apache-2.0）。
- 不新增 Python/npm 依赖、不联网下载。
- 用户刚刚明确要求不要操作浏览器。
