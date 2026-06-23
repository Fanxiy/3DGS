# HW3 题目一：基于 3DGS 与 AIGC 的多源资产生成与真实场景融合

## 作业要求对应关系

| 作业要求 | 实现路径 | 最终产物 |
|---|---|---|
| 物体 A：真实多视角重建，COLMAP + 3DGS | `data/object_a/images` -> 官方 `gaussian-splatting/convert.py` -> `train.py` | `outputs/object_a/object_a_3dgs.ply` |
| 物体 B：threestudio + SDS 文本到 3D | `scripts/object_b/01_train_threestudio_sds.sh` | `outputs/object_b/object_b.obj`, `outputs/object_b/object_b_3dgs.ply` |
| 物体 C：Zero123 单图到 3D | `scripts/object_c/01_preprocess_image.sh`, `scripts/object_c/02_train_zero123.sh` | `outputs/object_c/object_c.obj`, `outputs/object_c/object_c_3dgs.ply` |
| 背景场景：开源 3D 数据集 + 3DGS | 已选用 Mip-NeRF 360 `garden` -> 官方 3DGS | `outputs/background/garden_3dgs.ply` |
| 场景融合与漫游渲染 | 合并所有 3DGS PLY，准备官方渲染模型目录，渲染视频 | `outputs/fusion/merged_scene_3dgs.ply`, `outputs/videos/roaming_3dgs.mp4` |
| 报告与开源提交 | LaTeX 报告模板与产物统计 | `report/main.pdf`, GitHub 仓库链接，模型/产物网盘链接 |

## 环境配置

```bash
cd /home/gmemory/HW3_Task1_3DGS_AIGC
conda env create -f environment.yml
conda activate hw3_task1_3dgs
```

需要系统层面可用以下工具：

```bash
colmap -h
ffmpeg -version
nvidia-smi
```

如果 `nvidia-smi` 或 `torch.cuda.is_available()` 失败，不要开始训练。应先解决 GPU 可见性问题。

## 外部仓库

```bash
bash scripts/setup_external.sh
```

该脚本会准备以下外部实现：

- `external/gaussian-splatting`：官方 3DGS 实现。
- `external/threestudio`：基于 SDS 的文本到 3D 实现。
- `external/zero123`：需要安装课程或实验指定的 Zero123 实现。如果该目录不存在，脚本会打印必须满足的输入输出约束。

外部仓库依赖请按各自 README 安装。官方 3DGS 仓库通常还需要安装 CUDA 扩展：

```bash
pip install -e external/gaussian-splatting/submodules/diff-gaussian-rasterization
pip install -e external/gaussian-splatting/submodules/simple-knn
```

## 完整流程

### 1. 物体 A：真实多视角物体重建

将手机拍摄的多视角照片放入：

```text
data/object_a/images/
```

如果输入是手机视频，则先抽帧：

```bash
bash scripts/object_a/01_extract_frames.sh /path/to/object_video.mp4 2
```

运行 COLMAP 转换并训练官方 3DGS：

```bash
bash scripts/object_a/02_colmap_and_convert.sh
bash scripts/object_a/03_train_3dgs.sh
```

检查点云后裁剪前景物体：

```bash
bash scripts/object_a/04_crop_object.sh \
  outputs/object_a/object_a_3dgs_full.ply \
  outputs/object_a/object_a_3dgs.ply \
  "-4,-2,2" \
  "10,6,12"
```

### 2. 物体 B：threestudio + SDS 文本到 3D

```bash
bash scripts/object_b/01_train_threestudio_sds.sh \
  "a photorealistic wooden treasure chest with gold trim, high detail, 360 degree view"
```

训练完成后，将生成资产导出为：

```text
outputs/object_b/object_b.obj
outputs/object_b/object_b_texture.png
```

将 mesh 转换为 3DGS 高斯点：

```bash
bash scripts/object_b/02_mesh_to_3dgs.sh
```

### 3. 物体 C：Zero123 单图到 3D

先准备干净的单张输入图像：

```bash
bash scripts/object_c/01_preprocess_image.sh /path/to/object_c_photo.jpg
```

运行 Zero123 训练/导出流程：

```bash
bash scripts/object_c/02_train_zero123.sh
```

训练完成后，将生成资产导出为：

```text
outputs/object_c/object_c.obj
outputs/object_c/object_c_texture.png
```

将 mesh 转换为 3DGS 高斯点：

```bash
bash scripts/object_c/03_mesh_to_3dgs.sh
```

### 4. 背景场景：Mip-NeRF 360 Garden + 3DGS

本工程已选用 Mip-NeRF 360 的 `garden` 作为统一背景场景。数据目录应为：

```text
data/background/garden/
```

当前背景数据复用了旧工程中已有的 `garden` 数据，包含 `185` 张原图和 COLMAP `sparse/0`。接下来直接训练官方 3DGS：

```bash
bash scripts/background/02_prepare_and_train_3dgs.sh
```

### 5. 场景融合与渲染

在以下配置文件中调整三个前景物体的位置、旋转和缩放：

```text
configs/fusion.yaml
```

合并所有 3DGS PLY 文件：

```bash
bash scripts/fusion/01_merge_scene.sh
```

准备可被官方 3DGS 渲染器读取的模型目录，调用官方渲染脚本，并将渲染帧打包成视频：

```bash
bash scripts/fusion/02_render_video.sh
```

为报告汇总产物和指标：

```bash
bash scripts/report/01_summarize_artifacts.sh
```

该步骤会同时导出三条路线的训练可视化：

- `outputs/report_figures/object_a_loss_curve.png`
- `outputs/report_figures/object_a_validation_curve.png`
- `outputs/report_figures/object_b_loss_curve.png`
- `outputs/report_figures/object_b_validation_curve.png`
- `outputs/report_figures/object_c_loss_curve.png`
- `outputs/report_figures/object_c_validation_curve.png`

## 报告检查清单

最终 PDF 必须包含：

- 任务背景、数据集说明和方法概述。
- 物体 A 与背景场景的 COLMAP + 官方 3DGS 实现细节。
- 物体 B 的 threestudio/SDS 设置。
- 物体 C 的 Zero123 单图到 3D 设置。
- 统一表达形式的详细说明：AIGC 生成的 mesh 如何被采样为官方 3DGS PLY 字段，并与 3DGS 重建结果拼接。
- 真实 3DGS 重建部分的定量指标：PSNR、SSIM、LPIPS。
- 多视角重建、文本到 3D、单图到 3D 三种路线在几何准确度、纹理细节、计算耗时上的对比。
- WandB、SwanLab 或 TensorBoard 导出的可视化曲线。
- 详细超参数表。
- GitHub 仓库链接和模型/产物网盘链接。
