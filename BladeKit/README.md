# BladeKit 1.1 · 风机叶片缺陷检测

[在线手册](https://ljonjon.github.io/Wind-Turbine-Blade-Defect-Detection/) · [下载 v1.1.1 完整包（含两份权重）](https://github.com/Ljonjon/Wind-Turbine-Blade-Defect-Detection/releases/download/v1.1.1/BladeKit-1.1.zip) · [完整包 SHA256](https://github.com/Ljonjon/Wind-Turbine-Blade-Defect-Detection/releases/download/v1.1.1/BladeKit-1.1.zip.sha256) · [无权重源码版](https://github.com/Ljonjon/Wind-Turbine-Blade-Defect-Detection/releases/download/v1.1.1/BladeKit-1.1-source.zip) · [源码版 SHA256](https://github.com/Ljonjon/Wind-Turbine-Blade-Defect-Detection/releases/download/v1.1.1/BladeKit-1.1-source.zip.sha256)

BladeKit 帮助巡检人员在叶片近照中寻找需要复查的位置。YOLO11l 定位腐蚀、裂纹、漏油、针孔和表面损伤。ConvNeXt-Base 单独读取整张照片，冲蚀分数严格高于 0.50 时提醒复查。五类中的编号 2 代表漏油。

## 真实预测示例

![裂纹原图与检测结果](../handbook/docs/public/flow.png)

裂纹图的预测分数为 0.81012。下图中漏油为 0.81878，针孔为 0.62756。将门槛调到 0.70 后仅保留漏油框。该图的独立冲蚀分数为 0.13553。

![漏油和针孔定位](samples/results/oil-leakage.jpg)

五张选取的验证图共检出六个框。这些示例用于解释输出，不能估计独立测试集精度或判断叶片是否安全。

## 快速使用

下载上方 ZIP 并解压，进入 BladeKit 目录。发布 ZIP 内的手册.html 可离线阅读；仓库文档源码独立位于 ../handbook/docs。完整包已含两份任务权重；无权重源码版可离线阅读或复核保存结果。两种包均不含 Python、第三方依赖或完整训练集。使用 Python 3.11 即可从保存的结果导出表格。

~~~powershell
python blade.py csv samples/results/oil-leakage.json --min-score 0.70
python blade.py stats
~~~

完整包已提供 models/best.pt 和 models/erosion_v1.pth，无权重版可另取完整包中的配套权重。安装依赖后执行以下命令。

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe predict.py --source samples/images
.\.venv\Scripts\python.exe blade.py joint samples/images/oil-leakage.jpg
~~~

Windows 上 pip check 通过仍可能遇到 torch._C DLL 导入错误。检查 Python 位数和运行库。已有匹配检测权重时可安装 requirements-light.txt 并运行 predict.py --reference，限配套的 640×640 示例。

## 项目结构与来源

- predict.py、classify.py 和 blade.py 负责检测、筛查、联合推理、抽帧、统计和导出。
- train.py train 和 train.py val 分别用于微调和验证。configs 保存类别定义，samples 保存样例、标注和参考结果，tools/compare.py 比较实现一致性。
- 维护者确认两份任务权重均由本人训练。检测模型基于 Ultralytics YOLO11l，分类模型基于 timm ConvNeXt-Base ImageNet-1k 预训练模型。详见 [权重与训练来源](models/README.md) 及 [许可范围](LICENSE-SCOPE.md)。
- 五类样例来自 [new-fans-defect v2](https://universe.roboflow.com/1111-gzfxi/new-fans-defect/dataset/2)，冲蚀错例来自 [blade_2 v3](https://universe.roboflow.com/chill-xlecu/blade_2/dataset/3)。按数据包标示的 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 署名，示例有裁切、缩放、框线和文字。详见 [资料与版本](../handbook/docs/sources.md) 和 [第三方声明](THIRD_PARTY_NOTICES.md)。
