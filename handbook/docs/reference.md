# 接口参考

所有命令在项目根目录执行。以下模型调用使用[完整依赖](./use)，快速开始的参考模式除外。下面的参数跟在相应脚本或子命令后，可用 `--help` 查看语法。相对输入路径从当前工作目录算起，默认示例相对于脚本目录。

## predict.py · 检测照片

~~~powershell
.\.venv\Scripts\python.exe predict.py --source samples/images/crack.jpg --conf 0.25 --iou 0.50 --imgsz 640 --device cpu
~~~

| 参数 | 类型和默认值 | 改动效果 |
|---|---|---|
| `--reference` | 开关，默认关闭 | 启用轻量 CPU 实现，校验配套权重文件（须自行提供）、640×640 输入和默认参数 |
| `--source` | 路径，`samples/images/crack.jpg` | 可传 JPG、JPEG、PNG 或目录。目录不递归 |
| `--weights` | 路径，`models/best.pt` | 切换检测器。须为相同五类顺序的 detect 模型 |
| `--conf` | 浮点数 0–1，0.25 | 提高后低分候选更少，部分小目标可能消失 |
| `--iou` | 浮点数 0–1，0.50 | 控制同类重复框抑制。调低时更容易合并重叠候选，也可能压掉相邻目标 |
| `--imgsz` | 整数 640，32–2048 的 32 倍数 | 改变送入网络的图像尺度。增大通常更慢，更占内存 |
| `--device` | 字符串 `cpu` | 已配好 CUDA 的环境可尝试 `0` 指定首张 GPU |

位置匹配与去重都会用到 IoU，即两个框重合面积除以它们合起来占的面积。上面的 `--iou` 控制预测之间的去重。评估时比较预测与标注的 IoU 另行设置。

单图写入 `annotated.jpg`、`boxes.json` 和 `complete.json`。目录输入每张图单独建子目录，完成标记在本次输出的最外层。零框对应 `count=0` 和空数组。

## classify.py · 整图冲蚀

| 参数 | 默认值 | 效果 |
|---|---|---|
| `--image` | `samples/images/crack.jpg` | 单个本地图片路径 |
| `--weights` | `models/erosion_v1.pth` | ConvNeXt Base 二分类参数字典，正类索引为 1 |
| `--threshold` | 浮点数 0–1，0.50 | 分数严格大于此值才提醒，不改变原始分数 |
| `--device` | `cpu` | PyTorch 设备字符串，GPU 示例为 `cuda:0` |

输出 CSV 保留文件名、参考标签、预测标签、冲蚀分数。预处理固定使用 RGB、640×640、均值 (0.485, 0.456, 0.406) 和标准差 (0.229, 0.224, 0.225)。

## blade.py · 工具命令

| 子命令 | 输入与参数 | 输出与作用 |
|---|---|---|
| `coords` | 可选 JSON，`--min-score` 默认 0 | `coordinates.json`，列出位置和宽高 |
| `csv` | 同上 | `boxes.csv`，每个框一行 |
| `draw` | 同上 | `overlay.svg`，只有坐标层 |
| `stats` | 默认 `samples/batch.csv`，`--threshold` 默认 0.50 | `metrics.json` 和 `errors.csv`，用分数重新判定 |
| `video` | 必填本地视频，`--step` 默认 30，`--limit` 默认 10 | `frames.csv`、PNG。可选 `--weights` 启用逐帧检测及 JSON、SVG |
| `joint` | 必填照片，`--weights` 默认 `models/best.pt`，`--cls-python` 默认当前解释器 | 单图框与 `joint.json`，另存分类 CSV。`--threshold` 默认 0.50，同时用于分类 CSV 与联合报告 |

前三项默认读取 `samples/results/crack.json`。`--min-score` 取 0–1，保留**大于或等于**门槛的现有记录。`stats` 和 `joint` 的分类门槛均为 0–1，要求严格大于。抽帧步长为 1–10000 的整数，上限为 1–120 的整数。视频检测和联合检测固定 CPU、640、0.25、0.50。

## train.py · 微调与验证

| 参数 | 默认值 | 效果 |
|---|---|---|
| 位置参数 `mode` | 必填 | `train` 更新参数，`val` 仅验证 |
| `--data` | `datasets/new-fans-defect` | 解压后的数据根目录，包含 data.yaml 和 train、valid |
| `--weights` | `models/best.pt` | 指定五类起点或要评估的模型 |
| `--epochs` | 正整数 20 | 训练轮数上限，验证不使用 |
| `--batch` | 正整数 2 | 每批图片数，内存不足时先改为 1 |
| `--device` | `cpu` | 计算设备，支持的 GPU 环境可用 `0` |

## Python 调用与字段

~~~python
from pathlib import Path
from blade import detector, infer
from boxes import convert

model = detector(Path("models/best.pt"))
result = infer(model, Path("samples/images/crack.jpg"), conf=0.25)
for row in convert(result):
    print(row[3], row[4], row[5:9])
~~~

`detector(path)` 校验检测任务和类别表。`infer(model, path, conf=0.25, iou=0.5, imgsz=640, device="cpu")` 返回字典，不写图片。`boxes.convert(result)` 检查编号、名称、分数、边界和框数后返回行列表。

| 字段 | 约定 |
|---|---|
| `image`、`height_width` | 图片文件名和原图 [高, 宽] |
| `count`、`boxes` | 整数框数和记录数组，两者数量相同 |
| `class_id`、`name` | 0 到 4 的整数与英文名一一对应 |
| `confidence`、`xyxy` | 0 到 1 的分数与 [左, 上, 右, 下] 像素坐标 |

参数解析错误通常退出 2。运行中出现 `STOP` 时退出 1。成功退出 0。先看终端，再检查完整输出，不能仅根据目录是否存在判断成功。

