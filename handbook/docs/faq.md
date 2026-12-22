# 按现象排查

## 下载后看不到 predict.py

按[快速开始](./start)下载 Release 附件，解压后进入 BladeKit 文件夹。若没有 `models/best.pt` 或 `models/erosion_v1.pth`，检查是否下载了无权重源码版或 GitHub 自动生成的 Source code，而不是 v1.1.1 完整包。

## 找不到 py 或 python.exe

安装 Python 后重新打开终端。运行 `py -0p` 列出可用解释器。若只有 python 命令可用，先运行 `python --version`，确认版本为 3.11 后用 `python -m venv .venv` 创建环境。后续始终使用项目内的解释器，无需执行激活脚本。

## 安装失败或提示缺少模块

看第一条失败信息。网络超时先检查网络，磁盘空间不足先腾出空间。`No module named ultralytics` 说明运行环境缺少完整依赖。用同一个解释器执行[完整安装](./use)。

## pip check 通过，为什么 torch._C 仍然报 DLL 错误？

`pip check` 只检查依赖版本是否兼容。用同一环境执行 `.\.venv\Scripts\python.exe -c "import torch"` 才能确认运行库能否加载。遇到 DLL 错误时，检查 Python 是否为 64 位及对应的 Visual C++ 运行库，并在较短路径的独立环境重试。下载完整包的读者也可先按[快速开始](./start)用 `predict.py --reference` 运行轻量示例，无需导入 PyTorch。

## 找不到模型或图片

~~~powershell
Test-Path .\models\best.pt
Test-Path .\samples\images\crack.jpg
~~~

两行应返回 True。检查文件扩展名、路径引号和当前目录。`Class order mismatch` 或类似提示表示模型类别与程序不一致，请换回对应的权重。改文件名无法改变类别表。

## 有结果却没有框

确认 `complete.json` 存在。若 `count` 为 0，先恢复默认设置跑示例，再检查现场照片是否过远或模糊。若缺少完成标记，读取终端最后一条 STOP。批量运行中断时，可能只生成部分文件。

## 参考模式拒绝照片

参考模式固定处理 640×640 图片，使用原配模型和默认设置。要换任意尺寸、权重或门槛，请安装完整依赖并去掉 `--reference`。

## 视频或网页打不开

视频抽帧需要 FFmpeg。网页播放使用浏览器自身的 MP4 支持。将离线 HTML 保存到本地后用 Edge 或 Chrome 打开，避免在聊天附件预览器里操作。如果复制按钮提示手动复制，请按 Ctrl+C。

