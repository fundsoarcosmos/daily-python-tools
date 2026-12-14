# 109 个中文 Python 小工具

这是一批用 Python 标准库编写的本地命令行工具。每个工具有单独的入口，尽量把问题缩小到一种明确的交接或版本变化场景。输入格式、用法和适用范围见各目录的中文说明。

| 目录 | 工具数 | 用途 |
|---|---:|---|
| [docs](tools/docs/) | 18 | 文档与 Markdown 版本核对 |
| [tabular](tools/tabular/) | 18 | CSV/TSV 导出差异与交接 |
| [locale](tools/locale/) | 18 | 本地化与编辑交接 |
| [build](tools/build/) | 18 | 构建产物、分片与重试清单 |
| [research](tools/research/) | 18 | 数据整理与复现记录 |
| [media](tools/media/) | 18 | 媒体制作与交付清单 |
| [refs](tools/refs/) | 1 | 正文引用未改时识别 DOI 改指 |

从仓库根目录运行 `python3 tools/verify.py` 可核对整个工具集。从各工具所在目录运行 `python3 文件名.py --help`。工具返回码和输出因用途而异，请先看所在目录的例子。工具只处理本地输入，不需要 API 密钥。

选题阶段逐项搜索了公开 GitHub 上的同类实现；各目录保留了查重记录。结果只表示在所查范围内未找到等价工具，不意味着 GitHub 上绝对没有。原先单独提交的 CSV 列值频次统计工具不计入本批 109 个。
