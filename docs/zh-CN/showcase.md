# 研究展示页：预览和维护

[English](../showcase.md) · 简体中文参考译文；如有差异，以英文为准。

[研究站](https://runchengxie.github.io/ai-stock-picker/)是了解项目结果的主要入口。首页展示核对过的对比，每项研究都有中英文大白话笔记。[工具页](https://runchengxie.github.io/ai-stock-picker/tool.html)介绍如何安装和试用命令行工具。两者都是静态网页，不调用 AI 模型，也不需要 API 密钥。

头条和条形图从同一份已核验的研究数据中读取可用次数、总次数和最低要求，与下方研究结果保持一致。六篇笔记在电脑上排在头条右侧，手机上移到头条下方。

## 页面展示什么

网站收录五项归档研究：模型稳定性、Flash 与 Pro 对比、两次规则回放和一次换手实验。失败的检查和缺失结果也会显示。当前汇总还没有核验后的连续每日序列；7 月 18 日的离线演练单独标出。这些都是历史研究，不是投资建议，也不能证明工具适合实盘。

网页由 Python 构建。默认英文，读者可以切换语言和深色模式；浏览器允许时会记住选择。`docs/research/` 和 `docs/zh-CN/research/` 中的笔记是正文唯一来源，Python 直接读取，并检查每篇英文笔记是否都有一篇中文译文。

全站统一使用顶部的语言下拉框：首页和工具页会切换当前页面的文字，研究笔记会打开同一篇的另一语言版本。下拉框始终显示当前笔记的语言；浏览器允许存储时，选择会在页面之间保留。网页正文中不再重复展示语言链接，仓库里的 Markdown 原文仍保留导航。

构建时直接复制 `public/` 中的 JavaScript 模块。指向研究笔记的 Markdown 相对链接会转换为网页地址；其他文档链接会打开 GitHub 上的原文。之前发布的错误语言链接会跳转到对应笔记。

## 本地预览

安装 uv 和 Python 3.11。构建使用锁定的 `site` 依赖组。运行前端测试时才需要 Node.js 24 和 npm。下载 `site/research-source.json` 中指定的数据版本，暂存到仓库外，再构建到仓库外的新目录：

```bash
gh release download research-data-2026-10-01 \
  --repo runchengxie/ai-stock-picker \
  --pattern research.json \
  --dir "$HOME/data/ai-stock-picker/research-site/download"
export AIPICK_RESEARCH_SNAPSHOT="$HOME/data/ai-stock-picker/research-site/download/research.json"
uv run --locked --only-group site python -m scripts.site.generate \
  --outDir "$HOME/data/ai-stock-picker/research-site/preview-20261002/ai-stock-picker"
python -m http.server 8000 \
  --directory "$HOME/data/ai-stock-picker/research-site/preview-20261002" \
  --bind 127.0.0.1
```

打开 `http://localhost:8000/ai-stock-picker/`。每次构建使用新的预览目录，不要把生成文件放进仓库。数据版本更新后，以 `site/research-source.json` 中的新标签替换示例标签。

## 自动发布怎么做

Pages 工作流会在 PR 上检查内容、前端、数据和生成的页面。它下载固定版本，使用 `scripts/site/generate.py` 校验 SHA-256 和公开字段，再把静态网站构建到 runner 临时目录。只有 `main` 上成功的构建会部署。

公开 JSON 只包含核对过的汇总结果和来源指纹，不包含私有候选池、Prompt、原始模型响应或凭据。哈希能识别文件内容，但不能证明文件创建时间。更新 release 标签或哈希需要通过 PR 审核。新数据应发布为新的 release 资产，不要替换旧资产。

要加入每日观察，先准备真实的 owner 日级归档，再运行 `scripts/site/export_daily.py`。导出器会检查重复运行、共识和冻结启动来源，并且只导出公开合同允许的字段。它不会计算收益，也不会提高证据等级。核对汇总后，通过 PR 更新数据版本。

## 检查

提交 PR 前运行 Python 检查和前端、内容测试：

```bash
uv run python scripts/dev/check.py
npm ci
npm run check
node --test tests/site/*.test.mjs
```

生成页面的测试需要先完成 Python 构建，并让 `AIPICK_SITE_OUTPUT` 指向构建目录（上面的预览步骤已展示）。用 `npx playwright install chromium` 安装 Chromium 后，在相同输出路径设置下运行 `npm run test:browser`，检查真实语言切换、选择保留，以及存储或译文不可用时的行为。构建目录需要包含 `data/research.json`。浏览器结果默认放在仓库外的 `/tmp/aipick-browser-results`，也可通过 `AIPICK_BROWSER_OUTPUT` 指定；Pages 工作流会自动执行这些检查。调整指标时要对照数据核验页面显示，并同步更新英文笔记和中文参考译文。
