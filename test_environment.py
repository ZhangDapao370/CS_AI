"""
环境测试脚本
验证所有依赖是否正确安装
"""
import sys


def test_imports():
    """测试所有依赖导入"""
    print("=" * 60)
    print("测试依赖导入")
    print("=" * 60)

    required_packages = [
        ('torch', 'PyTorch'),
        ('cv2', 'OpenCV'),
        ('numpy', 'NumPy'),
        ('PIL', 'Pillow'),
        ('mss', 'MSS'),
        ('keyboard', 'keyboard'),
        ('yaml', 'PyYAML'),
        ('ultralytics', 'Ultralytics YOLOv8'),
    ]

    failed = []

    for module_name, display_name in required_packages:
        try:
            __import__(module_name)
            print(f"✓ {display_name}")
        except ImportError as e:
            print(f"✗ {display_name} - {e}")
            failed.append(display_name)

    print()

    if failed:
        print(f"❌ {len(failed)} 个依赖缺失，请安装:")
        for pkg in failed:
            print(f"   - {pkg}")
        return False
    else:
        print("✓ 所有依赖已安装")
        return True


def test_gpu():
    """测试GPU可用性"""
    print("\n" + "=" * 60)
    print("测试GPU")
    print("=" * 60)

    try:
        import torch

        if torch.cuda.is_available():
            print(f"✓ GPU可用")
            print(f"  设备: {torch.cuda.get_device_name(0)}")
            print(f"  CUDA版本: {torch.version.cuda}")
            print(f"  PyTorch版本: {torch.__version__}")
            return True
        else:
            print("✗ GPU不可用（将使用CPU训练，速度较慢）")
            return False
    except Exception as e:
        print(f"✗ GPU测试失败: {e}")
        return False


def test_screen_capture():
    """测试屏幕捕获"""
    print("\n" + "=" * 60)
    print("测试屏幕捕获")
    print("=" * 60)

    try:
        from mss import mss
        import numpy as np

        with mss() as sct:
            monitor = sct.monitors[1]
            screenshot = sct.grab(monitor)
            img = np.array(screenshot)

        print(f"✓ 屏幕捕获成功")
        print(f"  分辨率: {img.shape[1]}x{img.shape[0]}")
        print(f"  颜色通道: {img.shape[2]}")
        return True
    except Exception as e:
        print(f"✗ 屏幕捕获失败: {e}")
        return False


def test_yolo():
    """测试YOLO模型"""
    print("\n" + "=" * 60)
    print("测试YOLOv8")
    print("=" * 60)

    try:
        from ultralytics import YOLO
        import torch

        # 加载预训练模型（首次会自动下载）
        print("正在加载YOLOv8n模型（首次运行会下载约6MB）...")
        model = YOLO('yolov8n.pt')

        print(f"✓ YOLOv8模型加载成功")
        print(f"  设备: {'GPU' if torch.cuda.is_available() else 'CPU'}")

        # 测试推理
        print("测试推理...")
        import numpy as np
        test_img = np.zeros((640, 640, 3), dtype=np.uint8)
        results = model(test_img, verbose=False)

        print(f"✓ 推理测试成功")
        return True
    except Exception as e:
        print(f"✗ YOLOv8测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_project_structure():
    """测试项目结构"""
    print("\n" + "=" * 60)
    print("测试项目结构")
    print("=" * 60)

    from pathlib import Path

    required_dirs = [
        'data/raw_screenshots/bright',
        'data/raw_screenshots/dark',
        'data/labeled/images',
        'data/labeled/labels',
        'data/active_learning',
        'data/models',
        'modules',
        'utils',
    ]

    required_files = [
        'data_collector.py',
        'train_model.py',
        'active_learning.py',
        'organize_data.py',
        'modules/screen_capture.py',
        'modules/frame_analyzer.py',
        'utils/config.py',
        'data/labeled/classes.txt',
    ]

    all_ok = True

    print("检查目录:")
    for dir_path in required_dirs:
        if Path(dir_path).exists():
            print(f"  ✓ {dir_path}")
        else:
            print(f"  ✗ {dir_path}")
            all_ok = False

    print("\n检查文件:")
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"  ✓ {file_path}")
        else:
            print(f"  ✗ {file_path}")
            all_ok = False

    print()
    if all_ok:
        print("✓ 项目结构完整")
        return True
    else:
        print("✗ 部分文件/目录缺失")
        return False


def main():
    """主函数"""
    print("\n")
    print("🔍 环境测试开始")
    print("=" * 60)
    print()

    results = []

    # 运行所有测试
    results.append(("依赖导入", test_imports()))
    results.append(("GPU支持", test_gpu()))
    results.append(("屏幕捕获", test_screen_capture()))
    results.append(("YOLOv8", test_yolo()))
    results.append(("项目结构", test_project_structure()))

    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name}: {status}")

    print()
    print(f"通过率: {passed}/{total}")

    if passed == total:
        print("\n🎉 所有测试通过！环境配置完成！")
        print("\n下一步：运行数据采集")
        print("命令: python data_collector.py")
    else:
        print("\n⚠ 部分测试失败，请检查上述错误信息")

    print("=" * 60)


if __name__ == "__main__":
    main()
