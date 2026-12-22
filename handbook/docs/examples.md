# 读取、导出和绘图

下面三项直接使用已保存的裂纹预测，暂时不需要加载模型。换成自己刚生成的 `boxes.json` 路径即可复用。

## 01　从两个角算出宽高

~~~powershell
.\.venv\Scripts\python.exe blade.py coords
~~~

在 `coordinates.json` 的 `items` 中查看 `width` 和 `height`。同一张示例图应该得到约 131.32 和 184.48。把这两个值和[读图示例](./readout)中的四个坐标相减结果对照。

## 02　导出表格

~~~powershell
.\.venv\Scripts\python.exe blade.py csv samples/results/oil-leakage.json --min-score 0.70
~~~

用表格软件打开 `boxes.csv`。默认示例的针孔框被过滤，只保留漏油。把 0.70 改为 0.25 试一次，可得到两行数据。`source` 说明输入来源状态，`unverified-input` 表示转换工具没有验证该文件如何生成。

## 03　自定义绘图

~~~powershell
.\.venv\Scripts\python.exe blade.py draw samples/results/crack.json
~~~

浏览器打开 `overlay.svg`。空白背景是正常现象。位置层不包含原图，将其按同一宽高叠加到原图才能对齐。若要改颜色，查看 `blade.py` 的 `svg` 函数。若要改检测照片上的实线框，修改 `predict.py` 内的 `draw.rectangle`。

## 如何继续

[04 视频抽帧和 06 联合推理](./joint) · [05 统计报告](./evaluate) · [07 交互坐标工具](./interactive)

