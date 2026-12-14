# 文档变更工具（18 个）

Python 3.9+。除注明为「目录模式」的工具外，运行方式为 `python3 工具.py 旧文档 新文档`。目录模式：`python3 工具.py 旧目录 新目录 旧相对文档 [新相对文档]`。输出 JSON；发现变化返回 1，未发现返回 0，输入错误返回 2。

工具仅支持明确列出的简单语法，不是通用 Markdown 解析器。重复身份无法可靠关联时会跳过。目录模式只读取指定版本目录中的本地文件，不跟随目录外链接。`ordinal_drift` 仅匹配 `<!-- 步骤: deploy -->` 后的有序列表，以及正文中的 `步骤 deploy#2`；`sample_marker` 使用 `<!-- sample-from: path; sha256: 64位小写十六进制摘要 -->`；`quote_attribution` 使用 `> — 署名` 的单行署名。

查重：以各节的中英文行为关键词限定 `site:github.com` 检索公开索引。这些检索未见完整等价实现，不构成穷尽性证明。

## 1. 检查仍有效的 Markdown 同名标题锚点被悄悄改指

`link_retarget.py` 配合公共实现 `_doc_core.py`（目录模式）。

- 检索词：`markdown duplicate heading anchor silently retargets compare revisions`；`Markdown 同名标题 锚点 版本 改指 未失效`
- 近邻：[公开结果](https://github.com/eslint/markdown/blob/main/docs/rules/no-duplicate-headings.md)。重复标题规则只标注同名标题，不跨版本追踪原段落。

## 2. 查找仍被正文采用的 Markdown 引用定义地址变化

`ref_target.py` 配合公共实现 `_doc_core.py`。

- 检索词：`markdown link reference first definition changed unchanged usage git diff checker`；`Markdown 引用 链接 定义 改指 版本 检查`
- 近邻：[公开结果](https://github.com/commonmark/commonmark-java/blob/main/commonmark-test-util/src/main/resources/spec.txt)。现有 Markdown 规则侧重重复引用定义或静态解析。

## 3. 查找文档移动后改指另一现存文件的相对链接

`relocated_links.py` 配合公共实现 `_doc_core.py`（目录模式）。

- 检索词：`markdown unchanged inline relative link resolves different file when relocated compare directories`；`Markdown 移动 相对 链接 指向 另一个 文件 检测`
- 近邻：[公开结果](https://github.com/Microsoft/vscode-docs/blob/main/docs/languages/markdown.md)。VS Code 可以重写引用路径；本工具报告仍有效但改指其他文件的原链接。

## 4. 查找内容没变但语法高亮标记变化的代码围栏

`fenced_language.py` 配合公共实现 `_doc_core.py`。

- 检索词：`markdown fenced language changed unchanged body git checker`；`Markdown 代码块 语言 标记 内容 不变 对比`
- 近邻：[公开结果](https://github.com/lars-1987/fenced)。fenced 将 Markdown 代码围栏渲染为 HTML；没有看到这一跨版本检测。

## 5. 查找正文不变但由已完成变为未完成的 Markdown 任务

`task_reset.py` 配合公共实现 `_doc_core.py`。

- 检索词：`markdown task checkbox reset unchanged task across revisions detector`；`Markdown 检查任务 已完成 重置 版本 对比`
- 近邻：[公开结果](https://github.com/callumalpass/tasknotes/blob/main/docs/releases/4.3.3.md)。TaskNotes 面向任务管理和主动重置，不对两个文档快照做此报告。

## 6. 查找数据行未移动但表头顺序错位的 Markdown 表格

`table_columns.py` 配合公共实现 `_doc_core.py`。

- 检索词：`markdown table unchanged column header reordered changed interpretation migration checker`；`Markdown 表头 调换 数据行 不变 检测`
- 近邻：[公开结果](https://github.com/heyliamme/csv-semantic-diff)。csv-semantic-diff 比较 CSV，并非 Markdown 原样数据行下的表头错位。

## 7. 查找仍在正文出现但释义改变的 Markdown 缩略语

`abbreviation.py` 配合公共实现 `_doc_core.py`。

- 检索词：`markdown stable abbreviation glossary markdown changed expansion unchanged usages lint`；`Markdown 缩略语 展开 含义 版本 对比`
- 近邻：[公开结果](https://github.com/Python-Markdown/markdown/blob/master/docs/changelog.md)。Python-Markdown 负责渲染扩展，不报告双版本语义漂移。

## 8. 查找 alt 和路径都没变但文件字节已变化的相对图片链接

`image_bytes.py` 配合公共实现 `_doc_core.py`（目录模式）。

- 检索词：`markdown unchanged image alt text but image bytes swapped audit git revision`；`Markdown 图片 路径 alt 不变 文件变更 哈希`
- 近邻：[公开结果](https://github.com/eslint/markdown/blob/main/docs/rules/require-alt-text.md)。ESLint 检查 alt 是否存在；不检查双版本资产内容。

## 9. 查找 AsciiDoc 固定 tag 引用所包含的片段变化

`include_tags.py` 配合公共实现 `_doc_core.py`（目录模式）。

- 检索词：`asciidoc unchanged include line changed tagged snippet diff repository`；`AsciiDoc tag 引用 未变 代码片段 版本 对比`
- 近邻：[公开结果](https://github.com/asciidoctor/asciidoctor/blob/main/lib/asciidoctor.rb)。Asciidoctor 展开 tag；未发现这类给不变引用逐项出报告的比较。

## 10. 查找正文仍引用的 reStructuredText 命名链接改指

`rst_target.py` 配合公共实现 `_doc_core.py`。

- 检索词：`rst same reference target name changed hyperlink across revisions reports unchanged usage`；`reStructuredText 引用目标 变更 比较`
- 近邻：[公开结果](https://github.com/docutils/docutils/blob/master/docutils/docs/ref/rst/restructuredtext.rst)。Docutils 处理单版本目标解析；不比较两版里仍在使用的映射。

## 11. 查找仍被引用但正文改变的单行 Markdown 脚注

`footnote.py` 配合公共实现 `_doc_core.py`。

- 检索词：`markdown footnote label resolves different body across edits audit unchanged references`；`Markdown 脚注 文字 变更 仍引用 比较`
- 近邻：[公开结果](https://github.com/Python-Markdown/markdown/blob/master/docs/extensions/footnotes.md)。Python-Markdown 渲染脚注，不报告两版共同引用的正文漂移。

## 12. 查找不变的 Markdown 图片引用背后的 PNG 画布尺寸变化

`png_shape.py` 配合公共实现 `_doc_core.py`（目录模式）。

- 检索词：`markdown unchanged image dimensions differ when asset replaced github lint`；`Markdown 图片 链接 画布尺寸 变更 检查`
- 近邻：[公开结果](https://github.com/github/docs/blob/main/content/repositories/working-with-files/using-files/working-with-non-code-files.md)。GitHub 可以预览图片差异；未发现从不变文档引用出发检查尺寸的工具。

## 13. 查找带源码哈希标记的示例由同步变为过时

`sample_marker.py` 配合公共实现 `_doc_core.py`（目录模式）。

- 检索词：`markdown example file sample outdated copy compare git checksum marker`；`Markdown 示例 源码 哈希标记 过时 检查`
- 近邻：[公开结果](https://github.com/msynk/git-file-history)。近邻涵盖文件历史或清单校验，未发现检查文档快照中不变示例标记的命令。

## 14. 查找 Markdown 表中同键但不同内容的行发生互换

`duplicate_row_swap.py` 配合公共实现 `_doc_core.py`。

- 检索词：`markdown table row duplicate key swap between revisions unchanged values lint`；`Markdown 表格 重复主键 行交换 检查`
- 近邻：[公开结果](https://github.com/heyliamme/csv-semantic-diff)。近邻 CSV 语义 diff 和 Markdown patch 并非这一判定。

## 15. 查找引用编号仍存在但指向不同内容的文档步骤

`ordinal_drift.py` 配合公共实现 `_doc_core.py`。

- 检索词：`markdown ordered list ordinal references drift after insertion documentation lint`；`Markdown 文档 步骤 编号 改指 对比`
- 近邻：[公开结果](https://github.com/DavidAnson/markdownlint/blob/main/doc/md029.md)。MD029 检查有序列表编号风格，不解析约定标记并跟踪改指。

## 16. 查找 Markdown 引文未变但署名变了的记录

`quote_attribution.py` 配合公共实现 `_doc_core.py`。

- 检索词：`markdown quote attribution swapped across revisions unchanged quote detector`；`Markdown 引文 内容不变 署名 改变 检查`
- 近邻：[公开结果](https://github.com/michal-ciechan/markdown-package/blob/master/docs/investigations/review-comments.md)。近邻版本化审阅锚点和引语核验，不报告双快照不变引文的署名漂移。

## 17. 查找正文相同但等级变化的 GitHub Markdown 提示块

`alert_kind.py` 配合公共实现 `_doc_core.py`。

- 检索词：`markdown alert severity changed unchanged body two revisions GitHub admonition audit`；`Markdown 提示块 等级 内容不变 版本检查`
- 近邻：[公开结果](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax)。GitHub 文档说明提示块渲染，未发现跨快照等级漂移工具。

## 18. 查找摘要不变但默认展开行为变了的 details 块

`details_default.py` 配合公共实现 `_doc_core.py`。

- 检索词：`markdown html details default open changed unchanged summary diff cli`；`Markdown details 默认展开 摘要不变 版本检查`
- 近邻：[公开结果](https://github.com/coatless-quarto/details)。Quarto 扩展生成 details，不做两版默认状态比较。

