"""
单张截图检测演示
功能：对单张图片进行敌人检测
"""
import cv2
import sys
from pathlib import Path
from ultralytics import YOLO


def find_latest_model():
    """查找最新训练的模型"""
    models_dir = Path("data/models")
    if not models_dir.exists():
        return None

    model_dirs = sorted(models_dir.glob("train_*"),
                      key=lambda x: x.stat().st_mtime,
                      reverse=True)

    if not model_dirs:
        return None

    best_model = model_dirs[0] / 'weights' / 'best.pt'
    return str(best_model) if best_model.exists() else None


def detect_image(image_path, model_path=None, save_result=True):
    """
    检测单张图片

    Args:
        image_path: 图片路径
        model_path: 模型路径（None则自动查找）
        save_result: 是否保存结果
    """
    # 加载模型
    if model_path is None:
        model_path = find_latest_model()

    if model_path is None:
        print("❌ 错误：未找到训练好的模型")
        print("   请先运行 'python train_model.py' 训练模型")
        return

    print("=" * 60)
    print("单张图片检测")
    print("=" * 60)
    print(f"模型: {model_path}")
    print(f"图片: {image_path}")
    print()

    # 加载模型
    model = YOLO(model_path)

    # 检测
    print("正在检测...")
    results = model(image_path, verbose=False)[0]

    # 统计结果
    boxes = results.boxes
    num_detections = len(boxes)

    # 统计各类别数量
    class_names = ['enemy', 'teammate']
    enemy_count = 0
    teammate_count = 0

    for box in boxes:
        class_id = int(box.cls[0])
        if class_id == 0:
            enemy_count += 1
        elif class_id == 1:
            teammate_count += 1

    print(f"\n检测结果:")
    print(f"  检测到 {enemy_count} 个敌人")
    print(f"  检测到 {teammate_count} 个队友")

    if num_detections > 0:
        print(f"\n详细信息:")
        for i, box in enumerate(boxes):
            conf = float(box.conf[0])
            class_id = int(box.cls[0])
            x1, y1, x2, y2 = map(int, box.xyxy[0].cpu().numpy())

            class_name = class_names[class_id] if class_id < len(class_names) else f"class_{class_id}"

            print(f"  {class_name} {i+1}:")
            print(f"    置信度: {conf:.2%}")
            print(f"    位置: ({x1}, {y1}) -> ({x2}, {y2})")
            print(f"    尺寸: {x2-x1} x {y2-y1}")

    # 可视化
    print(f"\n正在生成可视化结果...")
    annotated = results.plot()

    # 显示
    img_name = Path(image_path).stem
    cv2.imshow(f'Detection: {img_name}', annotated)

    # 保存结果
    if save_result:
        output_dir = Path("demo_results")
        output_dir.mkdir(exist_ok=True)

        output_path = output_dir / f"detected_{img_name}.jpg"
        cv2.imwrite(str(output_path), annotated)
        print(f"✓ 结果已保存: {output_path}")

    print("\n" + "=" * 60)
    print("按任意键关闭窗口...")
    print("=" * 60)

    cv2.waitKey(0)
    cv2.destroyAllWindows()


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  python demo_screenshot.py <image_path> [model_path]")
        print()
        print("示例:")
        print("  python demo_screenshot.py screenshot.jpg")
        print("  python demo_screenshot.py data/labeled/images/frame_001.jpg")
        print("  python demo_screenshot.py test.jpg data/models/train_xxx/weights/best.pt")
        return

    image_path = sys.argv[1]

    if not Path(image_path).exists():
        print(f"❌ 错误：图片不存在 {image_path}")
        return

    # 可选的模型路径
    model_path = sys.argv[2] if len(sys.argv) > 2 else None

    # 检测
    detect_image(image_path, model_path)


if __name__ == "__main__":
    main()
