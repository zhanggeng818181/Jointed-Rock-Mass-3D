---
title: JRM3D 项目说明
description: 基于双目立体视觉的节理岩体三维结构建模与结构面分析工程
tags: [stereo-vision, rock-mass, point-cloud, OpenCV]
---

# JRM3D

`JRM3D` 是 **Jointed Rock Mass 3D** 的简称，对应“基于双目立体视觉的节理岩体三维结构建模方法”。项目将原 MATLAB App 的图像导入、双目拆分、相机标定、校正、视差、深度和点云流程重建为 Python/OpenCV 工程，并新增结构面产状提取。

## 系统框图

```mermaid
flowchart TD
    A["左右目棋盘格标定图"] --> B["双目标定 · calibrate"]
    B --> C["标定文件 stereo.yaml"]
    D["双目合成图"] --> E["左右目拆分 · split"]
    E --> F["待测岩体左右目图像"]
    C --> G["极线校正"]
    F --> G
    G --> H["SGBM 稠密视差"]
    H --> I["视差预览 disparity.png"]
    H --> J["Q 矩阵三维重投影"]
    C --> J
    J --> K["深度筛选与点云滤波"]
    K --> L["彩色点云 rock_mass.ply"]
    L --> M["RANSAC 平面拟合与产状计算 · analyze"]
    M --> N["结构面结果 discontinuities.csv"]
```

已有独立的左右目原图时，可直接输入 `reconstruct`。该命令执行极线校正、视差计算、重投影和点云滤波。产状以输入点云坐标系计算，报告地理倾向前需将点云统一到具有北向和竖直基准的坐标系。

## 快速开始

```powershell
cd JRM3D
python -m venv .venv
.venv\Scripts\pip install -e .
jrm3d split <双目合成图> data/processed
jrm3d calibrate data/calibration/left data/calibration/right data/calibration/stereo.yaml
jrm3d reconstruct data/raw/left.png data/raw/right.png data/calibration/stereo.yaml outputs
jrm3d analyze outputs/rock_mass.ply outputs/discontinuities.csv
```

推荐使用 10 mm 棋盘格、约 20 组不同姿态标定图，标定距离约为基线的 25 倍。论文试验中 12 cm 基线、目标距离约 3 m 的效果优于 6 cm 基线；这些是特定 LenaCV 系统的经验值，换相机、镜头或分辨率后必须重新标定和验证。

## 输出

- `stereo.yaml`：双目内外参、校正矩阵和重投影矩阵 Q。
- `disparity.png`：彩色视差质量预览。
- `rock_mass.ply`：带 RGB 颜色的岩体点云。
- `discontinuities.csv`：结构面法向量、走向、倾角和倾向。

完整的背景、原理、应用和工程说明见 [项目概述](docs/PROJECT_OVERVIEW.md)。

