# 题目一提交审计

审计时间：2026-06-21
项目目录：`/home/gmemory/HW3_Task1_3DGS_AIGC`
审计范围：`/home/gmemory/HW3_final.pdf` 中题目一与提交要求

## 一、题目一完成情况

### 1. 物体 A：真实多视角重建

- 状态：已完成
- 输入：`data/object_a/images`
- 训练输出：
  - `outputs/object_a/gaussian_model`
  - `outputs/object_a/object_a_3dgs_full.ply`
  - `outputs/object_a/object_a_3dgs.ply`
- 可视化：
  - `outputs/report_figures/object_a_loss_curve.png`
  - `outputs/report_figures/object_a_validation_curve.png`
- 指标：
  - `outputs/object_a/gaussian_model/results.json`
  - `outputs/metrics/report_metrics.json`

说明：
- 物体 A 先按官方 3DGS 训练得到完整高斯云，再通过包围盒裁剪得到最终前景高斯云。
- 当前有效裁剪参数：
  - `bbox_min = [-4.0, -2.0, 2.0]`
  - `bbox_max = [10.0, 6.0, 12.0]`

### 2. 物体 B：文本到 3D 生成

- 状态：已完成
- 输出：
  - `outputs/object_b/object_b.obj`
  - `outputs/object_b/object_b.mtl`
  - `outputs/object_b/object_b_texture.png`
  - `outputs/object_b/object_b_3dgs.ply`
- 可视化：
  - `outputs/report_figures/object_b_loss_curve.png`
  - `outputs/report_figures/object_b_validation_curve.png`
- 元数据：
  - `outputs/metrics/object_b_metadata.json`

### 3. 物体 C：单图到 3D 生成

- 状态：已完成
- 输出：
  - `outputs/object_c/object_c.obj`
  - `outputs/object_c/object_c.mtl`
  - `outputs/object_c/object_c_texture.png`
  - `outputs/object_c/object_c_3dgs.ply`
- 可视化：
  - `outputs/report_figures/object_c_loss_curve.png`
  - `outputs/report_figures/object_c_validation_curve.png`
- 元数据：
  - `outputs/metrics/object_c_metadata.json`

### 4. 背景场景重建

- 状态：已完成
- 场景：Mip-NeRF 360 `garden`
- 输出：
  - `outputs/background/garden_3dgs.ply`
  - `outputs/background/garden_3dgs/results.json`

### 5. 场景融合与漫游渲染

- 状态：已完成
- 输出：
  - `outputs/fusion/merged_scene_3dgs.ply`
  - `outputs/fusion/merged_model_for_render`
  - `outputs/videos/roaming_3dgs.mp4`
- 融合统计：
  - `outputs/metrics/fusion_summary.json`

### 6. 统一表达形式

- 状态：已完成
- 当前实现方式：
  - 物体 A 与背景直接使用官方 3DGS 高斯球表示。
  - 物体 B/C 先导出带纹理 Mesh，再采样并转换为官方 3DGS PLY 字段。
  - 三个前景与背景最终统一为显式 3DGS 表达，再完成代码级拼接与渲染。

## 二、提交要求完成情况

### 1. 图表可视化

- 状态：已满足
- 已存在文件：
  - `outputs/report_figures/object_a_loss_curve.png`
  - `outputs/report_figures/object_a_validation_curve.png`
  - `outputs/report_figures/object_b_loss_curve.png`
  - `outputs/report_figures/object_b_validation_curve.png`
  - `outputs/report_figures/object_c_loss_curve.png`
  - `outputs/report_figures/object_c_validation_curve.png`

### 2. 代码仓库要求

- 状态：基本满足，仍需补最终对外提交信息
- 已具备：
  - `README.md`
  - `environment.yml`
  - `requirements.txt`
  - `configs/`
  - `scripts/`
  - `src/`
- 仍需你在最终提交时补充：
  - Public GitHub Repository 链接

### 3. 模型权重要求

- 状态：本地结果已齐，仍需补最终对外提交信息
- 本地可打包内容已具备：
  - `outputs/object_a/gaussian_model`
  - `outputs/background/garden_3dgs`
  - `outputs/fusion/merged_model_for_render`
  - `outputs/object_b/*`
  - `outputs/object_c/*`
- 仍需你在最终提交时补充：
  - 云盘下载链接
  - 若有提取码，需写入报告

### 4. 实验报告 PDF

- 状态：尚未完成
- 当前仅有 LaTeX 源：
  - `report/main.tex`
  - `report/references.bib`
- 仍需你完成：
  - 正式 PDF
  - 首页组员信息与分工
  - GitHub 链接
  - 权重网盘链接
  - 超参数详表
  - 三路线对比分析

## 三、当前建议的报告引用文件

- 总指标：`outputs/metrics/report_metrics.json`
- 融合统计：`outputs/metrics/fusion_summary.json`
- A 曲线索引：`outputs/metrics/object_a_curve_summary.json`
- B/C 曲线索引：`outputs/metrics/training_curve_summary.json`
- 产物统计：`outputs/metrics/artifact_summary.json`

## 四、结论

结论：
- 题目一核心实验、结果、曲线、视频与代码均已齐备。
- 当前未完成项主要是“最终提交材料层面”的内容，而不是实验结果本身。
- 最终提交前仍需你补：正式报告 PDF、GitHub 仓库链接、模型权重云盘链接。
