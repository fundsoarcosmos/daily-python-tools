# 表格交接专项审计（18 个）

每个脚本只读 UTF-8 CSV/TSV：按扩展名选择逗号或 Tab，首行为唯一表头，以指定主键匹配，输出 JSON。它们是专项规则，不是通用差分或完整数据质量保证；金额比较只使用有限十进制值。测试：`python3 -m unittest discover -s tools/tabular -p 'test_*.py'`（如果当前在本目录，可用 `python3 -m unittest -q`）。

示例：`python3 pair_swap.py 旧.csv 新.csv 订单号 外部编号`。各脚本的 `--help` 给出参数。

逐项通过公开 GitHub 网页索引做中英文功能检索并查看相邻资料。以下未发现可直接运行的等价专项实现；搜索不涵盖私有或未索引代码，不作全 GitHub 唯一性保证。

| 工具 | 中文关键词 | 英文关键词 | 最接近的公开项目及差别 |
|---|---|---|---|
| [pair_swap](pair_swap.py) | 次级唯一标识 双记录 互换 | CSV diff two records swap unique secondary identifiers reciprocal compare | [公开结果](https://github.com/wrinfotel/csvdiff)：普通主键差异不会合并报告保持唯一的两条反向互换。 |
| [label_reuse](label_reuse.py) | 相同唯一标签 改绑 记录键 | CSV export label reuse old stable IDs same unique label reassignment | [公开结果](https://github.com/HumanSignal/label-studio/blob/develop/label_studio/io_storages/base_models.py)：Label Studio 源码展示标注存储，不是两份快照的唯一标签改绑审计。 |
| [partition_move](partition_move.py) | 主键业务值不变 仅交付分区迁移 | CSV compare only partition path changed business fields unchanged audit | [公开结果](https://github.com/thegreyedbook/csvCompare)：普通差分会显示字段改变，但不单独要求全部业务字段未变。 |
| [sentinel_takeover](sentinel_takeover.py) | 原始实值被哨兵文本替换 | CSV migration different nonempty values become a shared null sentinel comparison | [公开结果](https://gist.github.com/YospGeng/a3929a421b85db267c1a4e2acd684751)：资料解释 CSV 行身份；本工具明确对比非空业务值是否改成指定哨兵。 |
| [normalized_split](normalized_split.py) | Unicode NFC 旧组拆分 同构字符串 | CSV compare detect original group splits into Unicode NFC equivalent raw spellings | [公开结果](https://github.com/unicode-org/icu/blob/main/docs/design/normalization/custom.md)：ICU 规范化定义本身不分析旧版一致组在新版如何分裂。 |
| [identifier_collapse](identifier_collapse.py) | 科学计数法 不同数字标识 合并 | CSV compare Excel scientific notation collision old IDs become same token | [公开结果](https://github.com/thegreyedbook/csvCompare)：普通差分不将不同历史 ID 映射到同一新版科学计数文本后成组报告。 |
| [unit_scale_drift](unit_scale_drift.py) | 统一数值倍率 单位漂移 | CSV compare detect all values scale exact unit conversion multiplier two snapshots | [公开结果](https://github.com/thegreyedbook/csvCompare)：普通差分没有要求整组至少两条且共同符合给定倍率。 |
| [cross_release_payload_clone](cross_release_payload_clone.py) | 已移除行签名 新键复用 | CSV compare detect new ID reuses deleted record business signature | [公开结果](https://github.com/thegreyedbook/csvCompare)：普通差分把新增和删除分别列出；本工具按指定签名关联。 |
| [implied_label_fill](implied_label_fill.py) | 向下填充旧标签 推定新增 | CSV diff recognize grouped label fill-down propagation from blank previous row | [公开结果](https://github.com/wrinfotel/csvdiff)：逐格差分不会按旧版物理行序验证向下填充来源。 |
| [stable_date_flip](stable_date_flip.py) | 日期日月对调 稳定主键 | CSV compare swapped day month across two snapshots stable ID | [公开结果](https://github.com/Mudkipboo/CSV-diff-viewer)：可视差分不要求年份一致并检查日月精确对换。 |
| [retired_id_in_label](retired_id_in_label.py) | 退役主键 成为新版标签 | CSV retired key reused as changed label in new export | [公开结果](https://github.com/thegreyedbook/csvCompare)：逐格差异不把消失的旧主键与新标签联系起来。 |
| [reused_key_after_gap](reused_key_after_gap.py) | 三版导出 中途缺失 主键复用 | three CSV snapshots detect missing then reused ID stable identifier | [公开结果](https://github.com/Mudkipboo/CSV-diff-viewer)：通用双文件差分不观察中间快照缺失后的键复用。 |
| [unchanged_token_locale](unchanged_token_locale.py) | 相同字面值 地区小数解释改变 | unchanged CSV locale numeric token cross-version ambiguity same raw token | [公开结果](https://github.com/MetaCSV/MetaCSV/blob/main/README.asciidoc)：MetaCSV 描述元数据与互操作；本工具报告相同文字按两种规则得出不同数量。 |
| [all_zero_to_blank](all_zero_to_blank.py) | 零值变空 非零不变 | CSV export diff exactly zero values become blanks nonzero unchanged | [公开结果](https://github.com/KanadeK/csv-bagdiff)：多集差分不要求零变空且同列有未变的非零对照。 |
| [pair_dependency_break](pair_dependency_break.py) | 组内函数依赖 单条类别改变 | CSV compare functional dependency isolated one row category drift within stable group | [公开结果](https://github.com/thegreyedbook/csvCompare)：逐格差分不判断稳定组内旧函数依赖仅遭单条破坏。 |
| [run_boundary_swap](run_boundary_swap.py) | 组成员不变 首条记录改变 | compare CSV grouping first record changed same group members reorder | [公开结果](https://github.com/pandas-dev/pandas/blob/main/doc/source/user_guide/groupby.rst)：pandas 提供分组首行操作，不比较两个版本同成员但首键变化。 |
| [compensated_offset](compensated_offset.py) | 同组两条变动 正负抵消 | CSV reconciliation grouped equal opposite delta hides two record changes | [公开结果](https://github.com/KanadeK/row-reconcile)：通用主键核对不专门寻找同组恰好两条金额抵消。 |
| [split_boundary_crossing](split_boundary_crossing.py) | 复合键同串不同字段边界 | CSV keyed composite serialized collision same output changed field boundary | [公开结果](https://github.com/apache/commons-csv/blob/master/src/main/java/org/apache/commons/csv/CSVRecord.java)：Commons CSV 提供记录字段解析，不分析复合键拼接串不变与组成分界变化。 |

