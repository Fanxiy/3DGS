# 题目一报告事实清单

本文件用于写报告时直接引用，避免口径不一致。

## 1. 三条路线

- 物体 A：真实多视角重建，手机拍摄，多视角照片/视频抽帧，COLMAP + 官方 3DGS。
- 物体 B：threestudio + SDS，文本到 3D，再转为官方 3DGS PLY。
- 物体 C：单张真实照片，去背景后走 Zero123-style 单图到 3D，再转为官方 3DGS PLY。

## 2. 背景与融合

- 背景场景：Mip-NeRF 360 `garden`
- 统一表达形式：全部统一为显式 3DGS 高斯球表示
- 融合输出：
  - `outputs/fusion/merged_scene_3dgs.ply`
  - `outputs/videos/roaming_3dgs.mp4`

## 3. 关键结果路径

- A 前景：`outputs/object_a/object_a_3dgs.ply`
- A 完整高斯云：`outputs/object_a/object_a_3dgs_full.ply`
- B mesh：`outputs/object_b/object_b.obj`
- B 3DGS：`outputs/object_b/object_b_3dgs.ply`
- C mesh：`outputs/object_c/object_c.obj`
- C 3DGS：`outputs/object_c/object_c_3dgs.ply`
- 背景：`outputs/background/garden_3dgs.ply`
- 融合：`outputs/fusion/merged_scene_3dgs.ply`
- 漫游视频：`outputs/videos/roaming_3dgs.mp4`

## 4. A 路线说明

- A 先训练完整高斯云，再裁剪得到前景高斯云。
- 当前裁剪参数：
  - `bbox_min = [-4.0, -2.0, 2.0]`
  - `bbox_max = [10.0, 6.0, 12.0]`

## 5. 定量指标

来自 `outputs/metrics/report_metrics.json`：

- A：
  - PSNR `31.29794692993164`
  - SSIM `0.9298253059387207`
  - LPIPS `0.2091273069381714`
- 背景：
  - PSNR `27.37818717956543`
  - SSIM `0.8572251796722412`
  - LPIPS `0.1217922568321228`

## 6. 融合统计

来自 `outputs/metrics/fusion_summary.json`：

- background：`787267`
- object_a：`15298`
- object_b：`100000`
- object_c：`100000`
- merged：`1002565`

## 7. 产物统计

来自 `outputs/metrics/artifact_summary.json`：

- `outputs/object_a/object_a_3dgs.ply`：`15301` vertices
- `outputs/object_b/object_b_3dgs.ply`：`100000` vertices
- `outputs/object_c/object_c_3dgs.ply`：`100000` vertices
- `outputs/background/garden_3dgs.ply`：`4216556` vertices
- `outputs/fusion/merged_scene_3dgs.ply`：`1002565` vertices

## 8. 曲线与日志

- A：
  - `outputs/report_figures/object_a_loss_curve.png`
  - `outputs/report_figures/object_a_validation_curve.png`
  - `outputs/object_a/gaussian_model/train_metrics.csv`
  - `outputs/object_a/gaussian_model/eval_metrics.csv`
- B：
  - `outputs/report_figures/object_b_loss_curve.png`
  - `outputs/report_figures/object_b_validation_curve.png`
- C：
  - `outputs/report_figures/object_c_loss_curve.png`
  - `outputs/report_figures/object_c_validation_curve.png`

## 9. 训练耗时元数据

- B：见 `outputs/metrics/object_b_metadata.json`
- C：见 `outputs/metrics/object_c_metadata.json`
- A：可从训练日志与 CSV 衍生，但当前主汇总未单列总耗时字段

## 10. 报告里必须如实写的点

- A 不是直接得到纯净前景，而是“官方 3DGS 完整训练 + 包围盒裁剪”。
- B/C 最终不是直接拿 mesh 去和背景拼，而是先转换成官方 3DGS PLY，再与背景高斯球统一拼接渲染。
- A 的曲线来自 WandB offline + 本地 CSV 导出链路。
