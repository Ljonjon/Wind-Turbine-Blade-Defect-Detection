# Third-party notices

## Dataset

- Source: Roboflow Universe project `chill-xlecu/blade_2`, version 3
- URL: https://universe.roboflow.com/chill-xlecu/blade_2/dataset/3
- License: CC BY 4.0
- Classes: Crack, Dirt, Erosion, PU-tape, Pin_Hole, oil_leakage

When redistributing the dataset, retain the attribution above and comply with CC BY 4.0.

## Ultralytics YOLO

The training and inference scripts use the `ultralytics` package and the YOLO11 model family. Ultralytics 8.3.249 and the YOLO-derived task checkpoint are distributed under the applicable AGPL-3.0 terms; see LICENSE and LICENSE-SCOPE.md:

- https://github.com/ultralytics/ultralytics
- https://www.ultralytics.com/license

## BladeKit 1.1

Five-class examples: 1111-gzfxi, [new-fans-defect v2](https://universe.roboflow.com/1111-gzfxi/new-fans-defect/dataset/2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Images are cropped, resized or annotated for illustration. See samples/sources.json in BladeKit.

[Ultralytics licensing](https://www.ultralytics.com/license) describes AGPL-3.0 and enterprise options. [timm](https://github.com/huggingface/pytorch-image-models/blob/main/LICENSE) has separate terms. The maintainer confirms both task checkpoints were trained by him. The original ConvNeXt-Base pretrained checkpoint has Apache-2.0 license metadata (https://huggingface.co/timm/convnext_base.fb_in1k); the task classifier has a changed two-class head and fine-tuned parameters. Upstream model and library licenses/notices remain applicable. See models/README.md and LICENSE-SCOPE.md.
