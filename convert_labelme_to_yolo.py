"""
将labelme的JSON标注转换为YOLO格式
"""
import json
import os
from pathlib import Path


def convert_labelme_to_yolo(json_dir, output_dir, class_names=['enemy', 'teammate']):
    """
    转换labelme JSON标注为YOLO txt格式

    Args:
        json_dir: labelme JSON文件目录
        output_dir: YOLO txt输出目录
        class_names: 类别名称列表
    """
    json_dir = Path(json_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 获取所有JSON文件
    json_files = list(json_dir.glob("*.json"))

    if len(json_files) == 0:
        print(f"❌ 未找到JSON文件: {json_dir}")
        return

    print("=" * 60)
    print("labelme → YOLO 格式转换")
    print("=" * 60)
    print(f"输入目录: {json_dir}")
    print(f"输出目录: {output_dir}")
    print(f"类别: {class_names}")
    print(f"找到 {len(json_files)} 个JSON文件\n")

    converted = 0
    skipped = 0

    for json_file in json_files:
        try:
            # 读取JSON
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 获取图片尺寸
            img_width = data.get('imageWidth')
            img_height = data.get('imageHeight')

            if img_width is None or img_height is None:
                print(f"⚠ 跳过 {json_file.name}: 缺少图片尺寸信息")
                skipped += 1
                continue

            # 获取所有标注
            shapes = data.get('shapes', [])

            if len(shapes) == 0:
                print(f"⚠ 跳过 {json_file.name}: 没有标注")
                skipped += 1
                continue

            # 转换为YOLO格式
            yolo_lines = []

            for shape in shapes:
                label = shape.get('label')
                points = shape.get('points', [])
                shape_type = shape.get('shape_type')

                # 检查是否是矩形
                if shape_type != 'rectangle' or len(points) != 2:
                    continue

                # 获取类别ID
                if label not in class_names:
                    print(f"⚠ 未知类别 '{label}'，跳过")
                    continue

                class_id = class_names.index(label)

                # 提取坐标
                x1, y1 = points[0]
                x2, y2 = points[1]

                # 确保x1<x2, y1<y2
                x_min = min(x1, x2)
                x_max = max(x1, x2)
                y_min = min(y1, y2)
                y_max = max(y1, y2)

                # 转换为YOLO格式（归一化的中心点+宽高）
                x_center = (x_min + x_max) / 2 / img_width
                y_center = (y_min + y_max) / 2 / img_height
                width = (x_max - x_min) / img_width
                height = (y_max - y_min) / img_height

                # 添加到列表
                yolo_lines.append(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}")

            # 保存YOLO txt文件
            if yolo_lines:
                txt_file = output_dir / f"{json_file.stem}.txt"
                with open(txt_file, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(yolo_lines))

                converted += 1

                if converted % 10 == 0:
                    print(f"已转换 {converted} 个文件...")

        except Exception as e:
            print(f"❌ 处理 {json_file.name} 时出错: {e}")
            skipped += 1

    print("\n" + "=" * 60)
    print("转换完成")
    print("=" * 60)
    print(f"✓ 成功转换: {converted} 个")
    if skipped > 0:
        print(f"⚠ 跳过: {skipped} 个")
    print(f"\nYOLO标签已保存至: {output_dir.absolute()}")
    print("=" * 60)


def main():
    """主函数"""
    import sys

    if len(sys.argv) < 2:
        print("使用方法:")
        print("  python convert_labelme_to_yolo.py <json_dir> [output_dir]")
        print()
        print("示例:")
        print("  python convert_labelme_to_yolo.py data/raw_screenshots/bright")
        print("  python convert_labelme_to_yolo.py annotations data/labeled/labels")
        print()
        print("默认:")
        print("  如果不指定output_dir，将输出到 data/labeled/labels")
        return

    json_dir = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "data/labeled/labels"

    if not Path(json_dir).exists():
        print(f"❌ 错误：目录不存在 {json_dir}")
        return

    # 转换
    convert_labelme_to_yolo(json_dir, output_dir)


if __name__ == "__main__":
    main()
