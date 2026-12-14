# 离线构建产物核对

工具接受本地 UTF-8 JSON 清单（不是原始压缩包），只读取、不修改输入。每个工具的 `normal` 项是最小清单示例，`expected` 项是对应输出；见 [manifest.json](manifest.json)。摘要等字段视为已经采集的清单值；工具不自行验证摘要。查重记录仅代表公开搜索未找到等价功能，不保证所有项目中不存在。

- [`archive_empty_directory_loss.py`](archive_empty_directory_loss.py)：列出 TAR 转 ZIP 时完全消失的显式空目录。用法：`python3 archive_empty_directory_loss.py 清单.json`。
- [`retry_relocated_output.py`](retry_relocated_output.py)：报告 CI 重试中唯一同散列但跨分片改名的产物。用法：`python3 retry_relocated_output.py 清单.json`。
- [`successful_matrix_missing_download.py`](successful_matrix_missing_download.py)：只找已成功矩阵格中下载列表确实缺失的产物。用法：`python3 successful_matrix_missing_download.py 清单.json`。
- [`sdist_wheel_exec_parity.py`](sdist_wheel_exec_parity.py)：找出源包到轮子时同内容文件丢失执行位。用法：`python3 sdist_wheel_exec_parity.py 清单.json`。
- [`exclusive_roles_same_digest.py`](exclusive_roles_same_digest.py)：按显式互斥角色对报告实际却相同的构建产物。用法：`python3 exclusive_roles_same_digest.py 清单.json`。
- [`checksums_basename_swapped.py`](checksums_basename_swapped.py)：同名发布文件位置未改，但两个目录间内容互换。用法：`python3 checksums_basename_swapped.py 清单.json`。
- [`zip_mode_only_drift.py`](zip_mode_only_drift.py)：在 ZIP 清单中隔离 CRC 与大小均同、Unix 权限位不同的成员。用法：`python3 zip_mode_only_drift.py 清单.json`。
- [`chunk_range_double_claim.py`](chunk_range_double_claim.py)：找出不同分片对同一产物字节区间的重叠声明。用法：`python3 chunk_range_double_claim.py 清单.json`。
- [`wheelhouse_interchange_gaps.py`](wheelhouse_interchange_gaps.py)：按目标标签找公共轮仓转移后丢失的一方独有锁定版本。用法：`python3 wheelhouse_interchange_gaps.py 清单.json`。
- [`shard_retry_checksum_forks.py`](shard_retry_checksum_forks.py)：选定成功尝试后，找出只有失败尝试拥有的预期分片。用法：`python3 shard_retry_checksum_forks.py 清单.json`。
- [`tar_hardlinks_order_inversion.py`](tar_hardlinks_order_inversion.py)：找出原先位于硬链接之前、现在位于之后的现有目标成员。用法：`python3 tar_hardlinks_order_inversion.py 清单.json`。
- [`gzip_header_rename.py`](gzip_header_rename.py)：解压内容摘要相同但 gzip 首成员原文件名头部变动。用法：`python3 gzip_header_rename.py 清单.json`。
- [`unicode_normalization_transition.py`](unicode_normalization_transition.py)：报告同内容路径在两次制作间只改 Unicode 规范化形式。用法：`python3 unicode_normalization_transition.py 清单.json`。
- [`casefold_merge_only.py`](casefold_merge_only.py)：报告单独清单无冲突、合并时新增的大小写折叠冲突。用法：`python3 casefold_merge_only.py 清单.json`。
- [`symlink_reroute_same_payload.py`](symlink_reroute_same_payload.py)：链接文本改了但解引用产物内容相同的改道清单。用法：`python3 symlink_reroute_same_payload.py 清单.json`。
- [`zip_repackaged_extension_mismatch.py`](zip_repackaged_extension_mismatch.py)：只报约定扩展名变化但完整 ZIP 目录清单不变的发布物。用法：`python3 zip_repackaged_extension_mismatch.py 清单.json`。
- [`version_change_reused_cache.py`](version_change_reused_cache.py)：标识输入不变但工具换版后仍复用旧缓存输出的构建步。用法：`python3 version_change_reused_cache.py 清单.json`。
- [`stage_retained_file_drift.py`](stage_retained_file_drift.py)：按阶段声明的保留文件排除预计变化，查找意外残留的上步产物。用法：`python3 stage_retained_file_drift.py 清单.json`。
