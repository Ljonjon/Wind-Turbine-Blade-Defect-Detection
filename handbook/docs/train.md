# 训练与替换

涉及模型的标准命令需先[安装完整依赖](./use)。

## 先保存一个可比较的结果

准备好[数据目录](./data)并安装[完整依赖](./use)。在原模型上运行验证，保存终端结果与输出目录。

~~~powershell
.\.venv\Scripts\python.exe train.py val --batch 1
~~~

程序会检查类别顺序，生成指向当前解压目录的新配置，原始 data.yaml 保持不变。只读取验证划分做评估。

## 用一轮训练检查流程

~~~powershell
.\.venv\Scripts\python.exe train.py train --epochs 1 --batch 1
~~~

一轮表示遍历一次训练集，CPU 可能需要较长时间。确认输出中能看到训练记录和新权重后，再决定是否增加轮数。训练新实验使用单独目录，保留原权重。

~~~powershell
.\.venv\Scripts\python.exe train.py train --epochs 20 --batch 2 --device 0
~~~

第二条只适用于已配置 CUDA 的电脑。不要同时启动两条命令。若显存不足，先把 batch 降到 1。

## 更换同一套类别的权重

从本次 `outputs` 目录下的 `train/weights` 找到新生成的 `best.pt`，复制到 `models` 并改名为 `candidate.pt`。先在同一验证集对照，再看实际照片。

~~~powershell
.\.venv\Scripts\python.exe train.py val --weights models/candidate.pt --batch 1
~~~

~~~powershell
.\.venv\Scripts\python.exe predict.py --weights models/candidate.pt --source samples/images
~~~

重点比较各类别召回、误报和耗时。五张示例可用来检查功能，单独使用它们不足以选出最佳模型。

## 换更小的网络

若目标是低配置电脑运行，可用同一数据另训 YOLO11n。通用预训练模型的类别与叶片不一致，训练前不能直接放进本项目的检测入口。下面的独立示例从已生成的实验配置读取路径，在项目根目录另存为 `small.py`。先把示例目录名替换成第一个验证步骤实际生成的目录。首次获取通用模型需要联网。

~~~python
from ultralytics import YOLO
if __name__ == "__main__":
    model = YOLO("yolo11n.pt")
    model.train(data="outputs/替换为实际目录/data.yaml",
                epochs=20, imgsz=640, batch=2, workers=0,
                device="cpu", project="outputs", name="small")
~~~

用 `.\.venv\Scripts\python.exe small.py` 启动。训练结束后按照上一节替换。比较速度时使用同一设备、同一批图片、相同尺寸和门槛，单独记录首次加载耗时。

## 新增类别时还要改什么

增加一种缺陷需要补充对应标注、更新配置与编号并重新训练。同步修改 `boxes.py` 的 `NAMES`、`configs/data.yaml`、数据集的类别表、网页导入工具和测试。尽量在末尾追加，保留已有编号含义。训练入口检查旧权重类别，类别变更时使用上面的独立训练流程和新数据配置。

换冲蚀分类器时，还要核对 `classify.py` 中的网络名称、输出维度、输入尺寸、归一化和正类索引。更换后重新评估门槛。

