# 本地部署与维护

涉及模型的标准命令需先[安装完整依赖](./use)。

## 在另一台 Windows 电脑运行

复制已配置授权模型的项目目录，保留模型、脚本和示例的相对位置。换电脑后重新创建虚拟环境。先完成[快速开始](./start)，核对示例，再换现场照片。离线阅读只需双击手册。模型推理还需要相应的 Python 依赖。

## 没有网络的电脑

先在相同系统、处理器架构和 Python 版本的联网电脑上，用已建好的虚拟环境下载依赖。预留足够空间保存安装包。

~~~powershell
.\.venv\Scripts\python.exe -m pip download -r requirements.txt -d wheels
~~~

把 wheels 目录连同项目一起复制，在离线电脑上安装 Python 并建立虚拟环境，再执行下面的命令。

~~~powershell
.\.venv\Scripts\python.exe -m pip install --no-index --find-links wheels -r requirements.txt
~~~

运行一次单图确认依赖齐全。若要继续复现本次环境，把安装版本存下来。

~~~powershell
.\.venv\Scripts\python.exe -m pip freeze > installed.txt
~~~

## 检查五张参考结果

~~~powershell
.\.venv\Scripts\python.exe tools/compare.py
~~~

工具用 Ultralytics 重新计算五张图，将同类框与参考框对照。检查框数、最大分数偏差和最小 IoU。差异较大时，优先检查权重版本、图片解码、尺寸和门槛。这里只核对两种实现，没有估计泛化精度。

## 维护文档

只阅读无需 Node.js。维护站点时，使用 Node.js 24，在仓库 handbook 目录或解压后的 BladeKit 根目录运行以下命令。npm.cmd 是 Windows 命令入口。

~~~powershell
npm.cmd ci
npm.cmd run build
npm.cmd run preview -- --port 43873
~~~

打开终端显示的本机网址，按 Ctrl+C 结束。修改 `docs` 中的 Markdown 后重新构建。离线手册可用下面的命令另存为一个新文件。

~~~powershell
node tools/make-preview.cjs docs manual-new.html
~~~

离线版将图、视频和交互页面内嵌。导航由 `tools/nav.json` 统一维护。添加章节后同时测试链接、搜索、手机目录和离线效果。

