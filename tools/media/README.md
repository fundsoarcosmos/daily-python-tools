# 影视交接清单工具（18 个）

独立 Python 3 脚本，只使用标准库。输入为 UTF-8 JSON 清单；不会读取或修改影音文件。区间左闭右开（含开始，不含结束）。用 `python3 脚本名.py --example` 输出示例、`python3 脚本名.py --self-test` 自测，或 `python3 脚本名.py 示例.json` 检查清单。退出码 0 为无异常，1 为发现问题，2 为输入错误或自测失败。

## 1. 换源后裁剪窗口越界

- 脚本：[`crop_raster_regression.py`](crop_raster_regression.py)
- 用途：检查先前合法、换到较小光栅后才越界的像素矩形。只接受同坐标系，旋转应预先处理。
- 查重：`取景裁剪跨版本越界 开源 影片 剪辑 清单`；`editor crop keyframes source dimensions change pixel region clipped revision manifest`。
- 近似项目：[查看源码或说明](https://github.com/palmier-io/palmier-pro/blob/main/Sources/PalmierPro/Agent/Tools/ToolDefinitions.swift)。提供静态裁剪与关键帧编辑；未见比较换源前后并单独报新增越界。

## 2. 素材解释帧率变化造成长度漂移

- 脚本：[`interpreted_rate_drift.py`](interpreted_rate_drift.py)
- 用途：保持同一段源帧数，按原、新解释帧率计算输出帧上的精确长度漂移；并非检测文件的真实帧率。
- 查重：`帧率误解移交 开源 影片 剪辑 清单`；`editing footage interpreted fps expected cut length drift export edit manifest compare`。
- 近似项目：[查看源码或说明](https://github.com/thejunglefruit/edit-as-data)。检查媒体供给和实际帧对齐；未见把相同素材帧数分别按两次解释速率比较。

## 3. 遮幅修订压住原本可见的图形

- 脚本：[`matte_overlay_regression.py`](matte_overlay_regression.py)
- 用途：比较同一图形包围盒在旧、新可见画面内的可见面积，报告丢失大于阈值的图形；不识别字幕或实际图像。
- 查重：`遮幅区字幕风险 开源 影片 剪辑 清单`；`edit revision title safe overlay bounding box letterbox region compare subtitle excluded graphics`。
- 近似项目：[查看源码或说明](https://github.com/ConformLabs/surehand-mcp)。逐帧检测 AE 图层的绝对安全区；本工具仅比两版遮幅对同一个图形造成的新增可见面积损失。

## 4. 多机位角位编号没变但素材错接

- 脚本：[`multicam_angle_alias.py`](multicam_angle_alias.py)
- 用途：按事件编号匹配两份剪辑决策，仅指出角位编号不变但两次映射指向不同源素材的事件。
- 查重：`多机位角位重映射 开源 影片 剪辑 清单`；`multicam angle order renumber unchanged edit source clip wrong angle detection revision`。
- 近似项目：[查看源码或说明](https://github.com/simon-lowes/montage)。含多机位编辑器；未见对角位编号保持不变的切点做跨版本素材换绑诊断。

## 5. 变速镜头的过渡预留不足

- 脚本：[`retime_handle_budget.py`](retime_handle_budget.py)
- 用途：在离散的源帧坐标上按进、出区间相邻两个关键帧的斜率线性外推过渡；支持反放，超出源边界即报告。
- 查重：`变速镜头可用范围 开源 影片 剪辑 清单`；`retime edit keyframe reserve source handles for dissolves detect overshoot timeline`。
- 近似项目：[查看源码或说明](https://github.com/thejunglefruit/edit-as-data)。提示镜头要求的时间超过素材；未见按倒放/变速关键帧外推过渡预留。

## 6. 双系统拍板基线被更换

- 脚本：[`slate_baseline_shift.py`](slate_baseline_shift.py)
- 用途：本工具比较同一场记板在两个交接版本中声画锚点偏差，并排除只发生在两轨同时平移的情况，不对媒体做自动同步。
- 查重：`双系统同步漂移 开源 影片 剪辑 清单`；`dual-system sound clapper drift two sync anchors compare camera recorder slate manifest`。
- 近似项目：[查看源码或说明](https://github.com/tin2tin/Audio_Sync_Tools)。对媒体自动找同步，未见基于两份场记快照识别已记录偏移的变化。

## 7. 跨目的地复用的交付别名错指剪辑

- 脚本：[`delivery_alias_mixup.py`](delivery_alias_mixup.py)
- 用途：同一个交付别名同时出现于多个目的地时，按每个目的地单独声明的应交剪辑检查实际映射。相同剪辑的合法复用不报。
- 查重：`平台交付别名交叉串线 开源 影片 剪辑 清单`；`video archival deliverables ISO territory platform alias delivery filename semantic metadata same basename conflicting cut ID two destinations`。
- 近似项目：[查看源码或说明](https://github.com/Georgie995/manifest-doctor)。解释实际文件清单路径冲突；不针对不同目的地同一业务别名到剪辑版号的语义串线。

## 8. 代理和原片的旋转解释不一致

- 脚本：[`proxy_rotation_disagreement.py`](proxy_rotation_disagreement.py)
- 用途：以代理与原片明确声明的显示方向差异，求两者应用旋转与像素长宽比后的画面比例；排除允许的等效缩放，不读取媒体。
- 查重：`代理原片声明矛盾 开源 影片 剪辑 清单`；`proxy manifest original full raster crop orientation audio track contradiction editorial media ingest`。
- 近似项目：[查看源码或说明](https://github.com/samuelgursky/davinci-resolve-mcp/blob/main/resolve-advanced/server/editorial.mjs)。通过交接清单支持保形；未见同时使用代理旋转烘焙声明和原片像素比例验证配对。

## 9. 只找时间线上看不出的滑移剪辑

- 脚本：[`timeline_slip_only.py`](timeline_slip_only.py)
- 用途：从两版剪辑列表中筛出轨道、时间线区间和源素材不变，但同长源区间前后等量滑动的事件。
- 查重：`巡检滑移镜头 开源 影片 剪辑 清单`；`edit decision lists identify slip edits same sequence interval shifted source compare source ranges`。
- 近似项目：[查看源码或说明](https://github.com/leancoderkavy/premiere-pro-mcp/blob/main/src/tools/advanced.ts)。支持执行并验证单次源裁剪；未见只从两份交接快照筛出纯滑移。

## 10. 派生交付物仍绑定已替换母版

- 脚本：[`rendition_parent_staleness.py`](rendition_parent_staleness.py)
- 用途：按依赖链追溯每个派生件，列出不在本交付路线指定母版中的最终来源；同时识别缺失父版本和依赖循环，不能冒充真实性验证。
- 查重：`母版派生谱系断环 开源 影片 剪辑 清单`；`media encoding delivery manifest provenance versions detect orphan derivative revision stale lineage`。
- 近似项目：[查看源码或说明](https://github.com/starreel/starreel-mcp/blob/main/SKILL.md)。用冻结快照登记交付并防止交付依据漂移；这里检查按路线规定的多级当前母版根与清单实录是否冲突。

## 11. 片尾字幕修订后个人姓名累计曝光不足

- 脚本：[`credit_exposure_regression.py`](credit_exposure_regression.py)
- 用途：按姓名稳定编号合并可见时间段，比较旧、新剪辑，找出本来达标、现在累计曝光不足的名字。
- 查重：`片尾名单停留债务 开源 影片 剪辑 清单`；`credit roll per-person visibility seconds window compared two versions minimum readable exposure credit shared”;”`。
- 近似项目：[查看源码或说明](https://github.com/candyandy951/ae-csv-to-credits)。由 CSV 生成字幕条目；不比较同一姓名在两版片尾中的实际可见区间并做并集。

## 12. 广告断点从安全间隙移动进保护段

- 脚本：[`break_marker_intrusion.py`](break_marker_intrusion.py)
- 用途：检查同名同保护段的新旧时码，报告只有新版断点进入保护段的情况；半开区间，开始帧属于保护段，结束帧不属于。
- 查重：`广告禁切位检查 开源 影片 剪辑 清单`；`broadcast break marker moving inside protected scene new cut timeline revision check`。
- 近似项目：[查看源码或说明](https://github.com/mackandall/jellyfin-plugin-comskip-segments)。自动寻找节目广告段；没有依据用户定义的保护段比对两次剪辑的断点新侵入。

## 13. 两级下混让指定录音在监听中抵消

- 脚本：[`dialogue_polarity_projection.py`](dialogue_polarity_projection.py)
- 用途：把指定声源经声道导向表与监听折叠表做两次线性映射，仅在正负路径确实互抵后报警；不分析媒体波形。
- 查重：`折叠导向左右合成抵消 开源 影片 剪辑 清单`；`audio matrices consecutive downmix cancel designated dialogue source opposite polarity downstream monitor layout`。
- 近似项目：[查看源码或说明](https://github.com/kajisho5/ffmpeg-skill/blob/main/scripts/audio.py)。应用固定下混配方处理真实媒体；不把编辑手工声明的两级矩阵传播到指定对白声源上以定位抵消。

## 14. 授权时间段之外的转场预留

- 脚本：[`stock_consent_handles.py`](stock_consent_handles.py)
- 用途：源素材授权为可用帧区间。只报告可见区间已完整获准、但扩大到转场预留后才越过同一完整获准连续区间的镜头；不给法律意见。
- 查重：`镜头授权时间裁剪 开源 影片 剪辑 清单`；`stock footage license allowed time span compare timeline source edits handles editorial`。
- 近似项目：[查看源码或说明](https://github.com/shutterstock/public-api-javascript-sdk/blob/master/docs/VideosApi.md)。选择或购买素材许可；不核对已提供的时间范围与编辑转场帧预留相交。

## 15. 封面时间戳仍有效却已指向另一镜头

- 脚本：[`poster_timestamp_source_shift.py`](poster_timestamp_source_shift.py)
- 用途：按时间线取海报帧并计算实际源帧，只检测旧、新都唯一匹配的海报点；线性正速、倒速或静帧，忽略多轨冲突。
- 查重：`视频海报时移 开源 影片 剪辑 清单`；`video poster timestamp still in timeline but different source scene after edit revision audit`。
- 近似项目：[查看源码或说明](https://github.com/EddieViz/hyperframes-101/blob/main/skills/short-form-video/SKILL.md)。说明原时间定位与剪辑时间定位偏移；未见检查两份剪辑中相同海报点解析到的素材帧是否被换掉。

## 16. 冻结画面最后一帧悄然换成了相邻帧

- 脚本：[`freeze_donor_boundary.py`](freeze_donor_boundary.py)
- 用途：比较事件同素材的冻结帧在两版素材所选区间中是否仍引用原边界帧；稳定事件编号由操作者提供。
- 查重：`静帧跨剪切复用 开源 影片 剪辑 清单`；`freeze frame source donor frame accidentally changed clip edit revision trim freeze reference`。
- 近似项目：[查看源码或说明](https://github.com/XIANGDEEN/cutlist-editor)。提供剪辑操作；未见区分手工保持冻结帧与冻结端点随素材裁剪漂移。

## 17. 转场长度没变却交换了进出素材

- 脚本：[`transition_donor_swap.py`](transition_donor_swap.py)
- 用途：找出两版同长度转场中，来路和去路素材正好对调的事件；仅报确切互换，不报单边替换。
- 查重：`镜头重叠素材错位 开源 影片 剪辑 清单`；`EDL transition overlap refers two sources compare revised source handles`。
- 近似项目：[查看源码或说明](https://github.com/leancoderkavy/premiere-pro-mcp/blob/main/src/tools/advanced.ts)。能改动转场附近的素材边界并验证变更；未见对两份转场清单保持同长度的来路与去路互换进行诊断。

## 18. 旁白录音在互斥场景被意外复用

- 脚本：[`voice_take_scene_clash.py`](voice_take_scene_clash.py)
- 用途：找出同一录音编号被两个明确互斥的场景采用的情况；并非语音指纹去重，允许预先声明的特定配对复用。
- 查重：`旁白录制源洞察 开源 影片 剪辑 清单`；`voiceover delivery takes spoken source line reused multiple scenes recording gap editorial manifest`。
- 近似项目：[查看源码或说明](https://github.com/fal-ai-community/skills/blob/main/skills/fal-video-production/references/production-guide.md)。描述旁白制作流程；未见检查场景互斥关系、录音复用和逐配对白名单。

查重覆盖当时可检索的公开内容；未找到功能等价实现，不保证全站不存在。
