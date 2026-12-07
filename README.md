---
title: JRM3D 项目说明
description: 基于双目立体视觉的节理岩体三维结构建模与结构面分析工程
tags: [stereo-vision, rock-mass, point-cloud, OpenCV]
---

# JRM3D

`JRM3D` 是 **Jointed Rock Mass 3D** 的简称，对应“基于双目立体视觉的节理岩体三维结构建模方法”。项目将原 MATLAB App 的图像导入、双目拆分、相机标定、校正、视差、深度和点云流程重建为 Python/OpenCV 工程，并新增结构面产状提取。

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

