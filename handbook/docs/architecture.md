# 系统架构

程序以文件为输入和输出。普通用户只需关注照片、模型和 `outputs`。开发时可以从结果文件向上追踪对应函数。

## 数据怎样流动

| 入口 | 读取与处理 | 写出 |
|---|---|---|
| `predict.py` | 本地图片 → `blade.detector` 加载 YOLO → `infer` 推理 → `boxes.convert` 验证框 | 带框 JPG 和 JSON |
| `classify.py` | 整图 → RGB → 640×640 → 归一化 → ConvNeXt → 两类分数归一化 | 整图冲蚀 CSV |
| `blade.py joint` | 同一文件分别走以上两条路径，前后校验文件摘要 | 两个独立判断和关联目录 |
| `blade.py csv` | 读取单图 JSON → 验证类别和坐标 → 按分数筛选 | 每框一行的表格 |
| `train.py` | 读取图片、标注和类别配置 → 训练或验证 | 新权重或验证报告 |

检测和分类可以各自运行。分类读取整张原图，不读取检测框裁下来的局部。联合模式不会把漏油或腐蚀转换成冲蚀。

## 根目录中的文件

| 文件 | 具体职责 | 常见改动 |
|---|---|---|
| `README.md` | 项目入口、下载包内容与启动说明 | 发布时同步说明 |
| `手册.html` | 已打包的离线手册 | 由文档源生成 |
| `reference_cpu.py` | 对固定权重实现 NumPy 前向计算和重叠框筛选 | 仅用于重现示例 |
| `requirements-light.txt` | 轻量模式依赖 | 只运行示例时使用 |
| `requirements.txt` | Python 依赖列表 | 新环境安装或更新依赖 |
| `predict.py` | 收集输入、调用检测、绘制蓝框、分配输出目录 | 输入格式、颜色、文件名 |
| `classify.py` | 创建分类网络、图像预处理、输出正类分数 | 分类模型或预处理 |
| `blade.py` | 加载检测器、推理、抽帧、导出、计算指标和联合运行 | 新子命令或后处理 |
| `boxes.py` | 类别顺序、字段定义、框校验和宽高换算 | 类别或结果结构 |
| `train.py` | 检查目录与类别配置，启动微调或验证 | 训练选项、模型加载 |
| `package.json`、`package-lock.json` | 文档站命令与依赖版本 | 只在维护网页时使用 |

## 子目录中的文件

| 路径 | 内容和关系 |
|---|---|
| `models/best.pt` | YOLO11l 的五类检测参数 |
| `models/erosion_v1.pth` | ConvNeXt Base 的二分类参数 |
| `configs/data.yaml` | 类别名称及训练、验证图片相对路径 |
| `samples/images/*.jpg` | 五张 640×640 验证照片 |
| `samples/labels/*.txt` | 与照片同名的数据集标注，坐标按比例记录 |
| `samples/results/*.json` 和 JPG | 与照片同名的参考预测与带框图，坐标按像素记录 |
| `samples/sources.json` | 短文件名、原文件名、参考预测和标注坐标对照 |
| `samples/batch.csv` | 独立的冲蚀筛查记录，用于重算统计 |
| `datasets/new-fans-defect/` | 训练时再准备，解压数据集后应直接看到 data.yaml |
| `outputs/` | 首次执行时创建，每次使用新目录 |
| `tests/test_kit.py` | 校验五类框、阈值边界、统计和示例 |
| `tools/compare.py` | 用安装好的 Ultralytics 对照随包的五张参考预测 |
| `docs/*.md` | 左侧每篇正文对应一个 Markdown 文件 |
| `docs/public/` | 三幅图、读图视频、图层对照、坐标工具、错例面板 |
| `docs/.vitepress/` | 导航配置、样式与网站主题 |
| `tools/book-shell.html`、`tools/make-preview.cjs` | 离线页面外观与打包程序 |
| `tools/nav.json` | 网站与离线手册共用的分组和页面顺序 |

## 修改后从哪检查

改检测标签时先查看 [接口参考](./reference) 和 [训练与替换](./train)。只改网页时，查看[维护文档](./deploy)。运行结果和权重分开放，避免一次调试覆盖基准文件。

