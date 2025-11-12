"""
模型训练脚本
功能：使用YOLOv8训练敌人检测模型
"""
import os
import torch
import yaml
from pathlib import Path
from ultralytics import YOLO
from datetime import datetime

from utils.config import TRAIN_CONFIG, DATASET_CONFIG, PATHS


def create_dataset_yaml():
    """创建YOLO数据集配置文件"""

    # 数据集路径
    data_root = Path("data/labeled").absolute()
    yaml_path = data_root / "dataset.yaml"

    # 创建配置（从config.py读取）
    dataset_config = {
        'path': str(data_root),
        'train': 'images',  # 训练图片目录
        'val': 'images',    # 验证图片目录（首次训练用相同数据）
        'names': {i: name for i, name in enumerate(DATASET_CONFIG['names'])},  # 类别名称
        'nc': DATASET_CONFIG['nc'],  # 类别数量
    }

    # 保存YAML文件
    with open(yaml_path, 'w', encoding='utf-8') as f:
        yaml.dump(dataset_config, f, sort_keys=False)

    print(f"✓ 数据集配置已创建: {yaml_path}")
    return yaml_path


def check_data_ready():
    """检查训练数据是否准备好"""
    images_dir = Path(PATHS['labeled_images'])
    labels_dir = Path(PATHS['labeled_labels'])

    if not images_dir.exists() or not labels_dir.exists():
        print("❌ 错误：标注数据目录不存在")
        print(f"   请确保以下目录存在：")
        print(f"   - {images_dir.absolute()}")
        print(f"   - {labels_dir.absolute()}")
        return False

    images = list(images_dir.glob("*.jpg")) + list(images_dir.glob("*.png"))
    labels = list(labels_dir.glob("*.txt"))

    if len(images) == 0:
        print("❌ 错误：未找到训练图片")
        print(f"   请先运行 'python organize_data.py' 整理数据")
        return False

    if len(labels) == 0:
        print("❌ 错误：未找到标注文件")
        print(f"   请使用labelImg完成标注")
        return False

    print(f"✓ 找到 {len(images)} 张图片")
    print(f"✓ 找到 {len(labels)} 个标注文件")

    # 检查配对
    image_stems = {img.stem for img in images}
    label_stems = {lbl.stem for lbl in labels}
    matched = len(image_stems & label_stems)

    if matched < len(labels):
        print(f"⚠ 警告：只有 {matched}/{len(labels)} 个标签有对应图片")

    return matched > 0


def train():
    """训练模型"""

    print("=" * 60)
    print("YOLOv8 模型训练")
    print("=" * 60)

    # 检查GPU
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"使用设备: {device.upper()}")
    if device == 'cuda':
        print(f"GPU: {torch.cuda.get_device_name(0)}")
    print()

    # 检查数据
    print("检查训练数据...")
    if not check_data_ready():
        return
    print()

    # 创建数据集配置
    print("创建数据集配置...")
    dataset_yaml = create_dataset_yaml()
    print()

    # 加载预训练模型
    print(f"加载预训练模型: {TRAIN_CONFIG['model_name']}")
    model = YOLO(TRAIN_CONFIG['model_name'])
    print()

    # 训练参数
    print("训练参数:")
    print(f"  Epochs: {TRAIN_CONFIG['epochs']}")
    print(f"  Batch size: {TRAIN_CONFIG['batch_size']}")
    print(f"  Image size: {TRAIN_CONFIG['img_size']}")
    print(f"  Learning rate: {TRAIN_CONFIG['lr0']}")
    print()

    # 开始训练
    print("=" * 60)
    print("开始训练...")
    print("=" * 60)

    try:
        results = model.train(
            data=str(dataset_yaml),
            epochs=TRAIN_CONFIG['epochs'],
            batch=TRAIN_CONFIG['batch_size'],
            imgsz=TRAIN_CONFIG['img_size'],
            device=device,

            # 优化器
            optimizer=TRAIN_CONFIG['optimizer'],
            lr0=TRAIN_CONFIG['lr0'],

            # 数据增强
            augment=TRAIN_CONFIG['augment'],
            hsv_h=TRAIN_CONFIG['hsv_h'],
            hsv_s=TRAIN_CONFIG['hsv_s'],
            hsv_v=TRAIN_CONFIG['hsv_v'],
            degrees=TRAIN_CONFIG['degrees'],
            translate=TRAIN_CONFIG['translate'],
            scale=TRAIN_CONFIG['scale'],
            fliplr=TRAIN_CONFIG['fliplr'],

            # 其他设置
            project='data/models',  # 保存路径
            name=f'train_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
            exist_ok=True,
            verbose=True,
        )

        print("\n" + "=" * 60)
        print("✓ 训练完成！")
        print("=" * 60)

        # 获取最佳模型路径
        best_model_path = Path(results.save_dir) / 'weights' / 'best.pt'
        last_model_path = Path(results.save_dir) / 'weights' / 'last.pt'

        print(f"最佳模型: {best_model_path}")
        print(f"最新模型: {last_model_path}")
        print(f"训练结果: {results.save_dir}")
        print()

        # 评估模型
        print("评估模型性能...")
        metrics = model.val()

        print("\n模型性能:")
        print(f"  mAP50: {metrics.box.map50:.3f}")
        print(f"  mAP50-95: {metrics.box.map:.3f}")
        print(f"  Precision: {metrics.box.mp:.3f}")
        print(f"  Recall: {metrics.box.mr:.3f}")

        print("\n" + "=" * 60)
        print("下一步：运行主动学习筛选难样本")
        print("命令: python active_learning.py")
        print("=" * 60)

        return best_model_path

    except Exception as e:
        print(f"\n❌ 训练失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def quick_test(model_path=None):
    """快速测试模型"""
    if model_path is None:
        print("请提供模型路径")
        return

    print(f"\n加载模型: {model_path}")
    model = YOLO(model_path)

    # 在测试图片上测试
    test_images = list(Path(PATHS['labeled_images']).glob("*.jpg"))[:5]

    if test_images:
        print(f"在 {len(test_images)} 张图片上测试...")
        results = model(test_images)

        for i, result in enumerate(results):
            num_detections = len(result.boxes)
            print(f"  图片 {i + 1}: 检测到 {num_detections} 个目标")


if __name__ == "__main__":
    # 训练模型
    best_model = train()

    # 可选：快速测试
    if best_model:
        quick_test(best_model)
