# 本地化与字幕交接：18 个独立工具

这组脚本只读 UTF-8 JSON 文件，不联网，不覆盖输入。字幕、XLIFF 和 PO 相关脚本接收编辑器或导出端归一后的记录；不直接解析这些文件格式。运行 `python3 脚本.py --help` 查看输入结构。输出 JSON 数组（没有发现时为 `[]`），非法输入退出码 2。示例见 `fixtures.json`，可用 `python3 test_locale.py` 运行命中、不命中、非法输入三类用例。

查重涵盖 GitHub 域名的公开搜索；GitHub 代码搜索部分请求用户侧遇到限流，使用公开索引补充。以下仅表示本轮用列出的关键词未找到实际流程等价的实现，不是 GitHub 上绝对不存在的证明。

## 1. [`xliff-nobreak-edge.py`](xliff-nobreak-edge.py)

找出 XLIFF 占位符两侧不可断空格在译文中被替换的位置。

- 输入：JSON 手工导出：每行 id、src、dst；占位符用 {name}。仅判断每侧是否紧邻 U+00A0 或 U+202F。
- 搜索词："placeholder" "wrap" "XLIFF" "adjacent" translator "no-break"；找出 XLIFF 占位符两侧不可断空格在译文中被替换的位置。
- 相近结果：[GitHub](https://github.com/xulihang/BasicCAT-docs/blob/master/source/translatingFiles.rst)。CAT 翻译文件流程，不是占位符相邻不换行空格两侧的差异报告。

## 2. [`segment-id-content-swap.py`](segment-id-content-swap.py)

定位同文复用下 XLIFF 导出稳定编号之间的译文互换。

- 输入：JSON 对象含 before、after；每项 id、src、dst。只报告同源文本且两条不同译文明显互换。
- 搜索词："XLIFF" "segment id" "duplicate source" "reordered" migration audit；定位同文复用下 XLIFF 导出稳定编号之间的译文互换。
- 相近结果：[GitHub](https://github.com/maxprograms-com/OpenXLIFF)。支持创建、合并、校验 XLIFF；未见在两个导出中查同文异译编号对换。

## 3. [`cue-split-silent-gap.py`](cue-split-silent-gap.py)

发现同文拆分字幕时新增的空屏间隙。

- 输入：JSON 有 before、after，均为数组；每项 start、end 是整数毫秒，text 是文字。只查边界完全保留且按空白归一后正文一致的拆分。
- 搜索词："subtitles" "split cue" "same words" "gaps" "compare" SRT；发现同文拆分字幕时新增的空屏间隙。
- 相近结果：[GitHub](https://github.com/SubtitleEdit/subtitleedit/issues/14962)。讨论字幕拆分操作和断行，不比较同文拆分前后新增空屏区间。

## 4. [`speaker-alias-partial-rollout.py`](speaker-alias-partial-rollout.py)

检查字幕说话人别名在同一段落内是否只改了一半。

- 输入：JSON 有 aliases（旧名到新名）和 cues（section、speaker）；只报告同一 section 中新旧名并存的组。
- 搜索词："subtitles" "speaker prefix" "renamed speaker" "alias" audit SRT；检查字幕说话人别名在同一段落内是否只改了一半。
- 相近结果：[GitHub](https://github.com/CrispStrobe/CrispASR/releases)。支持字幕说话人标签，不查明确别名更名后同段落混用。

## 5. [`placeholder-isolate-scope.py`](placeholder-isolate-scope.py)

找出双向文字译稿里方向隔离符吞入占位符之外的正文。

- 输入：JSON 数组，每项 id、text；检查直接包含单独一个 {name} 的 U+2066–U+2068…U+2069，报告同层还包入可见字符的情况。
- 搜索词："translation" "bidi control" "isolate" "boundary" "placeholder" check；找出双向文字译稿里方向隔离符吞入占位符之外的正文。
- 相近结果：[GitHub](https://github.com/DeepL/deepl-cli/blob/main/CHANGELOG.md)。有 ICU 与占位符结构检查；所见说明未识别占位符的方向隔离范围过宽。

## 6. [`glossary-exemption-collision.py`](glossary-exemption-collision.py)

发现同一译文在例外场景合法、在普通场景偷带禁词。

- 输入：JSON 含 rules（term、allowed_contexts）和 rows（id、context、target）。仅提示存在已放行的完全相同译文且当前语境不在白名单的项。术语按区分大小写的子串查找。
- 搜索词："translation" "term" "forbidden" "except" "context" "glossary" lint identical target；发现同一译文在例外场景合法、在普通场景偷带禁词。
- 相近结果：[GitHub](https://github.com/jimmysu0309/shinkansen/blob/main/README.en.md)。扫描禁词泄漏，不对比同译文在例外场景合法、普通场景违规的记录对。

## 7. [`context-comment-stale-approval.py`](context-comment-stale-approval.py)

找出源文、译文均未改而语境备注改变的已审译稿。

- 输入：JSON 对象含 before、after，两者都按键映射到条目；条目含 source、target、context、status。新旧状态都是 approved 才提示。
- 搜索词："localization" "CSV" "comment changed" "translation unchanged" "context" QA；找出源文、译文均未改而语境备注改变的已审译稿。
- 相近结果：[GitHub](https://github.com/weblateorg/weblate)。翻译平台支持翻译和审阅；本次未发现专门用于比对交接快照中仅语境备注变、译文仍审批的检测。

## 8. [`menu-accelerator-state-witness.py`](menu-accelerator-state-witness.py)

发现菜单翻译助记键冲突并列出真实可同时出现的状态。

- 输入：JSON 含 items（id、menu、accelerator、states）。states 是已枚举可见状态，空列表为从不出现，按菜单匹配并忽略键大小写。
- 搜索词："localization" "accelerator" "same action" "mutually exclusive" menu conflicts；发现菜单翻译助记键冲突并列出真实可同时出现的状态。
- 相近结果：[GitHub](https://github.com/microsoft/microsoft-ui-reactor/blob/main/docs/guide/commanding.md)。在界面层绑定操作和助记键，不输出已枚举共存状态下的冲突证据。

## 9. [`tm-obsolete-lineage-reuse.py`](tm-obsolete-lineage-reuse.py)

发现翻译记忆回填记录的唯一来路已废弃。

- 输入：JSON 有 tm（locale、source、target、status）和 delivered（同前三字段，另有 id、origin）。只查 origin 为 memory，且精确匹配记录全部 obsolete 的项。
- 搜索词："translation memory" "backfill" "obsolete" "reviewed" "source hash" QA；发现翻译记忆回填记录的唯一来路已废弃。
- 相近结果：[GitHub](https://github.com/DeepL/deepl-cli/blob/main/CHANGELOG.md)。有翻译回填状态管理，不对照 TM 中同源同译来路是否全部废弃。

## 10. [`plural-index-cycle.py`](plural-index-cycle.py)

找出复数译稿各索引文字发生整组循环位移的项目。

- 输入：JSON 数组，每项 id、before、after。before/after 是从索引 0 开始的字符串数组。空译文或重复译文不报告。
- 搜索词："PO" "plural" "singular" "rotated" "msgstr" audit swapped；找出复数译稿各索引文字发生整组循环位移的项目。
- 相近结果：[GitHub](https://github.com/DeepL/deepl-cli/blob/main/CHANGELOG.md)。有 PO 复数解析和保留选项，不定位两版不同译文索引的整组旋转。

## 11. [`caption-region-overlap-regression.py`](caption-region-overlap-regression.py)

比较字幕轨道版本，定位因区域重分配才发生的同屏字幕竞争。

- 输入：JSON 含 before、after，均是按稳定 cue id 映射的对象，每项 start、end 为毫秒，region 为布局区域；只判旧版区分开的时间重叠。
- 搜索词："WebVTT" "overlap" "region" "move" compare "cue identifier"；比较字幕轨道版本，定位因区域重分配才发生的同屏字幕竞争。
- 相近结果：[GitHub](https://github.com/oxideav/oxideav-subtitle)。提供多字幕格式编解码；未见按稳定 cue ID 比较两个版本并追溯区域重分配造成的竞争。

## 12. [`same-text-offset-steps.py`](same-text-offset-steps.py)

在两版字幕中找出文字没变但整体延迟突然跳变的分界。

- 输入：JSON 含 before、after 两个数组，条目 id、start、end、text，时间为整数毫秒。仅把严格同文且起止同移作为证据；需要各侧至少两个连续同偏移的 cue。
- 搜索词："SRT" "cumulative" "drift" "short gap" "same text" compare subtitle；在两版字幕中找出文字没变但整体延迟突然跳变的分界。
- 相近结果：[GitHub](https://github.com/xuminic/subsync)。让字幕与视频时间轴同步，不凭两版字幕同文同移的连续证据定位分段偏移。

## 13. [`unit-placeholder-binding-swap.py`](unit-placeholder-binding-swap.py)

发现翻译改序之后单位仍齐全、却绑定到另一个数值占位符。

- 输入：JSON 有 rows（id、src、dst）以及 units（精确单位符号数组）。只检查 {变量} 后紧接单位；多次出现同变量的条目不猜绑定。
- 搜索词："localization" "placeholder reordered" "unit" "value" "adjacent" swapped；发现翻译改序之后单位仍齐全、却绑定到另一个数值占位符。
- 相近结果：[GitHub](https://github.com/DeepL/deepl-cli/blob/main/CHANGELOG.md)。验证占位符结构和可重排选择器；未见核对数量变量与单位的整组互换，即使占位符和单位清单均未增删。

## 14. [`silent-fallback-blocker.py`](silent-fallback-blocker.py)

定位原先的语言回退被新加入的空白译文截断的键。

- 输入：JSON 含 before、after，均按语言到键值映射，另有首次优先的 chain 和 keys。回退以键是否存在为准，空串也会阻断；不模拟其他策略。
- 搜索词："translation" "same key" "blank" "fallback" "whitespace only" locales snapshot compare；定位原先的语言回退被新加入的空白译文截断的键。
- 相近结果：[GitHub](https://github.com/app.nodaro.ai/app.nodaro.ai/blob/main/docs/deployment.md)。单快照在加载前拒绝空覆盖，不复现两版目录存在键优先的回退遮断。

## 15. [`review-notes-roundtrip-orphan.py`](review-notes-roundtrip-orphan.py)

找出译稿回传后译文虽保留、待答审阅意见却丢失的条目。

- 输入：JSON 含 sent、returned（键到条目）；条目有 target、comments，意见含 id、state。只查发出时 open 且未回传 ID 的意见。
- 搜索词："localization" "QA" "required" "reviewer comment" "round-trip" CSV handoff；找出译稿回传后译文虽保留、待答审阅意见却丢失的条目。
- 相近结果：[GitHub](https://github.com/hoshF/ilyenkov-translation-workflow/blob/main/translation/ARTICLE_TRANSLATION_WORKFLOW.md)。翻译审阅工作流说明；未见同译文回传中待答意见唯一 ID 缺失的快照检查。

## 16. [`refrain-linebreak-instability.py`](refrain-linebreak-instability.py)

发现相同字幕复句在同一说话人和版式预算下反复换行不一致。

- 输入：JSON 数组，每项 id、speaker、budget、text；单个空白序列作分词。同文、同一版式预算、同一说话人，才对比词间断行。
- 搜索词："subtitles" "line break" "repeated cue" "inconsistent" glossary QA；发现相同字幕复句在同一说话人和版式预算下反复换行不一致。
- 相近结果：[GitHub](https://github.com/vcb-s/VCB-S_Collation/blob/master/%E5%AD%97%E5%B9%95%E5%92%8C%E5%AD%97%E4%BD%93%E5%8C%85%E6%A3%80%E6%9F%A5%E8%A7%84%E8%8C%83.md)。字幕质量检查规范；未见按说话人、版式预算和词序分组，报告同复句断行变体。

## 17. [`catalog-canonical-byte-drift.py`](catalog-canonical-byte-drift.py)

列出已审批的本地化键在源文不变时仅因 Unicode 规范化造成的译文散列变化。

- 输入：JSON 含 before、after（稳定键到 source、target、approved 条目，approved 为布尔值）。仅比较两个均已审批且 NFC 相等的不同译文。
- 搜索词："localization" "changelog" "hidden characters" "source unchanged" unicode normalization；列出已审批的本地化键在源文不变时仅因 Unicode 规范化造成的译文散列变化。
- 相近结果：[GitHub](https://github.com/s1f102500012/LibraryOfRuina/blob/master/docs/%E5%9B%9B%E8%AF%AD%E6%9C%AC%E5%9C%B0%E5%8C%96%E9%80%9A%E7%94%A8%E8%A7%84%E8%8C%83.md)。本地化规范，不是在双审批且源文不变的快照下比较 NFC 等价和实际字节散列。

## 18. [`regional-fallback-source-lineage.py`](regional-fallback-source-lineage.py)

检查区域目录回退到父语言时有没有继承错误的源文版本。

- 输入：JSON 有 chain（区域到根语言）、catalogs（语言到键到 source_rev、value）、expected（键到期望源文版本）。只判断第一条命中的非首选语言。
- 搜索词："localization" "same key" "language fallback" "different source" "parent locale" audit；检查区域目录回退到父语言时有没有继承错误的源文版本。
- 相近结果：[GitHub](https://github.com/CodeFlow26/worldmonitor_v)。描述本地化回退加载，未见按命中的父语言记录核对源版本来路。
