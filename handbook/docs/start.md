# 快速开始

目标是在 Windows 电脑上用 CPU 检测一张示例照片，打开带框图。首次安装需要联网。无需显卡、训练数据或编程基础。

## 1　先试在线示例

[下载 v1.1.1 完整包（含两份权重）](https://github.com/Ljonjon/Wind-Turbine-Blade-Defect-Detection/releases/download/v1.1.1/BladeKit-1.1.zip) · [完整包 SHA256](https://github.com/Ljonjon/Wind-Turbine-Blade-Defect-Detection/releases/download/v1.1.1/BladeKit-1.1.zip.sha256) · [无权重源码版](https://github.com/Ljonjon/Wind-Turbine-Blade-Defect-Detection/releases/download/v1.1.1/BladeKit-1.1-source.zip) · [源码版 SHA256](https://github.com/Ljonjon/Wind-Turbine-Blade-Defect-Detection/releases/download/v1.1.1/BladeKit-1.1-source.zip.sha256)。完整包含代码、样例和两份模型权重；源码版不含权重。两种包均不含 Python、第三方依赖或完整训练集。无需安装即可[查看检测结果](./readout)、[导入坐标](./interactive)或[调整冲蚀门槛](./review)。

解压后进入 BladeKit 目录。没有模型时可用 Python 3.11 运行 `python blade.py coords`。完整包可直接找到 `models/best.pt`。如果下载的是源码版，先从完整包取得对应模型文件。

| 现在应该能找到 | 用处 |
|---|---|
| `predict.py` 与 `requirements-light.txt` | 运行检测、安装依赖 |
| `models\best.pt` | 五类检测权重（完整包已含） |
| `samples\images\crack.jpg` | 首页的裂纹照片 |
| `手册.html` | 双击离线阅读 |

如果只看见一个文件夹，继续点进去。**看到 predict.py 才算到达项目根目录。**

## 2　安装 Python

打开 [Python 3.11.9 下载页](https://www.python.org/downloads/release/python-3119/)，在 Files 中选择 Windows installer (64-bit)，适用于普通 Intel 或 AMD 64 位电脑。打开安装器，勾选 Add python.exe to PATH，选择 Install Now。已有可用的 Python 3.11 可以跳过安装。

回到刚才的文件夹，单击文件资源管理器上方显示路径的地址栏，输入 `powershell`，按回车。之后的命令都粘贴到弹出的窗口中，每次粘贴一行并回车，等提示符重新出现再继续。

~~~powershell
py -3.11 --version
~~~

看到 `Python 3.11.x` 即可，末尾数字可以不同。再确认窗口位于正确的目录。

~~~powershell
Test-Path .\predict.py
~~~

返回 `True` 再继续。出现 `False` 时，回到能看见脚本的文件夹重新打开 PowerShell。

## 3　安装程序需要的工具

第一条命令建立项目专用环境，文件夹名为 `.venv`。没有额外提示也可能已经成功。

~~~powershell
py -3.11 -m venv .venv
~~~

第二条安装轻量依赖。这条路径只需 NumPy 和 Pillow，使用配套权重在 CPU 上计算 640×640 的照片。下载可能需要一段时间，等窗口重新出现 `PS` 开头的提示符。

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-light.txt
~~~

用下面一行做检查。最后出现 `OK` 说明核心依赖可以加载。

~~~powershell
.\.venv\Scripts\python.exe -c "import numpy, PIL; print('OK')"
~~~

## 4　检测第一张图

~~~powershell
.\.venv\Scripts\python.exe predict.py --reference
~~~

参考模式会校验 models/best.pt 的配套权重，只使用默认参数。程序默认读取 `samples\images\crack.jpg`。看到 `Output:` 后面跟着一个文件夹路径，等程序结束再打开。CPU 运行时可能需要等待。

## 5　找到结果

双击 `outputs`，按修改时间找到刚生成的 `detect_` 开头的文件夹。

1. 打开 `annotated.jpg`，看照片中间细线附近是否有蓝框。
2. 用记事本打开 `boxes.json`，查找 `crack`。参考结果约为 0.81，环境差异可能影响末位。
3. 确认有 `complete.json`。它说明本次任务写完了。是否框对了，还要与原图和标注对照。

没有找到文件或出现红字时，保留最后几行提示，进入[按现象排查](./faq)。

## 下次怎么运行

在同一个目录重新打开 PowerShell，直接重复第 4 步。换照片见[功能指南](./use)。想知道为什么有时没有框，先试[检测结果解读](./readout)。

