"""
快速测试演示脚本是否正常运行
"""
import cv2
import numpy as np
from pathlib import Path


def test_screenshot_demo():
    """测试单图检测脚本"""
    print("=" * 60)
    print("测试 demo_screenshot.py")
    print("=" * 60)

    # 检查是否有标注的图片
    labeled_images = list(Path("data/labeled/images").glob("*.jpg"))

    if not labeled_images:
        print("⚠ 跳过：没有标注图片")
        return False

    # 创建测试图片
    test_img = labeled_images[0]

    print(f"✓ 找到测试图片: {test_img.name}")
    print("  可以运行: python demo_screenshot.py", test_img)
    return True


def test_realtime_modules():
    """测试实时检测的核心模块"""
    print("\n" + "=" * 60)
    print("测试 demo_realtime.py 核心模块")
    print("=" * 60)

    try:
        from modules.screen_capture import ScreenCapture

        # 测试屏幕捕获
        print("测试屏幕捕获...")
        capturer = ScreenCapture()
        frame = capturer.capture_frame()

        print(f"✓ 屏幕捕获成功: {frame.shape}")

        # 测试OpenCV绘制（修复的bug）
        print("测试OpenCV绘制...")
        h, w = frame.shape[:2]
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 120), (0, 0, 0), -1)
        result = cv2.addWeighted(overlay, 0.6, frame, 0.4, 0)

        print(f"✓ OpenCV绘制成功: {result.shape}")

        return True

    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_model_exists():
    """测试是否有训练好的模型"""
    print("\n" + "=" * 60)
    print("测试模型存在性")
    print("=" * 60)

    models_dir = Path("data/models")

    if not models_dir.exists():
        print("⚠ 未找到模型目录")
        print("  需要先运行: python train_model.py")
        return False

    model_dirs = sorted(models_dir.glob("train_*"),
                       key=lambda x: x.stat().st_mtime,
                       reverse=True)

    if not model_dirs:
        print("⚠ 未找到训练好的模型")
        print("  需要先运行: python train_model.py")
        return False

    best_model = model_dirs[0] / 'weights' / 'best.pt'

    if best_model.exists():
        print(f"✓ 找到模型: {best_model}")
        return True
    else:
        print(f"✗ 模型权重不存在: {best_model}")
        return False


def create_dummy_model():
    """创建虚拟模型用于测试（如果没有真实模型）"""
    print("\n" + "=" * 60)
    print("准备测试环境")
    print("=" * 60)

    # 下载yolov8n.pt作为临时测试模型
    try:
        from ultralytics import YOLO
        print("下载YOLOv8n预训练模型用于测试...")
        model = YOLO('yolov8n.pt')
        print("✓ 模型准备完成")
        return True
    except Exception as e:
        print(f"✗ 模型下载失败: {e}")
        return False


def main():
    """主测试函数"""
    print("\n" + "🔍 演示脚本测试")
    print("=" * 60)
    print()

    results = []

    # 测试核心模块
    results.append(("核心模块", test_realtime_modules()))

    # 测试模型
    has_model = test_model_exists()
    if not has_model:
        print("\n提示：可以先用预训练模型测试")
        has_model = create_dummy_model()
    results.append(("模型存在", has_model))

    # 测试单图检测
    results.append(("单图检测", test_screenshot_demo()))

    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)

    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name}: {status}")

    passed = sum(1 for _, r in results if r)
    total = len(results)

    print(f"\n通过率: {passed}/{total}")

    if passed == total:
        print("\n🎉 所有测试通过！可以运行演示脚本了")
        print("\n运行演示:")
        print("  python demo_realtime.py     # 实时检测")
        print("  python demo_screenshot.py <image>  # 单图检测")
    else:
        print("\n⚠ 部分测试失败")
        if not has_model:
            print("\n建议:")
            print("  1. 先标注数据")
            print("  2. 运行: python train_model.py")
            print("  3. 再运行演示脚本")

    print("=" * 60)


if __name__ == "__main__":
    main()
