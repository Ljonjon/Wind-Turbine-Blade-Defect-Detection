# 资料与版本

## 1.1.1 版

用户手册从第一次打开照片讲到导出结果。五类定位和整图冲蚀筛查各自保留独立的标签、示例与统计。支持离线阅读、搜索、主题切换和本地 JSON 导入。

本版本增加两份维护者自训的任务权重、许可与训练来源说明。完整包中的 YOLO 权重已移除一条本地训练输出目录元数据，模型张量没有改变。原始模型文件与发布模型的 SHA256 区分见 `models/README.md`；源码版本不包含模型。自有 BladeKit 代码采用 AGPL-3.0，第三方模型、数据与材料按各自许可。

## 照片与数据

- 叶片近照和五类标注来自 [1111-gzfxi / new-fans-defect v2](https://universe.roboflow.com/1111-gzfxi/new-fans-defect/dataset/2)，按数据包说明以 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 署名。示例保留原始验证图，图鉴做局部放大，演示图与视频添加预测框和中文说明。原文件对应关系见 `samples/sources.json`。
- 冲蚀错例来自 [chill-xlecu / blade_2 v3](https://universe.roboflow.com/chill-xlecu/blade_2/dataset/3)，按数据配置标示的 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 署名。叠加了原标签轮廓与分类分数。
- 全景参考为 Patrickroque01 拍摄的 [Pililla Wind Farm drone 4](https://commons.wikimedia.org/wiki/File%3APililla_Wind_Farm_drone_4_%28Pililla%2C_Rizal%3B_08-01-2026%29.jpg)，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)，链接至原作页面。

## 如何理解示例

五张示例按类别与可读性从验证图片中选取，使用项目五类权重的 NumPy 前向计算结果，分数保留五位小数，坐标保留三位。页面标记由坐标绘制。推理与人工标注分开保存，演示数值不代表完整验证集成绩。标准引擎对照方式见[本地部署](./deploy)。

## 延伸阅读

[YOLO11 模型说明](https://docs.ultralytics.com/models/yolo11/) · [ConvNeXt 论文](https://arxiv.org/abs/2201.03545) · [项目仓库](https://github.com/Ljonjon/Wind-Turbine-Blade-Defect-Detection)

