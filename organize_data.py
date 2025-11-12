"""
数据整理脚本
功能：将标注后的数据整理到训练目录
"""
import os
import shutil
from pathlib import Path


def organize_labeled_data():
    """整理标注数据：将图片和标签配对"""

    # 源目录
    raw_bright = Path("data/raw_screenshots/bright")
    raw_dark = Path("data/raw_screenshots/dark")
    labels_dir = Path("data/labeled/labels")

    # 目标目录
    images_dir = Path("data/labeled/images")
    images_dir.mkdir(exist_ok=True, parents=True)

    # 获取所有标签文件
    label_files = list(labels_dir.glob("*.txt"))

    if not label_files:
        print("❌ 错误：未找到标注文件！")
        print(f"   请确认标签文件保存在: {labels_dir.absolute()}")
        return

    print("=" * 60)
    print("开始整理标注数据")
    print("=" * 60)
    print(f"找到 {len(label_files)} 个标注文件\n")

    # 复制对应的图片
    copied = 0
    missing = []

    for label_file in label_files:
        # 查找对应的图片（jpg或png）
        img_name = label_file.stem
        found = False

        for raw_dir in [raw_bright, raw_dark]:
            if not raw_dir.exists():
                continue

            for ext in ['.jpg', '.png', '.jpeg']:
                img_path = raw_dir / f"{img_name}{ext}"
                if img_path.exists():
                    # 复制图片到labeled/images
                    dest_path = images_dir / f"{img_name}{ext}"
                    shutil.copy(img_path, dest_path)
                    copied += 1
                    found = True

                    if copied % 20 == 0:
                        print(f"已处理 {copied} 张图片...")

                    break

            if found:
                break

        if not found:
            missing.append(img_name)

    print("\n" + "=" * 60)
    print("整理完成")
    print("=" * 60)
    print(f"✓ 已复制 {copied} 张标注图片")
    print(f"  图片目录: {images_dir.absolute()}")
    print(f"  标签目录: {labels_dir.absolute()}")

    if missing:
        print(f"\n⚠ 警告：{len(missing)} 个标签找不到对应图片")
        print("缺失的图片文件名:")
        for name in missing[:10]:  # 只显示前10个
            print(f"  - {name}")
        if len(missing) > 10:
            print(f"  ... 还有 {len(missing) - 10} 个")

    print("\n✓ 数据已准备好用于训练！")
    print("=" * 60)


def verify_labels():
    """验证标注数据完整性"""
    images_dir = Path("data/labeled/images")
    labels_dir = Path("data/labeled/labels")

    if not images_dir.exists() or not labels_dir.exists():
        print("❌ 错误：labeled目录不存在")
        return

    images = list(images_dir.glob("*.jpg")) + list(images_dir.glob("*.png"))
    labels = list(labels_dir.glob("*.txt"))

    print("\n" + "=" * 60)
    print("数据验证报告")
    print("=" * 60)
    print(f"图片数量: {len(images)}")
    print(f"标签数量: {len(labels)}")

    # 检查配对
    image_stems = {img.stem for img in images}
    label_stems = {lbl.stem for lbl in labels}

    missing_labels = image_stems - label_stems
    missing_images = label_stems - image_stems

    if missing_labels:
        print(f"\n⚠ 警告：{len(missing_labels)} 张图片没有标签")

    if missing_images:
        print(f"\n⚠ 警告：{len(missing_images)} 个标签没有对应图片")

    if not missing_labels and not missing_images:
        print("\n✓ 所有数据配对正确！")

    # 统计标注框数量
    total_boxes = 0
    for label_file in labels:
        with open(label_file, 'r') as f:
            total_boxes += len(f.readlines())

    print(f"\n标注统计:")
    print(f"  总标注框数: {total_boxes}")
    if len(labels) > 0:
        print(f"  平均每张图: {total_boxes / len(labels):.1f} 个目标")

    print("=" * 60)


if __name__ == "__main__":
    # 整理数据
    organize_labeled_data()

    # 验证数据
    verify_labels()
