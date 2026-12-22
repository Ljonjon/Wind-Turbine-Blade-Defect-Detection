# Wind Turbine Blade Defect Detection

## BladeKit 1.1 · 风机叶片缺陷检测手册

[在线手册](https://ljonjon.github.io/Wind-Turbine-Blade-Defect-Detection/) · [v1.1.0 发布页](https://github.com/Ljonjon/Wind-Turbine-Blade-Defect-Detection/releases/tag/v1.1.0) · [下载源码、样例与离线手册（不含权重）](https://github.com/Ljonjon/Wind-Turbine-Blade-Defect-Detection/releases/download/v1.1.0/BladeKit-1.1-source.zip) · [SHA256](https://github.com/Ljonjon/Wind-Turbine-Blade-Defect-Detection/releases/download/v1.1.0/BladeKit-1.1-source.zip.sha256)

BladeKit 面向叶片近照的辅助检查：YOLO11l 定位腐蚀、裂纹、漏油、针孔和表面损伤；ConvNeXt-Base 独立进行整图冲蚀筛查。在线手册结合五张真实验证图的保存预测、标注对照和交互工具（不在浏览器运行模型）。五张示例不代表整体检测精度。

![裂纹原图与检测结果](handbook/docs/public/flow.png)

- [BladeKit 源码和使用说明](BladeKit/README.md)；文档源码位于 [handbook](handbook/docs)，历史实验保留在原目录。
- 下载正式附件后解压，进入 `BladeKit`，双击 `手册.html` 可离线阅读。没有模型也可使用已保存的预测与统计。
- 在自己的图片上运行推理前，需要自行取得授权的匹配权重；本公开版本**不包含权重和完整训练集**。数据来源、许可证边界见 [第三方声明](BladeKit/THIRD_PARTY_NOTICES.md)。

## 历史实验（另一组六类标签）

下列历史实验使用独立的 blade_2 数据与标签。98.14% 为 269 张独立测试图像的 ConvNeXt 冲蚀分类准确率，不是新版五类 YOLO 定位精度。

两阶段风力发电机叶片缺陷检测项目。第一阶段使用 YOLO11 定位六类缺陷，第二阶段使用 ConvNeXt-Base 对 Erosion 进行二分类精炼。

> 训练日志目录 `run/` 为空，未找到 `results.csv`、`args.yaml` 或混淆矩阵原始文件。以下指标均来自可核实的模型文件或独立测试集复评，详细说明见 [METRICS.md](METRICS.md)。

## Verified Results

| 模块 | 验证方式 | 指标 |
|---|---|---|
| ConvNeXt Erosion 分类 | 269 张独立测试集复评 | Accuracy 98.14%、Precision 90.91%、Recall 86.96%、F1 88.89%、ROC-AUC 99.73% |
| Erosion 分类混淆矩阵 | 23 正 / 246 负 | TP 20、TN 244、FP 2、FN 3 |
| YOLO11 检测 | 未找到可用训练权重 | 无法核实 mAP、Precision、Recall、F1 |

说明：

- ConvNeXt 指标由 `models/erosion_v1.pth` 在完整测试集上重新推理得到。
- 原目录中的 `best.pt` 实际为 YAML 文本，不是可用的 YOLO 检测权重。
- CPU 参考速度为 640 × 640 输入下约 0.82 秒/图，硬件不同不具有直接可比性。

## 核心架构

1. **YOLO11l**：检测 `Crack`、`Dirt`、`Erosion`、`PU-tape`、`Pin_Hole`、`oil_leakage` 六类缺陷。
2. **ConvNeXt-Base**：对候选区域进行 `Normal / Erosion` 二分类，缓解样本不平衡和细粒度误报。

## 项目结构

```text
.
├── classification_dataset/blade2/Erosion/test/
│   ├── positive/
│   └── negative/
├── datasets/blade2/
│   ├── data.yaml
│   └── test/
│       ├── images/
│       └── labels/
├── models/README.md
├── label_to_2cls.py
├── train.py
├── test.py
├── predict.py
├── train_2cls_erosion.py
├── test_2cls_erosion.py
├── pred_2cls_erosion.py
├── METRICS.md
└── requirements.txt
```

## 数据说明

当前仓库包含 269 张 640 × 640 测试图，其中 53 张为纯背景，216 张含缺陷标注。标注同时包含检测框和分割多边形。

| 类别 | 图片数 |
|---|---:|
| Crack | 54 |
| Dirt | 55 |
| Erosion | 23 |
| PU-tape | 43 |
| Pin_Hole | 29 |
| oil_leakage | 56 |
| 纯背景 | 53 |

数据来源为 Roboflow Universe 的 `chill-xlecu/blade_2` 数据集，许可为 CC BY 4.0。完整 train/valid split 未包含在当前目录中。

## 环境与使用

```bash
pip install -r requirements.txt
python train.py
python test.py --model runs/wind_blade_0/exp_XXXX/weights/best.pt
python predict.py --model runs/wind_blade_0/exp_XXXX/weights/best.pt --source datasets/blade2/test/images
```

ConvNeXt 二分类流程：

```bash
python label_to_2cls.py
python train_2cls_erosion.py
python test_2cls_erosion.py
python pred_2cls_erosion.py
```

分类权重默认保存到 `models/erosion_v1.pth`。该文件约 334 MB，不包含在普通 Git 提交中，获取和发布方式见 [models/README.md](models/README.md)。

## License

原始项目未提供代码许可证。数据集按 CC BY 4.0 使用，必须保留数据来源署名。公开使用或二次分发代码和模型前，请确认相应授权。
