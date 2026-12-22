# 功能指南

以下命令都在项目根目录执行。首次使用请先完成[快速开始](./start)。

## 安装完整依赖

快速开始使用轻量参考模式。要处理任意尺寸照片、调节模型参数、筛查冲蚀或训练，请先在同一个环境安装以下依赖。只需做一次。

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
~~~

~~~powershell
.\.venv\Scripts\python.exe -c "import torch, torchvision, ultralytics, timm, PIL; print('OK')"
~~~

看到 OK 后，以下命令均使用标准引擎，不再添加 `--reference`。

## 换一张照片

在项目目录下新建 `my-images` 文件夹，放入一张 JPG 或 PNG，改名为 `blade.jpg`。如果系统隐藏扩展名，只改前面的名称，避免得到 `blade.jpg.jpg`。

~~~powershell
.\.venv\Scripts\python.exe predict.py --source ".\my-images\blade.jpg"
~~~

也可以把引号内的路径换成照片的完整路径。保留引号可处理路径里的空格。

## 一次处理多张照片

~~~powershell
.\.venv\Scripts\python.exe predict.py --source samples/images
~~~

这会处理内置的五张图。换成 `my-images` 即可批量检测自己的照片。只读取当前层，按文件路径排序，每张图写入 0001、0002 等子目录。打开各自的 `boxes.json` 查看原文件名。根目录中的 `complete.json` 记录本次图片总数。

## 调节显示门槛

~~~powershell
.\.venv\Scripts\python.exe predict.py --source samples/images/oil-leakage.jpg --conf 0.70
~~~

先用默认值 0.25，再用 0.70。分别打开两个输出文件夹，核对少了哪些框。想减少漏检可以尝试降低门槛，同时留意是否增加了误报。

## 选择其他功能

| 需求 | 操作 |
|---|---|
| 整图筛查冲蚀 | [执行分类](./classify) |
| 单图表格、坐标转换 | [开发例程](./examples) |
| 处理视频、同时运行两种模型 | [视频与联合推理](./joint) |
| 修改输入尺寸或设备 | [接口参考](./reference) |

只加载可信来源的模型文件。检测使用本地路径，保留照片原件，分享结果前检查图中是否包含敏感信息。

