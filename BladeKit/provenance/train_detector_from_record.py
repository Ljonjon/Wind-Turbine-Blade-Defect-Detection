"""Reconstructed YOLO training launcher from saved checkpoint arguments.
This is not the original launcher, and has not been rerun against the dataset.
Use Ultralytics 8.3.249 and your lawfully acquired five-class train/valid data.
"""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', required=True, type=Path, help='Five-class new-fans-defect data.yaml')
    parser.add_argument('--model', default='yolo11l.pt', help='Matching initial Ultralytics checkpoint')
    parser.add_argument('--device', default=None, help='Override recorded device if needed')
    parser.add_argument('--project', default='runs/reconstructed_detector')
    cli = parser.parse_args()
    if not cli.data.is_file():
        parser.error('data.yaml does not exist')
    args = json.loads(Path(__file__).with_name('detector_args.json').read_text(encoding='utf-8'))
    args.pop('model', None)
    args.pop('mode', None)
    args['data'] = str(cli.data.resolve())
    args['project'] = cli.project
    args['resume'] = False
    if cli.device is not None:
        args['device'] = cli.device
    from ultralytics import YOLO
    YOLO(cli.model).train(**args)


if __name__ == '__main__':
    main()
