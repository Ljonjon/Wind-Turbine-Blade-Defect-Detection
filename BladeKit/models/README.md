# 权重与训练来源

项目维护者刘海俊确认两份任务权重均为本人训练。已核对其保存的原始 checkpoint 字节；未重新训练。

| 文件 | 任务与基础模型 | 发布 SHA-256 |
|---|---|---|
| `best.pt` | Ultralytics YOLO11l 五类位置检测；训练参数记录表明从 `yolo11l.pt` 开始 | `69881c2702aea9f2725ac12a7afc8fe0aefd4240acdff20c3819e0b364d2b233` |
| `erosion_v1.pth` | timm `convnext_base.fb_in1k` 迁移学习，整图冲蚀二分类 | `96c06d8b013be25817def7f09203db75693076ef2fd3e0efcfddf8e19c8c0dbc` |

原始 YOLO checkpoint SHA-256：`4b03d0c897e411f9109ca8c81a13712d3ed0b52533becc9755ad2b2e41ccc7d3`。发布副本仅将一条本地训练输出目录的字符串替换为等长度的脱敏相对路径，并更新该存档成员校验；其余 1024 个 ZIP 成员逐一验证字节相同，模型张量未修改。分类 checkpoint 字节与原始文件完全相同。新版本的 `reference_cpu.py` 使用发布副本 SHA-256，勿混用不同版本脚本和权重。

模型基础许可与来源：
- Ultralytics YOLO11l，训练记录标注 Ultralytics 8.3.249；按 AGPL-3.0 提供对应代码、配置和训练配方。https://github.com/ultralytics/ultralytics/tree/v8.3.249
- timm ConvNeXt-Base ImageNet-1k 预训练模型（`convnext_base.fb_in1k`），上游模型卡 Apache-2.0；项目更换为二分类头并微调。https://huggingface.co/timm/convnext_base.fb_in1k
- 训练配方及证据范围见 `provenance/README.md`。项目训练资料并非全部原始训练日志，不能据此声称逐比特复现。完整训练集不随包提供；数据来源与署名见 `THIRD_PARTY_NOTICES.md`。

两份权重由 v1.1.1 完整 Release 附件提供，不提交进 Git 历史。无权重源码包的 `models/` 目录只包含本说明。
