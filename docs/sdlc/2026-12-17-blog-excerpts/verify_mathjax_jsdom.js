const fs = require("fs");
const path = require("path");

let JSDOM, VirtualConsole;
try {
  ({ JSDOM, VirtualConsole } = require("jsdom"));
} catch {
  ({ JSDOM, VirtualConsole } = require("C:/Program Files/programme/ai_tools/voyager/node_modules/jsdom"));
}

const root = path.resolve(__dirname, "../../..");
const site = path.join(root, "site");
const configScript = fs.readFileSync(path.join(root, "docs/javascripts/mathjax.js"), "utf8");
const bundle = fs.readFileSync(path.join(root, "docs/javascripts/mathjax/tex-svg-full.js"), "utf8");

function walk(dir) {
  let out = [];
  for (const name of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, name.name);
    if (name.isDirectory()) out = out.concat(walk(p));
    else if (name.name.endsWith(".html")) out.push(p);
  }
  return out;
}

(async () => {
  const files = walk(site).sort();
  let pages = 0;
  let totalBefore = 0;
  let totalContainers = 0;
  let totalBad = 0;
  let totalRequests = 0;
  let totalErrors = 0;
  let helloDetail = null;

  for (const file of files) {
    const rel = path.relative(site, file).split(path.sep).join("/");
    const html = fs.readFileSync(file, "utf8");
    if (!html.includes('class="arithmatex"')) continue;
    pages++;

    const pageUrl = "http://127.0.0.1:8765/" + (rel.endsWith("/index.html") ? rel.slice(0, -10) : rel);
    const vc = new VirtualConsole();
    const consoleErrors = [];
    const jsdomErrors = [];
    vc.on("error", (...args) => consoleErrors.push(args.join(" ")));
    vc.on("jsdomError", (e) => jsdomErrors.push(String(e)));

    const dom = new JSDOM(html, {
      url: pageUrl,
      runScripts: "outside-only",
      pretendToBeVisual: true,
      virtualConsole: vc,
    });
    const w = dom.window;
    const requests = [];
    w.fetch = (...args) => { requests.push(String(args[0])); return Promise.reject(new Error("network blocked")); };
    const xhrOpen = w.XMLHttpRequest.prototype.open;
    w.XMLHttpRequest.prototype.open = function (method, url) {
      requests.push(String(url));
      return xhrOpen.apply(this, arguments);
    };
    w.document$ = { subscribe: () => {} };

    const previousUnhandled = process.listeners("unhandledRejection");
    const unhandled = [];
    const onUnhandled = (reason) => unhandled.push(String(reason));
    process.on("unhandledRejection", onUnhandled);

    try {
      const before = w.document.querySelectorAll(".arithmatex").length;
      totalBefore += before;
      w.eval(configScript);
      w.eval(bundle);
      if (!w.MathJax) throw new Error("MathJax did not load");
      await w.MathJax.startup.promise;
      if (typeof w.MathJax.typesetPromise !== "function") throw new Error("MathJax typesetPromise missing after startup");
      await w.MathJax.typesetPromise();

      const wrappers = [...w.document.querySelectorAll(".arithmatex")];
      const containers = [...w.document.querySelectorAll("mjx-container")];
      let bad = 0;
      for (const wrapper of wrappers) {
        const inside = [...wrapper.querySelectorAll("mjx-container")];
        if (inside.length !== 1) { bad++; continue; }
        const c = inside[0];
        if (c.getAttribute("jax") !== "SVG") bad++;
        if (c.textContent.includes("\\(") || c.textContent.includes("\\[")) bad++;
      }
      const wrongContainerCount = containers.length !== before;
      totalRequests += requests.length;
      totalErrors += consoleErrors.length + jsdomErrors.length + unhandled.length;
      totalContainers += containers.length;
      totalBad += bad;

      if (rel.includes("hello-world")) {
        const w2 = wrappers.filter(x => x.textContent.length > 0);
        const inline = containers.find(c => c.getAttribute("display") === null);
        const display = containers.find(c => c.getAttribute("display") === "true");
        helloDetail = {
          before,
          after: containers.length,
          inlineJax: inline && inline.getAttribute("jax"),
          displayJax: display && display.getAttribute("jax"),
          firstContainerStart: containers[0] ? containers[0].outerHTML.slice(0, 160) : null,
        };
      }

      console.log("PAGE", rel, "before=" + before, "containers=" + containers.length, "bad=" + bad,
        "requests=" + requests.length, "consoleErrors=" + consoleErrors.length, "jsdomErrors=" + jsdomErrors.length, "unhandled=" + unhandled.length);
      if (bad || wrongContainerCount || requests.length || consoleErrors.length || jsdomErrors.length || unhandled.length) {
        console.log("  ISSUES", { bad, wrongContainerCount, requests, consoleErrors: consoleErrors.slice(0,3), jsdomErrors: jsdomErrors.slice(0,3), unhandled: unhandled.slice(0,3) });
        process.exitCode = 1;
      }
    } catch (e) {
      totalErrors++;
      process.exitCode = 1;
      console.log("PAGE ERROR", rel, String(e));
      if (jsdomErrors.length) console.log(jsdomErrors.slice(0, 5));
    } finally {
      process.removeListener("unhandledRejection", onUnhandled);
      dom.window.close();
    }
  }

  console.log("SUMMARY", JSON.stringify({ pages, totalBefore, totalContainers, totalBad, totalRequests, totalErrors, helloDetail }));
  if (!pages || !totalBefore || totalContainers !== totalBefore || totalBad || totalRequests || totalErrors) {
    process.exitCode = 1;
  }
})().catch((e) => { console.error(e); process.exitCode = 1; });
