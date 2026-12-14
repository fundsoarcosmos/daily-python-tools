# 研究复现与数据整理

这 18 个工具均为独立 Python 3 命令行程序，使用标准库，读取 UTF-8 JSON，并以 JSON 输出。可以运行 `python3 工具.py --help` 查阅输入字段，或用 `python3 工具.py --self-test` 自测。发现项不改变输入文件。结果用于复核，不是统计显著性或独创性的证明。

- [断点续跑种子配置漂移](seed_resume.py)：对象，runs 每项是 {lineage,segment,seed,params}，seed 为整数。
- [识别新增可成对比较的评估样本](newly_paired.py)：对象，models 是两个模型名；before/after 每项是 [样本名,模型名]，报告导致新增配对的原缺方。
- [核对固定种子抽样名单重排](sample_reorder.py)：对象，before/after 是同一批唯一字符串标识的两个排列；seed 与 size 为整数。
- [核查纯重排导致的去重代表换人](dedup_survivor.py)：对象，before/after 是 [组标识,记录标识] 列表，记录标识唯一。
- [验证交叉验证折号是否只是改名](fold_rename.py)：对象，before/after 是 样本→折号 的映射；折号为字符串。
- [定位相邻闭区间造成的事件重复归窗](boundary_double.py)：对象，windows 为 [窗口名,开端,结尾]，events 为 [事件名,整数时间]。
- [检测恢复后的重叠步数值冲突](step_disagree.py)：对象，rows 为 [片段,全局步,指标名,十进制数值]，tolerance 可选且非负。
- [查找不改标签名却改变祖先路径的分类](taxonomy_reparent.py)：对象，before/after 字典键为稳定标签码，值为 [标签名,上级码或 null]。
- [找出配对覆盖限制引起的名次反转](coverage_parent.py)：对象，a/b 各为 样本标识→十进制分数 对象；仅报告严格名次反转。
- [量化排除瀑布图的顺序敏感性](first_failure_order.py)：对象，order 为判据优先序；failures 是 样本名→失败判据数组 对象。
- [核查同周期采样组的时间格点偏移](cadence_phase.py)：对象，period 为正整数，groups 为 名称→整数时间列表；至少两个观测才比较。
- [定位 Python 实验分组键的布尔数值合并](bool_key_collision.py)：对象，rows 为 [记录标识,原始 JSON 标量分组键]，只报告布尔和数值混分组。
- [找出报告四舍六入五成双产生的假并列](rounded_ties.py)：对象，digits 为小数位数，scores 为 名称→原始十进制数值 对象。
- [逐层核对计划对照组是否有观测](contrast_missing.py)：对象，treatment/control 为组名；strata 为预注册层名数组；rows 为 [层,组]。
- [把参数网格缺跑项按相邻索引连片](nonrectangular_holes.py)：对象，axes 是各参数的有序字符串取值数组；done 是执行过的坐标数组。
- [核对离线复跑同可见延迟下的可用性翻转](first_observed_future.py)：对象，lag 为允许迟到量；before/after 字典值是 [发生时刻,首次可读时刻] 整数，事件身份及发生时刻必须相同。
- [找出同一检查点内容被标为不同训练轮次](duplicate_checkpoint_claim.py)：对象，rows 为 [实验谱系,文件散列,轮次,标签]；输入散列为已计算的非空字符串。
- [审计同一盲评者是否见过重叠原文片段](overlap_offsets.py)：对象，rows 为 [评审,原文标识,题目,起始偏移,结束偏移]；半开区间。

## 公开 GitHub 查重记录

针对每个操作行为做了中英文关键词公开 GitHub 搜索，并打开相近结果检查。在检索范围内没有发现能直接替代对应检查的实现；这不保证 GitHub 全站不存在同类。关键词、相近项目和区别见 [manifest.json](manifest.json)。

