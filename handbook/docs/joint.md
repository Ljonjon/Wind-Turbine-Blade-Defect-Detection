# 视频与联合推理

涉及模型的标准命令需先[安装完整依赖](./use)。

## 04　从视频抽取照片

视频模式需要电脑能在 PowerShell 中运行 `ffmpeg -version`，并支持 `-fps_mode`。可从 [FFmpeg 下载页](https://ffmpeg.org/download.html) 找到 Windows 构建。安装后把包含 ffmpeg.exe 的 bin 目录加入 Path，重新打开终端检查。

先用随包的读图演示视频测试抽帧。它有字幕和排版，仅用来验证视频读取。

~~~powershell
.\.venv\Scripts\python.exe blade.py video docs/public/read.mp4 --step 120 --limit 3
~~~

打开 `frames.csv`，源帧从 0 计数，依次是 0、120、240。`sample_only` 表示只抽帧，框数一栏留空。帧号间隔按帧计算，不保证固定秒数。

将真实巡检原视频命名为 `inspection.mp4` 放在项目根目录，再运行下面一条。

~~~powershell
.\.venv\Scripts\python.exe blade.py video inspection.mp4 --step 30 --limit 10 --weights models/best.pt
~~~

每帧会多出 JSON 与 SVG。相邻帧可能拍到同一处损伤，直接相加得到的是框的出现次数，无法当作独立缺陷数。

## 06　一次查看两种判断

~~~powershell
.\.venv\Scripts\python.exe blade.py joint samples/images/oil-leakage.jpg
~~~

检查 `joint.json` 中的 `classes` 和 `erosion_prob`。前者列出检测到的类别，后者表示整张图的冲蚀分数。`classifier_erosion` 给出按指定门槛计算的提醒，`classification_run` 指向单独的分类目录。

两种模型回答的问题不同，出现漏油框且冲蚀分数很低完全可能。输入相同不代表两种结果互相验证。

